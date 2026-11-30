#!/usr/bin/env python3
"""Probe staged binaries in isolated homes; never use a real wallet."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--bin", type=Path, required=True)
p.add_argument("--version", default="1.0.0-transition2-dev")
a = p.parse_args()
root = a.bin.resolve()
failed = False
for name in ("aurzola", "aurzolad", "aurzola-cli", "aurzola-wallet", "aurzola-tx", "aurzola-util", "aurzola-qt"):
    exe = root / name
    for flag in ("--version", "--help"):
        with tempfile.TemporaryDirectory(prefix="aurzola-tr2-smoke-") as tmp:
            home = Path(tmp)
            env = dict(os.environ, HOME=tmp, XDG_CONFIG_HOME=str(home / "config"),
                       XDG_DATA_HOME=str(home / "data"), XDG_CACHE_HOME=str(home / "cache"),
                       QT_QPA_PLATFORM="offscreen")
            try:
                r = subprocess.run([str(exe), flag], cwd=tmp, env=env,
                                   capture_output=True, text=True, timeout=30)
                combined = r.stdout + r.stderr
                created = [str(x.relative_to(home)) for x in home.rglob("*")]
                crypto_dirs = [x for x in created if any(
                    part.lower() in (".aurzola", ".europa", ".bitcoin", ".taocoin", ".denzuve")
                    for part in Path(x).parts)]
                ok = r.returncode == 0 and bool(combined.strip()) and not crypto_dirs
                if flag == "--version":
                    ok = ok and a.version in combined
                print(f"{'PASS' if ok else 'FAIL'} {name} {flag}; paths created: {created}")
            except (OSError, subprocess.TimeoutExpired) as exc:
                ok = False
                print(f"FAIL {name} {flag}: {exc}")
            failed |= not ok
# An explicit informational command must also work when normal startup
# configuration is broken, and must not change any existing user data.
for flag in ("--version", "--help"):
    for scenario in ("existing-invalid-config", "missing-explicit-datadir"):
        with tempfile.TemporaryDirectory(prefix="aurzola-tr2-daemon-info-") as tmp:
            home = Path(tmp)
            env = dict(os.environ, HOME=tmp, XDG_CONFIG_HOME=str(home / "config"),
                       XDG_DATA_HOME=str(home / "data"), XDG_CACHE_HOME=str(home / "cache"),
                       QT_QPA_PLATFORM="offscreen")
            command = [str(root / "aurzolad"), flag]
            if scenario == "existing-invalid-config":
                data = home / ".aurzola"
                data.mkdir()
                (data / "aurzola.conf").write_text("invalid configuration line without equals\n")
                (data / "settings.json").write_text("invalid settings sentinel\n")
                command.append("-datadir=" + str(data))
                command.append("-conf=" + str(data / "aurzola.conf"))
            else:
                command.append("-datadir=" + str(home / "missing"))
            def snapshot():
                return {str(x.relative_to(home)): x.read_bytes() if x.is_file() else None
                        for x in home.rglob("*")}
            before = snapshot()
            try:
                r = subprocess.run(command, cwd=tmp, env=env, capture_output=True,
                                   text=True, timeout=30)
                output = r.stdout + r.stderr
                expected = a.version if flag == "--version" else "Usage: aurzolad [options]"
                ok = r.returncode == 0 and expected in output and snapshot() == before
                print(f"{'PASS' if ok else 'FAIL'} aurzolad {flag} {scenario}; exit={r.returncode}")
            except (OSError, subprocess.TimeoutExpired) as exc:
                ok = False
                print(f"FAIL aurzolad {flag} {scenario}: {exc}")
            failed |= not ok
sys.exit(int(failed))
