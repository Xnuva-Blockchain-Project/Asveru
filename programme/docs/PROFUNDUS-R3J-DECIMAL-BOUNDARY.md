# R3J — amount formatting and denomination boundary

Parameterise decimal precision, minimum displayed fractional digits,
amount limit and historical whole-digit guard. The Aurzola adapter retains
8 decimals, 2 minimum display decimals, 10 whole digits, bare-point
acceptance, outer whitespace trimming and embedded-NUL rejection.
No JSON amount parsing, Qt settings, fee-rate string formatting or
transaction policy changes. Signed-minimum formatting uses unsigned
magnitude; parsing guards multiplication and addition before evaluation.
New fixture includes signed extremes, invalid input and a second precision.

Fee arithmetic review: FeeFrac already separates fee/size fractions and
explicit signed floor/ceiling calculations. CFeeRate retains special
negative-fee behavior, unit labels, serialization and fee policy.
Do not duplicate or change this arithmetic until its native/fallback
contracts and caller range assumptions are reviewed. Fee extraction deferred.

Repair malformed staged CI test selector from earlier replacement;
add decimal contract and native util_tests to the affected qualification.
New tests not executed at commit time. Keep standalone package in existing
atomic amount module branch. No monetary policy or activation changes.
