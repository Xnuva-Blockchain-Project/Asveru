// SPDX-License-Identifier: MIT
#include <consensus/tx_structure.h>
#include <array>
#include <cassert>
#include <limits>
#include <utility>

using xnuva::amount::AtomicAmount;
using xnuva::tx::OutputResult;
using xnuva::tx::CheckOutputAmounts;
using xnuva::tx::UniqueInputs;
struct Output { AtomicAmount amount; };
struct Input { std::pair<int,int> outpoint; int sequence; };
int main()
{
    const auto value = [](const Output& o) { return o.amount; };
    const auto check = [&](auto outputs, AtomicAmount cap) {
        return CheckOutputAmounts(outputs, value, cap);
    };
    assert(check(std::array<Output,2>{{{40},{60}}},100) == OutputResult::valid);
    assert(check(std::array<Output,2>{{{40},{61}}},100) == OutputResult::total_limit);
    assert(check(std::array<Output,2>{{{40},{61}}},200) == OutputResult::valid);
    assert(check(std::array<Output,2>{{{-1},{101}}},100) == OutputResult::negative);
    assert(check(std::array<Output,2>{{{101},{-1}}},100) == OutputResult::individual_limit);
    assert(check(std::array<Output,3>{{{70},{40},{-1}}},100) == OutputResult::total_limit);
    assert(check(std::array<Output,2>{{{100},{0}}},100) == OutputResult::valid);
    constexpr auto hi = std::numeric_limits<AtomicAmount>::max();
    assert(check(std::array<Output,2>{{{hi},{1}}},hi) == OutputResult::total_limit);
    assert(check(std::array<Output,2>{{{hi-1},{1}}},hi) == OutputResult::valid);
    const auto key = [](const Input& in) -> const auto& { return in.outpoint; };
    const std::array<Input,3> unique{{{{1,0},1},{{1,1},1},{{2,0},1}}};
    const std::array<Input,3> duplicate{{{{1,0},1},{{1,1},1},{{1,0},2}}};
    assert(UniqueInputs(unique,key));
    assert(!UniqueInputs(duplicate,key));
    assert(UniqueInputs(std::array<Input,0>{},key));
}
