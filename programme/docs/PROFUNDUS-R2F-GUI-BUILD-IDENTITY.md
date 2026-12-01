# PRF-R2F — neutral GUI source and generated build identity

The GUI library now has canonical target xnuva_core_gui and link aliases
xnuva::core_gui and bitcoinqt, retaining the original archive basename.
Qt localisation and GUI test targets use the real target; both Qt lrelease
branches expect xnuva_core_gui_lrelease. Correct the GUI test entrypoint
reference missed in R2E. Move five GUI implementation/header pairs to
neutral filenames; preserve existing old header include paths as shims.
Update CMake and explicit amount-field moc include. Actual QObject class
names, QMetaObject identities, .ui custom widget names and translation
contexts remain unchanged pending coordinated catalogue migration.
Renaming a C++ class blindly would silently break translated strings and
potentially designer or metaobject consumers; do not claim completion.

Generate canonical xnuva-build-config.h and xnuva-build-info.h. Preserve
legacy generated include paths using forwarding headers; configuration
macros, version, copyright and Git provenance behavior unchanged.
The legacy template is retained as a shim, not standalone configuration
generation. External independent build tooling needs audit and migration.

This candidate has not been configured or compiled. Verify GUI ON/OFF,
Qt older/newer lrelease, moc, translations, test target, shared localisation,
IPC and old include compatibility. Source paths in catalogues may require
regeneration. No production release or ID gate closure. No monetary or
consensus changes. Staged only pending integration build evidence.
