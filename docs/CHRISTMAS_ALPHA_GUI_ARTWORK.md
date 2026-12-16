# ASV-REL-03 — provisional Christmas Alpha GUI branding

The Asveru (ASVR) ticker icon and 480 × 270 splash artwork from
`ec3c4f257dc8040d055faf4433b778824c9cefc1` are retained byte-for-byte.
The splash renders at 960 × 540 logical pixels; the status panel and its
text rectangles leave a clear gap to the centred ALPHA label.
Existing Qt resource aliases and their source filenames remain stable to
avoid changing shared GUI consumers. They are not public application names.

The public Windows executable metadata, Linux desktop icon installation,
macOS ARM64 bundle identity, icon resource, payment URI and build/help
descriptions now refer to Asveru. The dormant Windows installer template
also uses Asveru only; it remains disabled and is not an approved installer.
The macOS resource is copied from the existing Asveru-branded ICNS blob.
No protocol version, release version, historical identifier, monetary policy,
activation parameter, shared module pin or validation rule has changed.

Run `python3 programme/release/verify-asveru-branding.py` for source and
resource consistency checks. Native GUI rendering, Windows executable
resource inspection, Linux installed desktop/icon inspection and relocated
macOS portable bundle qualification are still required.
