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

## Continuation checkpoint — F2C/F2E (2 December 2026)

F2C extends the existing vector harness at 69a8db9487d7077eb3caf7817a4793df2753ea6c
with full-length alternate-key probes and test-only import fault injection.
Execution evidence is not yet verified. Import ambiguity remains open.

F2E reuses the native adapter and CCheckQueue. Source review established
that the legacy queue stops after its first error, and ConnectBlock maps
script failures to consensus-invalid. Do not route candidate operational
faults through that path. The isolated candidate disposition reducer
preserves local deferral over candidate rejection, irrespective of order.
The existing native fixture tests missing-provider handling; the queue
contract tests 49 ordered pairs with zero and three worker threads,
using only synthetic outcomes and independent result slots. The native
Error state is demonstrated without modifying its live callers.
No candidate disposition proves whole-transaction or block validity.

The existing core workflow now has an R5-specific job limited to the
affected native adapter suite. The full integrated workflow on the
consolidated branch remains unchanged. Compilation and execution are
unverified at this checkpoint. The next unfinished task is actual bounded
cryptographic work dispatch with immutable authenticated prevouts and
per-worker provider ownership, followed by native state/cache/peer error
propagation and activation qualification. No mainnet, Phoenix, witness
version, wallet or monetary changes. Do not merge or activate on this
evidence alone.
