# Copyright (c) 2026 The XNUVA Blockchain Project
# Distributed under the MIT software license, see COPYING.
import pathlib
import subprocess
import tempfile
import unittest
from review_queue import classify, build_queue

class ReviewQueueTests(unittest.TestCase):
    def test_provisional_categories(self):
        for path, expected in [
            ("aurzola-core/src/qt/bitcoin.cpp", "B"),
            ("aurzola-core/src/wallet/bitcoin.cpp", "C"),
            ("aurzola-core/src/qt/test/bitcoin.cpp", "C"),
            ("aurzola-core/src/secp256k1/bitcoin.h", "D"),
            ("aurzola-core/src/util/bitcoin.cpp", "A"),
        ]:
            self.assertEqual(classify(path)[0], expected)

    def test_commit_bound_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            p = root / "aurzola-core/src/qt/bitcoin.cpp"
            p.parent.mkdir(parents=True)
            p.write_text("// Bitcoin provenance\n", encoding="utf-8")
            subprocess.run(["git", "-C", tmp, "add", "."], check=True)
            subprocess.run(["git", "-C", tmp, "-c", "user.name=Fixture", "-c",
                            "user.email=fixture@example.invalid", "commit", "-qm", "fixture"], check=True)
            report = build_queue(root)
            self.assertFalse(report["dirty"])
            self.assertFalse(report["gate_closed"])
            self.assertEqual(report["category_counts"], {"B": 1})
            self.assertEqual(report["review_candidates"][0]["disposition"], "OPEN")
            self.assertEqual(report["commit"], subprocess.check_output(
                ["git", "-C", tmp, "rev-parse", "HEAD"], text=True).strip())
            p.write_text("// modified\n", encoding="utf-8")
            self.assertTrue(build_queue(root)["dirty"])

if __name__ == "__main__":
    unittest.main()
