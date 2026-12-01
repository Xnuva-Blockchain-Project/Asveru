# PRF-R2G — GUI identity qualification prerequisite

R2F headless integration passed run 46760911457. Before renaming QObject
classes, establish an actual GUI build and test baseline. New independent
GUI workflow compiles the GUI and GUI test target using the inherited
catalogue compatibility path. This does not qualify the pinned shared
Localisation dependency; a second configuration must exercise it.

The actual Qt class names BitcoinApplication, BitcoinGUI, BitcoinUnits,
BitcoinAmountField, BitcoinAddressEntryValidator and
BitcoinAddressCheckValidator remain unchanged in this batch. Their names
can affect translation contexts, Designer custom widgets, moc, and
metaobject names. A coordinated migration must audit all source, UI,
localisation module catalogues and persisted settings, preserve translated
messages and test the resulting contexts. Do not mass replace Bitcoin
strings, protocol names or copyright. No production gate closed.
Workflow not yet executed at commit time. No consensus or monetary change.
