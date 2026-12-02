# R3O — generic historical Merkle root reduction

Extract duplicate-last root reduction and mutation detection while retaining
the native SHA256D64 bulk in-place pair hashing, actual transaction and
witness leaf selection, empty-root behavior and mutation output semantics.
The native wrapper moves the existing leaf vector. No new hash scheme,
commitment format, block validity rule or witness policy. Keep the
historical ambiguity warning; this tree is not a recommended new protocol.

The standalone contract uses noncryptographic fixture hashes only,
tests ordering, padding, equal-sibling mutation and higher-level
duplication. Native merkle_tests compare actual roots and paths with
historical fixtures and remain mandatory. Constant-space Merkle path
calculation is unchanged and deferred. New tests not executed at commit.
No change to Quantum Shield commitments or production activation.
Stage independently of the ongoing GUI qualification.
