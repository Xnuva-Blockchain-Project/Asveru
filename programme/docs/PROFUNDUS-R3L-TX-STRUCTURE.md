# R3L — generic context-independent transaction structure

Extract output range and duplicate-input checks into generic templates.
The native adapter retains transaction and witness size checks, empty
input/output checks, coinbase script bounds, null outpoints, reject codes
and validation order. The native amount cap is unchanged; static assertion
establishes the existing two-valid-operands sum fits int64_t, so checking
before addition has the same result on valid intermediate states.
The reusable template also handles larger caller-supplied limits safely.
No changes to actual input summation, UTXO availability, fees, finality,
script validation, maturity, issuance or Quantum Shield activation.
Do not infer consensus equivalence beyond the reviewed paths until tested.

Add independent contract for first failing output, exact limit, negative
and overflowing aggregate, distinct outpoint index and duplicate despite
different sequence. Include native transaction_tests in the next affected
qualification. New tests pending. Stage separately while R3F–R3J builds.
Package depends on the separately staged atomic amount module.
No new repository, mainnet or Phoenix changes.
