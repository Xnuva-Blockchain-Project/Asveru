# ASV-REL-05 — consolidated corrective engineering candidate
Date: 2026-12-17. Base: 7d2b55bb88d965f50f5b68bd38fbbe5088f69a39.

## Historical evidence (operator-reported)
Three independently operated legacy Hopium node instances reported mainnet blocks=headers=157973, common tip 864dab3a010c02a2aa9321400c79e0172207707cc0288b57f28e2bcad8d87c5c, and common chainwork 000000000000000000000000000000000000000000000009d33e553451e588fd.
Genesis, block 1 and existing buried anchor 151084 matched the Asveru policy. Anchor chainwork 000000000000000000000000000000000000000000000009d311265e9a6ce7a6 matched on all three. Existing producer policy values remain unchanged; both native producer paths already use the Asveru-specific policy, not the shared Europa constants. Foreign stale-tip recovery remains disabled.
The original live historical wallet was queried and a consistent native backup was made on the same filesystem; an earlier cross-device destination failed. No production wallet was replaced. Private custody evidence is retained by the operator. Migration and balance/ownership reconciliation are still pending.

## Delta
- Typed local block-template readiness error: only this error yields no work in the native CPU adapter; other errors remain fatal. The template gate checks script validity and fresh tip as well as the existing history, peer, loading and IBD safeguards. A targeted gate regression was added.
- Duprezo 154c506f GUI autostart isolation adapted to Asveru. Windows and Linux use per-coin/per-network entries only, never migrate or remove shared Bitcoin startup entries.
- Mainnet optional BIP155 fixed-seed hints for the verified Contabo Hopium listener and UK TCP-reachable address. UK address also observed as source of two legacy Hopium connections (inbound to Contabo); the exact outward connection and clean modern sync are not established. Testnet and regtest seeds remain empty. No compulsory peer or public RPC requirement. Encoding regression added.
- Inherit Denzuve f6a2deaacacf9b6544e2f398e3c97213793a0661 bounded historical short-form DER private-key decoder and synthetic scalar regression; existing long-form behavior preserved. Short-form loads always verify the stored public key. No production key data committed.
- No activation-height, monetary policy, consensus-history, asset or wallet-format redesign.

## Qualification disposition
Source/static review only, not a compiled or release-qualified candidate. Preserve previously qualified history through 151084; prove native continuation to a refreshed common tip. Historical native result 10/12 was recorded but failed case names and raw logs are not available; do not claim closure. Retrieve logs or obtain agreement for bounded replacement tests. Verify actual disposable historical wallet migration and reopen, CPU retry, desktop toggle/reset isolation, seed discovery, combined issuance and maturity, forward-only activation and Shield protected receiving/spending. No final build freeze, production deployment or publication authorised. Activation remains 180000.
