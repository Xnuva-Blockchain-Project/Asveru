#!/usr/bin/env python3
"""Native smoke qualification of immutable artifacts; no build or public peers."""
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
import zipfile

root = Path.cwd()
inp, evidence = root / "input", root / "evidence"
target = os.environ["PLATFORM"]
mac = target == "macos-arm64"
win = target == "windows-x86_64"
suffix = ".exe" if win else ""
names = ("asverud", "asveru-cli", "asveru-qt", "asveru-wallet")
GENESIS = "00000270333dc42277a321c31bf0107115d8d6b551279e4c13c187a36ec6e133"
app = inp / "Asveru.app"
bins = app / "Contents/MacOS" if mac else inp / "qualification"

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def check(path, expected):
    require(digest(path) == expected, f"SHA256 mismatch: {path}")
    print(f"SHA256 PASS: {path}", flush=True)

def register(base, manifest):
    for line in manifest.read_text().splitlines():
        sha, name = line.split(maxsplit=1)
        p = base / name.strip().lstrip("*")
        require(p.resolve().is_relative_to(base.resolve()), "manifest path escape")
        check(p, sha)

def prepare():
    # Preparation is performed from checksum-verified original artifacts by CI.
    if mac:
        register(app, evidence / "packaged-mach-o-SHA256SUMS")
        subprocess.run(["codesign", "--verify", "--deep", "--strict", str(app)], check=True)
    else:
        register(bins, bins / "SHA256SUMS")
    for name in names:
        p = bins / (name + suffix)
        require(p.is_file(), f"missing {p}")
        if not win and not mac:
            p.chmod(p.stat().st_mode | 0o700)

def run():
    machine = platform.machine().lower()
    require(machine in (("arm64", "aarch64") if mac else ("amd64", "x86_64")), f"unexpected architecture {machine}")
    require(platform.system() == ("Darwin" if mac else "Windows" if win else "Linux"), "wrong OS")
    (evidence / "host.txt").write_text(platform.platform() + "\n" + machine + "\n")
    with tempfile.TemporaryDirectory(prefix="asveru-runtime-") as tmp:
        home = Path(tmp)
        env = os.environ.copy()
        for key in list(env):
            if key.startswith(("DYLD_", "LD_", "QT_", "QML")) or key in ("GH_TOKEN", "GITHUB_TOKEN"):
                env.pop(key)
        env.update(HOME=str(home), USERPROFILE=str(home), APPDATA=str(home), LOCALAPPDATA=str(home))
        if mac:
            env["PATH"] = "/usr/bin:/bin:/usr/sbin:/sbin"
            env["QT_QPA_PLATFORM"] = "cocoa"
        def command(name, args, label, timeout=60):
            path = evidence / (label + ".txt")
            try:
                result = subprocess.run([str(bins / (name + suffix)), *args], env=env,
                                        capture_output=True, text=True, errors="replace", timeout=timeout)
            except subprocess.TimeoutExpired as exc:
                def decode(value):
                    return value.decode("utf-8", errors="replace") if isinstance(value, bytes) else (value or "")
                with path.open("a", encoding="utf-8") as out:
                    out.write(f"TIMEOUT after {timeout}s\n" + decode(exc.stdout) + "\n" + decode(exc.stderr) + "\n")
                raise
            with path.open("a", encoding="utf-8") as out:
                out.write(f"EXIT {result.returncode}\n" + result.stdout + "\n" + result.stderr + "\n")
            require(result.returncode == 0, f"{label}: exit {result.returncode}")
            return result.stdout
        for name in ("asverud", "asveru-cli", "asveru-wallet"):
            output = command(name, ["--version"], name + "-version")
            require(os.environ["BUILD_SOURCE"] in output, f"wrong build version: {name}")
        walletdir = home / "wallet-tool"
        walletdir.mkdir()
        command("asveru-wallet", [f"-datadir={walletdir}", "-wallet=smoke", "create"], "wallet-create")
        command("asveru-wallet", [f"-datadir={walletdir}", "-wallet=smoke", "info"], "wallet-info")
        for name, port in (("asverud", 38441), ("asveru-qt", 38442)):
            data = home / name
            data.mkdir()
            common = [f"-datadir={data}", f"-rpcport={port}"]
            flags = common + ["-server=1", "-rpcbind=127.0.0.1", "-listen=0",
                "-networkactive=0", "-maxconnections=0", "-dnsseed=0", "-fixedseeds=0",
                "-discover=0", "-listenonion=0", "-i2pacceptincoming=0", "-natpmp=0",
                "-disablewallet=1", "-printtoconsole=1"]
            with (evidence / (name + "-process.log")).open("w") as log:
                proc = subprocess.Popen([str(bins / (name + suffix)), *flags], env=env,
                                        stdout=log, stderr=subprocess.STDOUT)
                try:
                    deadline = time.monotonic() + 120
                    while True:
                        require(proc.poll() is None, f"{name} exited before readiness")
                        try:
                            output = command("asveru-cli", common + ["getblockchaininfo"], name + "-chain", 10)
                            chain = json.loads(output)
                            break
                        except (RuntimeError, subprocess.TimeoutExpired):
                            if time.monotonic() >= deadline:
                                raise
                            time.sleep(2)
                    require(chain["chain"] == "main" and chain["blocks"] == 0
                            and chain["headers"] == 0 and chain["bestblockhash"] == GENESIS,
                            "unexpected mainnet genesis state")
                    shield = json.loads(command("asveru-cli", common + ["getquantumshieldinfo"], name + "-shield"))
                    # The isolated historical genesis is not a script-validated tip.
                    # RPC must fail closed at this exact genesis, not claim activation.
                    print(f"{name} Shield genesis status: {json.dumps(shield, sort_keys=True)}", flush=True)
                    require(shield["activation_height"] == 180000 and shield["status"] == "tip_unavailable"
                            and shield["height"] == -1 and shield["candidate_modules_built"] is True
                            and shield["active"] is False and shield["consensus_integrated"] is True
                            and shield["provider_available"] is True and shield["wallet_rpc_built"] is True
                            and shield["protected_receiving_enabled"] is False
                            and shield["protected_spending_enabled"] is False,
                            "incorrect pre-activation Shield state")
                    net = json.loads(command("asveru-cli", common + ["getnetworkinfo"], name + "-network"))
                    require(net["networkactive"] is False and net["connections"] == 0, "network isolation failed")
                    command("asveru-cli", common + ["stop"], name + "-stop")
                    require(proc.wait(timeout=90) == 0, f"{name} unclean shutdown")
                finally:
                    if proc.poll() is None:
                        proc.terminate()
                        try:
                            proc.wait(timeout=15)
                        except subprocess.TimeoutExpired:
                            proc.kill()
                            proc.wait()
                    if (data / "debug.log").is_file():
                        shutil.copy2(data / "debug.log", evidence / (name + "-debug.log"))
def final_integrity():
    failures = []
    def audit(label, action):
        try:
            action()
            with (evidence / "final-integrity.txt").open("a") as out:
                out.write(label + ": PASS\n")
        except Exception as exc:
            failures.append(label)
            with (evidence / "final-integrity.txt").open("a") as out:
                out.write(label + ": FAIL: " + repr(exc) + "\n")
    audit("binary hashes", lambda: register(app, evidence / "packaged-mach-o-SHA256SUMS")
          if mac else register(bins, bins / "SHA256SUMS"))
    if mac:
        def signature():
            result = subprocess.run(["codesign", "--verify", "--deep", "--strict", "--verbose=2", str(app)],
                                    capture_output=True, text=True, errors="replace")
            (evidence / "final-signature.txt").write_text(result.stdout + "\n" + result.stderr)
            require(result.returncode == 0, "final signature verification failed")
        audit("strict signature", signature)
    require(not failures, "final integrity failure: " + ", ".join(failures))

if __name__ == "__main__":
    phase = sys.argv[1]
    try:
        if phase == "prepare":
            prepare()
        elif phase == "run":
            try:
                run()
            finally:
                final_integrity()
            (evidence / "result.txt").write_text("PASS: native offline mainnet startup, RPC, wallet utility and GUI process shutdown\n")
        else:
            raise RuntimeError("unknown phase")
    except BaseException:
        (evidence / "result.txt").write_text("FAIL: " + phase + "\n" + traceback.format_exc())
        raise
