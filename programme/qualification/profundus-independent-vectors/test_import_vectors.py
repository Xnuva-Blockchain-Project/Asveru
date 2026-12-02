# SPDX-License-Identifier: MIT
import unittest
from import_vectors import candidate, unique, decode_hex

class ImportTests(unittest.TestCase):
    def test_selection_and_exclusions(self):
        rows, evidence=[],[]
        pk,sig="ab"*1952,"cd"*3309
        for i,msg,signature,ctx in [(1,"",sig,""),(2,"",sig,"01"),(3,"",sig[:-2],""),(4,"00"*4097,sig,"")]:
            candidate("fixture",1,i,pk,msg,signature,ctx,"invalid",rows,evidence)
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0].split()[2],"-")
        self.assertEqual([x.get("reason") for x in evidence],
                         [None,"nonempty_context","key_or_signature_length","message_bound"])
    def test_bad_input(self):
        for bad in ["0","xx","00\n",None]:
            with self.assertRaises(ValueError):
                decode_hex(bad)
        with self.assertRaises(ValueError):
            unique([{"tcId":1},{"tcId":1}],"tcId")
        with self.assertRaises(ValueError):
            candidate("fixture",1,1,"00","","","","acceptable",[],[])

if __name__=="__main__":
    unittest.main()
