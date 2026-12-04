cmake_minimum_required(VERSION 3.22)
project(AsveruHybridProofQualification LANGUAGES C CXX ASM)
include(CTest)
include(FetchContent)
set(BUILD_TESTING OFF CACHE BOOL "Build dependency tests" FORCE)
include(../../cmake/XnuvaModulePins.cmake)
FetchContent_Declare(asveru_shared_randomx
  GIT_REPOSITORY https://github.com/Xnuva-Blockchain-Project/Xnuva-RandomX-Engine.git
  GIT_TAG ${XNUVA_RANDOMX_REVISION}
  GIT_SHALLOW FALSE)
FetchContent_Declare(asveru_pow_transition
  GIT_REPOSITORY https://github.com/Xnuva-Blockchain-Project/Xnuva-PoW-Consensus-Transition.git
  GIT_TAG ${XNUVA_POW_TRANSITION_REVISION}
  GIT_SHALLOW FALSE)
FetchContent_MakeAvailable(asveru_shared_randomx asveru_pow_transition)
include(../../cmake/AsveruProofOfStake.cmake)
add_executable(asveru-hybrid-proof ../../tests/hybrid_proof.cpp)
target_compile_features(asveru-hybrid-proof PRIVATE cxx_std_20)
target_include_directories(asveru-hybrid-proof PRIVATE ../../src)
target_link_libraries(asveru-hybrid-proof PRIVATE xnuva::pos xnuva::randomx_foundation Xnuva::PowTransition)
enable_testing()
add_test(NAME asveru-hybrid-proof COMMAND asveru-hybrid-proof)
