# Copyright (c) 2023-present The Bitcoin Core developers
# Distributed under the MIT software license, see the accompanying
# file COPYING or https://opensource.org/license/mit/.

function(generate_setup_nsi)
  set(abs_top_srcdir ${PROJECT_SOURCE_DIR})
  set(abs_top_builddir ${PROJECT_BINARY_DIR})
  set(CLIENT_URL ${PROJECT_HOMEPAGE_URL})
  set(CLIENT_TARNAME "aurzola")
  set(BITCOIN_WRAPPER_NAME "aurzola")
  set(BITCOIN_GUI_NAME "aurzola-qt")
  set(BITCOIN_DAEMON_NAME "aurzolad")
  set(BITCOIN_CLI_NAME "aurzola-cli")
  set(BITCOIN_TX_NAME "aurzola-tx")
  set(BITCOIN_WALLET_TOOL_NAME "aurzola-wallet")
  set(BITCOIN_TEST_NAME "test_bitcoin")
  set(EXEEXT ${CMAKE_EXECUTABLE_SUFFIX})
  configure_file(${PROJECT_SOURCE_DIR}/share/setup.nsi.in ${PROJECT_BINARY_DIR}/aurzola-win64-setup.nsi USE_SOURCE_PERMISSIONS @ONLY)
endfunction()
