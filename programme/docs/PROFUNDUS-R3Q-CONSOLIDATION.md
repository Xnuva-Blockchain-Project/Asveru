# R3Q — consolidated R3K–R3P qualification

R3J baseline 2d8fb0c: integrated core run 46825476774 and GUI run
46825476794 completed successfully. Consolidate fee ratios, transaction
structure, locks, value conservation, Merkle reduction and paths.
Add independent 256-bit target arithmetic fixture using Boost headers
(test-only) and arbitrary-precision reference work. Native compact
decoding remains in each consumer.

Compile all small contracts and require exact native inventory and
non-skipped results: pow_tests, amount_tests, feefrac_tests,
transaction_tests, merkle_tests. Chain and util suites passed on R3J
and are not repeated in this batch. Keep existing five QS candidate
smoke tests to detect integration regressions, not to claim activation.
GUI workflow remains unchanged. New qualification is not yet complete.
No production gate closed; no repository creation, Phoenix or mainnet changes.
