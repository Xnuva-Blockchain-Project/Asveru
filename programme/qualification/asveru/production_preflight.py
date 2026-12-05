#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Adapt Denzuve DZ-R5 configured-candidate preflight to Asveru."""
import argparse
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[3]
REQUIRED_ON = (
    "ASVERU_PRODUCTION_QUALIFICATION", "XNUVA_ENABLE_RANDOMX",
    "AURZOLA_NATIVE_CPU_MINING", "AURZOLA_ENABLE_QUANTUMSHIELD",
    "ENABLE_WALLET", "BUILD_DAEMON", "BUILD_CLI", "BUILD_GUI",
    "BUILD_WALLET_TOOL", "BUILD_TESTS", "BUILD_GUI_TESTS",
    "BUILD_BITCOIN_BIN", "BUILD_TX", "BUILD_UTIL",
)
PINS = {
    "taox_shared_randomx_foundation": ("RANDOMX", "908a466710c252cc7f19563018d0924f24658d5c"),
    "aurzola_shared_resilience": ("RESILIENCE", "082379b78a55634a85a5eb6d497cd4ed78207a97"),
    "aurzola_shared_mining": ("MINING", "57fbf4ad24149f08f6ff51f7052c195653aabc1f"),
    "asveru_shared_pos": ("POS", "7349e521f3692ac2b9abad4f5ab13d913dafb8f8"),
}

def revision(path):
    return subprocess.check_output(["git", "-C", str(path), "rev-parse", "HEAD"], text=True).strip()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    args = parser.parse_args()
    cache = {}
    for line in (args.build / "CMakeCache.txt").read_text().splitlines():
        if not line.startswith(("//", "#")) and "=" in line:
            key, value = line.split("=", 1)
            cache[key.split(":", 1)[0]] = value
    expected = dict.fromkeys(REQUIRED_ON, "ON")
    expected.update({"ENABLE_IPC": "OFF", "XNUVA_LEGACY_ARCHIVE_NAMES": "OFF",
                     "CMAKE_BUILD_TYPE": "Release",
                     "OPENSSL_CRYPTO_LIBRARY": "/opt/asveru-openssl/lib/libcrypto.so",
                     "OPENSSL_INCLUDE_DIR": "/opt/asveru-openssl/include"})
    bad = {key: cache.get(key) for key, value in expected.items() if cache.get(key) != value}
    for flag in ("BUILD_FOR_FUZZING", "PROFUNDUS_TEST_QUEUED_IMPORT_FAULT"):
        if cache.get(flag, "OFF") not in ("OFF", "FALSE", "0"):
            bad[flag] = cache[flag]
    if bad:
        raise SystemExit("Candidate configuration mismatch: " + json.dumps(bad, sort_keys=True))
    pin_text = (ROOT / "asveru-core/cmake/XnuvaModulePins.cmake").read_text()
    pins = dict(re.findall(r'^set\(XNUVA_([A-Z_]+)_REVISION "([0-9a-f]{40})"\)$', pin_text, re.M))
    verified = {}
    for folder, (key, pinned) in PINS.items():
        actual = revision(args.build / "_deps" / (folder + "-src"))
        if actual != pinned or pins.get(key) != pinned:
            raise SystemExit("Dependency mismatch: " + folder)
        verified[key] = actual
    nested = revision(args.build / "_deps/xnuva_randomx_pinned-src")
    if nested != "853a3171ece198f60b5125a16dca83d68a8f53c3":
        raise SystemExit("Nested RandomX revision mismatch")
    verified["RANDOMX_NESTED"] = nested
    localisation = revision(ROOT / "modules/localisation")
    if localisation != "e78d15a0db30585363ff8e4363e07c20d72c1c45":
        raise SystemExit("Localisation dependency mismatch")
    verified["LOCALISATION"] = localisation
    print(json.dumps({"features": expected, "verified_pins": verified,
                      "result": "PASS", "scope": "native checkpoint configuration only"}, indent=2))

if __name__ == "__main__":
    main()
