#include <aurzola/monetary_policy.h>
#include <cassert>
#include <cstdint>
#include <iostream>

int main()
{
    using namespace aurzola::monetary;

    std::int64_t base_total = 0;
    std::int64_t adjusted_total = 0;
    std::int64_t deductions = 0;
    std::int64_t advances = 0;

    int activation_count = 0;

    for (int h = 0; h <= FIRST_ZERO_SUBSIDY_HEIGHT; ++h) {

        const auto base =
            BaseSubsidy(h, HALVING_INTERVAL);

        const auto adjusted =
            BlockSubsidy(h, HALVING_INTERVAL, RECOVERY_HEIGHT);

        const auto deduction =
            RecoveryDeduction(h, RECOVERY_HEIGHT, HALVING_INTERVAL);

        const auto advance =
            RecoveryAdvance(h, RECOVERY_HEIGHT);

        assert(base >= 0);
        assert(adjusted >= 0);
        assert(adjusted + deduction == base);

        assert(BlockSubsidy(h, HALVING_INTERVAL, -1) == base);
        assert(RecoveryAdvance(h, -1) == 0);

        base_total += base;
        adjusted_total += adjusted + advance;
        deductions += deduction;
        advances += advance;

        if (advance != 0)
            ++activation_count;

        assert(adjusted_total <= MAX_LIFETIME_ISSUANCE);
    }

    assert(activation_count == 1);
    assert(deductions == RECOVERY_TOTAL);
    assert(advances == RECOVERY_TOTAL);
    assert(base_total == adjusted_total);
    assert(base_total == ScheduledLifetimeSubsidy());

    assert(BlockSubsidy(17999, 210000, 18000)
           == 1000000000LL);

    assert(BlockSubsidy(18000, 210000, 18000)
           == 974317708LL);

    assert(BlockSubsidy(145999, 210000, 18000)
           == 974317708LL);

    assert(BlockSubsidy(146000, 210000, 18000)
           == 974317709LL);

    assert(BlockSubsidy(209999, 210000, 18000)
           == 974317709LL);

    assert(BlockSubsidy(210000, 210000, 18000)
           == 500000000LL);

    assert(BaseSubsidy(6299999, 210000) == 1);
    assert(BaseSubsidy(6300000, 210000) == 0);
    assert(BaseSubsidy(6300001, 210000) == 0);

    std::cout << "Heights examined: "
              << FIRST_ZERO_SUBSIDY_HEIGHT + 1 << '\n';

    std::cout << "Original scheduled issuance: "
              << base_total << '\n';

    std::cout << "Recovery-adjusted issuance: "
              << adjusted_total << '\n';

    std::cout << "Recovery deductions: "
              << deductions << '\n';

    std::cout << "Recovery advances: "
              << advances << '\n';

    std::cout << "Recovery activation count: "
              << activation_count << '\n';

    std::cout << "PASS: Exhaustive monetary module test\n";
}
