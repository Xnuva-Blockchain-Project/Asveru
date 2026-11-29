#!/usr/bin/env python3
"""Compare two already-running nodes using read-only RPCs.
No mining, wallet, shutdown, network reconfiguration or database changes.
Candidate anchor corroboration only; never enables mainnet block production.
Run on trusted independent Europa/Aurzola nodes with explicit configs.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

GENESIS = "3371d05fac15f3aa5ceb494538e736ea3b9fcb5c78613ef57c0abe3205ac44a3"
BLOCK1 = "b4bfd0c47191b145e6a74fedc9398cf3b08102418fc23639cca263bb533104e7"
HEIGHT = 13000
ANCHOR = "fec01c387598a2323026285963474e4d14e990e3b5a9d4cacae6f93bea847e07"
WORK = "000000000000000000000000000000000000000000000000000046e2d6b92b7d"

p = argparse.ArgumentParser(description=__doc__)
for label in ("legacy", "modern"):
    for field in ("cli", "conf", "datadir"):
        p.add_argument(f"--{label}-{field}", required=True, type=Path)
a = p.parse_args()

def rpc(label, method, *args):
    cli, conf, data = (getattr(a, f"{label}_{f}").resolve()
                       for f in ("cli", "conf", "datadir"))
    # Never accept secrets as command-line parameters or log raw stderr.
    try:
        r = subprocess.run([str(cli), f"-conf={conf}", f"-datadir={data}",
                            method, *map(str, args)], capture_output=True,
                           text=True, timeout=30, check=True)
    except (OSError, subprocess.SubprocessError):
        raise RuntimeError(f"{label}: RPC {method} failed") from None
    out = r.stdout.strip()
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        return out

def block_info(label, block_hash):
    try:
        return rpc(label, "getblockheader", block_hash)
    except RuntimeError:
        return rpc(label, "getblock", block_hash)

def collect(label):
    chain = rpc(label, "getblockchaininfo")
    hashes = {str(h): rpc(label, "getblockhash", h) for h in (0, 1, HEIGHT)}
    anchor_info = block_info(label, hashes[str(HEIGHT)])
    return {"chain": chain["chain"], "blocks": chain["blocks"],
            "headers": chain.get("headers"), "tip": chain["bestblockhash"],
            "chainwork": chain.get("chainwork"),
            "ibd": chain.get("initialblockdownload"),
            "peers": rpc(label, "getconnectioncount"), "hashes": hashes,
            "anchor_work": anchor_info.get("chainwork")}

def work(value):
    return int(value, 16) if isinstance(value, str) else None

try:
    snapshots = {label: collect(label) for label in ("legacy", "modern")}
    common = min(s["blocks"] for s in snapshots.values())
    common_hash = {label: rpc(label, "getblockhash", common)
                   for label in snapshots}
    common_work = {label: work(block_info(label, h).get("chainwork"))
                   for label, h in common_hash.items()}
    # Confirm the sampled common height still maps to the same block.
    stable = all(rpc(label, "getblockhash", common) == h
                 for label, h in common_hash.items())
    checks = {}
    for label, s in snapshots.items():
        checks[label] = (s["chain"] == "main" and s["blocks"] >= HEIGHT
            and s["hashes"] == {"0": GENESIS, "1": BLOCK1, str(HEIGHT): ANCHOR}
            and work(s["anchor_work"]) == work(WORK)
            and s["ibd"] is False and s["peers"] > 0)
    result = {"nodes": snapshots, "common_height": common,
              "common_hash": common_hash, "checks": checks,
              "common_hash_match": len(set(common_hash.values())) == 1,
              "common_work_match": None not in common_work.values()
                 and len(set(common_work.values())) == 1,
              "common_height_stable": stable}
    print(json.dumps(result, indent=2))
    passed = all(checks.values()) and result["common_hash_match"] and result["common_work_match"] and stable
    sys.exit(0 if passed else 1)
except (RuntimeError, ValueError, TypeError, KeyError, AttributeError) as exc:
    sys.exit(f"Chain qualification incomplete: {exc}")
