// SPDX-License-Identifier: MIT
#include <consensus/pow/target_work.h>
#include <boost/multiprecision/cpp_int.hpp>
#include <cassert>
#include <cstdint>
#include <array>

using boost::multiprecision::cpp_int;
using boost::multiprecision::uint256_t;

// Test-only independently implemented compact decoder. Not a production
// replacement for the consuming currency's native target type.
struct Target {
    uint256_t value{};
    Target() = default;
    Target(std::uint64_t n) : value(n) {}
    explicit Target(uint256_t n) : value(n) {}
    void SetCompact(std::uint32_t bits, bool* negative, bool* overflow)
    {
        const unsigned size = bits >> 24;
        const unsigned mantissa = bits & 0x7fffffU;
        cpp_int decoded = mantissa;
        if (size <= 3) decoded >>= 8 * (3-size);
        else decoded <<= 8 * (size-3);
        *negative = decoded != 0 && (bits & 0x800000U);
        *overflow = decoded >= (cpp_int{1} << 256);
        value = static_cast<uint256_t>(decoded);
    }
    friend bool operator==(const Target&, const Target&) = default;
    friend bool operator>(const Target& a, const Target& b) { return a.value > b.value; }
    friend Target operator~(const Target& a) { return Target(uint256_t(~a.value)); }
    friend Target operator+(const Target& a, const Target& b) { return Target(uint256_t(a.value+b.value)); }
    friend Target operator/(const Target& a, const Target& b) { return Target(uint256_t(a.value/b.value)); }
};
int main()
{
    using namespace xnuva::consensus_pow;
    const auto one = DecodePositiveTarget<Target>(0x01010000U);
    assert(one && one->value == 1);
    assert(DecodeLimitedTarget<Target>(0x01030000U,Target(3)));
    assert(!DecodeLimitedTarget<Target>(0x01030000U,Target(2)));
    assert(WorkForCompact<Target>(0x01030000U).value == (uint256_t{1} << 254));
    const std::array<std::uint32_t,7> invalid{0U,0x01000001U,0x01810000U,0x23010000U,0x22000100U,0x21010000U,0x1d80ffffU};
    for (auto bits : invalid) {
        assert(!DecodePositiveTarget<Target>(bits));
        assert(WorkForCompact<Target>(bits).value == 0);
    }
    const std::array<std::uint32_t,8> valid{0x01010000U,0x01030000U,0x02010000U,0x0300ffffU,0x1d00ffffU,0x207fffffU,0x2100ffffU,0x220000ffU};
    for (auto bits : valid) {
        const auto target = DecodePositiveTarget<Target>(bits);
        assert(target);
        const cpp_int exact = (cpp_int{1} << 256) / (cpp_int(target->value)+1);
        assert(cpp_int(WorkForCompact<Target>(bits).value) == exact);
    }
}
