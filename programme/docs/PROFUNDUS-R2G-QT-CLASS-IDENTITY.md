# PRF-R2G — Qt identity migration, first safe class group

Rename the actual two address validator QObject classes and their constructors,
update GUIUtil consumers and retain C++ source aliases. These validators do
not call tr() or contain UI strings. Their Qt metaobject class names change
intentionally; check any external introspection, designer or translation
catalogue users before closing the gate. Add a targeted Qt test for actual
class names, alias identity and unchanged validation behavior. No address
format or validation algorithm change. Also rename four translation-unit-local
initialization classes without changing the executable or IPC names.

WalletApplication, WalletWindow, AmountField and CurrencyUnits/CurrencyUnit
neutral source aliases are introduced. Their actual legacy QObject types
and translation contexts remain. The shared localisation module, local
catalogues, designer widgets, QMetaObject names, signal/slot signatures,
forward declarations and generated moc/uic output need coordinated audit
before renaming the underlying translated classes. No mass catalogue edits
or claim that translated classes are migrated. Existing translations and
external visible behavior intended to be preserved.

Staged against 7f952eec787e7aea5ddadbdb9b916c18222bb4f5; no GUI build/test executed. Qualify wallet and
non-wallet GUI builds, moc/uic/lrelease, translation loading and actual Qt
test executable. Previous smoke workflow has GUI disabled; it cannot
qualify this change. No change to consensus, monetary rules, Phoenix, or
mainnet activation. No ID gate closed.
