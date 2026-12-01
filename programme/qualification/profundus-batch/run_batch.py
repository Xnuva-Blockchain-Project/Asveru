#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Run only Profundus laboratory checks; never start a daemon or use wallets."""
import argparse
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path, help="New directory outside the repository")
    parser.add_argument("--native", action="store_true", help="Also build OpenSSL >=3.5 laboratory suite")
    args = parser.parse_args()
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
        report["model_tests_passed"] = models(evidence)
        if args.native:
            report["native_tests_passed"] = native(evidence)
        else:
            report["native_tests"] = "NOT_RUN"
        after = run(["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                    evidence / "source-after.log").strip()
        if after != report["source_commit"] or git_status(ROOT, evidence / "source-status-after.log"):
            raise RuntimeError("source checkout changed")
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
            hashlib.sha256(p.read_bytes()).hexdigest()+"  "+p.name+"\n" for p in files),
            encoding="utf-8")
        print(f"Evidence: {evidence / 'summary.json'}")


if __name__ == "__main__":
    raise SystemExit(main())
