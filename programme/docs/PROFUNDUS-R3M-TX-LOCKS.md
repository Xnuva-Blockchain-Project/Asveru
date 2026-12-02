# R3M — transaction finality and relative locks

Extract absolute finality, relative sequence-lock calculation and evaluation
into standard-library-only templates. The native adapter supplies the exact
existing threshold, sequence constants, version/activation flag expression,
prevout heights and authenticated ancestor median time. Preserve strict
comparison, last-invalid semantics, disabled-input height clearing,
genesis clamp and parent median-time evaluation. No change to lock rules,
script enforcement, UTXO lookup, maturity, fees, issuance or activation.
Inherited arithmetic preconditions remain documented; no broadened claim
of validation for arbitrary malformed consumer state.

Add standalone contracts for equality boundaries, final sequence bypass,
disabled enforcement, mixed height/time inputs, genesis and custom policy.
Native transaction_tests remain mandatory. Tests pending at commit time.
Extend the existing transaction structure module branch rather than create
another repository candidate. No production or Phoenix changes.
