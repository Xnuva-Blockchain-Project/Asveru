#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Offline structural witness inventory. Input: complete getblock(hash,2) JSONL."""
import argparse
import collections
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

def inventory(lines, genesis, tip, height):
    native, wrapped = collections.Counter(), collections.Counter()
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
        previous = block_hash
        seen += 1
    if seen != height + 1 or previous != tip:
        raise ValueError("incomplete or different tip snapshot")
    return {"schema": 1, "genesis": genesis, "tip": tip, "height": height,
            "blocks": seen, "transactions": transactions, "outputs": outputs,
            "native_program_shapes": dict(sorted(native.items())),
            "single_push_redeem_candidates": dict(sorted(wrapped.items())),
            "limitations": ["structural inventory only; does not validate block hashes or merkle roots",
                            "redeem candidates are not authenticated P2SH spends",
                            "does not classify unspent outputs or establish safe activation"]}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True, type=pathlib.Path)
    p.add_argument("--genesis", required=True)
    p.add_argument("--tip", required=True)
    p.add_argument("--height", required=True, type=int)
    p.add_argument("--output", required=True, type=pathlib.Path)
    a = p.parse_args()
    with a.input.open(encoding="utf-8") as f:
        report = inventory(f, a.genesis, a.tip, a.height)
    with a.output.open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        f.write("\n")

if __name__ == "__main__":
    main()
