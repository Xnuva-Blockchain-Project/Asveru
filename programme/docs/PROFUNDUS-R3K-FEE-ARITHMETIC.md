# R3K — reusable fee ratio arithmetic

Move the existing signed wide multiplication and rounded division bodies
into a standard-library-only header; retain native FeeFrac API, precondition
checks, fast path, ordering, serialization and all fee policies.
Positive divisor and representable rounded result remain mandatory.
No new bounds or fee rules. Fee fraction and transaction-cost policy
remain with the consumer; this is arithmetic, not fee estimation.

Contracts cover signed floor/ceiling, extreme operands, exact division,
native/fallback agreement and fallback compilation. Add native feefrac_tests
to affected CI. All tests pending at commit time. Stage separately while
R3F–R3J integration qualifies. No Phoenix, issuance or activation changes.
