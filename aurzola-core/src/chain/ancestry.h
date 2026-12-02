// Copyright (c) 2009-2010 Satoshi Nakamoto
// Copyright (c) 2009-present The Bitcoin Core developers
// Copyright (c) 2026 The XNUVA Blockchain Project
// Distributed under the MIT software license, see COPYING.
#ifndef XNUVA_CHAIN_ANCESTRY_H
#define XNUVA_CHAIN_ANCESTRY_H
#include <cassert>

namespace xnuva::chain {
// Caller owns a valid, immutable index graph for the duration of traversal.
// Parent and skip pointers must refer to the correct heights on its ancestry.
// This is navigation, not authentication or fork-choice policy.
/** Turn the lowest '1' bit in the binary representation of a number into a '0'. */
inline constexpr int InvertLowestOne(int n) { return n & (n - 1); }

/** Compute what height to jump back to with the CBlockIndex::pskip pointer. */
inline constexpr int GetSkipHeight(int height) {
    if (height < 2)
        return 0;

    // Determine which height to jump back to. Any number strictly lower than height is acceptable,
    // but the following expression seems to perform well in simulations (max 110 steps to go back
    // up to 2**18 blocks).
    return (height & 1) ? InvertLowestOne(InvertLowestOne(height - 1)) + 1 : InvertLowestOne(height);
}

template <typename Index>
const Index* GetAncestor(const Index* tip, int height)
{
    if (height > tip->nHeight || height < 0) {
        return nullptr;
    }

    const Index* pindexWalk = tip;
    int heightWalk = tip->nHeight;
    while (heightWalk > height) {
        int heightSkip = GetSkipHeight(heightWalk);
        int heightSkipPrev = GetSkipHeight(heightWalk - 1);
        if (pindexWalk->pskip != nullptr &&
            (heightSkip == height ||
             (heightSkip > height && !(heightSkipPrev < heightSkip - 2 &&
                                       heightSkipPrev >= height)))) {
            // Only follow pskip if pprev->pskip isn't better than pskip->pprev.
            pindexWalk = pindexWalk->pskip;
            heightWalk = heightSkip;
        } else {
            assert(pindexWalk->pprev);
            pindexWalk = pindexWalk->pprev;
            heightWalk--;
        }
    }
    return pindexWalk;
}

} // namespace xnuva::chain
#endif
