# PRF-D2 — isolated real-provider candidate

Research only. The candidate uses the existing Aurzola secp256k1 source and the pinned Quantum Shield research OpenSSL provider. Both BIP340-style Schnorr and pure ML-DSA-65 must validate the same fixed-size synthetic transcript; neither can fall back to the other. No new cryptographic primitive is implemented here. No algorithm or provider is approved for production. See PRF-D1 source audit.

From repository root, with CMake >=3.22, C/C++ toolchain and OpenSSL >=3.5:

    cmake -S programme/qualification/profundus-hybrid-candidate -B /tmp/prf-hybrid -DCMAKE_BUILD_TYPE=Release
    cmake --build /tmp/prf-hybrid
    ctest --test-dir /tmp/prf-hybrid --output-on-failure --no-tests=error

Use a fresh build directory; record exact Aurzola commit, fetched QS pin, clean sources, provider/compiler versions and complete logs. Require all expected tests, including profundus.hybrid_candidate; skipped tests are not evidence. Existing qualification runner is deliberately unchanged and targets a different test inventory.

Candidate test uses real classical and PQ signatures, disposable keys, key substitution, signature mutation, wrong chain/spending commitment, missing provider, synthetic provider fault and exact signature bounds. No production key generation or real funds. A self-consistent round trip is not an independent vector. No execution claimed at commit time.

## Remaining gates

- Independent BIP340 and FIPS 204 verification vectors (including invalid inputs and pure mode with empty context); compare independent implementations and architectures. Sources: https://bips.dev/340/ ; https://pages.nist.gov/ACVP/draft-celi-acvp-ml-dsa.html ; https://docs.openssl.org/3.5/man7/EVP_SIGNATURE-ML-DSA/ .
- Pin supported OpenSSL and secp versions, review errata/security advisories, licences, provider configuration and reproducibility; compare other providers. OpenSSL >=3.5 is a laboratory build requirement only.
- Resolve malformed input versus operational failure in PQ provider; prove adversarial inputs cannot force a node halt, and true operational failure cannot permanently invalidate a valid block.
- Design canonical output commitment, transaction digest from authoritative chain data, activation semantics and resource limits separately. The lab transcript is NOT a consensus proposal, protected address or wire format. Never accept arbitrary caller commitments as proof of ownership.
- No daemon linking, mainnet activation, wallet migration or release until applicable QS and Golden Standard gates pass.
