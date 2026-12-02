// SPDX-License-Identifier: MIT
#include <consensus/amount_arithmetic.h>
#include <limits>

using namespace xnuva::amount;
constexpr AtomicAmount max = std::numeric_limits<AtomicAmount>::max();
constexpr AtomicAmount min = std::numeric_limits<AtomicAmount>::min();

static_assert(!InRange(-1, 100));
static_assert(!InRange(0, -1));
static_assert(InRange(0, 0));
static_assert(InRange(100, 100));
static_assert(!InRange(101, 100));
static_assert(!InRange(min, max));
static_assert(InRange(max, max));
static_assert(CheckedAdd(40, 60, 100) == 100);
static_assert(!CheckedAdd(40, 61, 100));
static_assert(CheckedAdd(40, 61, 200) == 101);
static_assert(!CheckedAdd(-1, 1, 100));
static_assert(!CheckedAdd(max, 1, max));
static_assert(CheckedAdd(max-1, 1, max) == max);
static_assert(!CheckedAdd(0, min, max));
static_assert(CheckedSubtract(100, 100, 100) == 0);
static_assert(CheckedSubtract(max, 1, max) == max-1);
static_assert(!CheckedSubtract(1, 2, 100));
static_assert(!CheckedSubtract(101, 1, 100));
static_assert(!CheckedSubtract(0, min, max));
static_assert(!CheckedSubtract(0, 0, -1));
int main() {}
