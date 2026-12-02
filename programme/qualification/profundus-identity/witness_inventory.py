#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Offline structural witness inventory. Input: complete getblock(hash,2) JSONL."""
import argparse
import collections
import hashlib
import subprocess
import json
import pathlib
import re

HASH = re.compile(r"[0-9a-f]{64}\Z")

def script(value):
    if not isinstance(value, str) or len(value) % 2 or not re.fullmatch(r"[0-9a-fA-F]*", value):
        raise ValueError("invalid script hex")
    return bytes.fromhex(value)

def witness(raw):
    if len(raw) < 4 or len(raw) > 42:
        return None
    version = 0 if raw[0] == 0 else raw[0] - 0x50 if 0x51 <= raw[0] <= 0x60 else None
    if version is None or raw[1] != len(raw) - 2:
        return None
    return f"v{version}:{raw[1]}"

def single_push(raw):
    if not raw:
        return None
    op, offset = raw[0], 1
    if 1 <= op <= 75:
        count = op
    elif op in (76, 77, 78):
        size = {76: 1, 77: 2, 78: 4}[op]
        if len(raw) < 1 + size:
            return None
        count = int.from_bytes(raw[1:1+size], "little")
        offset += size
    else:
        return None
    return raw[offset:] if len(raw) == offset + count else None

def inventory(lines, genesis, tip, height, bind_prevouts=False):
    native, wrapped = collections.Counter(), collections.Counter()
    bound, nonmatching = collections.Counter(), collections.Counter()
    prevouts_checked = 0
    previous = None
    transactions = outputs = 0
    if height < 0 or not HASH.fullmatch(genesis) or not HASH.fullmatch(tip):
        raise ValueError("invalid expected snapshot")
    seen = 0
    for h, line in enumerate(lines):
        block = json.loads(line)
        block_hash = block["hash"]
        if not HASH.fullmatch(block_hash) or type(block["height"]) is not int or block["height"] != h:
            raise ValueError("invalid hash or noncontiguous height")
        if h == 0:
            if block_hash != genesis or block.get("previousblockhash") is not None:
                raise ValueError("genesis mismatch")
        elif block["previousblockhash"] != previous:
            raise ValueError("chain discontinuity")
        if h > height:
            raise ValueError("snapshot exceeded")
        txs = block["tx"]
        if not isinstance(txs, list) or not txs or block["nTx"] != len(txs):
            raise ValueError("missing decoded transactions")
        for tx in txs:
            transactions += 1
            for out in tx["vout"]:
                outputs += 1
                key = witness(script(out["scriptPubKey"]["hex"]))
                if key:
                    native[key] += 1
            for inp in tx["vin"]:
                if "coinbase" in inp:
                    continue
                push = single_push(script(inp["scriptSig"]["hex"]))
                key = witness(push) if push is not None else None
                if key:
                    wrapped[key] += 1
                if bind_prevouts:
                    # Trusted node undo-derived prevout data; missing data fails closed.
                    prevout = inp.get("prevout")
                    if not isinstance(prevout, dict) or not isinstance(prevout.get("scriptPubKey"), dict):
                        raise ValueError("missing undo-derived prevout evidence")
                    previous_script = script(prevout["scriptPubKey"]["hex"])
                    prevouts_checked += 1
                    if key:
                        digest = hashlib.new("ripemd160", hashlib.sha256(push).digest()).digest()
                        if previous_script == b"\xa9\x14" + digest + b"\x87":
                            bound[key] += 1
                        else:
                            nonmatching[key] += 1
        previous = block_hash
        seen += 1
    if seen != height + 1 or previous != tip:
        raise ValueError("incomplete or different tip snapshot")
    report = {"schema": 1, "genesis": genesis, "tip": tip, "height": height,
            "blocks": seen, "transactions": transactions, "outputs": outputs,
            "native_program_shapes": dict(sorted(native.items())),
            "single_push_redeem_candidates": dict(sorted(wrapped.items())),
            "limitations": ["structural inventory only; does not validate block hashes or merkle roots",
                            "redeem candidates are not authenticated P2SH spends",
                            "does not classify unspent outputs or establish safe activation"]}
    if bind_prevouts:
        report["prevout_evidence"] = {
            "source": "trusted RPC verbosity 3 undo records",
            "inputs_checked": prevouts_checked,
            "p2sh_hash_matched_shapes": dict(sorted(bound.items())),
            "nonmatching_redeem_candidates": dict(sorted(nonmatching.items())),
        }
        report["limitations"][1] = "P2SH hash matches use trusted RPC undo data; not independent spend validation"
    return report

def export_snapshot(rpc, directory, genesis, tip, height, chain, bind_prevouts=False):
    """Read-only capture from a caller-trusted local node; manifest written last.

    A complete manifest proves capture consistency and file identity, not
    independent consensus validation. No activation decision is made.
    """
    if type(height) is not int or height < 0 or not HASH.fullmatch(genesis) or not HASH.fullmatch(tip):
        raise ValueError("invalid expected snapshot")
    if not chain:
        raise ValueError("expected chain required")

    def boundary():
        info = json.loads(rpc("getblockchaininfo"))
        if (info["chain"] != chain or info["blocks"] != height or
                info["bestblockhash"] != tip or info.get("pruned") is not False or
                rpc("getblockhash", "0").strip() != genesis or
                rpc("getblockhash", str(height)).strip() != tip):
            raise ValueError("wrong chain, incomplete/pruned node or changed tip")
        return {k: info.get(k) for k in
                ("chain", "blocks", "headers", "bestblockhash", "initialblockdownload", "pruned")}

    before = boundary()
    directory = pathlib.Path(directory)
    directory.mkdir(exist_ok=False)
    digest = hashlib.sha256()
    length = 0
    # Preserve exact JSON numeric tokens; joining pretty-printed lines
    # does not change strings (JSON cannot contain literal newlines in them).
    with (directory / "blocks.jsonl.partial").open("xb") as output:
        def lines():
            nonlocal length
            for h in range(height + 1):
                block_hash = rpc("getblockhash", str(h)).strip()
                if not HASH.fullmatch(block_hash):
                    raise ValueError("invalid RPC block hash")
                raw = rpc("getblock", block_hash, "3" if bind_prevouts and h > 0 else "2")
                line = "".join(part.strip() for part in raw.split("\n"))
                block = json.loads(line)
                if block["hash"] != block_hash or block["height"] != h:
                    raise ValueError("RPC response does not match request")
                encoded = (line + "\n").encode("utf-8")
                output.write(encoded)
                digest.update(encoded)
                length += len(encoded)
                yield line
        report = inventory(lines(), genesis, tip, height, bind_prevouts)
    after = boundary()
    (directory / "blocks.jsonl.partial").rename(directory / "blocks.jsonl")
    manifest = {"schema": 1, "status": "capture_complete",
                "node_before": before, "node_after": after,
                "data": {"file": "blocks.jsonl", "bytes": length, "sha256": digest.hexdigest()},
                "inventory": report,
                "limitations": ["trusted local RPC capture, not independently authenticated block data",
                                "tip equality cannot rule out a transient reorganisation",
                                ("P2SH matches use trusted RPC undo data; no independent validation or UTXO classification"
                                 if bind_prevouts else "does not authenticate P2SH prevouts or classify UTXOs"),
                                "not proof of safe activation"]}
    with (directory / "manifest.json.partial").open("x", encoding="utf-8") as out:
        json.dump(manifest, out, indent=2)
        out.write("\n")
    (directory / "manifest.json.partial").rename(directory / "manifest.json")
    return manifest


def cli_rpc(executable, datadir=None, conf=None):
    command = [str(executable)]
    if datadir is not None:
        command.append("-datadir=" + str(datadir))
    if conf is not None:
        command.append("-conf=" + str(conf))

    def call(method, *args):
        # No shell, no credentials in arguments, no mutating RPC methods.
        if method not in ("getblockchaininfo", "getblockhash", "getblock"):
            raise ValueError("unsupported read-only RPC")
        try:
            return subprocess.run(command + [method, *args], check=True,
                                  capture_output=True, text=True, timeout=120).stdout
        except (subprocess.SubprocessError, OSError) as exc:
            raise RuntimeError("local CLI RPC failed: " + method) from exc
    return call


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--input", type=pathlib.Path)
    mode.add_argument("--export-dir", type=pathlib.Path)
    p.add_argument("--cli", type=pathlib.Path)
    p.add_argument("--datadir", type=pathlib.Path)
    p.add_argument("--conf", type=pathlib.Path)
    p.add_argument("--chain", default="main")
    p.add_argument("--bind-prevouts", action="store_true", help="require undo-derived RPC prevout evidence")
    p.add_argument("--genesis", required=True)
    p.add_argument("--tip", required=True)
    p.add_argument("--height", required=True, type=int)
    p.add_argument("--output", type=pathlib.Path)
    a = p.parse_args()
    if a.export_dir is not None:
        if a.cli is None or a.output is not None:
            p.error("--export-dir requires --cli, not --output")
        export_snapshot(cli_rpc(a.cli, a.datadir, a.conf), a.export_dir,
                        a.genesis, a.tip, a.height, a.chain, a.bind_prevouts)
        return
    if a.output is None or a.cli is not None or a.datadir is not None or a.conf is not None:
        p.error("--input requires --output and no RPC configuration")
    with a.input.open(encoding="utf-8") as f:
        report = inventory(f, a.genesis, a.tip, a.height, a.bind_prevouts)
    with a.output.open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        f.write("\n")

if __name__ == "__main__":
    main()
