#!/usr/bin/env python3
"""Independent reference vectors, not the native client implementation."""
import hashlib
import json
import struct
import sys
from pathlib import Path

def sha256d(data):
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()

def compact_size(n):
    assert 0 <= n < 253
    return bytes([n])

def vector(data):
    return compact_size(len(data)) + data

def tx(version, time, inputs, outputs, lock=0):
    # Hopium legacy signed version; nTime serialized only when version < 2.
    return (struct.pack("<i", version) +
            (struct.pack("<I", time) if version < 2 else b"") +
            compact_size(len(inputs)) + b"".join(inputs) +
            compact_size(len(outputs)) + b"".join(outputs) + struct.pack("<I", lock))

def txin(prev, index, script, sequence=0xffffffff):
    return prev + struct.pack("<I", index) + vector(script) + struct.pack("<I", sequence)

def txout(value, script):
    return struct.pack("<q", value) + vector(script)

def header(version, parent, merkle, time, bits, nonce):
    return struct.pack("<i", version) + parent + merkle + struct.pack("<III", time, bits, nonce)

def scrypt_hash(h):
    assert len(h) == 80
    return hashlib.scrypt(h, salt=h, n=1024, r=1, p=1, dklen=32)

def block_id(h):
    return sha256d(h) if struct.unpack_from("<i", h)[0] > 6 else scrypt_hash(h)

def display(h):
    return h[::-1].hex()

def fixtures():
    stamp = b"12 02 2025 The last thing remaining was hope"
    time = 1739371451
    coinbase = tx(1, time, [txin(bytes(32), 0xffffffff, b"\x00\x01\x2a" + vector(stamp))], [txout(0,b"")])
    root = sha256d(coinbase)
    gen = header(1, bytes(32), root, time, 0x1e0fffff, 547879)
    assert display(root) == "ce5b6c5f10dcef789266b8c446915af0da47ab10a2572cd226b7055559a44a37"
    assert display(block_id(gen)) == "00000270333dc42277a321c31bf0107115d8d6b551279e4c13c187a36ec6e133"
    inputs = [txin(root, 0, b"\x51")]
    outputs = [txout(0,b""),txout(100000000,b"\x51")]
    stake1 = tx(1, time+16, inputs, outputs)
    stake2 = tx(2, time+16, inputs, outputs)
    assert stake1 != stake2
    assert stake2 == tx(2, time+32, inputs, outputs)
    assert stake1 != tx(1, time+32, inputs, outputs)
    # Synthetic format fixtures: not valid spendable staking transactions.
    items = []
    for version in (6,7):
        h = header(version, block_id(gen), sha256d(stake1), time+16, 0x1e0fffff, 42)
        items.append(dict(version=version,header=h.hex(),block_id=display(block_id(h)),legacy_pow=display(scrypt_hash(h))))
    assert items[0]["block_id"] == items[0]["legacy_pow"]
    assert items[1]["block_id"] != items[1]["legacy_pow"]
    # Legacy block serialization appends a CompactSize-prefixed block signature.
    sig = bytes.fromhex("3006020101020101")
    return {"provenance":"Hopium@3362dbe5bb13a0e0049dcec3cc2a38f4a09afddb; synthetic vectors except genesis",
            "genesis":{"tx":coinbase.hex(),"header":gen.hex(),"merkle":display(root),
                       "hash":display(block_id(gen)),"block":(gen+b"\x01"+coinbase+b"\x00").hex()},
            "transactions":[{"version":1,"hex":stake1.hex(),"txid":display(sha256d(stake1))},
                            {"version":2,"hex":stake2.hex(),"txid":display(sha256d(stake2))}],
            "headers":items,
            "synthetic_signed_block":{"hex":(bytes.fromhex(items[1]["header"])+b"\x01"+stake1+vector(sig)).hex(),
                                      "signature":sig.hex(),"consensus_valid":False}}

if __name__ == "__main__":
    result = json.dumps(fixtures(), indent=2, sort_keys=True) + "\n"
    if len(sys.argv) == 2:
        assert Path(sys.argv[1]).read_text() == result, "reference vectors changed"
        print("PASS: frozen Hopium wire fixtures and source genesis identity")
    else:
        print(result, end="")
