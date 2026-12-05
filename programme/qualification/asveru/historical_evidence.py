#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Read-only Hopium header evidence; never sets consensus or activates mainnet."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import struct
import subprocess

GENESIS = "00000270333dc42277a321c31bf0107115d8d6b551279e4c13c187a36ec6e133"
BURIAL = 500
ZERO = "0" * 64


def require(condition, message):
    if not condition:
        raise ValueError(message)


def header_identity(raw):
    header = bytes.fromhex(raw)
    require(len(header) == 80, "Expected exact 80-byte header")
    version, = struct.unpack_from("<i", header)
    if version <= 6:
        digest = hashlib.scrypt(header, salt=header, n=1024, r=1, p=1, dklen=32)
    else:
        digest = hashlib.sha256(hashlib.sha256(header).digest()).digest()
    return digest[::-1].hex(), header[4:36][::-1].hex()


def block_work(raw):
    bits, = struct.unpack_from("<I", bytes.fromhex(raw), 72)
    size, word = bits >> 24, bits & 0x007fffff
    require(not (bits & 0x00800000), "Negative compact target")
    target = word >> (8 * (3 - size)) if size <= 3 else word << (8 * (size - 3))
    require(0 < target < (1 << 256), "Invalid compact target")
    # Same integer formula as both historical Hopium and native Asveru.
    return (1 << 256) // (target + 1)


def verify(bundle):
    require(bundle["schema"] == 1 and bundle["network"] == "main", "Wrong evidence schema/network")
    height = bundle["anchor_height"]
    require(type(height) is int and height >= 1, "Invalid anchor height")
    require(bundle["tip_height"] - height >= BURIAL, "Anchor not buried")
    headers = bundle["headers"]
    require(len(headers) == height + 1, "Incomplete header ancestry")
    previous, total, block1 = ZERO, 0, None
    for index, raw in enumerate(headers):
        actual, parent = header_identity(raw)
        require(parent == previous, f"Ancestry mismatch at {index}")
        if index == 0:
            require(actual == GENESIS, "Wrong historical genesis")
        if index == 1:
            block1 = actual
        total += block_work(raw)
        require(total < (1 << 256), "Chainwork overflow")
        previous = actual
    require(previous == bundle["anchor_hash"], "Anchor hash mismatch")
    require(block1 == bundle["block1_hash"], "Block-one mismatch")
    require(total == int(bundle["reported_anchor_chainwork"], 16), "Reported chainwork mismatch")
    return {"genesis": GENESIS, "block1": block1, "buried_anchor_height": height,
            "buried_anchor_hash": previous, "minimum_chainwork": f"{total:064x}"}


def capture(args):
    command = list(args.cli)
    if command and command[0] == "--":
        command.pop(0)
    require(bool(command), "Provide the existing local CLI and its connection arguments")

    def rpc(method, *params, structured=False):
        result = subprocess.run([*command, method, *map(str, params)], check=True,
                                capture_output=True, text=True, timeout=60)
        value = result.stdout.strip()
        return json.loads(value) if structured else value

    status = rpc("getblockchaininfo", structured=True)
    require(status["chain"] == "main", "Not mainnet")
    tip_height = int(status["blocks"])
    tip_hash = status["bestblockhash"]
    require(tip_height == int(rpc("getblockcount")), "Tip changed before capture")
    height = args.anchor if args.anchor is not None else tip_height - BURIAL
    require(1 <= height <= tip_height - BURIAL, "Anchor must be at least 500 blocks below tip")
    require(rpc("getblockhash", 0) == GENESIS, "Not the historical Hopium chain")
    block1 = rpc("getblockhash", 1)
    anchor = rpc("getblockhash", height)
    info = rpc("getblockheader", anchor, structured=True)
    require(info["height"] == height and info["hash"] == anchor, "RPC anchor mismatch")
    require(info["confirmations"] >= BURIAL + 1, "RPC anchor is not buried")
    headers = []
    current = anchor
    for h in range(height, -1, -1):
        raw = rpc("getblockheader", current, "false")
        actual, previous = header_identity(raw)
        require(actual == current, f"Header identity mismatch at {h}")
        headers.append(raw)
        current = previous
    require(current == ZERO, "Genesis predecessor is not zero")
    require(rpc("getblockhash", height) == anchor and
            rpc("getblockhash", tip_height) == tip_hash, "Captured branch changed")
    bundle = {"schema": 1, "network": "main", "source_label": args.source,
              "captured_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "tip_height": tip_height, "tip_hash": tip_hash,
              "peer_count": int(rpc("getconnectioncount")),
              "anchor_height": height, "anchor_hash": anchor, "block1_hash": block1,
              "reported_anchor_chainwork": info["chainwork"], "headers": headers[::-1]}
    candidate = verify(bundle)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(bundle, stream, indent=2)
        stream.write("\n")
    print(json.dumps({"result": "single-source-header-evidence", "candidate": candidate,
                      "tip_height": tip_height, "peer_count": bundle["peer_count"],
                      "evidence_sha256": hashlib.sha256(args.output.read_bytes()).hexdigest(),
                      "output": str(args.output)}, indent=2))


def compare(args):
    first, second = (json.loads(p.read_text()) for p in (args.first, args.second))
    require(first["source_label"] != second["source_label"], "Distinct node labels required")
    a, b = verify(first), verify(second)
    require(a == b and first["headers"] == second["headers"], "Captured historical ancestry differs")
    print(json.dumps({"result": "matching-header-evidence", "candidate": a,
                      "sources": [first["source_label"], second["source_label"]],
                      "evidence_sha256": [hashlib.sha256(p.read_bytes()).hexdigest()
                                          for p in (args.first, args.second)],
                      "limits": "Operator must verify independent nodes and full native replay; no PoS proof or issuance validation from headers alone."}, indent=2))


def selftest():
    genesis = (struct.pack("<i", 1) + bytes(32) +
               bytes.fromhex("ce5b6c5f10dcef789266b8c446915af0da47ab10a2572cd226b7055559a44a37")[::-1] +
               struct.pack("<III", 1739371451, 0x1e0fffff, 547879)).hex()
    require(header_identity(genesis) == (GENESIS, ZERO), "Historical genesis vector")
    require(block_work(genesis) == 1048577, "Historical genesis work vector")
    # Synthetic linked version-7 header exercises hashing and cumulative work,
    # not actual historical PoS validation.
    child = (struct.pack("<i", 7) + bytes.fromhex(GENESIS)[::-1] + bytes(32) +
             struct.pack("<III", 1739371460, 0x1e0fffff, 0)).hex()
    child_hash, _ = header_identity(child)
    bundle = {"schema": 1, "network": "main", "anchor_height": 1,
              "tip_height": 501, "headers": [genesis, child], "anchor_hash": child_hash,
              "block1_hash": child_hash, "reported_anchor_chainwork": f"{2 * block_work(genesis):064x}"}
    verify(bundle)
    for changed in ({"reported_anchor_chainwork": "0"}, {"tip_height": 500},
                    {"headers": [genesis, genesis]}, {"anchor_hash": ZERO}):
        try:
            verify({**bundle, **changed})
        except ValueError:
            continue
        raise RuntimeError("Rejected evidence mutation was accepted")
    print("PASS historical genesis, ancestry, chainwork and rejection vectors")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    collect = commands.add_parser("capture")
    collect.add_argument("--source", required=True)
    collect.add_argument("--anchor", type=int)
    collect.add_argument("--output", required=True, type=Path)
    collect.add_argument("cli", nargs=argparse.REMAINDER)
    check = commands.add_parser("compare")
    check.add_argument("first", type=Path)
    check.add_argument("second", type=Path)
    commands.add_parser("selftest")
    args = parser.parse_args()
    if args.mode == "capture":
        capture(args)
    elif args.mode == "compare":
        compare(args)
    else:
        selftest()


if __name__ == "__main__":
    main()
