# SPDX-License-Identifier: MIT
cmake_minimum_required(VERSION 3.22)
if(NOT DEFINED CORE_SOURCE)
  message(FATAL_ERROR "Supply CORE_SOURCE")
endif()
include("${CORE_SOURCE}/cmake/XnuvaIdentity.cmake")
xnuva_read_identity("${CORE_SOURCE}/localisation/identity/aurzola.json")
function(expect actual expected)
  if(NOT "${actual}" STREQUAL "${expected}")
    message(FATAL_ERROR "Expected '${expected}', got '${actual}'")
  endif()
endfunction()
expect("${XNUVA_ID_application_name}" "Aurzola Core")
expect("${XNUVA_ID_ticker}" "AUZV")
expect("${XNUVA_ID_base_unit_singular}" "Princeps")
expect("${XNUVA_ID_base_unit_plural}" "Principes")
expect("${XNUVA_ID_payment_uri_label}" "aurzola:")
foreach(pair IN ITEMS "bitcoin|aurzola" "bitcoind|aurzolad" "bitcoin-cli|aurzola-cli" "bitcoin-qt|aurzola-qt" "bitcoin-wallet|aurzola-wallet" "bitcoin-tx|aurzola-tx" "bitcoin-util|aurzola-util" "bitcoin-node|aurzola-node" "bitcoin-gui|aurzola-gui" "bitcoin-chainstate|aurzola-chainstate" "test_bitcoin|test_bitcoin")
  string(REPLACE "|" ";" pair "${pair}")
  list(GET pair 0 target)
  list(GET pair 1 expected)
  xnuva_binary_name("${target}" actual)
  expect("${actual}" "${expected}")
endforeach()
message(STATUS "Aurzola build identity compatibility contract passed")

# Values used by generated native identity macros must match existing output.
if(NOT XNUVA_ID_project_name STREQUAL "Aurzola" OR
   NOT XNUVA_ID_ticker STREQUAL "AUZV" OR
   NOT XNUVA_ID_base_unit_singular STREQUAL "Princeps" OR
   NOT XNUVA_ID_base_unit_plural STREQUAL "Principes" OR
   NOT XNUVA_ID_payment_uri_label STREQUAL "aurzola:")
  message(FATAL_ERROR "Aurzola native identity compatibility mismatch")
endif()
