# SPDX-License-Identifier: MIT
import json
import unittest
import tempfile
import hashlib
from pathlib import Path
from witness_inventory import inventory, witness, single_push, export_snapshot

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

    def test_read_only_export(self):
        g, t = "a"*64, "b"*64
        blocks = [
            {"hash":g,"height":0,"nTx":1,"tx":[{"vin":[{"coinbase":"00"}],"vout":[{"scriptPubKey":{"hex":"51"}}]}]},
            {"hash":t,"height":1,"previousblockhash":g,"nTx":1,"tx":[{"vin":[{"coinbase":"01"}],"vout":[{"scriptPubKey":{"hex":"5220"+"ab"*32}}]}]}
        ]
        calls = []
        status = {"chain":"main","blocks":1,"headers":1,"bestblockhash":t,
                  "initialblockdownload":False,"pruned":False}

        def rpc(method, *args):
            calls.append((method, args))
            if method == "getblockchaininfo":
                return json.dumps(status)
            if method == "getblockhash":
                return [g,t][int(args[0])] + "\n"
            if method == "getblock":
                self.assertEqual(args[1], "2")
                return json.dumps(blocks[[g,t].index(args[0])], indent=2)
            self.fail("unexpected RPC")

        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "capture"
            manifest = export_snapshot(rpc, directory, g,t,1,"main")
            data = (directory / "blocks.jsonl").read_bytes()
            self.assertEqual(manifest["data"]["sha256"], hashlib.sha256(data).hexdigest())
            self.assertEqual(manifest["data"]["bytes"], len(data))
            self.assertEqual(manifest["inventory"]["native_program_shapes"], {"v2:32":1})
            self.assertEqual(json.loads((directory / "manifest.json").read_text()), manifest)
            self.assertRaises(FileExistsError, export_snapshot, rpc,directory,g,t,1,"main")

            def changed_tip(method, *args):
                result = rpc(method, *args)
                if method == "getblock" and args[0] == t:
                    status["bestblockhash"] = "c"*64
                return result
            partial = Path(tmp) / "changed"
            self.assertRaises(ValueError, export_snapshot, changed_tip,partial,g,t,1,"main")
            self.assertFalse((partial / "manifest.json").exists())
            status["bestblockhash"] = t

            def wrong_block(method, *args):
                if method == "getblock" and args[0] == t:
                    return json.dumps(blocks[0])
                return rpc(method,*args)
            partial = Path(tmp) / "wrong"
            self.assertRaises(ValueError, export_snapshot, wrong_block,partial,g,t,1,"main")
            self.assertFalse((partial / "manifest.json").exists())
            status["pruned"] = True
            self.assertRaises(ValueError, export_snapshot, rpc,Path(tmp)/"pruned",g,t,1,"main")
            self.assertFalse((Path(tmp)/"pruned").exists())
            self.assertEqual({method for method,_ in calls},
                             {"getblockchaininfo","getblockhash","getblock"})

    def test_prevout_binding(self):
        g, tip = "a"*64, "b"*64
        redeem = bytes.fromhex("5220" + "ab"*32)
        digest = hashlib.new("ripemd160", hashlib.sha256(redeem).digest()).hexdigest()
        p2sh = "a914" + digest + "87"
        inp = {"scriptSig":{"hex":"22"+redeem.hex()},
               "prevout":{"scriptPubKey":{"hex":p2sh}}}
        b0 = {"hash":g,"height":0,"nTx":1,"tx":[{"vin":[{"coinbase":"00"}],
               "vout":[{"scriptPubKey":{"hex":p2sh}}]}]}
        b1 = {"hash":tip,"height":1,"previousblockhash":g,"nTx":1,
               "tx":[{"vin":[inp],"vout":[{"scriptPubKey":{"hex":"51"}}]}]}
        def scan():
            return inventory([json.dumps(b0),json.dumps(b1)],g,tip,1,True)
        evidence = scan()["prevout_evidence"]
        self.assertEqual(evidence["inputs_checked"],1)
        self.assertEqual(evidence["p2sh_hash_matched_shapes"],{"v2:32":1})
        self.assertEqual(evidence["nonmatching_redeem_candidates"],{})
        inp["prevout"]["scriptPubKey"]["hex"] = "a914" + "00"*20 + "87"
        evidence = scan()["prevout_evidence"]
        self.assertEqual(evidence["p2sh_hash_matched_shapes"],{})
        self.assertEqual(evidence["nonmatching_redeem_candidates"],{"v2:32":1})
        inp.pop("prevout")
        self.assertRaises(ValueError,scan)
        inp["scriptSig"]["hex"] = ""
        self.assertRaises(ValueError,scan)
        inp["scriptSig"]["hex"] = "22"+redeem.hex()
        inp["prevout"] = {"scriptPubKey":{"hex":p2sh}}
        calls = []
        def rpc(method,*args):
            calls.append((method,args))
            if method == "getblockchaininfo":
                return json.dumps({"chain":"main","blocks":1,"headers":1,
                    "bestblockhash":tip,"initialblockdownload":False,"pruned":False})
            if method == "getblockhash":
                return [g,tip][int(args[0])]
            if method == "getblock":
                return json.dumps(b0 if args[0]==g else b1)
            self.fail("unexpected RPC")
        with tempfile.TemporaryDirectory() as tmp:
            manifest = export_snapshot(rpc,Path(tmp)/"capture",g,tip,1,"main",True)
            self.assertIn(("getblock",(g,"2")),calls)
            self.assertIn(("getblock",(tip,"3")),calls)
            self.assertEqual(manifest["inventory"]["prevout_evidence"]["p2sh_hash_matched_shapes"],
                             {"v2:32":1})

if __name__ == "__main__":
    unittest.main()
