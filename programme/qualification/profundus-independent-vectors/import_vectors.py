# SPDX-License-Identifier: MIT
"""Convert pinned public signature-verification fixtures; not a verifier."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import urllib.request

NIST = "b121fee031dc65d32c96f4109a42a10dacbe2076"
WYCHE = "c0cfeee0654850a5f407628a00381e6e685227cd"
ROOT = "https://raw.githubusercontent.com/"
NIST_PATH = "gen-val/json-files/ML-DSA-sigVer-FIPS204/"
SOURCES = {
    "prompt.json": ("usnistgov/ACVP-Server", NIST, NIST_PATH+"prompt.json", "8b1fdeeea18c15630e122c4a88879fbded9c7dd6", 3115883),
    "expectedResults.json": ("usnistgov/ACVP-Server", NIST, NIST_PATH+"expectedResults.json", "09864c1f53b2592ed0c558adfce512ab346f0185", 13956),
    "wycheproof.json": ("C2SP/wycheproof", WYCHE, "testvectors_v1/mldsa_65_verify_test.json", "fa871a3c8c76b0cf871879243ad34fa2cbd79000", 1664284),
}
HEX = re.compile(r"[0-9a-fA-F]*\Z")

def require(ok, message):
    if not ok:
        raise ValueError(message)

def decode_hex(value):
    require(isinstance(value, str) and len(value)%2 == 0 and HEX.fullmatch(value), "invalid hex")
    return value.lower()

def source_data(name, directory, fetch):
    repo, commit, path, blob, size = SOURCES[name]
    url = ROOT+repo+"/"+commit+"/"+path
    local = directory/name
    if fetch:
        with urllib.request.urlopen(url, timeout=60) as response:
            raw = response.read(size+1)
    else:
        with local.open("rb") as stream:
            raw = stream.read(size+1)
    require(len(raw)==size, name+": size mismatch")
    header = ("blob "+str(len(raw))+"\0").encode("ascii")
    require(hashlib.sha1(header+raw).hexdigest()==blob, name+": pinned Git blob mismatch")
    if fetch:
        with local.open("xb") as stream:
            stream.write(raw)
    return json.loads(raw), {"repository":repo,"commit":commit,"path":path,"git_blob":blob,
                             "bytes":size,"sha256":hashlib.sha256(raw).hexdigest(),"url":url}

def unique(items, key):
    out = {}
    for item in items:
        k = item[key]
        require(type(k) is int and k>0 and k not in out, "duplicate/invalid "+key)
        out[k] = item
    return out

def candidate(source, group, case, pk, msg, sig, ctx, expected, rows, evidence):
    pk, msg, sig, ctx = map(decode_hex, (pk,msg,sig,ctx))
    require(expected in ("valid","invalid"), "unsupported expected result")
    reason = ("nonempty_context" if ctx else
              "message_bound" if len(msg)>8192 else
              "key_or_signature_length" if len(pk)!=3904 or len(sig)!=6618 else None)
    entry = {"source":source,"group":group,"case":case,"expected":expected,
             "status":"excluded" if reason else "selected"}
    if reason:
        entry["reason"]=reason
    else:
        rows.append(" ".join((expected,pk,msg or "-",sig)))
        entry["row"]=len(rows)
    evidence.append(entry)

def convert(prompt, expected, wyche):
    for obj in (prompt,expected):
        require((obj["algorithm"],obj["mode"],obj["revision"])==("ML-DSA","sigVer","FIPS204"), "wrong ACVP dataset")
    require(prompt["vsId"]==expected["vsId"], "ACVP vsId mismatch")
    pg, eg = (unique(obj["testGroups"],"tgId") for obj in (prompt,expected))
    require(pg.keys()==eg.keys(), "ACVP group mismatch")
    rows, evidence = [], []
    for gid, g in pg.items():
        pt, et = (unique(x["tests"],"tcId") for x in (g,eg[gid]))
        require(pt.keys()==et.keys(), "ACVP case mismatch")
        selected_group = (g["parameterSet"]=="ML-DSA-65" and g["signatureInterface"]=="external"
                          and g.get("preHash")=="pure" and g["testType"]=="AFT")
        for cid, t in pt.items():
            result=et[cid]["testPassed"]
            require(type(result) is bool, "non-boolean ACVP result")
            label="valid" if result else "invalid"
            if selected_group:
                candidate("nist",gid,cid,t["pk"],t["message"],t["signature"],t["context"],label,rows,evidence)
            else:
                evidence.append({"source":"nist","group":gid,"case":cid,"expected":label,
                                 "status":"excluded","reason":"different_suite_or_interface"})
    require(wyche["algorithm"]=="ML-DSA-65" and wyche["schema"]=="mldsa_verify_schema.json", "wrong Wycheproof dataset")
    all_tests = [t for g in wyche["testGroups"] for t in g["tests"]]
    require(len(unique(all_tests,"tcId"))==wyche["numberOfTests"], "Wycheproof case mismatch")
    for gid,g in enumerate(wyche["testGroups"],1):
        require(g["type"]=="MlDsaVerify", "wrong Wycheproof group")
        for t in g["tests"]:
            candidate("wycheproof",gid,t["tcId"],g["publicKey"],t["msg"],t["sig"],
                      t.get("ctx",""),t["result"],rows,evidence)
    # Repeated source cases are retained with provenance, never counted as independent unique cases.
    counts = {label:sum(row.startswith(label+" ") for row in rows) for label in ("valid","invalid")}
    return rows, evidence, counts

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_directory",type=Path)
    parser.add_argument("output_directory",type=Path)
    parser.add_argument("--fetch",action="store_true",help="download only the three exact pinned sources to a new directory")
    args=parser.parse_args()
    if args.fetch:
        args.source_directory.mkdir(parents=True,exist_ok=False)
    args.output_directory.mkdir(parents=True,exist_ok=False)
    loaded = {name:source_data(name,args.source_directory,args.fetch) for name in SOURCES}
    rows,evidence,counts=convert(*(loaded[name][0] for name in SOURCES))
    require(counts=={"valid":78,"invalid":119} and len(evidence)==390, "unexpected pinned fixture inventory")
    payload=("\n".join(rows)+"\n").encode("ascii")
    manifest={"schema":1,"algorithm":"ML-DSA-65","interface":"external pure, empty context",
              "sources":{name:v[1] for name,v in loaded.items()},"counts":counts,
              "converted_sha256":hashlib.sha256(payload).hexdigest(),
              "cases":evidence,"status":"CONVERTED_NOT_VERIFIED"}
    (args.output_directory/"vectors.txt").write_bytes(payload)
    (args.output_directory/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(counts,sort_keys=True))

if __name__=="__main__":
    main()
