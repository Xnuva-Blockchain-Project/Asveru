# R4E — GUI identity and denomination compatibility

Use the existing manifest-backed generated configuration for GUI full,
milli, micro and atomic labels and descriptions, and current payment URI
scheme/prefix. The historical Europa scheme remains explicitly supported;
other schemes remain rejected. Keep IPC socket identity, QSettings names,
network-specific settings, enum metadata names, serialized unit values 0–3,
currency factors/precision and existing Qt translation source strings.
Do not change Qt parsing, privacy formatting, wallet records or payment
authorization. The GUI display unit is not a monetary policy parameter.
Retain historical BitcoinUnits/BitcoinUnit QObject/metatype identity to
avoid breaking persisted variants and translation lookups. Neutral
CurrencyUnits/CurrencyUnit aliases remain available. No mass rename of
translation catalogues or third-party material. Add native GUI contract
for all four labels, factor/precision and byte-for-byte unit serialization
round trips; existing URI tests remain mandatory. R4E staged, tests not run.
No live network, monetary policy, Phoenix or activation changes.
