#!/usr/bin/env python3
"""Apply first native Hopium wire adaptations to the exact imported Aurzola tree.
Development-only. No network activation, no production build authorization.
Existing witness extensions and unsigned version policy require separate review.
"""
import json
import subprocess
from pathlib import Path

BASE = "ce208f007423e7e5b3361796c6b9f96e65bb29df"
ROOT = Path("asveru-core")
EDITS = json.loads(r'''{"src/primitives/block.h":[["    std::vector<CTransactionRef> vtx;","    std::vector<CTransactionRef> vtx;\n    std::vector<unsigned char> vchBlockSig; // Historical Hopium block signature."],["READWRITE(AsBase<CBlockHeader>(obj), obj.vtx);","READWRITE(AsBase<CBlockHeader>(obj), obj.vtx, obj.vchBlockSig);"],["        vtx.clear();","        vtx.clear();\n        vchBlockSig.clear();"],["    std::string ToString() const;\n};","    bool IsProofOfStake() const { return vtx.size() > 1 && vtx[1]->IsCoinStake(); }\n    bool IsProofOfWork() const { return !IsProofOfStake(); }\n\n    std::string ToString() const;\n};"]],"src/primitives/block.cpp":[["    // TAO CONSENSUS: block IDs remain standard serialized double-SHA256.\n    return (HashWriter{} << *this).GetHash();","    // Historical Hopium identity is version-dependent, independent of future PoW.\n    if (nVersion <= 6) return GetPoWHash();\n    return (HashWriter{} << *this).GetHash();"]],"src/primitives/transaction.h":[["#include <compare>","#include <bit>\n#include <compare>"],["struct CMutableTransaction;","// Hopium encoded its version as signed int32; retain that wire predicate.\nconstexpr bool HopiumHasTxTime(uint32_t version) noexcept\n{\n    return std::bit_cast<int32_t>(version) < 2;\n}\n\nstruct CMutableTransaction;"],["    s >> tx.version;","    s >> tx.version;\n    tx.nTime = 0;\n    if (HopiumHasTxTime(tx.version)) s >> tx.nTime;"],["    s << tx.version;","    s << tx.version;\n    if (HopiumHasTxTime(tx.version)) s << tx.nTime;"],["    const uint32_t version;\n    const uint32_t nLockTime;","    const uint32_t version;\n    const uint32_t nTime;\n    const uint32_t nLockTime;"],["    uint32_t version;\n    uint32_t nLockTime;","    uint32_t version;\n    uint32_t nTime{0};\n    uint32_t nLockTime;"],["    friend bool operator==(const CTxOut& a, const CTxOut& b)","    bool IsEmpty() const { return nValue == 0 && scriptPubKey.empty(); }\n\n    friend bool operator==(const CTxOut& a, const CTxOut& b)"],["    friend bool operator==(const CTransaction& a, const CTransaction& b)","    bool IsCoinStake() const\n    {\n        return !vin.empty() && !vin[0].prevout.IsNull() && vout.size() >= 2 && vout[0].IsEmpty();\n    }\n\n    friend bool operator==(const CTransaction& a, const CTransaction& b)"]],"src/primitives/transaction.cpp":[["version{tx.version}, nLockTime{tx.nLockTime} {}","version{tx.version}, nTime{tx.nTime}, nLockTime{tx.nLockTime} {}"],["version{tx.version}, nLockTime{tx.nLockTime}, m_has_witness{ComputeHasWitness()}","version{tx.version}, nTime{HopiumHasTxTime(tx.version) ? tx.nTime : 0U}, nLockTime{tx.nLockTime}, m_has_witness{ComputeHasWitness()}",2]],"src/script/interpreter.cpp":[["        ::Serialize(s, txTo.version);\n        // Serialize vin","        ::Serialize(s, txTo.version);\n        if (HopiumHasTxTime(txTo.version)) ::Serialize(s, txTo.nTime);\n        // Serialize vin"]],"src/test/CMakeLists.txt":[["  transaction_tests.cpp\n","  transaction_tests.cpp\n  asveru_wire_tests.cpp\n"]]}''')
TEST = r'''// SPDX-License-Identifier: MIT
#include <primitives/block.h>
#include <primitives/transaction.h>
#include <streams.h>
#include <util/strencodings.h>
#include <boost/test/unit_test.hpp>
#include <algorithm>
#include <span>
#include <string>

BOOST_AUTO_TEST_SUITE(asveru_wire_tests)
BOOST_AUTO_TEST_CASE(hopium_genesis_wire)
{
    const std::string header{"010000000000000000000000000000000000000000000000000000000000000000000000374aa4595505b726d22c57a210ab47daf05a9146c4b8669278efdc105f6c5bcebbb3ac67ffff0f1e275c0800"};
    const std::string tx{"01000000bbb3ac67010000000000000000000000000000000000000000000000000000000000000000ffffffff3000012a2c3132203032203230323520546865206c617374207468696e672072656d61696e696e672077617320686f7065ffffffff0100000000000000000000000000"};
    const auto bytes = ParseHex(header + "01" + tx + "00");
    DataStream in{bytes};
    CBlock block;
    in >> TX_NO_WITNESS(block);
    BOOST_REQUIRE(in.empty());
    BOOST_REQUIRE_EQUAL(block.vtx.size(), 1U);
    BOOST_CHECK_EQUAL(block.vtx[0]->nTime, 1739371451U);
    BOOST_CHECK_EQUAL(block.vtx[0]->GetHash().ToString(), "ce5b6c5f10dcef789266b8c446915af0da47ab10a2572cd226b7055559a44a37");
    BOOST_CHECK_EQUAL(block.GetHash().ToString(), "00000270333dc42277a321c31bf0107115d8d6b551279e4c13c187a36ec6e133");
    BOOST_CHECK(block.IsProofOfWork());
    BOOST_CHECK(block.vchBlockSig.empty());
    DataStream out;
    out << TX_NO_WITNESS(block);
    const auto expected = std::as_bytes(std::span{bytes});
    BOOST_CHECK(std::equal(out.begin(),out.end(),expected.begin(),expected.end()));
    block.vchBlockSig = {0x30,0x06,0x02,0x01,0x01,0x02,0x01,0x01};
    DataStream signed_stream;
    signed_stream << TX_NO_WITNESS(block);
    CBlock decoded;
    signed_stream >> TX_NO_WITNESS(decoded);
    BOOST_CHECK(signed_stream.empty());
    BOOST_CHECK(decoded.vchBlockSig == block.vchBlockSig);
    BOOST_CHECK(decoded.GetHash() == block.GetHash());
}
BOOST_AUTO_TEST_CASE(transaction_time_predicate)
{
    BOOST_CHECK(HopiumHasTxTime(1));
    BOOST_CHECK(HopiumHasTxTime(0xffffffffU));
    BOOST_CHECK(!HopiumHasTxTime(2));
    CMutableTransaction tx;
    tx.version = 1;
    tx.nTime = 1739371451U;
    tx.vin.resize(1);
    tx.vout.emplace_back(0, CScript{});
    const auto id1 = tx.GetHash();
    ++tx.nTime;
    BOOST_CHECK(id1 != tx.GetHash());
    tx.version = 2;
    const auto id2 = tx.GetHash();
    ++tx.nTime;
    BOOST_CHECK(id2 == tx.GetHash());
    BOOST_CHECK_EQUAL(CTransaction(tx).nTime, 0U);
}
BOOST_AUTO_TEST_SUITE_END()
'''

def git(*args):
    return subprocess.check_output(["git", *args])

def main():
    if not ROOT.is_dir():
        raise SystemExit("Native import not present; do not create replacement tree")
    if git("status", "--porcelain"):
        raise SystemExit("Working tree must be clean")
    subprocess.run(["git", "merge-base", "--is-ancestor", BASE, "HEAD"], check=True)
    pending = {}
    for name, changes in EDITS.items():
        path = ROOT / name
        original = path.read_bytes()
        if original != git("show", f"{BASE}:aurzola-core/{name}"):
            raise SystemExit(f"Baseline mismatch: {name}")
        source = original.decode()
        for old, new, *count in changes:
            expected = count[0] if count else 1
            if source.count(old) != expected:
                raise SystemExit(f"Anchor mismatch: {name}")
            source = source.replace(old, new)
        pending[path] = source
    test = ROOT / "src/test/asveru_wire_tests.cpp"
    if test.exists():
        raise SystemExit("Native regression already exists")
    for path, source in pending.items():
        path.write_text(source)
    test.write_text(TEST)
    print("Applied native Hopium wire delta; native build and tests still required.")

if __name__ == "__main__":
    main()
