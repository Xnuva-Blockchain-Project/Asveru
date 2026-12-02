#!/usr/bin/env python3
# Copyright (c) 2026 The XNUVA Blockchain Project
# Distributed under the MIT software license, see COPYING.
"""Read-only evidence of configured direct module pins; not a full SBOM."""
import argparse
import json
import pathlib
import re
import subprocess

def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()

def inventory(root):
    cmake = (root / "aurzola-core/cmake/XnuvaModulePins.cmake").read_text(encoding="utf-8")
    consumers = (root / "aurzola-core/src/CMakeLists.txt").read_text(encoding="utf-8")
    results = []
    for name, repo in [
        ("RANDOMX", "Xnuva-RandomX-Engine"),
        ("RESILIENCE", "Xnuva-Difficulty-Resilience"),
        ("MINING", "Xnuva-Mining-Module"),
    ]:
        variable = "XNUVA_" + name + "_REVISION"
        matches = re.findall(r'^set\(' + variable + r'\s+"([0-9a-f]{40})"\)\s*$', cmake, re.M)
        if len(matches) != 1:
            raise ValueError("missing or ambiguous literal pin: " + variable)
        pattern = r'GIT_REPOSITORY\s+https://github\.com/Xnuva-Blockchain-Project/' + re.escape(repo) + r'\.git\s+GIT_TAG\s+\$\{' + variable + r'\}'
        if len(re.findall(pattern, consumers)) != 1:
            raise ValueError("pin consumer missing or ambiguous: " + variable)
        results.append({"module": repo, "revision": matches[0], "evidence": "configured FetchContent pin"})
    link = git(root, "ls-tree", "HEAD", "modules/localisation")
    match = re.fullmatch(r"160000 commit ([0-9a-f]{40})\tmodules/localisation", link)
    if not match:
        raise ValueError("missing localisation gitlink")
    results.append({"module": "Localisation", "revision": match[1], "evidence": "tracked gitlink"})
    return {"commit": git(root, "rev-parse", "HEAD"), "modules": results,
            "scope": "direct configured pins only; no resolved build, transitive dependencies, SBOM or module qualification claimed"}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=pathlib.Path, required=True)
    args = p.parse_args()
    root = args.root.resolve()
    if git(root, "status", "--porcelain"):
        p.error("require clean checkout")
    print(json.dumps(inventory(root), indent=2))

if __name__ == "__main__":
    main()
