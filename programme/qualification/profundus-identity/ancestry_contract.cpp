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
}
