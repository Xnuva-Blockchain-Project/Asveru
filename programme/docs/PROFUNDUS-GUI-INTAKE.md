# PRF-F initial GUI corrections (issue #2)

Mining presentation only: worker spin box uses its native style height and fixed vertical policy. Chart label margins use current font metrics instead of fixed 65-pixel left gutter; time labels avoid overlapping in narrow windows. Axis, current, average and peak rate use adaptive decimal SI units (H/s through TH/s). Raw measurements, worker settings, permission checks and accepted-block accounting are unchanged. Tests added to existing Qt suite for rate formatting and existing Princeps unit invariants.

Princeps already exists in Phoenix display unit names; the plural Principes is documented as terminology. Preserve stable unit identifiers, QDataStream mapping, decimal factors, wallet settings and amount parsing. No change to the current fixed unit labels is made here.

Native Qt build and actual screenshots/resize checks remain pending. Verify enabled/disabled workers, high DPI, narrow/wide windows and low/high rates; visual acceptance cannot be inferred from source review alone. Translation extraction and catalog review pending. No issue closure or production release.
