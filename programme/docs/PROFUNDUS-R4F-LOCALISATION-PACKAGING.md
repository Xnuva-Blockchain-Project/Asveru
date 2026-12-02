# R4F — shared localisation and package identity

Use the central identity manifest for the shared localisation call, generated
Linux desktop entry and Windows installer executable substitution variables.
Preserve the existing Aurzola installed desktop path, names and icon.
Do not register a Linux URI handler, enable Windows/macOS installers or
alter existing uninstall paths. The historical desktop source stays as
a compatibility reference; the generated entry is the installed file.

The shared localisation dependency remains at the existing gitlink
73233b44e093f07a3a43dded29f9fc06cc71d6a2. Do not update it or the historical
catalogues. GUI CI now has independent inherited/shared catalogue modes,
initialises only the pinned localisation submodule for the shared leg
and verifies its exact gitlink before configuration. Both legs build and
run the GUI regression suite and verify a temporary Linux GUI install.
Existing translation contexts and source-inventory are unchanged; full
translation coverage, rendering and source inventory drift still need
review. Windows/macOS installer activation remains blocked.

Staged only; no new CI has executed yet. No wallet, network, monetary,
consensus or Phoenix changes. Attribution retained.
