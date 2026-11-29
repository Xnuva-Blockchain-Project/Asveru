# TR2-K — RandomX mainnet transition qualification

Operator scope correction, 29 November 2026. RandomX activation is a
release-programme objective. No live activation or production approval
is implied. Current mainnet consensus remains unchanged by this record.

- Preserve all historical Scrypt blocks, genesis, chainwork, ownership,
  monetary cap, subsidies, maturity and the separately approved recovery
  outputs at height 18000. Do not reinterpret historical proof-of-work.
- Specify and independently review a future activation height, algorithm
  selection, seed origin/epoch rules, difficulty transition, chainwork
  semantics and reorganisation behaviour. No values are selected here.
- Pin shared RandomX engine and coin-specific adapter revisions; verify
  independent vectors, pre/post-boundary block production and acceptance,
  invalid algorithm and seed rejection, restart, reindex, reorg across
  activation and resource limits. Test interaction with recovery outputs
  at height 18000 without assuming activation is at that height.
- Qualify GUI and standalone CPU mining against native consensus, wallet
  credit/maturity, payments, treasury and EZHScan. Mining remains opt-in.
- Demonstrate historical interoperability before activation and independent
  upgraded peer agreement afterwards. Legacy Scrypt-only peers will not
  validate RandomX blocks; plan explicit upgrade coordination, risk
  disclosure and sufficient notice. Do not treat an uncoordinated split as
  successful activation.
- Pass all applicable GSH gates on exact release candidate, including
  complete regression and 24–48h sustained testing. Obtain explicit
  approval of activation parameters and deployment plan before any live
  consensus change. Plan pre-activation rollback and post-activation
  recovery without assuming safe downgrade to Scrypt-only software.

Existing approved artwork is retained. Functional GUI controls and
responsiveness remain mandatory; wholesale cosmetic redesign is not needed.
