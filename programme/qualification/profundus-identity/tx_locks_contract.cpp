// SPDX-License-Identifier: MIT
#include <consensus/tx_locks.h>
#include <array>
#include <cassert>
#include <cstdint>

using namespace xnuva::tx;
int main()
{
    constexpr std::uint32_t final = 0xffffffffU;
    constexpr std::uint32_t disable = 1U << 31, time_flag = 1U << 22;
    constexpr SequenceRules rules{disable,time_flag,0xffffU,9};
    const auto sequence = [](std::uint32_t v) { return v; };
    const std::array<std::uint32_t,2> nonfinal{0,final}, all_final{final,final};
    assert(IsFinal(0,0,0,500000000,final,nonfinal,sequence));
    assert(IsFinal(99,100,500000000,500000000,final,nonfinal,sequence));
    assert(!IsFinal(100,100,500000000,500000000,final,nonfinal,sequence));
    assert(IsFinal(100,100,500000000,500000000,final,all_final,sequence));
    assert(!IsFinal(500000000,100,500000000,500000000,final,nonfinal,sequence));
    assert(IsFinal(500000000,100,500000001,500000000,final,nonfinal,sequence));
    const std::array<std::uint32_t,3> mixed{5,time_flag|2,disable|9};
    std::vector<int> heights{100,200,300};
    int calls=0;
    const auto median = [&](int h) -> std::int64_t {
        ++calls; assert(h==199); return 10000;
    };
    const auto off = CalculateRelativeLocks(false,mixed,heights,rules,sequence,median);
    assert(off.first==-1 && off.second==-1 && calls==0 && heights[2]==300);
    const auto on = CalculateRelativeLocks(true,mixed,heights,rules,sequence,median);
    assert(on.first==104 && on.second==11023 && calls==1 && heights[2]==0);
    assert(!RelativeLocksSatisfied(104,11024,on));
    assert(!RelativeLocksSatisfied(105,11023,on));
    assert(RelativeLocksSatisfied(105,11024,on));
    const std::array<std::uint32_t,1> genesis{time_flag};
    heights={0};
    const auto zero = CalculateRelativeLocks(true,genesis,heights,rules,sequence,
        [](int h)->std::int64_t { assert(h==0); return 100; });
    assert(zero.first==-1 && zero.second==99);
    // A second consumer can supply its own threshold and relative-time scale.
    assert(!IsFinal(1000,5000,1000,1000,final,nonfinal,sequence));
    const SequenceRules other{disable,time_flag,0xffU,2};
    heights={4};
    const std::array<std::uint32_t,1> relative{time_flag|3};
    const auto custom = CalculateRelativeLocks(true,relative,heights,other,sequence,
        [](int h)->std::int64_t { assert(h==3); return 20; });
    assert(custom.second==31);
}
