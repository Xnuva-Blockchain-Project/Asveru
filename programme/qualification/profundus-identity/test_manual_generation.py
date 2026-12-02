# Copyright (c) 2026 The XNUVA Blockchain Project
# Distributed under the MIT software license, see COPYING.
import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

CORE = pathlib.Path(__file__).resolve().parents[3] / "aurzola-core"

class ManualTests(unittest.TestCase):
    def test_reference_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            binary = root / "aurzolad"
            binary.write_text("#!/bin/sh\ncase \"$1\" in\n--version) printf '%s\\n' 'Aurzola Core fixture' 'Copyright upstream';;\n--help) printf '%s\\n' '.evil' \"'request\" 'path\\test' '-conf';;\n*) exit 9;;\nesac\n")
            binary.chmod(0o700)
            output = root / "manuals"
            cmd = [sys.executable, str(CORE / "contrib/devtools/generate-manuals.py"),
                   "--manifest", str(CORE / "localisation/identity/aurzola.json"),
                   "--bin-dir", str(root), "--output-dir", str(output), "--role", "daemon"]
            subprocess.run(cmd, check=True)
            text = (output / "aurzolad.1").read_text()
            self.assertIn(r"\&.evil", text)
            self.assertIn(r"\&'request", text)
            self.assertIn(r"path\etest", text)
            self.assertIn("Copyright upstream", text)
            evidence = json.loads((output / "manual-evidence.json").read_text())
            self.assertEqual(evidence["binaries"][0]["sha256"], hashlib.sha256(binary.read_bytes()).hexdigest())
            self.assertEqual(evidence["status"], "candidate-review-required")
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual((output / "aurzolad.1").read_text(), text)
            missing = root / "missing-output"
            bad = cmd.copy()
            bad[bad.index(str(output))] = str(missing)
            bad.extend(["--role", "cli"])
            self.assertNotEqual(subprocess.run(bad, capture_output=True).returncode, 0)
            self.assertFalse(missing.exists())

if __name__ == "__main__":
    unittest.main()
