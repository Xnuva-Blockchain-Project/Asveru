# PRF-G — independent maintenance framework

Development policy: no wholesale Bitcoin Core rebases. Retain upstream licences, notices and provenance. Upstream security fixes are assessed individually; monitor Bitcoin Core and all inherited/dependent libraries including secp256k1, LevelDB, Qt, Boost, libevent, OpenSSL where used, RandomX, and XNUVA shared modules. Actual active versions, optional configurations and support windows must be inventoried before release; names alone are not a completed SBOM.

## Patch intake

Record advisory identifier and source, publication date, affected revisions and configurations, applicability to Aurzola, exposure, severity rationale, patch provenance and licence. Document whether the issue affects consensus, persistent state, network messages, wallet security, RPC or only development tools. Identify reviewers and necessary targeted tests. Port to an isolated development branch, preserve original patch references, compare behavioural effects, and record decision including reason for deferral or non-applicability. Never silently change historical validation or monetary rules.

## Release evidence

Record source and dependency revisions, compiler and toolchain, build options, reproducibility comparison, binary hashes, compatibility matrix, known limitations, test results and recovery procedure. Record unresolved vulnerabilities, assessment owner and next review trigger. Monitor upstream announcements and dependency advisories; this document does not create automated monitoring. Publish only safe advisory details; use private vulnerability reporting when available. Never expose wallet secrets, credentials or exploit details in public issues.

## Version separation

Public independent release version is distinct from inherited protocol/client compatibility fields. Do not alter persisted formats, network handshake behaviour or generated package metadata merely to change branding. Establish a release-number policy and verify every consumer before setting a final release version. Profundus remains development-only until the Golden Standard and applicable Quantum Shield gates pass.

Apply these principles to Aurzola first. Each of the five other currencies needs its own qualified adoption and evidence. No release, activation, deployment or dependency upgrade is authorised by this policy.
