#!/usr/bin/env python3
# Copyright (c) 2026 The XNUVA Blockchain Project
# Distributed under the MIT software license, see COPYING.
"""Produce a commit-bound triage queue, never automatic rename approvals."""
import argparse
import collections
import json
import pathlib
import subprocess
import audit

def classify(path):
    parts = pathlib.PurePosixPath(path).parts
    name = parts[-1]
    if any(p in {"secp256k1", "leveldb", "minisketch", "libmultiprocess", "univalue"} for p in parts) or name in {"COPYING", "LICENSE", "LICENSE.md"}:
        return "D", "Verify upstream provenance and licence; do not mass rename"
    if "kernel" in parts or "consensus" in parts or "script" in parts or "wallet" in parts or "test" in parts or "test_framework" in parts:
        return "C", "Review protocol, persisted state, ABI and regression dependencies"
    if any(p in {"qt", "localisation", "applications", "pixmaps", "man", "init", "completions", "examples"} for p in parts):
        return "B", "Inspect display, packaging and operator-facing compatibility"
    return "A", "Inspect references and distinguish generic implementation from coin policy"

def build_queue(root):
    source = audit.inventory(root)
    rows = []
    for entry in source["review_candidates"]:
        category, rationale = classify(entry["path"])
        rows.append(dict(entry, provisional_category=category, review_hint=rationale,
                         disposition="OPEN"))
    return {
        "schema": 1,
        "commit": subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip(),
        "dirty": bool(subprocess.check_output(["git", "-C", str(root), "status", "--porcelain"])),
        "category_counts": dict(sorted(collections.Counter(r["provisional_category"] for r in rows).items())),
        "review_candidates": rows,
        "unreadable_or_invalid_xml": source["unreadable_or_invalid_xml"],
        "legacy_qt_context_message_counts": source["legacy_qt_context_message_counts"],
        "scope": source["scope"],
        "gate_closed": False,
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, type=pathlib.Path)
    parser.add_argument("--output", required=True, type=pathlib.Path)
    args = parser.parse_args()
    root, output = args.root.resolve(), args.output.resolve()
    if output == root or root in output.parents:
        parser.error("write evidence outside checkout")
    report = build_queue(root)
    if report["dirty"]:
        parser.error("review evidence requires a clean source checkout")
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
