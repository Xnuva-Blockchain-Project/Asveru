# SPDX-License-Identifier: MIT
cmake_minimum_required(VERSION 3.22)
project(ProfundusQuantumShieldResearch LANGUAGES CXX)

# Deliberately standalone. Never add this directory to aurzola-core's build.
include(CTest)
include(FetchContent)
if(NOT BUILD_TESTING)
  message(FATAL_ERROR "Quantum Shield research qualification requires BUILD_TESTING=ON")
endif()

FetchContent_Declare(profundus_quantumshield
  GIT_REPOSITORY https://github.com/Xnuva-Blockchain-Project/Xnuva-QuantumShield.git
  GIT_TAG 343daac8f3507248311e9344bd7e8ca9e828a794
  GIT_SHALLOW FALSE
)
# Default path builds only the provider-independent research contract.
# Optional lab requires OpenSSL >=3.5; no production provider is selected.
option(PROFUNDUS_QS_OPENSSL_LAB "Enable isolated OpenSSL research tests" OFF)
if(PROFUNDUS_QS_OPENSSL_LAB)
  FetchContent_Declare(profundus_quantumshield_lab
    GIT_REPOSITORY https://github.com/Xnuva-Blockchain-Project/Xnuva-QuantumShield.git
    GIT_TAG 343daac8f3507248311e9344bd7e8ca9e828a794
    GIT_SHALLOW FALSE
    SOURCE_SUBDIR lab)
  FetchContent_MakeAvailable(profundus_quantumshield_lab)
else()
  FetchContent_MakeAvailable(profundus_quantumshield)
endif()
if(NOT TARGET quantumshield OR NOT TARGET quantumshield_verify_tests OR NOT TARGET quantumshield_hybrid_tests)
  message(FATAL_ERROR "Pinned Quantum Shield research contract or tests unavailable")
endif()
if(PROFUNDUS_QS_OPENSSL_LAB AND (NOT TARGET quantumshield_openssl_tests OR NOT TARGET quantumshield_openssl_hybrid_tests))
  message(FATAL_ERROR "Pinned OpenSSL laboratory tests unavailable")
endif()
