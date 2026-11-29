#!/usr/bin/env python3
"""Run a complete configured CTest inventory, retaining evidence.
No wallets, production RPCs or node services are accessed.
A successful run is only regression evidence, not production approval.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

EXPECTED = "cd789a58ec45916e1721cdd14e82ca4c93100959f1cef4e229b22e3bf539f095"
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--build", type=Path, required=True)
p.add_argument("--dataset", type=Path, required=True,
               help="Directory containing the pinned script_assets_test.json")
p.add_argument("--evidence", type=Path, required=True, help="New output directory")
p.add_argument("--jobs", type=int, default=2)
p.add_argument("--expected-count", type=int, default=157)
a = p.parse_args()
if a.jobs < 1 or a.expected_count < 1:
    p.error("jobs and expected-count must be positive")
build, dataset, evidence = (v.resolve() for v in (a.build, a.dataset, a.evidence))
fixture = dataset / "script_assets_test.json"
if not (build / "CMakeCache.txt").is_file() or not fixture.is_file():
    sys.exit("Missing configured build or required external fixture")
digest = hashlib.sha256()
with fixture.open("rb") as f:
    for chunk in iter(lambda: f.read(1024 * 1024), b""):
        digest.update(chunk)
if digest.hexdigest() != EXPECTED:
    sys.exit("Fixture SHA-256 mismatch")
evidence.mkdir(parents=True, exist_ok=False)
env = dict(os.environ, DIR_UNIT_TEST_DATA=str(dataset))
# Do not inherit CTest sharding/filtering configuration from an earlier run.
for key in ("CTEST_PARALLEL_LEVEL", "CTEST_TEST_LOAD", "CTEST_OUTPUT_ON_FAILURE"):
    env.pop(key, None)
inventory = subprocess.run(["ctest", "--test-dir", str(build), "--show-only=json-v1"],
                           env=env, check=True, capture_output=True, text=True)
(evidence / "inventory.json").write_text(inventory.stdout, encoding="utf-8")
tests = json.loads(inventory.stdout)["tests"]
if len(tests) != a.expected_count:
    sys.exit(f"Inventory mismatch: {len(tests)} vs {a.expected_count}; investigate before changing the expected count")
if any(any(prop["name"] == "DISABLED" and prop["value"]
           for prop in test.get("properties", [])) for test in tests):
    sys.exit("Disabled tests in inventory")
(evidence / "fixture.sha256").write_text(EXPECTED + "\n", encoding="utf-8")
# Caller must independently verify clean build provenance and dependency commits.
with (evidence / "ctest.log").open("w", encoding="utf-8") as log:
    run = subprocess.run(["ctest", "--test-dir", str(build), "--output-on-failure",
                          "--parallel", str(a.jobs), "--output-junit",
                          str(evidence / "ctest.xml")], env=env, stdout=log,
                         stderr=subprocess.STDOUT)
if not (evidence / "ctest.xml").is_file():
    sys.exit(f"CTest returned {run.returncode}; no JUnit evidence")
cases = list(ET.parse(evidence / "ctest.xml").iter("testcase"))
bad = [c.get("name") for c in cases if any(c.find(tag) is not None
       for tag in ("failure", "error", "skipped")) or c.get("status") in ("notrun", "disabled")]
summary = {"registered": len(tests), "reported": len(cases),
           "failed_or_skipped": bad, "ctest_exit": run.returncode,
           "fixture_sha256": EXPECTED}
(evidence / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
print(json.dumps(summary, indent=2))
sys.exit(0 if run.returncode == 0 and len(cases) == len(tests) and not bad else 1)
