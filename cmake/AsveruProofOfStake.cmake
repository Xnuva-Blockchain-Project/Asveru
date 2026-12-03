# SPDX-License-Identifier: MIT
# Laboratory dependency only; no consensus activation.
include(FetchContent)
set(ASVERU_POS_REVISION "7349e521f3692ac2b9abad4f5ab13d913dafb8f8")
FetchContent_Declare(asveru_shared_pos
  GIT_REPOSITORY https://github.com/Xnuva-Blockchain-Project/Xnuva-Proof-of-Stake-Engine.git
  GIT_TAG ${ASVERU_POS_REVISION}
  GIT_SHALLOW FALSE)
FetchContent_MakeAvailable(asveru_shared_pos)
if(NOT TARGET xnuva::pos)
  message(FATAL_ERROR "Pinned shared PoS target missing")
endif()
