# Aurzola Transition Release 1 — initial qualification plan

28 November 2026 — production release target; all checkpoints OPEN. No software qualification claimed. Experimental builds are intermediate checkpoints.

| Checkpoint | Work and exit evidence |
|---|---|
| AUZV-001 | Read-only original Europa source and deployed-version inventory; preserve Git history, source and dependency hashes, genesis and consensus parameters, monetary rules, wallet formats and historical signing identity. Record discrepancies. |
| AUZV-002 | Investigate reported balance loss and operational instability using the incident protocol. Reconcile independent chain and wallet evidence; document confirmed causes separately from hypotheses. |
| AUZV-003 | Establish isolated modernisation branch after audit; selectively reuse Denzuve architecture, preserve Europa-specific semantics and original licensing. No wholesale substitution of consensus rules. |
| AUZV-004 | Integrate pinned shared RandomX and coin-specific contextual PoW adapter; historical algorithm unchanged; disabled production activation; test seed, target, negative cases, epoch rollover and resource bounds. |
| AUZV-005 | Historical replay, UTXO and monetary reconciliation, legacy wallet migration and signing compatibility; preserve original issuance policy. |
| AUZV-006 | Functional isolated nodes, mining, payment, maturity, recovery, restart and explorer/treasury interface checks; native regression ledger and independent negative tests. |
| AUZV-007 | Rebrand after basic functional qualification; use shared localisation, preserve historical identities and requalify branded candidate. |
| AUZV-008 | Internal experimental candidate package and review; exact source tags, binary checksums, dependency notices, limitations and explicit distribution approval. |
| AUZV-009 | Mandatory full production qualification before release: fresh full regression, cross-machine and real-network acceptance, historical continuity, security/proxy/resource review, treasury integration, 24–48h sustained operation, rollback and independent review. |

| AUZV-010 | Production release and separately approved staged cutover: verify exact signed-off source and package, operator instructions, backups and rollback, monitor node/wallet/treasury/explorer reconciliation before wider deployment. RandomX activation is a separate consensus decision. |

Checkpoint identifiers are initial planning labels, not existing completed tests. Refine them after the source audit. Do not carry Denzuve PASS results into Aurzola. Production release and activation remain HOLD. Research into adaptive lost-coin emission is separately gated and excluded from Transition Release 1; no change to issuance authorised.
