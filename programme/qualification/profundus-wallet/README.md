# PRF-D4 — isolated wallet migration policy model

Run in this directory: python3 -m unittest -v test_migration_model.py

Synthetic only. There is no private-key implementation, real wallet, address,
signing, database, transaction, RPC or network access. Readiness and recovery
flags are hypothetical inputs, not trustworthy evidence. Unique 32-byte input
tokens are not actual outpoint serialization. Signed-int64 arithmetic bounds
are laboratory guards, not Aurzola monetary policy. Approval digest does not
replace a real wallet confirmation or cryptographic transaction authorization.
The model uses exact synthetic input values, protected amount, legacy change
and fee; no balance is credited by a status label. A real adapter must obtain
authoritative coins, check maturity, spendability and ownership, bind the full
unsigned transaction including change scripts and fee policy, and revalidate
before signing and broadcast under appropriate synchronization.

No native or model tests have been executed at publication. D4 remains open.
See programme/docs/PROFUNDUS-D4-WALLET-DESIGN.md for implementation gates.
