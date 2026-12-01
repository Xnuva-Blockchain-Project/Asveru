# SPDX-License-Identifier: MIT
import unittest
from dataclasses import replace
from hashlib import sha256
from reference import (
    Prevout, Output, key_commitment, encode_witness, decode_witness,
    matches_output, transaction_commitment, spending_commitment, charge,
    WITNESS_BYTES, KEY_DOMAIN, TX_DOMAIN, INPUT_DOMAIN, MAX_RECORDS,
)


class ReferenceTests(unittest.TestCase):
    def setUp(self):
        self.chain = bytes(range(32))
        self.inputs = [Prevout(bytes([2])*32, 1, 1000, b"\x51", 0xfffffffe),
                       Prevout(bytes([3])*32, 0, 2000, b"\x52", 1)]
        self.outputs = [Output(2900, b"\x53")]
        self.items = (bytes([4])*32, bytes([5])*1952,
                      bytes([6])*64, bytes([7])*3309)

    def digest(self, **kwargs):
        args = dict(chain=self.chain, version=2, inputs=self.inputs,
                    outputs=self.outputs, locktime=0)
        args.update(kwargs)
        return transaction_commitment(**args)

    def test_exact_witness_shape(self):
        raw = encode_witness(self.items)
        self.assertEqual(len(raw), WITNESS_BYTES)
        self.assertEqual(raw[:2], b"\x04\x20")
        self.assertEqual(raw[34:37], b"\xfd\xa0\x07")
        self.assertEqual(decode_witness(raw), self.items)
        self.assertTrue(matches_output(key_commitment(*self.items[:2]), raw))
        for bad in (raw[:-1], raw+b"\x00", b"\x05"+raw[1:],
                    raw[:34]+b"\xfd\x9f\x07"+raw[37:]):
            with self.assertRaises(ValueError):
                decode_witness(bad)
        with self.assertRaises(ValueError):
            encode_witness(self.items[:-1])

    def test_key_binding(self):
        classical, pq, *sigs = self.items
        program = key_commitment(classical, pq)
        self.assertEqual(program, sha256(KEY_DOMAIN+classical+pq).digest())
        self.assertFalse(matches_output(program, encode_witness(
            (bytes([9])*32, pq, *sigs))))
        self.assertFalse(matches_output(program, encode_witness(
            (classical, bytes([9])*1952, *sigs))))

    def test_every_transaction_field_is_bound(self):
        baseline = self.digest()
        cases = [dict(chain=bytes(32)), dict(version=3), dict(locktime=1),
                 dict(inputs=list(reversed(self.inputs))),
                 dict(outputs=[Output(2899, b"\x53")]),
                 dict(outputs=[Output(2900, b"\x54")]),
                 dict(outputs=self.outputs+[Output(0, b"")])]
        for field, value in [("txid", bytes(32)), ("index", 2),
                             ("amount", 999), ("script_pubkey", b"\x55"),
                             ("sequence", 2)]:
            cases.append(dict(inputs=[replace(self.inputs[0], **{field:value}),
                                      self.inputs[1]]))
        for case in cases:
            self.assertNotEqual(self.digest(**case), baseline, case)
        self.assertNotEqual(spending_commitment(baseline, 0, 2),
                            spending_commitment(baseline, 1, 2))
        with self.assertRaises(ValueError):
            spending_commitment(baseline, 2, 2)

    def test_literal_serialization(self):
        # Independent hand-assembled byte sequence for this synthetic fixture.
        expected = (TX_DOMAIN + self.chain +
            bytes.fromhex("0200000002000000") +
            bytes([2])*32 + bytes.fromhex("01000000e8030000000000000100000051feffffff") +
            bytes([3])*32 + bytes.fromhex("00000000d007000000000000010000005201000000") +
            bytes.fromhex("01000000540b000000000000010000005300000000"))
        digest = sha256(expected).digest()
        self.assertEqual(self.digest(), digest)
        self.assertEqual(spending_commitment(digest, 1, 2),
                         sha256(INPUT_DOMAIN+digest+bytes.fromhex("0200000001000000")).digest())

    def test_bounds(self):
        for bad in (dict(inputs=[]), dict(outputs=[]), dict(version=-1),
                    dict(inputs=[replace(self.inputs[0], amount=-1)]),
                    dict(outputs=[Output(2**64, b"")]),
                    dict(outputs=[Output(0, b"x"*10001)]),
                    dict(inputs=[self.inputs[0]]*(MAX_RECORDS+1)),
                    dict(outputs=[Output(0, b"x"*10000)]*110)):
            with self.assertRaises(ValueError):
                self.digest(**bad)

    def test_checked_work_budget(self):
        self.assertEqual(charge(0, 4, 3, 12), 12)
        self.assertEqual(charge(12, 0, 3, 12), 12)
        self.assertEqual(charge(0, 1, 2**64-1, 2**64-1), 2**64-1)
        for values in ((12, 1, 3, 12), (0, 2, 2**64-1, 2**64-1),
                       (13, 0, 3, 12), (0, 1, 0, 12), (-1, 1, 1, 12)):
            with self.assertRaises(ValueError):
                charge(*values)


if __name__ == "__main__":
    unittest.main()
