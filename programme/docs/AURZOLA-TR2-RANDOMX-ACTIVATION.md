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

## TR2-L — recovery-first activation sequencing

Operator direction: RandomX mainnet activation must follow the existing
lost-coins recovery activation at height 18000. Keep height 18000 under
historical Scrypt validation. Require a separately reviewed activation
height strictly greater than 18000 and a sufficient observation interval
for recovery accounting, maturity, independent chain agreement and upgraded
peer readiness. No exact height or interval is approved by this record.
Test reorganisation and replay across both independent boundaries. If the
recovery has not qualified, do not proceed with live RandomX activation;
coordinate any change to a published activation plan before its boundary.
No runtime consensus values changed.

## TR2-M — agreed candidate height 19000

Operator approved the proposed height 19000 on 29 November 2026. The
planned sequence is recovery at 18000 under Scrypt, observation through
18999, first RandomX block 19000. The existing ancestry-based seed rule
would use block 18999 for the first epoch. The intended 1000-block
separation is not a guaranteed wall-clock duration or recovery PASS.
The existing PoW boundary and difficulty continuity unit fixtures now
exercise 19000 using a synthetic 16-block epoch, explicitly not a
mainnet epoch selection. Mainnet runtime parameters remain -1 / 0 until
the epoch, initial target/retarget and chainwork implications, historical
replay, reorganisation, mining integration and upgrade coordination are
qualified and the activation configuration separately authorised. Do not
publish an activation-enabled binary prematurely. If recovery qualification
or network readiness cannot be achieved before the planned height, review
and coordinate any rescheduling before activation.

## TR2-N — automatic activation configured in development source

Operator approved enabling the scheduled switch in the development branch.
This supersedes the previous disabled-runtime status in TR2-M, but not
any release or live-network gate. Actual mainnet candidate parameters are
activation height 19000 and provisional epoch length 2048 blocks. The
2048-block epoch is an engineering choice for testing, not independently
approved production policy. The existing ancestry rule selects block 18999
as first seed, block 21047 for the epoch starting at 21048, and block 23095
for the epoch starting at 23096. This rule has no seed lag beyond the
previous block at epoch boundaries; assess grinding, precomputation,
reorg and cache-switch costs before approval. Regtest remains 2 / 16.
The existing difficulty and chainwork code is unchanged; initial target,
retarget and cross-algorithm fork-choice economics remain open gates.
Tests now use actual mainnet candidate parameters. They have not run.
No manual operator toggle is required at height 19000 in this candidate.
Do not deploy or publish this development build: the production mining
guard remains disabled, and a coordinated network transition and all
Golden Standard release gates are required. No live node changed.
