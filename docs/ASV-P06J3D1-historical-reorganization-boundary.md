# ASV-P06J.3D.1 — Historical reorganization admission boundary

Baseline: 555ec83d1bd392658e7072b52dfdad4ac3b6b613.

Pinned Hopium legacy-source/src/main.cpp ContextualCheckBlockHeader rejects an incoming non-genesis header when active height minus incoming height is greater than or equal to nMaxReorganizationDepth. legacy-source/src/chainparams.cpp sets main/test to 500 and regtest to 50. The native contextual header path now applies this exact predicate to either proof type; the boundary regression exercises both values and the initial empty-chain height. This is restoration of historical policy, not a newly invented fork-point depth rule.

Source implementation only: native compile and regression execution remain outstanding. Existing PoW-only presync and bounded direct-tip admission are unchanged. No claim of competing-branch support: authenticated branch UTXO reconstruction, side-branch stake origin/modifier validation, trusted chainwork publication, reorg replay/recovery and bounded peer fallback remain P06J.3D work. The historical reference is unchanged. No activation, mining, monetary or production feature switch changes.
