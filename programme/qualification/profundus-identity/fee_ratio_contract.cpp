// SPDX-License-Identifier: MIT
#include <util/fee_ratio_arithmetic.h>
#include <array>
#include <cassert>
#include <limits>
using namespace xnuva::fee;
int main()
{
    assert(DivFallback(MulFallback(7,3),2,true) == 10);
    assert(DivFallback(MulFallback(7,3),2,false) == 11);
    assert(DivFallback(MulFallback(-7,3),2,true) == -11);
    assert(DivFallback(MulFallback(-7,3),2,false) == -10);
    assert(DivFallback(MulFallback(7,-3),2,true) == -11);
    assert(DivFallback(MulFallback(0,3),2,false) == 0);
    const auto hi = std::numeric_limits<int64_t>::max();
    const auto lo = std::numeric_limits<int64_t>::min();
    const auto size = std::numeric_limits<int32_t>::max();
    for (auto amount : std::array<int64_t,9>{lo,lo+1,-1234567890123LL,-7,0,7,1234567890123LL,hi-1,hi}) {
        assert(DivFallback(MulFallback(amount,size),size,true) == amount);
        assert(DivFallback(MulFallback(amount,size),size,false) == amount);
        for (int32_t n : {0,1,3,127,1024}) {
            for (int32_t d : {1024,2049,size}) {
                for (bool down : {false,true}) {
                    const auto f = DivFallback(MulFallback(amount,n),d,down);
                    assert(f == Div(Mul(amount,n),d,down));
                }
            }
        }
    }
    assert(MulFallback(-1,1) < MulFallback(0,1));
    assert(MulFallback(1,3) == MulFallback(3,1));
}
