# Register — flows 9.1–9.4 (agent 2)

TOP GAPS:
1. [994] Reservation-not-expired check MISSING — no expiry on beast.budget.reservation; add expiry field + gate at route confirm/strategy complete.
2. [1017] Mini-competition route MISSING — ROUTES has framework_calloff only; AC demands distinct calloff vs mini-competition outcomes (framework with ≥N vendors → mini-comp).
3. [969] Sourceability clarification loop MISSING — targeted clarification on sourcing case, minor clarification preserves reservation.
4. [712/734] Targeted return reopens WHOLE record; no material-change reapproval — persist flagged line/field refs, re-lock unrelated content (beast_pr.py:804-812).
5. [876] External/provisional reservation before/after balance never set (beast_budget.py:622-633) — compute indicative balance from prior active confirmations.
6. [824/850] Budget mode is one global param (not per entity/context/date); no currency/context equality gate in matching.
7. [852/992] No SoD on internal clearance (clearer≠requester); no dedicated sole-source justification gate.
8. [701] Pre-deadline SLA REMINDERS missing — cron only escalates after breach (beast_task.py:143-168).
9. [566] Smart questions static per item, not dynamic by category/context/config.
10. [606/844] apply-common-details line wizard missing; budget reconcile shortfall raises instead of creating blocking reconciliation task.

SECONDARY:
- [556] no onchange clearing incompatible values when context flips.
- [579] user AUTHORIZATION to org/event value not verified at submit.
- [735] delegation/escalation not surfaced as timeline nodes.
- [965] category_manager_id not auto-assigned at intake.
- [973] framework coverage lacks rate schedule + explicit context.
- [977] route recommendation ignores complexity/risk/recurrence.
- [1018] category correction doesn't reload templates.

IMPLEMENTED highlights: context XOR, catalogue availability, request→task+SLA+audit, submit validations+snapshots, dimension relabel/hide, matrix resolve incl. delegation windows, SoD self-approval, targeted refusal wizard, internal/external clearance + evidence mandate, all-or-nothing, duplicate guard, version preservation, anti-splitting, market validation, route deviation authority.
