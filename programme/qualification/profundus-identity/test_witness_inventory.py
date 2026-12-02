# SPDX-License-Identifier: MIT
import json
import unittest
import tempfile
import hashlib
from pathlib import Path
from witness_inventory import (inventory, witness, single_push, export_snapshot, verify_capture,
    compare_native_scan, native_scan_plan, write_native_scan_plan, compare_native_batches, candidate_digest)
from unittest.mock import patch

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

    def test_candidate_unspent_replay_and_manifest(self):
        g, h1, tip = "a"*64, "b"*64, "c"*64
        native = "5220" + "ab"*32
        digest = hashlib.new("ripemd160", hashlib.sha256(bytes.fromhex(native)).digest()).hexdigest()
        wrapped = "a914" + digest + "87"
        unknown = "a914" + "11"*20 + "87"
        x, y, z = "1"*64, "2"*64, "3"*64
        def out(n, raw):
            return {"n":n,"scriptPubKey":{"hex":raw}}
        def spend(n, raw, sig=""):
            return {"txid":x,"vout":n,"scriptSig":{"hex":sig},
                    "prevout":{"scriptPubKey":{"hex":raw}}}
        b0 = {"hash":g,"height":0,"nTx":1,"tx":[{"txid":z,"vin":[{"coinbase":"00"}],"vout":[out(0,native)]}]}
        b1 = {"hash":h1,"height":1,"previousblockhash":g,"nTx":1,
              "tx":[{"txid":x,"vin":[{"coinbase":"01"}],"vout":[out(0,native),out(1,wrapped),out(2,wrapped),out(3,unknown)]}]}
        b2 = {"hash":tip,"height":2,"previousblockhash":h1,"nTx":1,
              "tx":[{"txid":y,"vin":[spend(0,native),spend(1,wrapped,"22"+native)],
                     "vout":[out(0,native)]}]}
        blocks = [b0,b1,b2]
        def scan():
            return inventory([json.dumps(b) for b in blocks],g,tip,2,True,True)
        expected = {"native_shapes":{"v2:32":1},
                    "p2sh_previously_revealed_shapes":{"v2:32":1},
                    "p2sh_without_matching_revealed_witness_shape":1,"tracked_outpoints":3,
                    "scope":"trusted history replay of candidate scripts only; not node UTXO proof"}
        self.assertEqual(scan()["candidate_unspent_evidence"],expected)
        report = scan()
        contract = report["candidate_scan_contract"]
        self.assertEqual(set(contract["scan_objects"]),
                         {"raw("+raw+")" for raw in (native,wrapped,unknown)})
        native_result = {"success":True,"height":2,"bestblock":tip,"txouts":10,
                         "unspents":[{"txid":x,"vout":2,"scriptPubKey":wrapped},
                                     {"txid":x,"vout":3,"scriptPubKey":unknown},
                                     {"txid":y,"vout":0,"scriptPubKey":native}]}
        result = compare_native_scan(report,native_result)
        self.assertEqual(result["matched_outpoints"],3)
        self.assertEqual(result["status"],"candidate_sets_match")
        native_result["unspents"].reverse()
        self.assertEqual(compare_native_scan(report,native_result),result)
        native_result["success"] = False
        self.assertRaises(ValueError,compare_native_scan,report,native_result)
        native_result["success"] = True
        native_result["bestblock"] = g
        self.assertRaises(ValueError,compare_native_scan,report,native_result)
        native_result["bestblock"] = tip
        row = native_result["unspents"].pop()
        self.assertRaises(ValueError,compare_native_scan,report,native_result)
        native_result["unspents"].append(row)
        native_result["unspents"].append(row)
        self.assertRaises(ValueError,compare_native_scan,report,native_result)
        native_result["unspents"].pop()
        old = row["scriptPubKey"]
        row["scriptPubKey"] = "51"
        self.assertRaises(ValueError,compare_native_scan,report,native_result)
        row["scriptPubKey"] = old
        row["vout"] += 100
        self.assertRaises(ValueError,compare_native_scan,report,native_result)

        b2["tx"][0]["vin"][0]["vout"] = 99
        self.assertRaises(ValueError,scan)
        b2["tx"][0]["vin"][0]["vout"] = 0
        b2["tx"][0]["vin"][0]["prevout"]["scriptPubKey"]["hex"] = "51"
        self.assertRaises(ValueError,scan)
        b2["tx"][0]["vin"][0]["prevout"]["scriptPubKey"]["hex"] = native
        b2["tx"][0]["vin"].append(spend(0,native))
        self.assertRaises(ValueError,scan)
        b2["tx"][0]["vin"].pop()
        def rpc(method,*args):
            if method == "getblockchaininfo":
                return json.dumps({"chain":"main","blocks":2,"headers":2,"bestblockhash":tip,
                    "initialblockdownload":False,"pruned":False})
            if method == "getblockhash":
                return [g,h1,tip][int(args[0])]
            if method == "getblock":
                return json.dumps(blocks[[g,h1,tip].index(args[0])])
            self.fail("unexpected RPC")
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)/"capture"
            manifest = export_snapshot(rpc,directory,g,tip,2,"main",True)
            self.assertEqual(verify_capture(directory,g,tip,2,"main"),manifest["inventory"])
            self.assertEqual(verify_capture(directory,g,tip,2,"main",True)["candidate_unspent_evidence"],expected)
            self.assertRaises(ValueError,verify_capture,directory,g,tip,2,"regtest")
            data = directory/"blocks.jsonl"
            raw = data.read_bytes()
            data.write_bytes(raw.replace(b'"height": 1',b'"height": 1 ',1))
            self.assertRaises(ValueError,verify_capture,directory,g,tip,2,"main")
            data.write_bytes(raw)
            manifest["inventory"]["outputs"] += 1
            (directory/"manifest.json").write_text(json.dumps(manifest))
            self.assertRaises(ValueError,verify_capture,directory,g,tip,2,"main")

    def test_partitioned_native_scan_plan(self):
        scripts = sorted(["5220"+"ab"*32,"5220"+"bc"*32,"a914"+"11"*20+"87"])
        x,y = "1"*64,"2"*64
        rows = {(x,0):bytes.fromhex(scripts[0]),(y,1):bytes.fromhex(scripts[2])}
        report = {"genesis":"a"*64,"tip":"b"*64,"height":9,
                  "candidate_scan_contract":{"script_hex":scripts,
                      "expected_outpoints":2,"expected_sha256":candidate_digest(rows)}}
        expected,chunks = native_scan_plan(report,max_bytes=128,max_descriptors=1)
        self.assertEqual(len(chunks),3)
        self.assertTrue(all(len(payload)<=128 for _,payload in chunks))
        self.assertEqual([item for _,payload in chunks for item in json.loads(payload)],
                         ["raw("+raw+")" for raw in scripts])
        with tempfile.TemporaryDirectory() as tmp:
            plan,results = Path(tmp)/"plan",Path(tmp)/"results"
            results.mkdir()
            # Force multiple partitions in the fixture only. Operator
            # defaults are intentionally larger to minimize UTXO scans.
            with patch("witness_inventory.native_scan_plan",return_value=(expected,chunks)):
                self.assertEqual(write_native_scan_plan(report,plan),expected)
                self.assertRaises(FileExistsError,write_native_scan_plan,report,plan)
                scans = []
                for metadata,payload in chunks:
                    allowed = {item[4:-1] for item in json.loads(payload)}
                    value = {"success":True,"height":9,"bestblock":report["tip"],"txouts":100,
                             "unspents":[{"txid":point[0],"vout":point[1],"scriptPubKey":raw.hex()}
                                         for point,raw in rows.items() if raw.hex() in allowed]}
                    file = results/metadata["result_file"]
                    file.write_text(json.dumps(value))
                    scans.append((file,value))
                result=compare_native_batches(report,plan,results)
                self.assertEqual(result["matched_outpoints"],2)
                self.assertEqual(len(result["batches"]),3)
                def invalid(index,key,value):
                    file,original=scans[index]
                    altered=dict(original)
                    altered[key]=value
                    file.write_text(json.dumps(altered))
                    self.assertRaises(ValueError,compare_native_batches,report,plan,results)
                    file.write_text(json.dumps(original))
                invalid(0,"bestblock","c"*64)
                invalid(0,"success",False)
                invalid(0,"txouts",101)
                invalid(1,"unspents",scans[0][1]["unspents"])
                invalid(2,"unspents",[])
                file,original=scans[0]
                file.unlink()
                self.assertRaises(ValueError,compare_native_batches,report,plan,results)
                file.write_text(json.dumps(original))
                descriptor=plan/chunks[0][0]["descriptor_file"]
                payload=descriptor.read_bytes()
                descriptor.write_bytes(payload+b" ")
                self.assertRaises(ValueError,compare_native_batches,report,plan,results)
                descriptor.write_bytes(payload)
                manifest=plan/"scan-plan.json"
                changed=dict(expected)
                changed["tip"]="c"*64
                manifest.write_text(json.dumps(changed))
                self.assertRaises(ValueError,compare_native_batches,report,plan,results)
        empty=dict(report)
        empty["candidate_scan_contract"]=dict(report["candidate_scan_contract"],script_hex=[])
        self.assertRaises(ValueError,native_scan_plan,empty)

if __name__ == "__main__":
    unittest.main()
