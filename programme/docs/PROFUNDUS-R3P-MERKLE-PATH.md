# R3P — historical inclusion paths

Extract the fixed-depth historical path computation with consumer-supplied
pair hashing. Preserve native transaction leaf selection and branch order.
Use a 64-bit working count and 33 slots so rounding up a theoretical
UINT32_MAX-leaf tree does not overflow the old 32-bit sweep. Explicitly
return an empty path for out-of-range positions, as for no matching leaf.
Native caller retains the existing size invariant.

New optional root reconstruction checks count, position, exact branch
depth and duplicate-last padding. It is not wired into consensus or wallet
acceptance. An authenticated root and leaf count are required, and branch
verification alone cannot establish mutation freedom or valid chain state.
Do not use the historical tree for new Quantum Shield commitment formats.

Standalone contract compares paths with an independent level-based
reference for all positions in sizes 1–129, using noncryptographic fixture
hashes. Native merkle_tests remain mandatory. Tests not executed at commit.
Keep the existing module branch, no new repository or live network changes.
