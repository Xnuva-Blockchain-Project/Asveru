# R3F — neutral compact target and work arithmetic

Extract positive compact target decoding, optional network-limit check and
historical per-block work contribution into a parameterised header.
Native arith_uint256 remains the arithmetic type. GetBitsProof deliberately
does not apply a network limit; DeriveTarget still does. Preserve negative,
overflow and zero rejection and complement/divide/add order. Chain selection,
cumulative-work accounting, actual hash verification and network parameters
remain in the core. No new consensus rules or algorithm weights.

Native pow_tests gains exact 2^255 and 2^254 work examples, invalid compact
encodings and limit boundary cases. No new tests executed at commit time.
Stage separately while earlier builds run. Standalone module extraction
requires matching 256-bit target semantics and consumer qualification.
No live activation, monetary policy or Phoenix changes.
