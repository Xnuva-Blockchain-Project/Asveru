// SPDX-License-Identifier: MIT
#include <wallet/asveru_staking.h>
#include <wallet/context.h>
#include <wallet/wallet.h>
#include <addresstype.h>
#include <chainparams.h>
#include <coins.h>
#include <common/args.h>
#include <interfaces/chain.h>
#include <key.h>
#include <node/miner.h>
#include <random.h>
#include <script/sign.h>
#include <script/solver.h>
#include <txmempool.h>
#include <util/chaintype.h>
#include <util/signalinterrupt.h>
#include <util/time.h>
#include <validation.h>

#include <algorithm>
#include <chrono>
#include <limits>
#include <map>
#include <stdexcept>
#include <stop_token>
#include <thread>
#include <vector>

namespace wallet {
namespace {
bool CanStakeWallet(const CWallet& wallet) EXCLUSIVE_LOCKS_REQUIRED(wallet.cs_wallet)
{
    return wallet.IsWalletFlagSet(WALLET_FLAG_DESCRIPTORS) &&
           !wallet.IsWalletFlagSet(WALLET_FLAG_DISABLE_PRIVATE_KEYS) &&
           !wallet.IsWalletFlagSet(WALLET_FLAG_EXTERNAL_SIGNER) &&
           !wallet.IsLocked();
}

std::optional<CKeyID> StakeKey(const CScript& script)
{
    CTxDestination destination;
    if (!ExtractDestination(script, destination)) return {};
    if (const auto* pub = std::get_if<PubKeyDestination>(&destination)) return pub->GetPubKey().GetID();
    if (const auto* pkh = std::get_if<PKHash>(&destination)) return ToKeyID(*pkh);
    return {};
}
}

std::optional<uint256> TryAsveruStake(CWallet& wallet, const COutPoint& prevout, uint32_t timestamp)
{
    auto* manager = wallet.HaveChain() ? wallet.chain().localChainstateManager() : nullptr;
    if (!manager || (manager->GetParams().GetChainType() != ChainType::REGTEST &&
                     manager->GetParams().GetChainType() != ChainType::MAIN))
        throw std::runtime_error("Asveru native staking requires a local mainnet or regtest node");
    if (manager->m_interrupt) return {};
    const bool has_peer = wallet.chain().hasLocalStakingPeer();
    std::optional<CBlock> block;
    {
        LOCK2(::cs_main, wallet.cs_wallet);
        if (!CanStakeWallet(wallet) || !wallet.IsMine(prevout) ||
            wallet.IsSpent(prevout) || wallet.IsLockedCoin(prevout))
            throw std::runtime_error("Stake output must be spendable, unlocked and owned by this descriptor wallet");
        const auto* tip = manager->ActiveTip();
        if (!tip || wallet.GetLastBlockHash() != tip->GetBlockHash())
            throw std::runtime_error("Wallet tip changed; retry after synchronization");
        auto& chainstate = manager->ActiveChainstate();
        if (auto* pool = chainstate.GetMempool(); pool && pool->isSpent(prevout))
            throw std::runtime_error("Stake output already spent by a mempool transaction");
        const auto& coin = chainstate.CoinsTip().AccessCoin(prevout);
        if (coin.IsSpent()) throw std::runtime_error("Stake output is not unspent on the active chain");
        const auto id = StakeKey(coin.out.scriptPubKey);
        if (!id) throw std::runtime_error("Only historical P2PK and P2PKH staking keys are supported");
        const auto key = wallet.GetKey(*id);
        if (!key) throw std::runtime_error("Stake signing key unavailable");
        block = node::CreateAsveruStakeBlock(chainstate, prevout, key->GetPubKey(), timestamp,
            [&](CMutableTransaction& tx, const Coin& verified_coin) {
                const std::map<COutPoint, Coin> coins{{prevout, verified_coin}};
                std::map<int, bilingual_str> errors;
                return wallet.SignTransaction(tx, coins, SIGHASH_ALL, errors);
            },
            [&](const uint256& hash, std::vector<unsigned char>& signature) {
                return key->Sign(hash, signature);
            }, has_peer);
    }
    if (!block || manager->m_interrupt) return {};
    const bool peer_now = wallet.chain().hasLocalStakingPeer();
    {
        LOCK(::cs_main);
        if (!manager->ActiveTip() || manager->ActiveTip()->GetBlockHash() != block->hashPrevBlock ||
            (manager->GetParams().GetChainType() == ChainType::MAIN && !peer_now)) return {};
    }
    const auto hash = block->GetHash();
    if (!manager->ProcessNewBlock(std::make_shared<const CBlock>(*block), true, true, nullptr))
        throw std::runtime_error("Native stake block submission rejected");
    {
        LOCK(::cs_main);
        const auto* accepted = manager->m_blockman.LookupBlockIndex(hash);
        if (!accepted || !manager->ActiveChain().Contains(accepted)) return {};
    }
    return hash;
}

namespace {
void StakingLoop(WalletContext& context, std::stop_token stop)
{
    using namespace std::chrono_literals;
    constexpr size_t MAX_ATTEMPTS_PER_SLOT = 16;
    const auto selected = context.args->GetArgs("-stakingwallet");
    if (selected.empty()) return;
    FastRandomContext rng;
    int64_t last_slot = -1;
    while (!stop.stop_requested()) {
        try {
            const auto now = TicksSinceEpoch<std::chrono::seconds>(NodeClock::now());
            auto* manager = context.chain->localChainstateManager();
            if (manager && !manager->m_interrupt && now > 0 &&
                now <= std::numeric_limits<uint32_t>::max()) {
                const auto mask = manager->GetConsensus().asveru_stake_timestamp_mask;
                const auto slot = now & ~static_cast<int64_t>(mask);
                if (slot > last_slot) {
                    last_slot = slot;
                    for (const auto& wallet : GetWallets(context)) {
                        if (stop.stop_requested() || manager->m_interrupt) break;
                        if (std::find(selected.begin(), selected.end(), wallet->GetName()) == selected.end()) continue;
                        if (!wallet->HaveChain()) continue;
                        const auto network = manager->GetParams().GetChainType();
                        if (network != ChainType::MAIN && network != ChainType::REGTEST) continue;
                        if (network == ChainType::MAIN && !wallet->chain().hasLocalStakingPeer()) continue;
                        std::vector<COutPoint> eligible;
                        {
                            LOCK2(::cs_main, wallet->cs_wallet);
                            const auto* tip = manager->ActiveTip();
                            if (!tip || wallet->GetLastBlockHash() != tip->GetBlockHash() ||
                                !CanStakeWallet(*wallet) ||
                                (network == ChainType::MAIN && manager->IsInitialBlockDownload())) continue;
                            const auto& params = manager->GetConsensus();
                            for (const auto& [outpoint, txo] : wallet->GetTXOs()) {
                                if (stop.stop_requested()) break;
                                const auto& wtx = txo.GetWalletTx();
                                const int depth = wallet->GetTxDepthInMainChain(wtx);
                                if (depth < params.asveru_stake_maturity ||
                                    ((wtx.IsCoinBase() || wtx.tx->IsCoinStake()) &&
                                     depth < params.asveru_reward_maturity) ||
                                    wallet->IsLockedCoin(outpoint) || wallet->IsSpent(outpoint) ||
                                    !StakeKey(txo.GetTxOut().scriptPubKey)) continue;
                                eligible.push_back(outpoint);
                            }
                        }
                        // Sample without replacement per slot, so large wallets do not
                        // monopolize chain validation or starve outputs in map order.
                        for (size_t i = 0; i < MAX_ATTEMPTS_PER_SLOT && !eligible.empty(); ++i) {
                            if (stop.stop_requested() || manager->m_interrupt) break;
                            const size_t index = rng.randrange(eligible.size());
                            const auto outpoint = eligible[index];
                            eligible[index] = eligible.back();
                            eligible.pop_back();
                            try {
                                if (TryAsveruStake(*wallet, outpoint, static_cast<uint32_t>(slot))) {
                                    LogInfo("Asveru automatic staking: accepted block");
                                    break;
                                }
                            } catch (const std::runtime_error&) {
                                // Wallet lock, tip change, immature/missing kernel origin,
                                // and unavailable native context are ordinary retries.
                                continue;
                            }
                        }
                    }
                }
            }
        } catch (const std::exception& error) {
            LogInfo("Asveru staking worker: %s", error.what());
        }
        std::this_thread::sleep_for(1s);
    }
}
}

void StartAsveruStaking(WalletContext& context)
{
    if (context.asveru_staking_worker.joinable() || !context.args || !context.chain ||
        context.args->GetArgs("-stakingwallet").empty()) return;
    context.asveru_staking_worker = std::jthread([&context](std::stop_token stop) { StakingLoop(context, stop); });
}

void StopAsveruStaking(WalletContext& context)
{
    if (!context.asveru_staking_worker.joinable()) return;
    context.asveru_staking_worker.request_stop();
    context.asveru_staking_worker.join();
}
} // namespace wallet
