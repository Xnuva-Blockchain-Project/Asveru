// SPDX-License-Identifier: MIT
#include <consensus/pow/seed_tracker.h>
#include <array>
#include <cassert>

using namespace xnuva::consensus_pow;
struct Header { int previous; int id; };
struct Rules {
    struct Params { int activation; int epoch; };
    static int Previous(const Header& h) noexcept { return h.previous; }
    static int HashOf(const Header& h) noexcept { return h.id; }
    static auto Select(int height, const Params& p) noexcept
    { return SelectPoWAlgorithm(height, p.activation, p.epoch); }
    static auto SeedHeight(int height, const Params& p) noexcept
    { return RandomXSeedHeight(height, p.activation, p.epoch); }
};
using Tracker = BasicSeedTracker<int, Header, Rules>;

void fixture(int activation, int epoch)
{
    const Rules::Params rules{activation, epoch};
    Tracker tracker;
    // An anchor at the activation boundary must retain its authenticated
    // epoch seed after the first header advances the verified tip.
    assert(tracker.SetVerifiedAnchorAndAncestorSeed(
        activation - 1, 100, activation - 1, 100, rules));
    const auto context = tracker.GetNextHeaderContext({100, 101}, rules);
    assert(context && context->algorithm == PoWAlgorithm::RandomX && context->seed == 100);
    const std::array<Header, 2> bad{{{100,101},{999,102}}};
    const auto accept = [](const Header&, const Tracker::NextHeaderContext&) { return true; };
    assert(!tracker.ValidateAndRecordBatch(bad, rules, accept));
    assert(tracker.VerifiedHeight() == activation - 1);
    const std::array<Header, 2> good{{{100,101},{101,102}}};
    assert(!tracker.ValidateAndRecordBatch(good, rules,
        [](const Header& h, const auto&) { return h.id != 102; }));
    assert(tracker.VerifiedHeight() == activation - 1);
    assert(tracker.ValidateAndRecordBatch(good, rules, accept));
    assert(tracker.VerifiedHeight() == activation + 1);
    for (int h = activation + 2; h < activation + epoch; ++h) {
        const int prev = 100 + (h - activation);
        const std::array<Header,1> next{{{prev,prev+1}}};
        assert(tracker.ValidateAndRecordBatch(next, rules, accept));
    }
    const auto rollover = tracker.GetNextHeaderContext({100+epoch, 101+epoch}, rules);
    assert(rollover && rollover->seed == 100+epoch);
    Tracker restored;
    assert(restored.SetVerifiedAnchorAndAncestorSeed(activation+epoch-1,
        100+epoch, activation+epoch-1, 100+epoch, rules));
    assert(restored.GetNextHeaderContext({100+epoch,101+epoch},rules)->seed == rollover->seed);
    assert(!restored.SetVerifiedAnchorAndAncestorSeed(activation+epoch-1,
        100+epoch, activation-1, 100, rules));
    assert(restored.VerifiedHeight() == -1);
}
int main()
{
    fixture(10,4);
    fixture(32,7);
}
