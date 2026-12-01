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

static CBlock CreateEuropaGenesisBlock()
{
    const char* pszTimestamp =
        "Europa Time For Zeus 23032023 1645";
    const CScript genesisOutputScript =
        CScript() << ParseHex("04c59ce68603af394b4c4d8155c17eaad7de6d987b2c4e3c0490c255b32f9be060f94d7f66416275fc6cd30f2dc4b087c42113a30f094486a5d46d1484432e810e")
                  << OP_CHECKSIG;

    CMutableTransaction txNew;
    txNew.version = 1;
    txNew.vin.resize(1);
    txNew.vout.resize(1);
    txNew.vin[0].scriptSig =
        CScript() << 486604799 << CScriptNum(4)
                  << std::vector<unsigned char>(
                         reinterpret_cast<const unsigned char*>(pszTimestamp),
                         reinterpret_cast<const unsigned char*>(pszTimestamp) + std::strlen(pszTimestamp));
    txNew.vout[0].nValue = 10 * COIN;
    txNew.vout[0].scriptPubKey = genesisOutputScript;

    CBlock genesis;
    genesis.nVersion = 1;
    genesis.nTime = 1679590894;
    genesis.nBits = 0x1e0ffff0;
    genesis.nNonce = 831965;
    genesis.vtx.push_back(MakeTransactionRef(std::move(txNew)));
    genesis.hashPrevBlock.SetNull();
    genesis.hashMerkleRoot = BlockMerkleRoot(genesis);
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

class CMainParams final : public CChainParams
{
public:
    CMainParams()
    {
        m_chain_type = ChainType::MAIN;
        consensus.signet_blocks = false;
        consensus.signet_challenge.clear();

        consensus.nSubsidyHalvingInterval = 210000;
        // Preserve the original Europa recovery consensus.
        consensus.nRecoveryActivationHeight = 18000;

        // Preserve Europa's historical activation heights.
        // Full script-rule compatibility requires historical replay.
        consensus.BIP34Height = 0;
        consensus.BIP34Hash = uint256{}; // intentionally unknown; keeps BIP30 checks enabled
        consensus.BIP65Height = 0;
        consensus.BIP66Height = 0;
        consensus.CSVHeight = 0;
        consensus.SegwitHeight = 0;
        consensus.MinBIP9WarningHeight = std::numeric_limits<int>::max();

        DisableAllVersionBits(consensus);

        consensus.powLimit =
            uint256{"00000fffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"};
        // TR2-N: automatic forward activation in the DEVELOPMENT candidate.
        // Recovery at 18000 remains Scrypt. Epoch 2048 is a candidate
        // parameter, not release-qualified. Do not deploy before GSH approval.
        consensus.randomx_activation_height = 19000;
        consensus.randomx_seed_epoch_length = 2048;
        consensus.nPowTargetTimespan = 10 * 60;
        consensus.nPowTargetSpacing = 5 * 60;
        consensus.fPowAllowMinDifficultyBlocks = false;
        consensus.enforce_BIP94 = false;
        consensus.fPowNoRetargeting = false;

        // No assumevalid shortcut until the Revival history has been revalidated.
        consensus.nMinimumChainWork = uint256{};
        consensus.defaultAssumeValid = uint256{};

        pchMessageStart = {0x44, 0x5c, 0xfb, 0x14};
        nDefaultPort = 11342;
        nPruneAfterHeight = 100000;
        m_assumed_blockchain_size = 1;
        m_assumed_chain_state_size = 1;

        genesis = CreateEuropaGenesisBlock();
        consensus.hashGenesisBlock = genesis.GetHash();
        assert(consensus.hashGenesisBlock ==
               uint256{"3371d05fac15f3aa5ceb494538e736ea3b9fcb5c78613ef57c0abe3205ac44a3"});
        assert(genesis.hashMerkleRoot ==
               uint256{"088e3e73609b492d5848cce9d2bc2eab6714fc7fd5c5580a4c40dd142cedb603"});

        // Restore the published historical Europa bootstrap endpoint in BIP155
        // network-id / CompactSize address length / address / big-endian port format.
        // Seeds are discovery hints only, never consensus or privileged peers.
        // DNS seed names require separate deployment and qualification.
        vSeeds.clear();
        vFixedSeeds = {
            0x01, 0x04, 0x51, 0x82, 0xd0, 0x97, 0x2c, 0x4e, // Historical T620
            0x01, 0x04, 0x54, 0xf7, 0xa4, 0x3e, 0x2c, 0x4e, // Contabo VPS 1; external qualification pending
        };

        base58Prefixes[PUBKEY_ADDRESS] = {34};
        base58Prefixes[SCRIPT_ADDRESS] = {5};
        base58Prefixes[SCRIPT_ADDRESS2] = {33};
        base58Prefixes[SECRET_KEY] = {161};

        // Revival predates HD extended-key and Bech32 formats. These extended
        // key prefixes are temporary modern-wallet plumbing, not historical
        // TAO consensus identity, and are release-gated pending wallet review.
        base58Prefixes[EXT_PUBLIC_KEY] = {0x04, 0x88, 0xB2, 0x1E};
        base58Prefixes[EXT_SECRET_KEY] = {0x04, 0x88, 0xAD, 0xE4};
        bech32_hrp = "era";

        fDefaultConsistencyChecks = false;
        m_is_mockable_chain = false;
        m_assumeutxo_data.clear();
        chainTxData = {1679590894, 1, 0.0};

        // Non-consensus header-sync memory tuning; calibrate during testing.
        m_headers_sync_params = {.commitment_period = 673, .redownload_buffer_size = 14460};
    }
};


class CRegTestParams final : public CChainParams
{
public:
    CRegTestParams()
    {
        m_chain_type = ChainType::REGTEST;

        consensus.signet_blocks = false;
        consensus.signet_challenge.clear();
        consensus.nSubsidyHalvingInterval = 150;

        consensus.BIP34Height = std::numeric_limits<int>::max();
        consensus.BIP34Hash.SetNull();
        consensus.BIP65Height = std::numeric_limits<int>::max();
        consensus.BIP66Height = std::numeric_limits<int>::max();
        consensus.CSVHeight = std::numeric_limits<int>::max();
        consensus.SegwitHeight = 0;
        consensus.MinBIP9WarningHeight = std::numeric_limits<int>::max();
        DisableAllVersionBits(consensus);

        consensus.powLimit =
            uint256{"7fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"};
        consensus.nPowTargetTimespan = 600;
        consensus.nPowTargetSpacing = 300;
        consensus.fPowAllowMinDifficultyBlocks = true;
        consensus.fPowNoRetargeting = true;
        consensus.enforce_BIP94 = false;

        // Regtest ONLY: one historical Scrypt block followed by RandomX.
        consensus.randomx_activation_height = 2;
        consensus.randomx_seed_epoch_length = 16;

        consensus.nMinimumChainWork.SetNull();
        consensus.defaultAssumeValid.SetNull();

        // Isolated Aurzola development network.
        pchMessageStart = {0x61, 0x75, 0x7a, 0x52};
        nDefaultPort = 32337;
        nPruneAfterHeight = 1000;
        m_assumed_blockchain_size = 1;
        m_assumed_chain_state_size = 1;

        genesis = CreateEuropaGenesisBlock();

        // Regtest-specific header. Preserve the genesis transaction
        // construction but never reuse the mainnet genesis hash.
        genesis.nTime = 1679592022;
        genesis.nBits = 0x207fffff;
        genesis.nNonce = 1;

        // Deterministically find a valid Scrypt regtest genesis nonce.
        if (!CheckProofOfWork(
                genesis.GetPoWHash(),
                genesis.nBits, consensus)) {
            throw std::runtime_error(
                "Aurzola regtest genesis proof of work invalid");
        }

        consensus.hashGenesisBlock = genesis.GetHash();

        // Pinned TaoX RandomX regtest genesis, independently observed
        // through the running node's getblockchaininfo and getblockhash RPCs.
        constexpr uint256 expected_regtest_genesis{
            "ea1e2b682394b7d10fc4efcf1dc01d78abd886bd93f6809db52119e4c5af6000"
        };

        if (consensus.hashGenesisBlock != expected_regtest_genesis)
            throw std::runtime_error(
                "Aurzola regtest genesis identity mismatch");

        if (consensus.hashGenesisBlock ==
            CChainParams::Main()->GetConsensus().hashGenesisBlock)
            throw std::runtime_error(
                "Aurzola regtest genesis matches mainnet");

        vSeeds.clear();
        vFixedSeeds.clear();

        base58Prefixes[PUBKEY_ADDRESS] = {111};
        base58Prefixes[SCRIPT_ADDRESS] = {196};
        base58Prefixes[SCRIPT_ADDRESS2] = {33};
        base58Prefixes[SECRET_KEY] = {239};
        base58Prefixes[EXT_PUBLIC_KEY] = {0x04, 0x35, 0x87, 0xCF};
        base58Prefixes[EXT_SECRET_KEY] = {0x04, 0x35, 0x83, 0x94};
        bech32_hrp = "rera";

        fDefaultConsistencyChecks = true;
        m_is_mockable_chain = true;
        m_assumeutxo_data.clear();
        chainTxData = {1679592022, 1, 0.0};
        m_headers_sync_params = {
            .commitment_period = 673,
            .redownload_buffer_size = 14460
        };
    }
};

} // namespace

std::unique_ptr<const CChainParams> CChainParams::Main()
{
    return std::make_unique<const CMainParams>();
}

std::unique_ptr<const CChainParams> CChainParams::TestNet()
{
    throw std::runtime_error(
        "TAO Revival testnet is unresolved: authoritative source contains a blank genesis placeholder");
}

std::unique_ptr<const CChainParams> CChainParams::TestNet4()
{
    throw std::runtime_error("Bitcoin testnet4 is not a TAO Revival network");
}

std::unique_ptr<const CChainParams> CChainParams::SigNet(const SigNetOptions&)
{
    throw std::runtime_error("Signet is not a TAO Revival network");
}

std::unique_ptr<const CChainParams> CChainParams::RegTest(const RegTestOptions&)
{
    return std::make_unique<const CRegTestParams>();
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
    const auto regtest = CChainParams::RegTest({})->MessageStart();
    if (std::ranges::equal(message, regtest)) return ChainType::REGTEST;
    return std::nullopt;
}
