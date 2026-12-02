#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Fetch immutable public verification vectors for the exact empty-context suite."""
import argparse
import collections
import json
import pathlib
import sys
import urllib.request

NIST = "https://raw.githubusercontent.com/usnistgov/ACVP-Server/c719d09ba78c58c8a2083f0967c23fafb2e088bc/gen-val/json-files/ML-DSA-sigVer-FIPS204/"
WYCHE = "https://raw.githubusercontent.com/C2SP/wycheproof/c0cfeee0654850a5f407628a00381e6e685227cd/testvectors_v1/mldsa_65_verify_test.json"

def fetch(url):
    with urllib.request.urlopen(url, timeout=60) as response:
        raw = response.read(16 * 1024 * 1024 + 1)
    if len(raw) > 16 * 1024 * 1024:
        raise ValueError("vector file exceeded bound")
    return json.loads(raw)

def case(label, key, message, sig, valid):
    if len(bytes.fromhex(key)) != 1952 or len(bytes.fromhex(sig)) != 3309 or len(bytes.fromhex(message)) > 4096:
        raise ValueError("unexpected vector dimensions")
    if type(valid) is not bool:
        raise ValueError("invalid expected result")
    return f"{label} {int(valid)} {key} {message or '-'} {sig}\n"

def expanded_rows(nist_row, w):
    # The exact pinned file was audited: all 210 cases have empty
    # context and messages within the candidate limit. Seven invalid
    # cases have noncanonical key/signature lengths.
    if w["algorithm"] != "ML-DSA-65" or w["numberOfTests"] != 210:
        raise ValueError("unexpected Wycheproof suite")
    rows = [nist_row]
    seen = set()
    counts = collections.Counter({0:1})
    for group in w["testGroups"]:
        if group["type"] != "MlDsaVerify":
            raise ValueError("unsupported vector type")
        key = group["publicKey"]
        for t in group["tests"]:
            i = t["tcId"]
            if type(i) is not int or i in seen or t.get("context"):
                raise ValueError("duplicate or unsupported test")
            seen.add(i)
            msg,sig = t["msg"],t["sig"]
            if len(bytes.fromhex(msg)) > 4096 or t["result"] not in ("valid","invalid"):
                raise ValueError("unsupported vector")
            canonical = len(bytes.fromhex(key))==1952 and len(bytes.fromhex(sig))==3309
            if t["result"]=="valid":
                if not canonical:
                    raise ValueError("valid vector outside candidate dimensions")
                status=1
            else:
                status=0 if canonical else 2
            counts[status]+=1
            rows.append(f"wycheproof-{i} {status} {key or '-'} {msg or '-'} {sig or '-'}\n")
    if len(seen)!=210 or counts!={0:125,1:79,2:7}:
        raise ValueError("unexpected expanded vector inventory")
    print("Expanded corpus:",dict(sorted(counts.items())))
    return rows

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=pathlib.Path)
    parser.add_argument("--expanded",action="store_true")
    args=parser.parse_args()
    p, e = fetch(NIST + "prompt.json"), fetch(NIST + "expectedResults.json")
    g = next(g for g in p["testGroups"] if g["tgId"] == 3)
    assert (g["parameterSet"],g["signatureInterface"],g["preHash"]) == ("ML-DSA-65","external","pure")
    t = next(t for t in g["tests"] if t["tcId"] == 40)
    a = next(t for g in e["testGroups"] if g["tgId"] == 3 for t in g["tests"] if t["tcId"] == 40)
    assert t["context"] == "" and a["testPassed"] is False
    rows = [case("nist-40",t["pk"],t["message"],t["signature"],False)]
    w = fetch(WYCHE)
    assert w["algorithm"] == "ML-DSA-65"
    if args.expanded:
        rows=expanded_rows(rows[0],w)
    else:
        for i in (1,2):
            g,t = next((g,t) for g in w["testGroups"] for t in g["tests"] if t["tcId"] == i)
            assert t["result"] == "valid" and not t.get("context")
            rows.append(case(f"wycheproof-{i}",g["publicKey"],t["msg"],t["sig"],True))
    with args.output.open("x", encoding="ascii") as f:
        f.writelines(rows)

if __name__ == "__main__":
    main()
