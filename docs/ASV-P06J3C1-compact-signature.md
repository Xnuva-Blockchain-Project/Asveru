# P06J.3C.1 — legacy compact-block signature transport

Restores the historical Hopium header/nonce/signature/short IDs/prefilled transaction wire ordering and carries the signature through reconstruction. Unknown direct-tip compact announcements use the existing bounded complete-block path. A dedicated native regression checks signature location and reconstruction independently of consensus validity.

Legacy source uses compact version 1 and txid short IDs; imported core negotiates version 2 and witness hashes. Those negotiation and service-flag differences, competing stake branches, reorganisation, full peer interoperability and native compilation remain outstanding. This commit deliberately does not change wire negotiation without an end-to-end compatibility test. No live network changes or production feature changes. T620 remains blocked.
