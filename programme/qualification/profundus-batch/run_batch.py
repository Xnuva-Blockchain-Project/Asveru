#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Run Profundus research checks or an isolated integrated test campaign."""
import argparse
import ast
import collections
import csv
import os
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import xml.etree.ElementTree as ET

PIN = "343daac8f3507248311e9344bd7e8ca9e828a794"
SOURCE = Path(__file__).resolve().parent.parent
ROOT = SOURCE.parent.parent
NATIVE = {"quantumshield.verify_contract", "quantumshield.hybrid_contract",
          "quantumshield.openssl_roundtrip", "quantumshield.openssl_hybrid",
          "profundus.hybrid_candidate"}
MODELS = {
    "profundus-protected-output": ("test_reference.ReferenceTests", (
        "test_exact_witness_shape", "test_key_binding",
        "test_every_transaction_field_is_bound", "test_literal_serialization",
        "test_bounds", "test_checked_work_budget")),
    "profundus-wallet": ("test_migration_model.MigrationTests", (
        "test_exact_plan_approval", "test_readiness_fail_closed",
        "test_wrong_chain_key_or_tip", "test_conservation_and_duplicates",
        "test_reorg_and_conflict_status")),
}


def run(cmd, log, cwd=None):
    with log.open("xb") as out:
        result = subprocess.run(cmd, cwd=cwd, stdout=out, stderr=subprocess.STDOUT,
                                check=False)
    if result.returncode:
        raise RuntimeError(f"exit {result.returncode}: {log.name}")
    return log.read_text(encoding="utf-8", errors="replace")


def git_status(path, log):
    return run(["git", "-C", str(path), "status", "--porcelain",
                "--untracked-files=all"], log).strip()


def models(evidence):
    # A separate process for each suite avoids module-name collisions.
    # Require the exact expected test inventory and actual successful results.
    script = """
import json, sys, unittest
expected = set(json.loads(sys.argv[1]))
suite = unittest.defaultTestLoader.loadTestsFromName(sys.argv[2])
observed = {test.id() for test in suite}
if observed != expected or suite.countTestCases() != len(expected):
    raise SystemExit("test inventory mismatch")
result = unittest.TextTestRunner(verbosity=2).run(suite)
if (not result.wasSuccessful() or result.testsRun != len(expected)
        or result.skipped or result.expectedFailures or result.unexpectedSuccesses):
    raise SystemExit("not every expected test passed")
"""
    total = 0
    for folder, (suite, names) in MODELS.items():
        expected = [suite + "." + name for name in names]
        run([sys.executable, "-B", "-c", script, json.dumps(expected), suite],
            evidence / (folder + ".log"), SOURCE / folder)
        total += len(expected)
    return total


def native(evidence):
    build = evidence / "native-build"
    run(["cmake", "--version"], evidence / "cmake-version.log")
    run(["ctest", "--version"], evidence / "ctest-version.log")
    run(["cmake", "-S", str(SOURCE / "profundus-hybrid-candidate"),
         "-B", str(build), "-DCMAKE_BUILD_TYPE=Release", "-DBUILD_TESTING=ON"],
        evidence / "configure.log")
    dep = build / "_deps" / "qs_candidate-src"
    for stage in ("before",):
        actual = run(["git", "-C", str(dep), "rev-parse", "HEAD"],
                     evidence / ("qs-pin-" + stage + ".log")).strip()
        if actual != PIN or git_status(dep, evidence / ("qs-status-" + stage + ".log")):
            raise RuntimeError("unexpected dependency revision or modifications")
    run(["cmake", "--build", str(build), "--config", "Release"],
        evidence / "build.log")
    inventory = json.loads(run(["ctest", "--test-dir", str(build), "-C", "Release",
                                "--show-only=json-v1"], evidence / "inventory.json"))
    names = [item["name"] for item in inventory["tests"]]
    if len(names) != len(NATIVE) or set(names) != NATIVE:
        raise RuntimeError("native inventory mismatch")
    result_file = evidence / "results.xml"
    run(["ctest", "--test-dir", str(build), "-C", "Release", "--output-on-failure",
         "--no-tests=error", "--output-junit", str(result_file)], evidence / "ctest.log")
    cases = list(ET.parse(result_file).getroot().iter("testcase"))
    passed = [case.get("name") for case in cases
              if case.get("status", "run") == "run"
              and not any(case.find(tag) is not None for tag in ("failure", "error", "skipped"))]
    if len(cases) != len(NATIVE) or len(passed) != len(NATIVE) or set(passed) != NATIVE:
        raise RuntimeError("native tests missing, skipped or failed")
    actual = run(["git", "-C", str(dep), "rev-parse", "HEAD"],
                 evidence / "qs-pin-after.log").strip()
    if actual != PIN or git_status(dep, evidence / "qs-status-after.log"):
        raise RuntimeError("dependency changed")
    return sorted(passed)


def functional_inventory(runner):
    """Extract the exact extended list without importing or executing runner code.
    Only the pinned literal list schema and two known named entries are supported.
    BUILD_BENCH is explicitly OFF for this campaign.
    """
    tree = ast.parse(runner.read_text(encoding="utf-8"))
    named_entries = {"TOOL_BENCH_SANITY_CHECK":"tool_bench_sanity_check.py",
                     "TEST_FRAMEWORK_UNIT_TESTS":"feature_framework_unit_tests.py"}
    values = {}
    for node in tree.body:
        if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
            name = node.targets[0].id
            if name in ("EXTENDED_SCRIPTS","BASE_SCRIPTS","ALL_SCRIPTS") or name in named_entries:
                if name in values:
                    raise ValueError("duplicate functional inventory assignment")
                values[name] = node.value
    for name,expected in named_entries.items():
        if name not in values or ast.literal_eval(values[name])!=expected:
            raise ValueError("missing or unexpected named functional entry: "+name)
    combined = values["ALL_SCRIPTS"]
    if not (isinstance(combined,ast.BinOp) and isinstance(combined.op,ast.Add)
            and isinstance(combined.left,ast.Name) and combined.left.id=="EXTENDED_SCRIPTS"
            and isinstance(combined.right,ast.Name) and combined.right.id=="BASE_SCRIPTS"):
        raise ValueError("unexpected functional runner combined inventory")
    names = []
    for group in ("EXTENDED_SCRIPTS","BASE_SCRIPTS"):
        if not isinstance(values[group],ast.List):
            raise ValueError("unsupported functional list schema")
        for item in values[group].elts:
            if isinstance(item,ast.Name):
                if item.id not in named_entries:
                    raise ValueError("unsupported named functional entry: "+item.id)
                name = named_entries[item.id]
            else:
                name = ast.literal_eval(item)
            if not isinstance(name,str) or not name.split() or not name.split()[0].endswith(".py"):
                raise ValueError("invalid functional test name")
            names.append(name)
    if not names or len(names)!=len(set(names)):
        raise ValueError("empty or duplicate functional inventory")
    if not set(named_entries.values()).issubset(names):
        raise ValueError("missing required named functional test")
    return names


def result_summary(expected, rows, exit_code):
    """Account for every expected entry; never silently accept missing or skipped tests."""
    if not expected or len(expected)!=len(set(expected)):
        raise ValueError("invalid expected test inventory")
    observed = [name for name,_ in rows]
    categories = {status:sorted(name for name,s in rows if s==status)
                  for status in ("Passed","Failed","Skipped")}
    missing = sorted(set(expected)-set(observed))
    unexpected = sorted(set(observed)-set(expected))
    duplicates = sorted(n for n,count in collections.Counter(observed).items() if count>1)
    unknown = sorted((name,status) for name,status in rows if status not in categories)
    return {"passed":categories["Passed"],"failed":categories["Failed"],
            "skipped":categories["Skipped"],"missing":missing,"unexpected":unexpected,
            "duplicates":duplicates,"unknown_status":unknown,"exit_code":exit_code,
            "complete":not (exit_code or categories["Failed"] or categories["Skipped"]
                            or missing or unexpected or duplicates or unknown)}


def ctest_summary(expected, xml, exit_code):
    rows = []
    for case in ET.parse(xml).getroot().iter("testcase"):
        name = case.get("name")
        if not name:
            raise ValueError("missing JUnit test name")
        if any(case.find(tag) is not None for tag in ("failure","error")):
            status = "Failed"
        elif case.find("skipped") is not None or case.get("status")=="notrun":
            status = "Skipped"
        elif case.get("status")=="run":
            status = "Passed"
        else:
            status = "Unknown"
        rows.append((name,status))
    return result_summary(expected,rows,exit_code)


def functional_summary(expected, output, exit_code):
    with output.open(newline="",encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames!=["test","status","duration(seconds)"]:
            raise ValueError("unexpected functional result header")
        rows = list(reader)
    if any(set(row)!={"test","status","duration(seconds)"} or
           not row["test"] or not row["status"] or not row["duration(seconds)"]
           for row in rows):
        raise ValueError("malformed functional result row")
    totals = [r for r in rows if r["test"]=="ALL"]
    result = result_summary(expected,[(r["test"],r["status"]) for r in rows if r["test"]!="ALL"],exit_code)
    result["total_status"] = totals[0]["status"] if len(totals)==1 else "INVALID"
    result["complete"] = result["complete"] and result["total_status"]=="Passed"
    return result


def file_digest(path):
    # Build and test logs can be very large; never read the whole log into RAM.
    with path.open("rb") as inp:
        digest = hashlib.sha256()
        for chunk in iter(lambda:inp.read(1024*1024),b""):
            digest.update(chunk)
        return digest.hexdigest()


def core_campaign(evidence, args, report):
    """Fresh integrated build, all registered CTests, optional extended functional suite."""
    build = evidence / "core-build"
    for cmd, name in ((["cmake","--version"],"cmake"),(["ctest","--version"],"ctest"),
                      (["c++","--version"],"compiler"),(["pkgconf","--modversion","openssl"],"openssl")):
        run(cmd,evidence / ("core-" + name + "-version.log"))
    run(["pkgconf","--atleast-version=3.5","openssl"],evidence / "core-openssl-check.log")
    flags = ["-DCMAKE_BUILD_TYPE=Release","-DAURZOLA_ENABLE_QUANTUMSHIELD=ON",
             "-DXNUVA_ENABLE_RANDOMX=ON","-DENABLE_IPC=OFF","-DENABLE_WALLET=ON",
             "-DBUILD_TESTS=ON","-DBUILD_DAEMON=ON","-DBUILD_CLI=ON","-DBUILD_BENCH=OFF",
             "-DWITH_CCACHE=OFF","-DPROFUNDUS_TEST_QUEUED_IMPORT_FAULT=ON",
             "-DBUILD_GUI=" + ("OFF" if args.headless else "ON"),
             "-DBUILD_GUI_TESTS=" + ("OFF" if args.headless else "ON"),
             "-DWITH_QRENCODE=OFF","-DWITH_DBUS=OFF"]
    report["core_configure_flags"] = flags
    run(["cmake","-S",str(ROOT/"aurzola-core"),"-B",str(build),*flags],evidence/"core-configure.log")
    cache = (build/"CMakeCache.txt").read_text(encoding="utf-8").splitlines()
    for flag in flags:
        key,value = flag[2:].split("=",1)
        if key == "CMAKE_BUILD_TYPE":
            continue
        if f"{key}:BOOL={value}" not in cache and f"{key}:INTERNAL={value}" not in cache:
            raise RuntimeError("configured option differs: " + key)
    with (evidence/"core-build.log").open("xb") as log:
        subprocess.run(["cmake","--build",str(build),"--parallel",str(args.jobs)],
                       stdout=log,stderr=subprocess.STDOUT,check=True)
    inventory = json.loads(run(["ctest","--test-dir",str(build),"--show-only=json-v1"],
                               evidence/"core-inventory.json"))
    names = [item["name"] for item in inventory["tests"]]
    required = {"profundus.pq_provider_smoke","profundus.protected_tx",
                "profundus.validation_candidate","profundus.wallet_keys_candidate",
                "profundus_adapter_tests","validation_tests","wallet_tests"}
    if not args.headless:
        required.add("test_bitcoin-qt")
    if not required.issubset(names) or len(set(names)) != len(names):
        raise RuntimeError("missing or duplicate required core tests")
    report["core_inventory_count"] = len(names)
    report["core_required_tests"] = sorted(required)
    env = dict(os.environ)
    env["QT_QPA_PLATFORM"] = "minimal"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    xml = evidence/"core-results.xml"
    with (evidence/"core-ctest.log").open("xb") as log:
        result = subprocess.run(["ctest","--test-dir",str(build),"--parallel",str(args.jobs),
            "--output-on-failure","--no-tests=error","--output-junit",str(xml)],
            stdout=log,stderr=subprocess.STDOUT,env=env,check=False)
    report["core_results"] = ctest_summary(names,xml,result.returncode)
    complete = report["core_results"]["complete"]
    if args.functional:
        runner = build/"test"/"functional"/"test_runner.py"
        if not runner.is_file():
            raise RuntimeError("configured functional runner missing")
        expected = functional_inventory(runner)
        (evidence/"functional-inventory.json").write_text(json.dumps(expected,indent=2)+"\n",encoding="utf-8")
        report["functional_inventory_count"] = len(expected)
        output = evidence/"functional-results.csv"
        scratch = evidence/"functional-tmp"
        scratch.mkdir()
        # Isolated host/VM is an operator prerequisite, not a sandbox created here.
        with (evidence/"functional.log").open("xb") as log:
            result = subprocess.run([sys.executable,"-B",str(runner),"--extended",
                "--jobs",str(args.jobs),"--tmpdirprefix",str(scratch),"--resultsfile",str(output)],
                stdout=log,stderr=subprocess.STDOUT,cwd=build,env=env,check=False)
        report["functional_results"] = functional_summary(expected,output,result.returncode)
        complete = complete and report["functional_results"]["complete"]
    else:
        report["functional_results"] = "NOT_RUN"
        complete = False
    return complete


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path, help="New directory outside the repository")
    parser.add_argument("--native", action="store_true", help="Also build OpenSSL >=3.5 laboratory suite")
    parser.add_argument("--core",action="store_true",help="Fresh integrated campaign instead of legacy lab mode")
    parser.add_argument("--expected-commit",help="Exact frozen 40-hex source revision")
    parser.add_argument("--jobs",type=int,default=2,help="Operator-controlled parallelism")
    parser.add_argument("--headless",action="store_true",help="Explicitly omit GUI")
    parser.add_argument("--functional",action="store_true",help="Run extended functional suite in isolated lab")
    parser.add_argument("--isolated",action="store_true",help="Confirm isolated lab, no production data or peers")
    args = parser.parse_args()
    if not 1 <= args.jobs <= 64:
        parser.error("--jobs must be between 1 and 64")
    if args.core and (not args.expected_commit or len(args.expected_commit)!=40 or
            any(c not in "0123456789abcdef" for c in args.expected_commit) or not args.isolated or args.native):
        parser.error("--core requires --expected-commit and --isolated, not --native")
    if not args.core and (args.functional or args.headless or args.isolated or args.expected_commit):
        parser.error("integrated campaign options require --core")
    evidence = args.evidence.resolve()
    if evidence == ROOT or ROOT in evidence.parents:
        parser.error("evidence must be outside the source repository")
    evidence.mkdir(parents=True, exist_ok=False)
    report = {"status": "FAILED", "research_only": True, "native_requested": args.native,
              "python": sys.version, "platform": platform.platform(),
              "production_gates_passed": [], "network_tests": "NOT_RUN"}
    try:
        report["source_commit"] = run(["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                                      evidence / "source-before.log").strip()
        if git_status(ROOT, evidence / "source-status-before.log"):
            raise RuntimeError("source checkout is dirty")
        if args.core:
            if report["source_commit"] != args.expected_commit:
                raise RuntimeError("source revision does not match frozen candidate")
            report["campaign"] = "integrated_core"
            report["core_complete"] = core_campaign(evidence,args,report)
        else:
            report["model_tests_passed"] = models(evidence)
        if args.native:
            report["native_tests_passed"] = native(evidence)
        elif not args.core:
            report["native_tests"] = "NOT_RUN"
        after = run(["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                    evidence / "source-after.log").strip()
        if after != report["source_commit"] or git_status(ROOT, evidence / "source-status-after.log"):
            raise RuntimeError("source checkout changed")
        if args.core:
            report["status"] = "INTEGRATED_TESTS_PASSED" if report["core_complete"] else "INTEGRATED_REVIEW_REQUIRED"
            return 0 if report["core_complete"] else 1
        report["status"] = "LAB_TESTS_PASSED" if args.native else "MODEL_TESTS_PASSED_ONLY"
        return 0
    except Exception as exc:
        report["error"] = str(exc)
        print(f"Qualification failed: {exc}")
        return 1
    finally:
        (evidence / "summary.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n",
                                               encoding="utf-8")
        files = sorted(p for p in evidence.iterdir() if p.is_file())
        (evidence / "SHA256SUMS").write_text("".join(
            file_digest(p)+"  "+p.name+"\n" for p in files),
            encoding="utf-8")
        print(f"Evidence: {evidence / 'summary.json'}")


if __name__ == "__main__":
    raise SystemExit(main())
