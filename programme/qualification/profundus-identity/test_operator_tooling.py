# Copyright (c) 2026 The XNUVA Blockchain Project
# Distributed under the MIT software license, see COPYING.
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]
CORE = ROOT / "aurzola-core"
TOOL = CORE / "contrib/devtools/generate-config-reference.py"

class OperatorToolTests(unittest.TestCase):
    def test_config_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            daemon = root / "daemon fixture"
            daemon.write_text('#!/bin/sh\ncase "$1" in\n--version) echo "Aurzola Core fixture";;\n--help) printf "%s\\n" "-datadir" "-conf" "rpcpassword=example";;\n*) exit 9;;\nesac\n')
            daemon.chmod(0o700)
            out = root / "aurzola.conf.example"
            cmd = [sys.executable, str(TOOL), "--daemon", str(daemon), "--output", str(out)]
            subprocess.run(cmd, check=True)
            original = out.read_text()
            self.assertTrue(all(line.startswith("#") for line in original.splitlines()))
            self.assertIn("# rpcpassword=example", original)
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(out.read_text(), original)
            out.unlink()
            daemon.write_text('#!/bin/sh\necho "Other Core"\n')
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertFalse(out.exists())
            self.assertNotEqual(subprocess.run(cmd[:-1] + [str(root / "aurzola.conf")], capture_output=True).returncode, 0)

    def test_service_isolated(self):
        text = (CORE / "contrib/init/aurzolad-regtest.service.example").read_text()
        line = next(x for x in text.splitlines() if x.startswith("ExecStart="))
        for token in ("aurzolad", "-regtest", "-daemon=0", "-listen=0", "-connect=0", "/var/lib/aurzola-regtest"):
            self.assertIn(token, line)
        self.assertNotIn("bitcoind", line)
        self.assertIn("Restart=no", text)

    def test_manual_guard_present(self):
        cmake = (CORE / "CMakeLists.txt").read_text()
        install = (CORE / "cmake/module/InstallBinaryComponent.cmake").read_text()
        self.assertIn('option(INSTALL_MAN "Install explicitly prepared currency-specific man pages." OFF)', cmake)
        self.assertIn('XNUVA_MANPAGE_DIR}/${output_name}.1', install)
        self.assertIn("message(FATAL_ERROR", install)
        self.assertNotIn("doc/man/${component}.1", install)

if __name__ == "__main__":
    unittest.main()
