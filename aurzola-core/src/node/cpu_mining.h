// SPDX-License-Identifier: MIT
#ifndef AURZOLA_NODE_CPU_MINING_H
#define AURZOLA_NODE_CPU_MINING_H
#include <cstdint>
#include <memory>
#include <string>
class CScript;
namespace node {
struct NodeContext;
struct CpuMiningStatus {
    std::string state;
    std::string algorithm;
    std::uint64_t hashes{};
    std::uint64_t accepted{};
    double hashes_per_second{};
    bool stopping{};
    bool finished{};
};
// Local in-process regtest candidate. The owner must destroy it before
// node shutdown tears down chainstate. No wallet or RPC credentials retained.
class CpuMiningSession final {
public:
    CpuMiningSession(NodeContext& node, const CScript& reward, unsigned threads);
    ~CpuMiningSession();
    CpuMiningSession(const CpuMiningSession&) = delete;
    CpuMiningSession& operator=(const CpuMiningSession&) = delete;
    void requestStop();
    CpuMiningStatus status() const;
private:
    struct Impl;
    std::unique_ptr<Impl> m_impl;
};
}
#endif
