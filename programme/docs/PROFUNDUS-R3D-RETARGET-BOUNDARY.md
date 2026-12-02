# R3D — legacy retarget arithmetic boundary

Extract the existing identical shift/multiply/divide/shift/clamp sequence
from CalculateNextWorkRequired and both permitted-transition bounds.
The native arithmetic type remains arith_uint256, and the operation order,
signed period arguments, bit-width comparison, clamp and compact encoding
remain unchanged. Remove the unused bnOld copy. Do not claim universal
retarget policy: Aurzola retains its ancestry selection, adjustment window,
clamp factors, no-retarget/minimum-difficulty behavior and network
parameters. No new difficulty rule or activation.

Add six exact native integer assertions covering no shift, odd-target
rounding, division, clamp and two independent parameter configurations.
Existing native pow_tests include historical and transition-boundary tests.
Add that suite and the R3C standalone seed-tracker contract to the next
integrated core workflow. These are affected tests, not a full regression
rerun. No new tests executed at commit time. Review actual results before
accepting consensus-equivalence claims. This is an internal module
boundary, not publication of an independently qualified dependency.

Staged separately while R3B core and GUI runs are active. No changes to
Phoenix, mainnet activation or monetary policy. No gate closed.
