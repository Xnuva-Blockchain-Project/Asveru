# R3N — ordinary transaction value conservation

Reuse the atomic amount module for bounded accumulation and ordinary
fee calculation. In CheckTxInputs retain HaveInputs, authenticated
AccessCoin, maturity checks, loop order, rejection codes and assignment
of the fee only on success. GetValueOut retains its exception and
range semantics. Check operands before summing: for valid operands
this preserves the prior result; malformed internal values that could
previously trigger signed overflow are rejected before arithmetic.
This is defensive hardening, not proof of a live exploit or demonstrated
consensus equivalence. Native transaction regression required.

No UTXO database changes, ownership or script authorization, issuance,
subsidy, recovery, coinstake/reward rules, maturity, or activation changes.
OrdinaryFee must not replace PoS/coinstake reward policy. Add compile-time
contract and native two-input aggregate rejection and fee preservation test.
Stage in existing transaction module; all new tests pending.
