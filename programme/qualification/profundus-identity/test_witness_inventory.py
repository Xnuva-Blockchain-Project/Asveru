# SPDX-License-Identifier: MIT
import json
import unittest
from witness_inventory import inventory, witness, single_push

class WitnessInventoryTests(unittest.TestCase):
    def test_shapes(self):
        self.assertEqual(witness(bytes.fromhex("5220" + "ab"*32)), "v2:32")
        self.assertEqual(witness(bytes.fromhex("0014" + "ab"*20)), "v0:20")
        self.assertIsNone(witness(bytes.fromhex("f020" + "ab"*32)))
        self.assertIsNone(witness(bytes.fromhex("5220" + "ab"*31)))
        self.assertEqual(single_push(bytes.fromhex("225220" + "ab"*32)), bytes.fromhex("5220" + "ab"*32))
        self.assertIsNone(single_push(bytes.fromhex("225220" + "ab"*32 + "00")))

    def test_snapshot(self):
        g, t = "a"*64, "b"*64
        shape = "5220" + "ab"*32
        b0 = {"hash":g,"height":0,"nTx":1,"tx":[{"vin":[{"coinbase":"00"}],"vout":[{"scriptPubKey":{"hex":shape}}]}]}
        b1 = {"hash":t,"height":1,"previousblockhash":g,"nTx":1,"tx":[{"vin":[{"scriptSig":{"hex":"22"+shape}}],"vout":[{"scriptPubKey":{"hex":"51"}}]}]}
        lines = [json.dumps(b) for b in (b0,b1)]
        report = inventory(lines,g,t,1)
        self.assertEqual(report["native_program_shapes"], {"v2:32":1})
        self.assertEqual(report["single_push_redeem_candidates"], {"v2:32":1})
        self.assertRaises(ValueError, inventory, lines[:1],g,t,1)
        b1["previousblockhash"] = "c"*64
        self.assertRaises(ValueError, inventory, [lines[0],json.dumps(b1)],g,t,1)

if __name__ == "__main__":
    unittest.main()
