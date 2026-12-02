// SPDX-License-Identifier: MIT
#include <consensus/tx_value.h>
#include <limits>
using namespace xnuva::tx;
using xnuva::amount::AtomicAmount;
constexpr bool accumulation()
{
    ValueAccumulator sum(100);
    if (!sum.Add(40) || !sum.Add(60) || sum.Total()!=100) return false;
    if (sum.Add(1) || sum.Add(-1) || sum.Total()!=100) return false;
    return sum.Add(0) && sum.Total()==100;
}
constexpr bool extremes()
{
    constexpr auto max = std::numeric_limits<AtomicAmount>::max();
    ValueAccumulator sum(max);
    return sum.Add(max-1) && sum.Add(1) && !sum.Add(1) &&
        !sum.Add(std::numeric_limits<AtomicAmount>::min()) && sum.Total()==max;
}
static_assert(accumulation());
static_assert(extremes());
static_assert(OrdinaryFee(100, 90, 100)==10);
static_assert(OrdinaryFee(100, 100, 100)==0);
static_assert(!OrdinaryFee(90, 100, 100));
static_assert(!OrdinaryFee(101, 0, 100));
static_assert(!OrdinaryFee(10, -1, 100));
static_assert(OrdinaryFee(101, 100, 200)==1);
int main() {}
