// SPDX-License-Identifier: MIT
#include <consensus/pow/transition.h>
#include <limits>

using xnuva::consensus_pow::PoWAlgorithm;
using xnuva::consensus_pow::SelectPoWAlgorithm;
using xnuva::consensus_pow::RandomXSeedHeight;

static_assert(!SelectPoWAlgorithm(-1, -1, 0));
static_assert(SelectPoWAlgorithm(100, -1, 0) == PoWAlgorithm::Scrypt);
static_assert(!SelectPoWAlgorithm(0, 0, 16));
static_assert(!SelectPoWAlgorithm(0, 2, 0));
static_assert(!SelectPoWAlgorithm(0, -2, 16));
static_assert(!RandomXSeedHeight(9, 10, 4));

// Two neutral consumers with unrelated transition parameters.
static_assert(SelectPoWAlgorithm(9, 10, 4) == PoWAlgorithm::Scrypt);
static_assert(SelectPoWAlgorithm(10, 10, 4) == PoWAlgorithm::RandomX);
static_assert(RandomXSeedHeight(10, 10, 4) == 9);
static_assert(RandomXSeedHeight(13, 10, 4) == 9);
static_assert(RandomXSeedHeight(14, 10, 4) == 13);
static_assert(SelectPoWAlgorithm(31, 32, 7) == PoWAlgorithm::Scrypt);
static_assert(RandomXSeedHeight(32, 32, 7) == 31);
static_assert(RandomXSeedHeight(38, 32, 7) == 31);
static_assert(RandomXSeedHeight(39, 32, 7) == 38);
static_assert(RandomXSeedHeight(std::numeric_limits<int>::max(),
                               std::numeric_limits<int>::max(), 1)
              == std::numeric_limits<int>::max() - 1LL);
int main() { return 0; }
