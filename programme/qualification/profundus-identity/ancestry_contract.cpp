// SPDX-License-Identifier: MIT
#include <chain/ancestry.h>
#include <array>
#include <cassert>

struct Index {
    int nHeight{};
    const Index* pprev{};
    const Index* pskip{};
};
int main()
{
    using namespace xnuva::chain;
    static_assert(GetSkipHeight(0) == 0);
    static_assert(GetSkipHeight(1) == 0);
    static_assert(GetSkipHeight(8) == 0);
    for (int h = 2; h < 1024; ++h) {
        assert(GetSkipHeight(h) >= 0 && GetSkipHeight(h) < h);
    }
    std::array<Index, 256> main{};
    std::array<Index, 128> fork{};
    for (int h = 1; h < 256; ++h) {
        main[h] = {h, &main[h-1], &main[GetSkipHeight(h)]};
    }
    for (int i = 0; i < 128; ++i) {
        const int h = 128+i;
        const int skip = GetSkipHeight(h);
        fork[i] = {h, i ? &fork[i-1] : &main[127],
                   skip < 128 ? &main[skip] : &fork[skip-128]};
    }
    for (int h = 0; h < 256; ++h) {
        assert(GetAncestor(&main.back(), h) == &main[h]);
        assert(GetAncestor(&fork.back(), h) ==
               (h < 128 ? &main[h] : &fork[h-128]));
    }
    assert(GetAncestor(&main.back(), -1) == nullptr);
    assert(GetAncestor(&main.back(), 256) == nullptr);
    // Exercise parent-only traversal without a skip pointer.
    const Index child{256, &main.back(), nullptr};
    assert(GetAncestor(&child, 0) == &main.front());
    const auto check = [](bool ok) { assert(ok); };
    assert(LastCommonAncestor(&main.back(), &fork.back(), check) == &main[127]);
    assert(LastCommonAncestor(&fork.back(), &main[100], check) == &main[100]);
    assert(LastCommonAncestor(&fork[20], &fork[20], check) == &fork[20]);
    assert(LastCommonAncestor(&main[200], &fork[3], check) == &main[127]);
    // Give branches different IDs, retaining identical IDs on shared ancestry.
    const auto hash_of = [&](const Index& node) {
        return GetAncestor(&main.back(), node.nHeight) == &node
            ? node.nHeight : node.nHeight + 1000;
    };
    const auto locator = LocatorEntries<int>(&main.back(), hash_of);
    const std::vector<int> expected{255,254,253,252,251,250,249,248,247,246,245,244,242,238,230,214,182,118,0};
    assert(locator == expected);
    const auto fork_locator = LocatorEntries<int>(&fork.back(), hash_of);
    assert(fork_locator.size() == expected.size());
    for (std::size_t i = 0; i < expected.size(); ++i) {
        assert(fork_locator[i] == expected[i] + (expected[i] >= 128 ? 1000 : 0));
    }
    assert(LocatorEntries<int>(static_cast<const Index*>(nullptr), hash_of).empty());
    assert(LocatorEntries<int>(&main.front(), hash_of) == std::vector<int>{0});
}
