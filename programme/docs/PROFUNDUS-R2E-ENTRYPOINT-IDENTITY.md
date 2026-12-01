# PRF-R2E — neutral executable entrypoint source filenames

Staged on development/profundus-r2-identity from 249cbc7946c7af63b8f75cb2fdcda69a94f5a788 while the integrated
R2D build is running. This is an internal source-path migration only.
All twelve moved blobs retain exactly the same content, including copyright,
licence, comments, code, executable identity strings and behavior. Update
13 source references in the core and Qt CMake lists (daemon main is shared).
No executable target, output file, install component, Windows resource path,
IPC executable name, protocol field, data path or wallet format is changed.

| Previous source | Neutral source |
|---|---|
| bitcoin.cpp | command_main.cpp |
| bitcoind.cpp | daemon_main.cpp |
| bitcoin-cli.cpp | rpc_cli_main.cpp |
| bitcoin-tx.cpp | transaction_tool_main.cpp |
| bitcoin-util.cpp | utility_main.cpp |
| bitcoin-wallet.cpp | wallet_tool_main.cpp |
| bitcoin-chainstate.cpp | chainstate_tool_main.cpp |
| init/bitcoin-wallet.cpp | init/wallet_tool.cpp |
| init/bitcoind.cpp | init/daemon.cpp |
| init/bitcoin-node.cpp | init/node_ipc.cpp |
| init/bitcoin-qt.cpp | init/gui_monolithic.cpp |
| init/bitcoin-gui.cpp | init/gui_ipc.cpp |

The executable entrypoints remain first-party core code; a neutral name is
not proof that each implementation is independently reusable. GUI class
names, generated build headers, packaging, resources, inherited IPC
executable names and external scripts remain a separate audit. Exact
filename references in historical docs or developer tools outside the two
updated CMake files still require review. No CMake configuration, compiler
or runtime test has been executed on this staged commit. Qualify daemon,
CLI, wrapper, wallet tool, tx/util, kernel demo, GUI and IPC configurations
as applicable before closing the identity gate. No ID gate closed.
No changes to Phoenix, chain parameters, monetary policy or activation.
