cmake_minimum_required(VERSION 3.22)
project(AsveruProfundusModuleQualification LANGUAGES C CXX ASM)
include(CTest)
include(FetchContent)
include(cmake/XnuvaModulePins.cmake)
FetchContent_Declare(asveru_shared_randomx
  GIT_REPOSITORY https://github.com/Xnuva-Blockchain-Project/Xnuva-RandomX-Engine.git
  GIT_TAG ${XNUVA_RANDOMX_REVISION}
  GIT_SHALLOW FALSE)
FetchContent_MakeAvailable(asveru_shared_randomx)
if(NOT TARGET xnuva::randomx_foundation)
  message(FATAL_ERROR "Pinned RandomX target missing")
endif()
include(cmake/AsveruProofOfStake.cmake)
# This is a module qualification harness, not a node or consensus adapter.
