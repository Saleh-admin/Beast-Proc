# Register — flows 9.5–9.9 (agent 3)

TOP GAPS:
1. [1290/1391/1426] Offline XLSX round-trip absent (response template export/import, bid workbook, downloadable error report).
2. [1532] Automatic score variance/tolerance detection missing — moderation purely chair-manual; add config tolerance + auto-flag forcing moderation.
3. [1267] Minimum-qualified-vendor count not enforced at tender release (only ≥1 invitation vs min_invitations snapshot).
4. [1671] Apple-to-apple BOQ×vendor comparison matrix missing (ranking is per-vendor summary only).
5. [1268] Mandatory tender documents presence check missing at release.
6. [1108] Provisional-vendor email-invite intake missing in BEAST (external portal only; no audited provisional-create + token).
7. [1540/1573/1679] Standalone technical & commercial evaluation reports missing (only combined closure pack).
8. [1406] Numeric/totals validation at bid submit missing in _validate_payload.
9. [1248/1571] Technical threshold & scoring scale not frozen into release hash (param/​hardcoded).
10. [1426/1710] Downloadable validation-error report + approved-correction reopen path missing.

SECONDARY:
- [1104] contacts/AVL projection on vendor selection.
- [1126] provisional dedupe by email/tax-id.
- [1127] invitation token unused (wire deep-links or drop).
- [1150] delivery/open notification events not explicitly audited.
- [1152] below-floor exception not guardian-flagged.
- [1240] template calculations (computed fields) unsupported.
- [1252/1266] committee constitution not required at release (staged model — decide).
- [1256] invitation date + BAFO round fields missing on tender.
- [1663] normalization is single price + notes, not structured worksheet.
- [1667] commercial scoring = price-ratio engine, not committee scores path.
- [1687] commercial deviations/conditions register missing.
- [2426-like] sub-transaction visual-state timeline is engine-side only.

IMPLEMENTED highlights: QUO-001 gates everywhere, restriction blocks, release freeze+hash+addendum-only, envelope separation (template/submission/evaluation), weights=100, clarifications portal-only + equal publication, sealed immutability + version chains, late-bid controlled, COI + assignment guards, mandatory reasons/evidence, moderation append-only, commercial opening SoD + qualified-only, combined weights config + basis, closure-pack drill.
