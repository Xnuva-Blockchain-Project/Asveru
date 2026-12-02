# R4C — canonical executable targets

Ten first-party executable targets now use neutral XNUVA roles. Install
components, existing resource/manpage source names and output filenames
remain compatible. Compatibility custom build targets retain historical
cmake --build --target commands; they are not executable aliases and
cannot be used with TARGET_FILE. Native maintenance targets (Windows
strip, macOS deployment) now refer to the actual executable targets.
No target changes for unit tests, imported libraries or IPC library.
Existing install paths and component keys deliberately retained.

Add Linux CLI/daemon/tool and GUI canonical build and legacy handle
qualification and output filename checks. Windows, macOS, IPC and
experimental chainstate builds require separate qualification. No release,
activation, monetary policy, data directory or wallet record changes.
R3Q core and GUI qualification passed; R4C not yet executed.
