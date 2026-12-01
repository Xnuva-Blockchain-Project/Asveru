# PRF-D — isolated Quantum Shield intake

This standalone build consumes the existing research commit 343daac8f3507248311e9344bd7e8ca9e828a794. It is not linked to Aurzola, not a release and not activation. No production wallet, keys, transactions or chain data may be used.

From the Aurzola repository root:

    cmake -S programme/qualification/profundus-quantumshield -B build-profundus-qs -DCMAKE_BUILD_TYPE=Release
    cmake --build build-profundus-qs
    ctest --test-dir build-profundus-qs --output-on-failure

Expected tests: quantumshield.verify_contract and quantumshield.hybrid_contract. With a separate build directory and -DPROFUNDUS_QS_OPENSSL_LAB=ON, also expect quantumshield.openssl_roundtrip and quantumshield.openssl_hybrid. OpenSSL 3.5+ is a laboratory prerequisite, not a production pin. Record compiler, CMake, provider version, exact fetched Git revision and complete test output; reject missing tests, unexpected fetch overrides or source modifications. Round trips are not independent known-answer vectors.

No tests have been run by this checkpoint. All QS gates remain open. Do not move to daemon integration until approved cryptographic provider, independent vectors, chain-specific commitment design, resource accounting and failure semantics have been reviewed. A provider error must not accept a signature or permanently invalidate a potentially valid block.
