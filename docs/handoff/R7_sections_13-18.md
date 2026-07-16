# Register — sections 13–18 (agent 7)

TOP GAPS:
1. [3311-3331] beast.integration.event model entirely MISSING (event_key/source-target/payload_hash/status queue/retry/dead-letter/attempts/business link) — backbone of §13.
2. [§14] Notification engine DEAD CODE — fire() has zero call sites; all 8 seeded NTF rules inert. Wire fire() at workflow/approval/award/receipt/guardian transitions.
3. [3339-3351] NTF catalogue incomplete — Warning + Exception classes unseeded; Action-required/FYI cover ~6 of ~20 events (missing vendor-invited, PO-issued, receipt-completed, scoring, clarification, contract-review, SLA-approaching, reservation/contract expiry, incomplete committee, failed integration, <3 vendors, exceptional award...).
4. [3303-3306] Email deep-link/Teams delivery + fallback channel + admin queue absent.
5. [3369-3384] ZHOME KPIs incomplete: Pending Budget Resolution, Open POs+aging, Committed Spend, SLA Compliance MISSING; Active Contracts + FT tiles deviate; counts only, no monetary values.
6. [3385-3391] Dashboard controls missing: global search, filters, refresh timestamp, charts, saved variants.
7. [3353-3359] SLA engine: hardcoded Sun–Thu (no resource.calendar/holidays/per-entity), no pre-breach reminders, single-level escalation, no delegation/OOO, no aging metric.
8. [3291-3298] Odoo Purchase reconciliation layer + account.move invoice-status reader… (NOTE: invoice status reader EXISTS in beast_proc_delivery/po_control_ext — agent may have missed it; verify before acting).
9. [3623] Config status set deviates (missing Active/Closed; extra validated/simulated/published) — reconcile mapping.
10. [3299-3302] Juro webhook side shallow (state draft/published/unpublished; no retry).

NOTES:
- §18.1 T-codes: ALL 40 seeded, all actions resolve — clean.
- §18.3 error standard: exact match.
- §18.2 statuses: 8/10 exact; PR has extra doa_approval (documented extension).
- §16 progress record + §17 cutover = documentation artifacts, low code priority.
- 23 mandatory E2E scenarios: map each to a test id (partial coverage today).
