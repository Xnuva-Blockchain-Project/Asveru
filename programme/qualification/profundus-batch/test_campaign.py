# SPDX-License-Identifier: MIT
import csv
import hashlib
import tempfile
import unittest
from pathlib import Path
from run_batch import (ROOT, functional_inventory, result_summary, ctest_summary,
                       functional_summary, file_digest)

class CampaignTests(unittest.TestCase):
    def test_actual_runner_inventory(self):
        names = functional_inventory(ROOT/"aurzola-core/test/functional/test_runner.py")
        self.assertGreater(len(names),100)
        self.assertIn("feature_pruning.py",names)
        self.assertIn("tool_bench_sanity_check.py",names)
        self.assertIn("feature_framework_unit_tests.py",names)
        self.assertIn("p2p_node_network_limited.py --v1transport",names)
        self.assertEqual(len(names),len(set(names)))

    def test_inventory_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"runner.py"
            source=('TOOL_BENCH_SANITY_CHECK="tool_bench_sanity_check.py"\n'
                    'TEST_FRAMEWORK_UNIT_TESTS="feature_framework_unit_tests.py"\n'
                    'EXTENDED_SCRIPTS=["a.py"]\n'
                    'BASE_SCRIPTS=[TOOL_BENCH_SANITY_CHECK,TEST_FRAMEWORK_UNIT_TESTS,"b.py"]\n'
                    'ALL_SCRIPTS=EXTENDED_SCRIPTS+BASE_SCRIPTS\n')
            path.write_text(source)
            self.assertEqual(functional_inventory(path),["a.py","tool_bench_sanity_check.py","feature_framework_unit_tests.py","b.py"])
            for changed in (source.replace('"b.py"','"a.py"'),
                            source.replace('EXTENDED_SCRIPTS+BASE_SCRIPTS','BASE_SCRIPTS'),
                            source.replace('"b.py"','dangerous()'),
                            source.replace('"b.py"','UNKNOWN_ENTRY'),
                            source.replace('feature_framework_unit_tests.py','unexpected.py'),
                            source.replace(',TEST_FRAMEWORK_UNIT_TESTS,',',')):
                path.write_text(changed)
                self.assertRaises(ValueError,functional_inventory,path)

    def test_result_accounting(self):
        expected=["a","b"]
        good=[("a","Passed"),("b","Passed")]
        self.assertTrue(result_summary(expected,good,0)["complete"])
        for rows,rc in ((good,1),(good[:1],0),(good+[("c","Passed")],0),
                        (good+[good[0]],0),([("a","Skipped"),good[1]],0),
                        ([("a","Failed"),good[1]],0),([("a","Unknown"),good[1]],0)):
            self.assertFalse(result_summary(expected,rows,rc)["complete"])

    def test_junit_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            xml=Path(tmp)/"junit.xml"
            def check(body):
                xml.write_text("<testsuite>"+body+"</testsuite>")
                return ctest_summary(["a","b"],xml,0)
            first='<testcase name="a" status="run"/>'
            self.assertTrue(check(first+'<testcase name="b" status="run"/>')["complete"])
            self.assertFalse(check(first+'<testcase name="b" status="run"><failure/></testcase>')["complete"])
            self.assertFalse(check(first+'<testcase name="b" status="notrun"><skipped/></testcase>')["complete"])
            self.assertFalse(check(first+'<testcase name="b"/>')["complete"])
            self.assertFalse(check(first)["complete"])

    def test_functional_exact_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"results.csv"
            good=[["a.py","Passed","1"],["b.py --mode","Passed","2"]]
            def check(rows,total="Passed"):
                with path.open("w",newline="") as out:
                    w=csv.writer(out)
                    w.writerow(["test","status","duration(seconds)"])
                    w.writerows(rows)
                    if total is not None: w.writerow(["ALL",total,"3"])
                return functional_summary(["a.py","b.py --mode"],path,0)
            self.assertTrue(check(good)["complete"])
            self.assertFalse(check(good[:1])["complete"])
            self.assertFalse(check(good+[good[0]])["complete"])
            self.assertFalse(check([good[0],["b.py --mode","Skipped","0"]])["complete"])
            self.assertFalse(check(good,"Failed")["complete"])
            self.assertFalse(check(good,None)["complete"])

    def test_streaming_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"log"
            data=b"a"*(1024*1024)+b"end"
            path.write_bytes(data)
            self.assertEqual(file_digest(path),hashlib.sha256(data).hexdigest())

if __name__=="__main__":
    unittest.main()
