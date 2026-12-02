#!/usr/bin/env python3
"""Read-only inventory; findings are review candidates, not automatic defects."""
import argparse
import collections
import json
import pathlib
import re
import subprocess
import xml.etree.ElementTree as ET

IDENTITY = re.compile(r"bitcoin|taox?|toax|europa", re.I)
CLASSES = {"BitcoinApplication", "BitcoinGUI", "BitcoinUnits",
           "BitcoinAmountField", "BitcoinAddressEntryValidator",
           "BitcoinAddressCheckValidator"}
TEXT_SUFFIXES = {".h", ".hpp", ".cpp", ".c", ".mm", ".py", ".cmake", ".in",
                 ".ui", ".qrc", ".ts", ".xlf", ".rc", ".json", ".sh", ".md"}

def inventory(root):
    tracked = subprocess.check_output(["git", "-C", str(root), "ls-files", "-z"])
    rows, contexts, unreadable = [], collections.Counter(), []
    for name in sorted(tracked.decode("utf-8").split("\0")):
        if not name.startswith("aurzola-core/"):
            continue
        p = root / name
        if not p.is_file() or p.is_symlink():
            continue
        path_hits = bool(IDENTITY.search(name))
        if p.suffix not in TEXT_SUFFIXES and p.name != "CMakeLists.txt":
            if path_hits:
                rows.append({"path": name, "path_match": True, "line_count": None})
            continue
        try:
            content = p.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            unreadable.append(name)
            continue
        hits = [i for i, line in enumerate(content.splitlines(), 1)
                if IDENTITY.search(line)]
        if path_hits or hits:
            rows.append({"path": name, "path_match": path_hits,
                         "line_count": len(hits), "first_lines": hits[:20]})
        if p.suffix in {".ts", ".ui"}:
            try:
                xml = ET.fromstring(content)
            except ET.ParseError:
                unreadable.append(name)
                continue
            for ctx in xml.findall(".//context"):
                if ctx.findtext("name") in CLASSES:
                    contexts[ctx.findtext("name")] += len(ctx.findall("message"))
            for widget in xml.findall(".//widget"):
                if widget.get("class") in CLASSES:
                    contexts["ui:" + widget.get("class")] += 1
    return {"schema": 1, "review_candidates": rows,
            "legacy_qt_context_message_counts": dict(sorted(contexts.items())),
            "unreadable_or_invalid_xml": unreadable,
            "scope": "tracked aurzola-core text; external module contents excluded"}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=pathlib.Path, required=True)
    parser.add_argument("--output", type=pathlib.Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    out = args.output.resolve()
    if out == root or root in out.parents:
        parser.error("write evidence outside source checkout")
    report = inventory(root)
    report["commit"] = subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    report["dirty"] = bool(subprocess.check_output(
        ["git", "-C", str(root), "status", "--porcelain"]))
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
