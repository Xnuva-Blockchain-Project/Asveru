# F2B–F2D — independent vector and work accounting qualification

Added a standalone workflow compiling the actual candidate provider and
protected transaction arithmetic. No full node build or Phoenix changes.
Pinned external NIST ACVP-Server c719d09ba78c58c8a2083f0967c23fafb2e088bc
sigVer group 3 case 40 (negative, empty context) and C2SP Wycheproof
c0cfeee0654850a5f407628a00381e6e685227cd cases 1 and 2 (positive,
empty/default context). Fetch public vectors at immutable commits; record
derived fixture SHA256 in CI. No private keys or production data used.
This is a limited independent verification sample, not FIPS certification,
full ACVP coverage or cross-provider qualification.

The contract checks rejection/acceptance, mutation and subsequent valid
verification, malformed key length, exact budget, one-over, overflow,
zero protected inputs and accumulated work. No numeric consensus costs
selected. Benchmark and calibrate CPU, memory and parallelism independently.

F2C remains OPEN: ambiguous provider import failures must not be changed
to consensus-invalid by assumption. Actual fault injection, peer-controlled
input classification and synchronous/queued native error propagation
remain necessary. F2D arithmetic fixtures are not block-wide enforcement.
No production output version, native enforcement, activation or release.
