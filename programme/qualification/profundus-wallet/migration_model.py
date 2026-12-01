# SPDX-License-Identifier: MIT
"""Synthetic wallet migration policy model. No keys, funds, RPC or network."""
from dataclasses import dataclass
from hashlib import sha256

MAX_INT = (1 << 63) - 1


def amount(n):
    if type(n) is not int or not 0 <= n <= MAX_INT:
        raise ValueError("amount out of range")
    return n


def identifier(data):
    if not isinstance(data, bytes) or len(data) != 32:
        raise ValueError("expected 32-byte synthetic identifier")
    return data


@dataclass(frozen=True)
class Readiness:
    chain: bytes
    tip: bytes
    activated: bool = False
    provider_ready: bool = False
    synced: bool = False
    wallet_unlocked: bool = False
    qualified_release: bool = False


@dataclass(frozen=True)
class RecoveryEvidence:
    # Synthetic evidence flags only. Real implementation MUST derive evidence
    # from verified durable storage and independently restored signing keys.
    chain: bytes
    commitment: bytes
    durable_pair: bool = False
    backup_complete: bool = False
    restore_verified: bool = False


@dataclass(frozen=True)
class Plan:
    chain: bytes
    tip: bytes
    commitment: bytes
    # Synthetic 32-byte unique outpoint tokens, with corresponding values.
    inputs: tuple
    protected: int
    legacy_change: int
    fee: int

    def digest(self):
        for value in (self.chain, self.tip, self.commitment):
            identifier(value)
        if not isinstance(self.inputs, tuple) or not 1 <= len(self.inputs) <= 4096:
            raise ValueError("invalid inputs")
        seen = set()
        total = 0
        h = sha256(b"XNUVA-PRF-LAB-MIGRATION-PLAN-V1")
        h.update(self.chain + self.tip + self.commitment)
        h.update(len(self.inputs).to_bytes(4, "little"))
        for token, value in self.inputs:
            identifier(token)
            if token in seen or amount(value) == 0:
                raise ValueError("duplicate or zero input")
            seen.add(token)
            total = amount(total + value)
            h.update(token + value.to_bytes(8, "little"))
        if amount(self.protected) == 0:
            raise ValueError("no protected value")
        if amount(self.protected + amount(self.legacy_change) + amount(self.fee)) != total:
            raise ValueError("unbalanced plan")
        for value in (self.protected, self.legacy_change, self.fee):
            h.update(amount(value).to_bytes(8, "little"))
        return h.digest()


def require_readiness(state, evidence):
    identifier(state.chain)
    identifier(state.tip)
    identifier(evidence.chain)
    identifier(evidence.commitment)
    if state.chain != evidence.chain:
        raise ValueError("wrong chain")
    if not all(flag is True for flag in
               (state.activated, state.provider_ready, state.synced,
                state.wallet_unlocked, state.qualified_release)):
        raise ValueError("wallet not ready")
    if not all(flag is True for flag in
               (evidence.durable_pair, evidence.backup_complete,
                evidence.restore_verified)):
        raise ValueError("recovery evidence incomplete")


def authorize(plan, state, evidence, approved_digest, max_fee):
    """Model-only authorization, does not sign or broadcast anything."""
    require_readiness(state, evidence)
    if (plan.chain, plan.tip, plan.commitment) != (
            state.chain, state.tip, evidence.commitment):
        raise ValueError("stale or mismatched plan")
    digest = plan.digest()
    if plan.fee > amount(max_fee):
        raise ValueError("fee exceeds approved limit")
    if identifier(approved_digest) != digest:
        raise ValueError("explicit plan approval missing or stale")
    return digest


def migration_status(*, confirmed, conflicted, activation_current):
    # No balance credit or coin deletion from these illustrative labels.
    if not activation_current:
        return "paused_reconcile"
    if conflicted:
        return "conflicted_reconcile"
    if confirmed:
        return "confirmed_reconcile"
    return "pending_reconcile"
