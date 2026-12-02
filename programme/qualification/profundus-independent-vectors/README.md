# PRF-QS independent verification intake (2026-12-02)

Latest integration baseline: 38ed2511b4a4575a7ae8b38b1f77d4c3a851235b. D1–D6, E1–E4 and F1 candidate integration already exist; do not duplicate them. This batch targets the remaining independent-vector gap in E1.

Pinned NIST ACVP sample: [v1.1.0.41](https://github.com/usnistgov/ACVP-Server/tree/b121fee031dc65d32c96f4109a42a10dacbe2076/gen-val/json-files/ML-DSA-sigVer-FIPS204). Pinned [Wycheproof verification corpus](https://github.com/C2SP/wycheproof/blob/c0cfeee0654850a5f407628a00381e6e685227cd/testvectors_v1/mldsa_65_verify_test.json). Retrieve the original bytes from the upstream repositories; this change does not vendor their data. Preserve source notices and provenance. The converter checks exact Git blob identifiers and byte sizes and records SHA256, case IDs and every exclusion.

The current provider only supports pure ML-DSA-65, empty context, 1952-byte public keys, 3309-byte signatures and messages <=4096 bytes. NIST contributes one matching positive case (tgId 3, tcId 35); the other NIST cases require different interfaces, contexts or limits. Wycheproof contributes 77 expected-valid and 119 expected-invalid cases in scope. Fourteen Wycheproof cases are excluded (seven nonempty contexts, seven key/signature length cases). Total: 197 selected rows, 390 source cases, 7 duplicate selected rows; duplicate source cases, if any, do not constitute independent evidence. This is selection evidence, not executed crypto evidence. Malformed lengths must be separately tested through the provider API; nonempty contexts and other algorithms are outside this candidate contract. No conversion of internal/prehash/mu vectors into pure signatures.

From a clean checkout, use new external directories:

    python3 programme/qualification/profundus-independent-vectors/import_vectors.py /tmp/prf-vector-sources /tmp/prf-vector-output --fetch
    python3 -m unittest discover -s programme/qualification/profundus-independent-vectors -p 'test_*.py'
    cmake -S programme/modules/profundus-pq-provider -B /tmp/prf-e1-vectors -DCMAKE_BUILD_TYPE=Release
    cmake --build /tmp/prf-e1-vectors
    /tmp/prf-e1-vectors/profundus_pq_vectors /tmp/prf-vector-output/vectors.txt

Expected verification summary: positive=78 negative=119. Any provider operational error, malformed result for a selected row, missing source case or unexpected inventory fails the qualification. Use the same source files and manifest for a separately reviewed second implementation and cross-architecture verification. Record exact compiler, OpenSSL version, binary revision, complete logs and manifest checksums. Do not treat successful sample tests as formal NIST certification or sufficient security review.

No test execution claimed. No provider code, wallet, consensus, activation, Phoenix or production configuration changed. Historical witness collision inventory remains separate outstanding work. All applicable release gates remain open.
