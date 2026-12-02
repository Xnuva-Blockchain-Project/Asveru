# R5C–R5E — module and handbook evidence crosswalk

Baseline c730ddc472d593cabc055b4be216ee121c04a8ba. R5A workflow
46841296326 succeeded. R4 core 46841072774 and GUI 46841073089 were
in progress at review; no new PASS is asserted for them.

## Direct effective module pins (source inspected)

| Module | Revision | Integration |
|---|---|---|
| MOD-01 RandomX | 908a466710c252cc7f19563018d0924f24658d5c | FetchContent, optional XNUVA_ENABLE_RANDOMX |
| MOD-08 Difficulty Resilience | 082379b78a55634a85a5eb6d497cd4ed78207a97 | FetchContent, node includes |
| MOD-04 Mining | 57fbf4ad24149f08f6ff51f7052c195653aabc1f | FetchContent, optional native mining |
| MOD-02 Localisation | 73233b44e093f07a3a43dded29f9fc06cc71d6a2 | Gitlink |

The modern-core gitlink 9be056a8a72b624dae9623b2f7bded92c2a21c91
is historical inventory; the active build root is aurzola-core.
Four in-tree Profundus Quantum Shield candidate libraries are linked
through cmake/profundus.cmake. Their build option is not activation.
The new pin inventory checks direct configured pins only, not resolved
or transitive dependencies, independent module qualification or SBOM.
No pins changed.

## GSH/ERH crosswalk

Reviewed Golden-Standard-Modernisation standards SELECTIVE_INTERNAL_NAMING.md,
MODULAR_FIRST_ENGINEERING.md and SHARED_MODULE_REGISTER.md. Respect
GS-ARCH-001 categories, GS-MOD-001 preference for qualified shared modules
and ERH-02's 17-module count (8 repositories, 9 staged exports).
The nine export repositories remain deferred until the workstation session.
Do not count candidate subcomponents or audit tooling as additional modules.
Do not apply universal prefixes or change chain-specific parameters.
This document is a consumer-side crosswalk, not a change to the handbooks.

## Release decision

ID-01 through ID-06 remain OPEN. R5B findings require actual remediation
and targeted verification; R5C lacks independent export/consumer evidence;
R5D crosswalk is recorded but handbook publication has not changed;
R5E requires the exact integrated core/GUI outcomes, remaining reviewed
dispositions and Golden Standard evidence. Live Quantum Shield requires
separate consensus, wallet, network, activation and sustained operation
qualification. No Phoenix, mainnet, monetary or wallet changes.
