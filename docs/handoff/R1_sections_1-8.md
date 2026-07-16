# Register — sections 1–8 (agent 1)

TOP GAPS:
1. [461] Capex classification (asset class/tag/custodian/location/ready-for-use/useful-life) MISSING entirely — protected Capex sub-form triggered on capex classification.
2. [345-346] beast.field.definition model MISSING — field label/mandatory/visibility/help governed imperatively (fields_view_get + fd.dimension), violates configuration-first. Implement or formally waive.
3. [291/343/104] beast.workflow.stage lacks reviewer/delegate/escalation-owner/action_set/reapproval-trigger columns.
4. [379] No source_object/target_object linkage on timeline/audit — cross-record traceability missing.
5. [171-184] Generic per-transaction "Check" (validate-without-commit) action missing; material-change → reapproval/rebudget/re-tender triggers missing (change control = frozen-content-only).
6. [401-408] beast.document missing validation_status + virus_scan_status fields.
7. [349-350] beast.sod.rule has no role_a/role_b columns (user-based matching) — DEVIATES from spec schema; reconcile for reporting.
8. [361-386] Timeline event fields split across timeline+audit tables; timeline row lacks action_code/old-new/hash — DEVIATES; confirm or unify projection.
9. [395/390] beast.task missing priority + reminder fields; mention→task conversion absent.
10. [107/139/144-155] Full ECC shell (menu bar/command bar/left tree/status bar) MISSING via client decision D6 — UI-ONLY low priority BUT ticket calls it non-negotiable; needs explicit sign-off of the conflict.

SECONDARY:
- [318-333] FIELD config area has no model (7 of 8 areas covered).
- [292] delegation approval step thin.
- [447] service entry folded into receipt — verify service-completion coverage.
- [127] verify evaluation ranking exposes calculation basis.

IMPLEMENTED highlights: 17-module architecture, config lifecycle + maker-checker + checksum, version preservation, SoD engine + all 7 seeded pairs, 22 roles, record rules + envelope security, audit hash chain + verify cron, document controls (type/envelope/version/expiry/confidentiality/sha256/access log/stage lock), master data models complete incl. before/after balances, dimension relabeling, capex EXCEPTION noted above.
