#!/usr/bin/env python3
"""Run the isolated Profundus research qualification; never builds aurzola-core.

Use a fresh, non-existing evidence directory:
  python3 programme/qualification/profundus-quantumshield/run_qualification.py /tmp/prf-qs-contract
Add --openssl-lab for the separate OpenSSL >=3.5 research configuration.
A successful run is research evidence only, not a production QS gate pass.
"""
import argparse
import json
from pathlib import Path
import subprocess

PIN = "343daac8f3507248311e9344bd7e8ca9e828a794"
CONTRACT_TESTS = {"quantumshield.verify_contract", "quantumshield.hybrid_contract"}
LAB_TESTS = {"quantumshield.openssl_roundtrip", "quantumshield.openssl_hybrid"}


def capture(args, log):
    with log.open("xb") as output:
        result = subprocess.run(args, stdout=output, stderr=subprocess.STDOUT, check=False)
    if result.returncode:
        raise RuntimeError(f"Command failed ({result.returncode}): {args[0]}; see {log}")
    return log.read_text(encoding="utf-8", errors="strict")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence_dir", type=Path, help="Fresh, non-existing output directory")
    parser.add_argument("--openssl-lab", action="store_true")
    args = parser.parse_args()
    source = Path(__file__).resolve().parent
    evidence = args.evidence_dir.resolve()
    evidence.mkdir(parents=True, exist_ok=False)
    build = evidence / "build"
    report = {"status": "FAILED", "research_only": True, "expected_pin": PIN,
              "openssl_lab": args.openssl_lab}
    try:
        report["aurzola_commit"] = capture(
            ["git", "-C", str(source), "rev-parse", "HEAD"],
            evidence / "aurzola-revision.log").strip()
        report["aurzola_worktree_clean"] = not capture(
            ["git", "-C", str(source), "status", "--porcelain", "--untracked-files=normal"],
            evidence / "aurzola-status.log").strip()
        capture(["cmake", "--version"], evidence / "cmake-version.log")
        capture(["ctest", "--version"], evidence / "ctest-version.log")
        capture(["cmake", "-S", str(source), "-B", str(build),
                 "-DCMAKE_BUILD_TYPE=Release", "-DBUILD_TESTING=ON",
                 "-DPROFUNDUS_QS_OPENSSL_LAB=" + ("ON" if args.openssl_lab else "OFF")],
                evidence / "configure.log")
        dependency = build / "_deps" / (
            "profundus_quantumshield_lab-src" if args.openssl_lab
            else "profundus_quantumshield-src")
        actual = capture(["git", "-C", str(dependency), "rev-parse", "HEAD"],
                         evidence / "dependency-revision.log").strip()
        report["actual_pin"] = actual
        if actual != PIN:
            raise RuntimeError("Quantum Shield dependency revision mismatch")
        if capture(["git", "-C", str(dependency), "status", "--porcelain",
                    "--untracked-files=all"], evidence / "dependency-status-before.log").strip():
            raise RuntimeError("Quantum Shield dependency worktree is modified")
        capture(["cmake", "--build", str(build), "--config", "Release"],
                evidence / "build.log")
        inventory = json.loads(capture(
            ["ctest", "--test-dir", str(build), "-C", "Release", "--show-only=json-v1"],
            evidence / "test-inventory.json"))
        names = [item["name"] for item in inventory["tests"]]
        expected = CONTRACT_TESTS | (LAB_TESTS if args.openssl_lab else set())
        report["expected_tests"] = sorted(expected)
        report["observed_tests"] = names
        if len(names) != len(expected) or set(names) != expected:
            raise RuntimeError("Missing, duplicate or unexpected CTest inventory")
        # CTest can exit successfully for disabled or skipped tests. Require
        # an actual passing result for every expected test in its JUnit report.
        capture(["ctest", "--test-dir", str(build), "-C", "Release",
                 "--output-on-failure", "--no-tests=error",
                 "--output-junit", str(evidence / "results.xml")],
                evidence / "ctest.log")
        import xml.etree.ElementTree as ET
        cases = list(ET.parse(evidence / "results.xml").getroot().iter("testcase"))
        passed = [case.get("name") for case in cases
                  if case.get("status", "run") == "run"
                  and not any(case.find(tag) is not None
                              for tag in ("failure", "error", "skipped"))]
        report["passed_tests"] = passed
        if len(cases) != len(expected) or len(passed) != len(expected) or set(passed) != expected:
            raise RuntimeError("Not all expected tests actually passed")
        if capture(["git", "-C", str(dependency), "status", "--porcelain",
                    "--untracked-files=all"], evidence / "dependency-status-after.log").strip():
            raise RuntimeError("Quantum Shield dependency modified during qualification")
        final_pin = capture(["git", "-C", str(dependency), "rev-parse", "HEAD"],
                            evidence / "dependency-revision-after.log").strip()
        if final_pin != PIN:
            raise RuntimeError("Quantum Shield dependency revision changed")
        if not report["aurzola_worktree_clean"]:
            raise RuntimeError("Aurzola source worktree was not clean at start")
        report["status"] = "RESEARCH_TESTS_PASSED"
        return 0
    except Exception as exc:
        report["error"] = str(exc)
        print(f"Qualification failed: {exc}")
        return 1
    finally:
        (evidence / "summary.json").write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"Evidence: {evidence / 'summary.json'}")


if __name__ == "__main__":
    raise SystemExit(main())
