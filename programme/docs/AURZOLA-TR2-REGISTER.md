# Aurzola Transition Release 2 — requirements register

29 November 2026. Branch: modernisation/aurzola-transition-release-2.
Base: 706f88a5ffe4562f7830ec241b9ee7d2283bdfdf (RC2 corrective work).
All source corrections require build/test evidence; no row is a production sign-off.
RC1 remains publicly available as unstable experimental non-mining software.

| ID | Requirement | Initial implementation status |
|---|---|---|
| R001 | Remove Denzuve user-facing references | Partial: RC2 + TR2-A/B |
| R002 | Aurzola PID filename and service compatibility | Source implemented; test restart and -pid override |
| R003 | RPC examples port 11341 | RC2 source; audit remaining docs |
| R004 | Wallet utility branding | RC2 source |
| R005 | Transaction utility branding | RC2 source |
| R006 | General utility branding | RC2 source |
| R007 | Independent embedded release version | TR2-A development version; final tag mapping pending |
| R008 | Universal one-click CPU mining | Shared engine source prepared; native/GUI integration pending |
| R009 | GUI mining controls and statistics | Functional controls pending; cosmetic redesign deferred |
| R010 | GUI consistency and localisation | Existing artwork largely complete per operator; functional integration/localisation and runtime qualification remain open |
| R011 | Universal migration module | Shared conversion/reconciliation/recovery source prepared; integration pending |
| R012 | Legacy installation detection | MIG-004 discovery source prepared; integration and runtime qualification pending |
| R013 | Graphical migration assistant | Functional migration assistant pending; cosmetic redesign deferred |
| R014 | Safe blockchain migration/rebuild | MIG-003 isolated replay candidate; historical qualification pending |
| R015 | Migration verification, backup, rollback | Protective staging and reconciliation source prepared; rollback qualification pending |
| R016 | End-user migration documentation | Open |
| R017 | Integrate and qualify shared migration module | TR2-J candidate pin; integration pending |
| R018 | Investigate version/help datadir side effects | Open; unconfirmed |
| R019 | Accurate GUI sync progress | TR2-A candidate fix; test IBD/reindex |
| R020 | Desktop launcher and icon integration | TR2-B candidate install rules |
| R021 | Simple installation packages | INS-001/002 source prepared; native package qualification pending |
| R022 | Fresh end-user installation | Open |
| R023 | Legacy migration usability | Open |
| R024 | GUI freeze during IBD | TR2-I: blocking chain lookup in wallet status poll corrected in source; actual freeze root cause not yet verified |
| R025 | Responsiveness under load | TR2-I adds GUI heartbeat and balance-refresh timing; contention regression added; loaded-wallet profiling pending |
| R026 | Transaction column widths | RC2 source |
| R027 | Inherited TAO mining messages | RC2 source; audit remaining |
| R028 | Historical Scrypt and production mining gate | Partial: RC2 guard; mining disabled |
| R029 | Automatic discovery and seeds | TR2-G/H: historical T620 and operator-approved Contabo VPS 1 fixed seeds; external reachability, fresh sync and DNS redundancy pending |
| R030 | Independent architecture and naming | Partial: TR2-A/B; deeper audit pending |
| R031 | Standard module interfaces | TR2-J pinned module candidates; adapter integration pending |
| R032 | Independent module versioning and qualification | Candidate manifest recorded; independent qualification pending |
| R033 | Runtime canonical chain identity | RC2 candidate; independent anchor verification pending |
| R034 | Historical Scrypt mining/submission | MIN-003 isolated regtest-only candidate; native mainnet integration pending |
| R035 | Legacy and modern live block acceptance | Initial explorer progression observed; independent qualification pending |
| R036 | Mining rewards and maturity | Open |
| R037 | Send and receive transactions | Open |
| R038 | Treasury integration | Open; protect existing mining |
| R039 | Underlying verification progress estimator | TR2-A candidate fix; regression added |
| R040 | Persistent discovery and restart reconnection | Existing native addrman/peers.dat mechanisms retained; TR2-G adds fresh-node/restart qualification plan |
| R041 | Transaction index and explorer compatibility | Initial RC1 recovery; final catch-up and TR2 qualification pending |
| R042 | Secure explorer migration authentication | RC1 path corrected; TR2 deployment verification pending |
| R043 | Standard systemd deployment | TR2-B sample service and guide; test pending |
| R044 | Full 157 registered regression suites on exact candidate | Open; cumulative prior tests not sufficient |
| R045 | 24–48h sustained operation | Open |
| R046 | Forward-only RandomX mainnet transition | Agreed target TR2-K/L; TR2-M agreed candidate height 19000 after recovery height 18000; TR2-N automatic candidate switch configured at 19000; provisional epoch 2048; difficulty, integration and qualification open |

## Immutable project boundaries

Preserve the historical Europa chain, genesis and ownership, hard lifetime cap
4,200,000 AUZV, base subsidy 10 AUZV, 210000-block halving, maturity 20,
300-second spacing, P2P 11342 / RPC 11341 and the approved recovery
activation at height 18000. Preserve historical Scrypt validation. Forward-only RandomX mainnet activation
is an agreed release target; current consensus is unchanged until separately
specified, approved and qualified. Preserve the independent recovery rules.

## Release gates

Use an exact candidate commit, clean build and pinned dependencies. The
full regression suite includes the native Qt suite; retain registered test
inventory, exit status, failure logs and coverage evidence. External test
dataset baseline: 2e9ddaf8b12b11485104d9b09eac0540ca6c0914.
Expected script_assets_test.json SHA-256:
cd789a58ec45916e1721cdd14e82ca4c93100959f1cef4e229b22e3bf539f095.
Point DIR_UNIT_TEST_DATA to the verified dataset; do not substitute empty fixtures.
Prior cumulative regression passes are not full exact-candidate qualification.

Qualify end-user install, isolated migration and rollback, balances and ownership,
real Scrypt block submission before transition, qualified RandomX activation,
independent pre/post-transition acceptance, coinbase credit/maturity,
send/receive, treasury and explorer accounting, node restart/recovery,
and 24–48h sustained operation. Do not publish a production release until
all applicable gates pass. Do not change RC1 binaries or existing lab nodes.

No wallet files, keys, RPC cookies or private production evidence in Git.

## Qualification tools added during TR2-C/D

- `programme/qualification/tr2-cli-smoke.py`: probe six staged binaries in disposable homes for version/help and data-directory side effects (R018/R022). Source inspection shows normal early help/version exits precede datadir setup; runtime side effects still require testing.
- `programme/qualification/tr2-regression.py`: checks fixture hash, registered test count, disabled tests, CTest exit status and JUnit evidence. Run from a clean exact-candidate build; requires CTest with JUnit output support.
- `programme/qualification/tr2-chain-identity.py`: read-only cross-node candidate-anchor and common-height comparison (R033/R035). Does not activate mining; incompatible legacy RPCs are an incomplete test.
- `programme/docs/AURZOLA-TR2-MODULE-BOUNDARIES.md`: proposed module contracts, not implementations or release approval.

TR2-C/D also refine GUI progress reporting during IBD and disk loading,
guard invalid progress/ETA arithmetic, and refine desktop installation
paths. No GUI responsiveness or install qualification is claimed yet.

## TR2-E/F — identity and directory boundary

Active source renamed to `aurzola-core/`; update external build scripts and use a fresh CMake build directory. Windows wrapper branding and active application documentation corrected. Full internal identifier and translation/packaging audit remains open. See [identity audit](AURZOLA-TR2-IDENTITY.md).

## TR2-J — agreed implementation baseline

See [implementation baseline](AURZOLA-TR2-IMPLEMENTATION.md) and [candidate manifest](../modules/tr2-candidates.json). These are pinned source inputs, not installed dependencies or qualified release artifacts. All agreed functionality remains in scope; defer new research and cosmetic redesign, not functional correctness. Production remains HOLD.
