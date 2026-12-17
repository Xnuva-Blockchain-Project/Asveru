// Copyright (c) 2009-present The Bitcoin Core developers
// Copyright (c) 2017-present The TaoCoin developers
// TAO Revival migration draft: UNTESTED / DO NOT RELEASE.

#include <kernel/chainparams.h>

#include <consensus/amount.h>
#include <consensus/merkle.h>
#include <consensus/params.h>
#include <primitives/block.h>
#include <pow.h>
#include <primitives/transaction.h>
#include <script/script.h>
#include <uint256.h>
#include <util/chaintype.h>
#include <util/strencodings.h>

#include <algorithm>
#include <cassert>
#include <cstring>
#include <limits>
#include <memory>
#include <ranges>
#include <stdexcept>
#include <vector>

namespace {

// Historical Hopium genesis. Tx timestamp is part of the version-1 txid.
// The zero-valued, empty output is deliberate: do not install a reward script.
static CBlock CreateHopiumGenesisBlock(uint32_t bits, uint32_t nonce)
{
    constexpr uint32_t time = 1739371451;
    const char* stamp = "12 02 2025 The last thing remaining was hope";
    CMutableTransaction tx;
    tx.version = 1;
    tx.nTime = time;
    tx.vin.resize(1);
    tx.vout.resize(1);
    tx.vin[0].scriptSig = CScript() << 0 << CScriptNum(42)
        << std::vector<unsigned char>(
            reinterpret_cast<const unsigned char*>(stamp),
            reinterpret_cast<const unsigned char*>(stamp) + std::strlen(stamp));
    tx.vout[0].nValue = 0;
    tx.vout[0].scriptPubKey.clear();
    CBlock genesis;
    genesis.nVersion = 1;
    genesis.nTime = time;
    genesis.nBits = bits;
    genesis.nNonce = nonce;
    genesis.hashPrevBlock.SetNull();
    genesis.vtx.push_back(MakeTransactionRef(std::move(tx)));
    genesis.hashMerkleRoot = BlockMerkleRoot(genesis);
    if (genesis.hashMerkleRoot != uint256{"ce5b6c5f10dcef789266b8c446915af0da47ab10a2572cd226b7055559a44a37"})
        throw std::runtime_error("Hopium genesis Merkle mismatch");
    return genesis;
}

static void DisableAllVersionBits(Consensus::Params& consensus)
{
    for (auto& deployment : consensus.vDeployments) {
        deployment.nStartTime = Consensus::BIP9Deployment::NEVER_ACTIVE;
        deployment.nTimeout = Consensus::BIP9Deployment::NO_TIMEOUT;
        deployment.min_activation_height = 0;
        deployment.threshold = 0;
        deployment.period = 0;
    }
}

// Development integration only. The native reward, script activation,
// hybrid difficulty, address codec and chain selection consumers are not
// yet adapted. Never use these constructors as production qualification.
class CHopiumParams final : public CChainParams
{
public:
    explicit CHopiumParams(ChainType chain)
    {
        const bool main = chain == ChainType::MAIN;
        const bool reg = chain == ChainType::REGTEST;
        if (!main && !reg && chain != ChainType::TESTNET)
            throw std::runtime_error("Unsupported Hopium chain type");
        m_chain_type = chain;
        consensus.signet_blocks = false;
        consensus.signet_challenge.clear();

        // Existing Bitcoin-style subsidy and buried script consumers must
        // be replaced/audited, not mistaken for Hopium monetary policy.
        consensus.nSubsidyHalvingInterval = main ? 210000 : 150;
        consensus.nRecoveryActivationHeight = -1; // Europa-only rule is inapplicable.
        consensus.BIP34Height = std::numeric_limits<int>::max();
        consensus.BIP34Hash.SetNull();
        consensus.BIP65Height = std::numeric_limits<int>::max();
        consensus.BIP66Height = std::numeric_limits<int>::max();
        consensus.CSVHeight = std::numeric_limits<int>::max();
        // Proposed coordinated development candidate; historical blocks remain witness-inactive.
        // Deployment requires legacy UTXO audit and full hybrid qualification.
        consensus.SegwitHeight = main ? 180000 : std::numeric_limits<int>::max();
        consensus.quantumshield_activation_height = consensus.SegwitHeight;
        consensus.MinBIP9WarningHeight = std::numeric_limits<int>::max();
        DisableAllVersionBits(consensus);
        // Proposed coordinated development candidate: same forward boundary as cap.
        // 2048 blocks per seed epoch (~2.84 days at 120 seconds).
        // Mainnet deployment requires hybrid transition/difficulty qualification.
        consensus.randomx_activation_height = main ? 180000 : -1;
        consensus.randomx_seed_epoch_length = main ? 2048 : 0;

        consensus.powLimit = main
            ? uint256{"00000fffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"}
            : uint256{"0000ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"};
        consensus.nPowTargetTimespan = 3600;
        consensus.nPowTargetSpacing = 120;
        // Historical Hopium per-network hybrid policy, not Aurzola's retarget.
        consensus.asveru_pos_limit = uint256{"00000fffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"};
        consensus.asveru_pos_limit_v2 = consensus.asveru_pos_limit;
        consensus.asveru_spacing_v1 = reg ? 64 : 120;
        consensus.asveru_protocol_v3_1_time = (!main && !reg) ? 1739371454LL : 4102437600LL;
        consensus.asveru_stake_maturity = main ? 100 : 10;
        consensus.asveru_reward_maturity = main ? 100 : 10;
        // Approved forward-only mainnet cap; preserve historical rules below 180000.
        // Testnet retains its separate, unscheduled activation policy.
        consensus.asveru_issuance_cap_height = main ? 180000 : reg ? 1 : -1;
        consensus.asveru_max_reorganization_depth = reg ? 50 : 500;
        consensus.asveru_last_pow_height = main ? 100000000 : reg ? 1000 : 0x7fffffff;
        consensus.asveru_no_pos_retarget = reg;
        consensus.fPowAllowMinDifficultyBlocks = !main;
        consensus.fPowNoRetargeting = reg;
        consensus.enforce_BIP94 = false;
        consensus.nMinimumChainWork = main
            ? uint256{"000000000000000000000000000000000000000000000009d311265e9a6ce7a6"}
            : reg ? uint256{} : uint256{"0000000000000000000000000000000000000000000000302f630a91c2ec0230"};
        consensus.defaultAssumeValid.SetNull();

        if (main) {
            pchMessageStart = {0x7b,0x85,0xa5,0xdc};
            nDefaultPort = 22536;
        } else if (reg) {
            pchMessageStart = {0x7b,0x85,0xa5,0x06};
            nDefaultPort = 35714;
        } else {
            pchMessageStart = {0xfb,0xfa,0x73,0xff};
            nDefaultPort = 32536;
        }
        nPruneAfterHeight = main || reg ? 100000 : 1000;
        m_assumed_blockchain_size = 1;
        m_assumed_chain_state_size = 1;
        genesis = CreateHopiumGenesisBlock(main ? 0x1e0fffffU : 0x1f00ffffU,
                                          main ? 547879U : 9339U);
        consensus.hashGenesisBlock = genesis.GetHash();
        const uint256 expected = main
            ? uint256{"00000270333dc42277a321c31bf0107115d8d6b551279e4c13c187a36ec6e133"}
            : uint256{"00006df14898b89ab69bee0a544e010b26b946c030060d2d363f0f3f3c570db3"};
        if (consensus.hashGenesisBlock != expected)
            throw std::runtime_error("Hopium genesis identity mismatch");
        if (!CheckProofOfWork(genesis.GetPoWHash(), genesis.nBits, consensus))
            throw std::runtime_error("Hopium genesis Scrypt target mismatch");

        // Optional BIP155 fixed-seed hints; ordinary peer discovery and validation
        // remain authoritative. Never depend on a project-operated peer.
        vSeeds.clear();
        vFixedSeeds.clear();
        if (main) {
            vFixedSeeds = {
                0x01, 0x04, 84, 247, 181, 132, 0x58, 0x08, // Contabo, TCP 22536
                0x01, 0x04, 81, 130, 208, 151, 0x58, 0x08, // UK, TCP 22536
            };
        }
        base58Prefixes[PUBKEY_ADDRESS] = {40};
        base58Prefixes[SCRIPT_ADDRESS] = {41};
        // Existing shared encoder uses SCRIPT_ADDRESS2 for P2SH.
        base58Prefixes[SCRIPT_ADDRESS2] = {41};
        base58Prefixes[SECRET_KEY] = {static_cast<unsigned char>(main || reg ? 168 : 239)};
        if (main || reg) {
            base58Prefixes[EXT_PUBLIC_KEY] = {0x04,0x88,0xB2,0x1E};
            base58Prefixes[EXT_SECRET_KEY] = {0x04,0x88,0xAD,0xE4};
        } else {
            base58Prefixes[EXT_PUBLIC_KEY] = {0x04,0x35,0x87,0xCF};
            base58Prefixes[EXT_SECRET_KEY] = {0x04,0x35,0x83,0x94};
        }
        // CashAddr is not Bech32. Preserve the legacy HRP in its own field.
        // Distinct network-specific witness namespaces; Base58/CashAddr unchanged.
        bech32_hrp = main ? "asvr" : reg ? "asvrrt" : "asvrtest";
        m_hopium_cashaddr_prefix = main ? "hopium" : reg ? "hopereg" : "hopetest";
        fDefaultConsistencyChecks = reg;
        m_is_mockable_chain = reg;
        m_assumeutxo_data.clear();
        chainTxData = {1739371451,1,0.0};
        m_headers_sync_params = {.commitment_period=673,.redownload_buffer_size=14460};
    }
};

} // namespace

std::unique_ptr<const CChainParams> CChainParams::Main()
{
    return std::make_unique<const CHopiumParams>(ChainType::MAIN);
}

std::unique_ptr<const CChainParams> CChainParams::TestNet()
{
    return std::make_unique<const CHopiumParams>(ChainType::TESTNET);
}

std::unique_ptr<const CChainParams> CChainParams::TestNet4()
{
    throw std::runtime_error("Bitcoin testnet4 is not an Asveru network");
}

std::unique_ptr<const CChainParams> CChainParams::SigNet(const SigNetOptions&)
{
    throw std::runtime_error("Signet is not an Asveru network");
}

std::unique_ptr<const CChainParams> CChainParams::RegTest(const RegTestOptions&)
{
    return std::make_unique<const CHopiumParams>(ChainType::REGTEST);
}

std::vector<int> CChainParams::GetAvailableSnapshotHeights() const
{
    std::vector<int> heights;
    heights.reserve(m_assumeutxo_data.size());

    for (const auto& entry : m_assumeutxo_data) {
        heights.push_back(entry.height);
    }

    return heights;
}

std::optional<ChainType> GetNetworkForMagic(const MessageStartChars& message)
{
    const auto mainnet = CChainParams::Main()->MessageStart();
    if (std::ranges::equal(message, mainnet)) return ChainType::MAIN;
    const auto testnet = CChainParams::TestNet()->MessageStart();
    if (std::ranges::equal(message, testnet)) return ChainType::TESTNET;
    const auto regtest = CChainParams::RegTest({})->MessageStart();
    if (std::ranges::equal(message, regtest)) return ChainType::REGTEST;
    return std::nullopt;
}
