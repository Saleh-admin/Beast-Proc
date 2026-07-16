# Register — flows 9.14–9.17 (agent 5)

TOP GAPS:
1. [2836] Closure authority not enforced — any user can close a ready procurement file; add config-driven Closeout Approver role gate on action_close.
2. [2687/2717/2718/2720] Vendor performance thin — no beast.improvement.plan (+actions/owners/milestones/vendor-ack/review), no engagement score/risk rating, no versioned locked KPI template, no vendor acknowledgement.
3. [2414] Capex asset fields not blocking — asset_ref captured but never required; add Capex detection + mandatory asset ref at certification.
4. [2539/2578] Change classification (administrative/material/fundamental) missing; fundamental change cannot force new PR/sourcing.
5. [2693] Assigned-evaluator restriction missing on scorecards (any user can score).
6. [2667] Scorecard auto-launch triggers unwired (only serious_ncr; quarterly/anniversary/milestone/event/po_closure never fire) — cron + hooks.
7. [2807/2831] Closure checklist ignores open amendment/PR-reapproval tasks.
8. [2683] Classification changes (preferred/approved/improvement/removal) ungated — only restriction/suspension HoP-gated.
9. [2402/2406] No persisted open qty/value balances on PO control; completion auto-fires without Business-Owner confirm.
10. [2554/2555] Amendment doesn't re-validate award/sourcing integrity nor trigger contract amendment.

SECONDARY:
- [2386] milestone lacks sla_hours.
- [2394] no return-for-correction receipt outcome (NCR is the path — document or add).
- [2398] no structured KPI-result capture on milestone.
- [2412] value ceiling (not just qty) at receipt.
- [2527] NCR lacks type + value + open-evidence fields.
- [2531] no structured impact assessment on NCR.
- [2438] no distinct approve step on service completion cert.
- [2827] no archive (active=False) on close.
- DEVIATES: beast.odoo.status.snapshot (computed + timestamp only, no history), beast.po.amendment (revision mechanism instead), beast.corrective.action (NCR fields).

IMPLEMENTED highlights: receipt outcomes incl. conditional, receiver SoD, qty cumulative gate, rejection reason + certify evidence, revision immutability, beyond-tolerance → PR re-approval + guardian, NCR lifecycle + serious→scorecard + closure evidence, invoice read-only categories + payment state + refresh audit, closure gates + pack + reservations release + quarterly aging cron.
