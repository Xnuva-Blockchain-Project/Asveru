// SPDX-License-Identifier: MIT
#include <consensus/merkle_reduction.h>
#include <cassert>
#include <cstdint>
#include <vector>

using Hash = std::uint64_t;
// Noncryptographic fixture only; actual hashing remains in the consumer.
constexpr Hash Pair(Hash left, Hash right) { return left * 101 + right * 17 + 1; }
int main()
{
    using xnuva::merkle::ReduceRoot;
    const auto reduce = [](std::vector<Hash>& level) {
        assert(!level.empty() && level.size()%2==0);
        for (std::size_t i=0; i<level.size()/2; ++i)
            level[i] = Pair(level[2*i], level[2*i+1]);
    };
    bool mutation = true;
    assert(ReduceRoot(std::vector<Hash>{}, &mutation, reduce)==0 && !mutation);
    assert(ReduceRoot(std::vector<Hash>{1}, &mutation, reduce)==1 && !mutation);
    assert(ReduceRoot(std::vector<Hash>{1,2}, &mutation, reduce)==Pair(1,2) && !mutation);
    const auto odd = ReduceRoot(std::vector<Hash>{1,2,3}, &mutation, reduce);
    assert(odd==Pair(Pair(1,2),Pair(3,3)) && !mutation);
    assert(ReduceRoot(std::vector<Hash>{1,2,3,3}, &mutation, reduce)==odd && mutation);
    const auto six = ReduceRoot(std::vector<Hash>{1,2,3,4,5,6}, &mutation, reduce);
    assert(!mutation);
    assert(ReduceRoot(std::vector<Hash>{1,2,3,4,5,6,5,6}, &mutation, reduce)==six && mutation);
    assert(ReduceRoot(std::vector<Hash>{1,1,2,3}, &mutation, reduce)==Pair(Pair(1,1),Pair(2,3)) && mutation);
    assert(ReduceRoot(std::vector<Hash>{2,1,3}, nullptr, reduce)!=odd);
    assert(ReduceRoot(std::vector<Hash>{1,2,3}, nullptr, reduce)==odd);
}
