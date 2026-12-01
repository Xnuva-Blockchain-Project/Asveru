# SPDX-License-Identifier: MIT
import unittest
from dataclasses import replace
from migration_model import (
    Plan, Readiness, RecoveryEvidence, authorize, migration_status, MAX_INT,
)


class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.chain = b"a"*32
        self.tip = b"b"*32
        self.commitment = b"c"*32
        self.state = Readiness(self.chain, self.tip, True, True, True, True, True)
        self.evidence = RecoveryEvidence(self.chain, self.commitment, True, True, True)
        self.plan = Plan(self.chain, self.tip, self.commitment,
                         ((b"d"*32, 700), (b"e"*32, 300)), 800, 190, 10)
        self.approval = self.plan.digest()

    def run_plan(self, plan=None, state=None, evidence=None, approval=None, max_fee=10):
        return authorize(plan if plan is not None else self.plan,
                         state if state is not None else self.state,
                         evidence if evidence is not None else self.evidence,
                         approval if approval is not None else self.approval, max_fee)

    def test_exact_plan_approval(self):
        self.assertEqual(self.run_plan(), self.approval)
        for p in (replace(self.plan, protected=799, legacy_change=191),
                  replace(self.plan, fee=9, legacy_change=191),
                  replace(self.plan, inputs=tuple(reversed(self.plan.inputs)))):
            with self.assertRaises(ValueError):
                self.run_plan(plan=p)
        with self.assertRaises(ValueError):
            self.run_plan(max_fee=9)

    def test_readiness_fail_closed(self):
        for flag in ("activated", "provider_ready", "synced",
                     "wallet_unlocked", "qualified_release"):
            with self.assertRaises(ValueError):
                self.run_plan(state=replace(self.state, **{flag: False}))
        for flag in ("durable_pair", "backup_complete", "restore_verified"):
            with self.assertRaises(ValueError):
                self.run_plan(evidence=replace(self.evidence, **{flag: False}))

    def test_wrong_chain_key_or_tip(self):
        for state in (replace(self.state, chain=b"z"*32),
                      replace(self.state, tip=b"z"*32)):
            with self.assertRaises(ValueError):
                self.run_plan(state=state)
        with self.assertRaises(ValueError):
            self.run_plan(evidence=replace(self.evidence, commitment=b"z"*32))
        with self.assertRaises(ValueError):
            self.run_plan(approval=b"z"*32)

    def test_conservation_and_duplicates(self):
        for plan in (replace(self.plan, protected=801),
                     replace(self.plan, protected=0, legacy_change=990),
                     replace(self.plan, fee=-1),
                     replace(self.plan, inputs=((b"d"*32, 700),(b"d"*32, 300))),
                     replace(self.plan, inputs=((b"d"*32, MAX_INT),(b"e"*32, 1)))):
            with self.assertRaises(ValueError):
                plan.digest()

    def test_reorg_and_conflict_status(self):
        self.assertEqual(migration_status(confirmed=True, conflicted=False,
                         activation_current=False), "paused_reconcile")
        self.assertEqual(migration_status(confirmed=True, conflicted=True,
                         activation_current=True), "conflicted_reconcile")
        self.assertEqual(migration_status(confirmed=False, conflicted=False,
                         activation_current=True), "pending_reconcile")
        self.assertEqual(migration_status(confirmed=True, conflicted=False,
                         activation_current=True), "confirmed_reconcile")


if __name__ == "__main__":
    unittest.main()
