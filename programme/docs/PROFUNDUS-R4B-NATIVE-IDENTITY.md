# R4B — native currency identity and neutral fee labels

Extend the existing R4A loader, not a second identity implementation.
Validate safe display tokens and URI/project agreement. Generated native
configuration owns project user-agent name and denomination labels.
Current Aurzola strings are unchanged; do not change numeric client
version or public release number here. Add canonical COIN_KVB and ATOM_VB
enum spellings, retaining the old names as equal-value compatibility aliases.
Native fee calculations and serialization remain untouched. Extend the
existing build identity contract and amount tests. No changes to GUI
translation contexts, persisted settings, network, issuance or activation.
R4B is separately staged; tests and packaging verification pending.
