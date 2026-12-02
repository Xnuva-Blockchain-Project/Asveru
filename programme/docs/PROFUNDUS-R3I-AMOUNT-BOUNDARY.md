# R3I — generic atomic amount arithmetic

Extract signed 64-bit amount type and exact MoneyRange predicate with a
caller-supplied inclusive limit. Preserve COIN, MAX_MONEY, signed type
and public MoneyRange signature. No changes to aurzola/monetary_policy.h,
subsidy, issuance, recovery, maturity or fee calculations. The existing
range check is not proof of lifetime issuance compliance.

Add overflow-safe nonnegative checked addition/subtraction as opt-in
utilities for future consumers. They are not wired into transaction
validation in this batch: changing a consensus validation path requires
separate review of historical behavior and error semantics. Input sums
in CheckTxInputs currently add before range checking; flag for that review,
not a proven exploitable live-network vulnerability.

Compile-time contracts exercise two limits, signed extremes, invalid
operands, underflow and overflow. Add standalone contract and native
amount_tests to future integrated qualification. No new tests executed at
commit time. No activation or Phoenix changes. No production gate closed.
