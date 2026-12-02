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

def p2sh(raw):
    return len(raw) == 23 and raw[:2] == b"\xa9\x14" and raw[-1:] == b"\x87"


def outpoint(txid, index):
    if not isinstance(txid, str) or not HASH.fullmatch(txid) or type(index) is not int or not 0 <= index <= 0xffffffff:
        raise ValueError("invalid outpoint")
    return txid, index


def candidate_digest(rows):
    """Canonical SHA256 of sorted outpoint/script tuples; not a chainstate hash."""
    digest = hashlib.sha256()
    for (txid, index), raw in sorted(rows.items()):
        digest.update((txid + ":" + str(index) + ":" + raw.hex() + "\n").encode("ascii"))
    return digest.hexdigest()


def compare_native_scan(report, scan):
    """Compare a complete native raw-descriptor scan at the same pinned tip."""
    contract = report["candidate_scan_contract"]
    scripts = set(contract["script_hex"])
    if not scripts:
        raise ValueError("empty historical candidate script inventory; no native scan comparison")
    if (scan.get("success") is not True or type(scan.get("height")) is not int or
            scan["height"] != report["height"] or scan.get("bestblock") != report["tip"]):
        raise ValueError("native scan incomplete or wrong snapshot")
    if type(scan.get("txouts")) is not int or scan["txouts"] < 0 or not isinstance(scan.get("unspents"), list):
        raise ValueError("malformed native scan")
    rows = {}
    for entry in scan["unspents"]:
        point = outpoint(entry["txid"], entry["vout"])
        raw = script(entry["scriptPubKey"])
        if raw.hex() not in scripts or point in rows:
            raise ValueError("unexpected script or duplicate native outpoint")
        rows[point] = raw
    if len(rows) > scan["txouts"]:
        raise ValueError("inconsistent native scan count")
    matched = len(rows) == contract["expected_outpoints"] and candidate_digest(rows) == contract["expected_sha256"]
    if not matched:
        raise ValueError("native chainstate candidate set differs from historical replay")
    return {"status": "candidate_sets_match", "height": report["height"],
            "tip": report["tip"], "matched_outpoints": len(rows),
            "sha256": candidate_digest(rows),
            "scope": "same-tip trusted-node comparison for observed scripts only; not independent consensus validation"}


def native_scan_plan(report, max_bytes=512*1024, max_descriptors=4096):
    """Deterministic bounded JSON argument files for native scantxoutset.
    Use one scan where practical; partitions each require a full UTXO scan.
    The byte/count bounds are operational conveniences, not RPC limits.
    """
    if type(max_bytes) is not int or not 128 <= max_bytes <= 512*1024:
        raise ValueError("invalid descriptor byte bound")
    if type(max_descriptors) is not int or not 1 <= max_descriptors <= 4096:
        raise ValueError("invalid descriptor count bound")
    contract = report["candidate_scan_contract"]
    scripts = contract["script_hex"]
    if not scripts or scripts != sorted(set(scripts)):
        raise ValueError("empty or noncanonical candidate script inventory")
    chunks = []
    group = []
    used = 3  # JSON brackets and final newline
    def emit():
        payload = (json.dumps(group,separators=(",",":"))+"\n").encode("ascii")
        if len(payload)>max_bytes:
            raise ValueError("descriptor argument exceeds bound")
        number = len(chunks)+1
        chunks.append(({
            "descriptor_file":f"descriptors-{number:06d}.json",
            "result_file":f"scan-{number:06d}.json",
            "descriptor_count":len(group),
            "bytes":len(payload),
            "sha256":hashlib.sha256(payload).hexdigest(),
        },payload))
    for raw in scripts:
        decoded = script(raw)
        if decoded.hex()!=raw or not (witness(decoded) or p2sh(decoded)):
            raise ValueError("not a canonical candidate script")
        descriptor = "raw("+raw+")"
        size = len(json.dumps(descriptor).encode("ascii"))
        if size+3>max_bytes:
            raise ValueError("one descriptor exceeds bound")
        if group and (len(group)>=max_descriptors or used+1+size>max_bytes):
            emit()
            group = []
            used = 3
        used += size + (1 if group else 0)
        group.append(descriptor)
    if group:
        emit()
    manifest = {"schema":1,"genesis":report["genesis"],"tip":report["tip"],
        "height":report["height"],"expected_outpoints":contract["expected_outpoints"],
        "expected_sha256":contract["expected_sha256"],
        "max_bytes":max_bytes,"max_descriptors":max_descriptors,
        "batches":[metadata for metadata,_ in chunks]}
    return manifest,chunks


def write_native_scan_plan(report, directory):
    """Write new immutable-by-convention evidence files, no RPC execution."""
    manifest,chunks = native_scan_plan(report)
    directory = pathlib.Path(directory)
    directory.mkdir(exist_ok=False)
    for metadata,payload in chunks:
        with (directory/metadata["descriptor_file"]).open("xb") as out:
            out.write(payload)
    with (directory/"scan-plan.json").open("x",encoding="utf-8") as out:
        json.dump(manifest,out,indent=2)
        out.write("\n")
    return manifest


def compare_native_batches(report, plan_directory, result_directory):
    """Check each saved scan against its exact partition and pinned tip.
    The trusted native scan cannot independently prove history completeness.
    """
    plan_directory = pathlib.Path(plan_directory)
    result_directory = pathlib.Path(result_directory)
    with (plan_directory/"scan-plan.json").open(encoding="utf-8") as inp:
        actual = json.load(inp)
    # Rebuild from verified capture rather than trusting a supplied plan.
    expected,chunks = native_scan_plan(report)
    if actual != expected:
        raise ValueError("scan plan does not match verified history")
    expected_results = {metadata["result_file"] for metadata,_ in chunks}
    if {p.name for p in result_directory.glob("scan-*.json")} != expected_results:
        raise ValueError("missing or unexpected batch results")
    rows = []
    points = set()
    evidence = []
    total = None
    for metadata,payload in chunks:
        if (plan_directory/metadata["descriptor_file"]).read_bytes()!=payload:
            raise ValueError("descriptor argument file changed")
        allowed = {item[4:-1] for item in json.loads(payload)}
        source = (result_directory/metadata["result_file"]).read_bytes()
        scan = json.loads(source)
        if (scan.get("success") is not True or type(scan.get("height")) is not int
                or scan["height"]!=report["height"] or scan.get("bestblock")!=report["tip"]):
            raise ValueError("native scan incomplete or wrong snapshot")
        if type(scan.get("txouts")) is not int or scan["txouts"]<0 or not isinstance(scan.get("unspents"),list):
            raise ValueError("malformed native scan")
        if total is None:
            total = scan["txouts"]
        if total!=scan["txouts"] or len(scan["unspents"])>total:
            raise ValueError("inconsistent native total UTXO count")
        for entry in scan["unspents"]:
            point = outpoint(entry["txid"],entry["vout"])
            raw = script(entry["scriptPubKey"]).hex()
            if raw not in allowed or point in points:
                raise ValueError("wrong partition or duplicate native outpoint")
            points.add(point)
            rows.append(entry)
        evidence.append({"file":metadata["result_file"],"sha256":hashlib.sha256(source).hexdigest(),
                         "matches":len(scan["unspents"])})
    # Reuse the single-scan comparison, including the complete set digest.
    result = compare_native_scan(report,{"success":True,"height":report["height"],
        "bestblock":report["tip"],"txouts":total,"unspents":rows})
    result["batches"] = evidence
    return result


def inventory(lines, genesis, tip, height, bind_prevouts=False, track_unspent=False):
    if track_unspent and not bind_prevouts:
        raise ValueError("unspent inventory requires prevout evidence")
    # Track only native witness and P2SH outputs. This is not a full UTXO
    # database or consensus replay. Ambiguous duplicate outpoints fail closed.
    tracked = {}
    revealed = {}
    historical_scripts = set()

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
                    if track_unspent:
                        point = outpoint(inp["txid"], inp["vout"])
                        candidate = witness(previous_script) or p2sh(previous_script)
                        if candidate:
                            if tracked.pop(point, None) != previous_script:
                                raise ValueError("candidate prevout missing, duplicated or mismatched")
                        elif point in tracked:
                            raise ValueError("undo script disagrees with tracked output")
                    if key:
                        digest = hashlib.new("ripemd160", hashlib.sha256(push).digest()).digest()
                        if previous_script == b"\xa9\x14" + digest + b"\x87":
                            bound[key] += 1
                            if track_unspent:
                                if previous_script in revealed and revealed[previous_script] != key:
                                    raise ValueError("ambiguous revealed redeem shape")
                                revealed[previous_script] = key
                        else:
                            nonmatching[key] += 1
            if track_unspent:
                # Inputs must be consumed before inserting the current
                # transaction's outputs; earlier same-block outputs exist.
                # Native ConnectBlock excludes genesis transactions.
                txid = tx["txid"]
                if not isinstance(txid, str) or not HASH.fullmatch(txid):
                    raise ValueError("invalid transaction id")
                for i, out in enumerate(tx["vout"]):
                    if type(out["n"]) is not int or out["n"] != i:
                        raise ValueError("noncanonical output index")
                    raw = script(out["scriptPubKey"]["hex"])
                    point = outpoint(txid, i)
                    if point in tracked:
                        raise ValueError("ambiguous duplicate unspent outpoint")
                    if witness(raw) or p2sh(raw):
                        historical_scripts.add(raw.hex())
                        if h != 0:
                            tracked[point] = raw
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

    if track_unspent:
        native_live, known_p2sh = collections.Counter(), collections.Counter()
        unknown_p2sh = 0
        for raw in tracked.values():
            shape = witness(raw)
            if shape:
                native_live[shape] += 1
            elif raw in revealed:
                known_p2sh[revealed[raw]] += 1
            else:
                unknown_p2sh += 1
        report["candidate_unspent_evidence"] = {
            "native_shapes": dict(sorted(native_live.items())),
            "p2sh_previously_revealed_shapes": dict(sorted(known_p2sh.items())),
            "p2sh_without_matching_revealed_witness_shape": unknown_p2sh,
            "tracked_outpoints": len(tracked),
            "scope": "trusted history replay of candidate scripts only; not node UTXO proof",
        }
        report["limitations"][2] = "candidate-only unspent replay; no independent UTXO or activation proof"
        report["candidate_scan_contract"] = {
            "script_hex": sorted(historical_scripts),
            "scan_objects": ["raw(" + raw + ")" for raw in sorted(historical_scripts)],
            "expected_outpoints": len(tracked),
            "expected_sha256": candidate_digest(tracked),
        }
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



def verify_capture(directory, genesis, tip, height, chain, track_unspent=False):
    """Verify captured bytes and recompute the original report before optional replay."""
    directory = pathlib.Path(directory)
    with (directory / "manifest.json").open(encoding="utf-8") as inp:
        manifest = json.load(inp)
    if manifest.get("schema") != 1 or manifest.get("status") != "capture_complete":
        raise ValueError("incomplete or unsupported capture")
    if manifest["data"]["file"] != "blocks.jsonl":
        raise ValueError("unexpected capture filename")
    original = manifest["inventory"]
    for side in ("node_before", "node_after"):
        boundary = manifest[side]
        if (boundary["chain"] != chain or boundary["blocks"] != height or
                boundary["bestblockhash"] != tip or boundary["pruned"] is not False):
            raise ValueError("manifest boundary mismatch")
    bind = "prevout_evidence" in original
    if track_unspent and not bind:
        raise ValueError("capture has no prevout evidence")
    digest = hashlib.sha256()
    length = 0
    with (directory / "blocks.jsonl").open("rb") as source:
        def lines():
            nonlocal length
            for line in source:
                digest.update(line)
                length += len(line)
                yield line.decode("utf-8")
        report = inventory(lines(), genesis, tip, height, bind, track_unspent)
    if length != manifest["data"]["bytes"] or digest.hexdigest() != manifest["data"]["sha256"]:
        raise ValueError("capture integrity mismatch")
    comparison = dict(report)
    comparison.pop("candidate_unspent_evidence", None)
    comparison.pop("candidate_scan_contract", None)
    if track_unspent:
        comparison["limitations"] = list(comparison["limitations"])
        comparison["limitations"][2] = "does not classify unspent outputs or establish safe activation"
    if comparison != original:
        raise ValueError("recomputed inventory differs from manifest")
    return report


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
    mode.add_argument("--verify-dir", type=pathlib.Path)
    p.add_argument("--track-unspent", action="store_true")
    scans = p.add_mutually_exclusive_group()
    scans.add_argument("--native-scan", type=pathlib.Path, help="compare saved native scantxoutset JSON, never execute RPC")
    scans.add_argument("--prepare-scan-plan", type=pathlib.Path, help="write descriptor files for isolated native scans")
    scans.add_argument("--native-batches", type=pathlib.Path, help="compare saved native scan batch result directory")
    p.add_argument("--scan-plan", type=pathlib.Path, help="descriptor plan directory for --native-batches")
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
    if any(x is not None for x in (a.native_scan,a.prepare_scan_plan,a.native_batches,a.scan_plan)) and (a.verify_dir is None or not a.track_unspent):
        p.error("native scan tooling requires --verify-dir and --track-unspent")
    if (a.native_batches is None)!=(a.scan_plan is None):
        p.error("--native-batches and --scan-plan must be used together")
    if a.verify_dir is not None:
        if a.output is None or a.cli is not None or a.datadir is not None or a.conf is not None or a.bind_prevouts:
            p.error("--verify-dir requires --output and uses capture manifest mode")
        report = verify_capture(a.verify_dir, a.genesis, a.tip, a.height, a.chain, a.track_unspent)
        if a.native_scan is not None:
            with a.native_scan.open(encoding="utf-8") as native:
                report["native_scan_comparison"] = compare_native_scan(report, json.load(native))
        if a.prepare_scan_plan is not None:
            report["native_scan_plan"] = write_native_scan_plan(report,a.prepare_scan_plan)
        if a.native_batches is not None:
            report["native_scan_comparison"] = compare_native_batches(report,a.scan_plan,a.native_batches)
        with a.output.open("x", encoding="utf-8") as out:
            json.dump(report, out, indent=2)
            out.write("\n")
        return
    if a.export_dir is not None:
        if a.cli is None or a.output is not None or a.track_unspent:
            p.error("--export-dir requires --cli, not --output")
        export_snapshot(cli_rpc(a.cli, a.datadir, a.conf), a.export_dir,
                        a.genesis, a.tip, a.height, a.chain, a.bind_prevouts)
        return
    if a.output is None or a.cli is not None or a.datadir is not None or a.conf is not None:
        p.error("--input requires --output and no RPC configuration")
    with a.input.open(encoding="utf-8") as f:
        report = inventory(f, a.genesis, a.tip, a.height, a.bind_prevouts, a.track_unspent)
    with a.output.open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        f.write("\n")

if __name__ == "__main__":
    main()
