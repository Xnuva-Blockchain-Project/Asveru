# SPDX-License-Identifier: MIT
"""PRF-D3 synthetic serialization reference. Never a consensus or wallet API."""
from dataclasses import dataclass
from hashlib import sha256
import struct

KEY_DOMAIN = b"XNUVA-PRF-LAB-OUTPUT-SCHNORR-MLDSA65-V1"
TX_DOMAIN = b"XNUVA-PRF-LAB-ALL-INPUTS-OUTPUTS-V1"
INPUT_DOMAIN = b"XNUVA-PRF-LAB-SPENDING-INPUT-V1"
ITEM_LENGTHS = (32, 1952, 64, 3309)
WITNESS_BYTES = 5366
MAX_RECORDS = 4096  # laboratory bound only
MAX_SCRIPT = 10000
MAX_PREIMAGE = 1024 * 1024  # laboratory bound only


def fixed(value, n):
    if not isinstance(value, bytes) or len(value) != n:
        raise ValueError("incorrect byte string length")
    return value


def integer(value, bits):
    if type(value) is not int or not 0 <= value < 2**bits:
        raise ValueError("integer out of range")
    return value.to_bytes(bits // 8, "little")


def script(value):
    if not isinstance(value, bytes) or len(value) > MAX_SCRIPT:
        raise ValueError("script outside laboratory bounds")
    return integer(len(value), 32) + value


def key_commitment(classical_key, pq_key):
    return sha256(KEY_DOMAIN + fixed(classical_key, 32) +
                  fixed(pq_key, 1952)).digest()


def compact_size(n):
    integer(n, 64)
    if n < 253:
        return bytes([n])
    if n <= 65535:
        return b"\xfd" + integer(n, 16)
    if n <= 4294967295:
        return b"\xfe" + integer(n, 32)
    return b"\xff" + integer(n, 64)


def encode_witness(items):
    """Exact four-item experimental shape. No script interpreter involved."""
    if not isinstance(items, (tuple, list)) or len(items) != 4:
        raise ValueError("incorrect item count")
    return compact_size(4) + b"".join(
        compact_size(n) + fixed(item, n) for item, n in zip(items, ITEM_LENGTHS))


def decode_witness(raw):
    fixed(raw, WITNESS_BYTES)
    if raw[0] != 4:
        raise ValueError("incorrect item count")
    pos = 1
    items = []
    for n in ITEM_LENGTHS:
        prefix = compact_size(n)
        if raw[pos:pos+len(prefix)] != prefix:
            raise ValueError("incorrect or noncanonical item length")
        pos += len(prefix)
        items.append(raw[pos:pos+n])
        pos += n
    if pos != len(raw):
        raise ValueError("unexpected trailing bytes")
    return tuple(items)


def matches_output(program, raw_witness):
    """Shape/key-commitment check ONLY, never signature authorization."""
    classical, pq, _, _ = decode_witness(raw_witness)
    return fixed(program, 32) == key_commitment(classical, pq)


@dataclass(frozen=True)
class Prevout:
    txid: bytes  # exactly 32 bytes in specified lab order
    index: int
    amount: int
    script_pubkey: bytes
    sequence: int


@dataclass(frozen=True)
class Output:
    amount: int
    script_pubkey: bytes


class BoundedHash:
    def __init__(self):
        self._hash = sha256()
        self.size = 0

    def add(self, data):
        if len(data) > MAX_PREIMAGE - self.size:
            raise ValueError("laboratory preimage budget exceeded")
        self._hash.update(data)
        self.size += len(data)

    def digest(self):
        return self._hash.digest()


def transaction_commitment(chain, version, inputs, outputs, locktime):
    """Reference only. Prevout data MUST come from authenticated chain state
    in a future adapter; this laboratory function cannot establish that."""
    if not isinstance(inputs, (tuple, list)) or not 1 <= len(inputs) <= MAX_RECORDS:
        raise ValueError("input count")
    if not isinstance(outputs, (tuple, list)) or not 1 <= len(outputs) <= MAX_RECORDS:
        raise ValueError("output count")
    h = BoundedHash()
    h.add(TX_DOMAIN)
    h.add(fixed(chain, 32))
    # Version represents its exact uint32 bit pattern, not signed conversion.
    h.add(integer(version, 32))
    h.add(integer(len(inputs), 32))
    for inp in inputs:
        h.add(fixed(inp.txid, 32))
        h.add(integer(inp.index, 32))
        h.add(integer(inp.amount, 64))
        h.add(script(inp.script_pubkey))
        h.add(integer(inp.sequence, 32))
    h.add(integer(len(outputs), 32))
    for out in outputs:
        h.add(integer(out.amount, 64))
        h.add(script(out.script_pubkey))
    h.add(integer(locktime, 32))
    return h.digest()


def spending_commitment(tx_digest, index, input_count):
    """Per-input commitment; input_count must match the hashed transaction."""
    integer(index, 32)
    integer(input_count, 32)
    if not 0 <= index < input_count <= MAX_RECORDS:
        raise ValueError("input index")
    return sha256(INPUT_DOMAIN + fixed(tx_digest, 32) +
                  integer(input_count, 32) + integer(index, 32)).digest()


def charge(used, count, cost, limit):
    """Illustrative checked uint64 work accounting; no approved cost values."""
    for value in (used, count, cost, limit):
        integer(value, 64)
    if not cost or used > limit or count > (limit - used) // cost:
        raise ValueError("work budget exceeded")
    return used + count * cost
