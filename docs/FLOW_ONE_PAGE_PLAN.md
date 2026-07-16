# One-Page Flow — Assessment & Execution Plan (DECISION PENDING)

**Status:** proposal only — nothing below is implemented. Prepared 2026-07-16
after the consolidation commit (`d813b2c`: approvals surfaced + decidable on
the PR, request → PR redirect, Advance Stage button).

## Where the flow stands (assessment)

The PR is now the anchor: submit, advance, see every approval, approve/refuse,
count budget reservations, documents and audit — all on one form. What still
forces a user OFF the page: clearing budget (ZBUD01), driving sourcing (case
screen), seeing what happens after contracting (PO/receipt/invoice screens),
and knowing *what to do next* when a gate silently waits (the #1 usability
killer in approval workflows). From a procurement-practice standpoint the
remaining gaps are: no forward visibility of the DoA chain, refusals lose
their correction context, free-text lines create cataloguing debt with no
follow-up loop, and no cycle-time signal (the metric procurement teams manage
by).

## Execution plan (phased; each phase independently shippable)

### Phase A — the page answers "what now?" (quick wins, ~1 day)
1. **Next-Action banner**: computed strip at the top of the PR — who acts
   next and what blocks ("Waiting on Budget Approver — no cleared
   reservation: 0 / 80,000 SAR"). Reads stage + gate states; pure UX.
2. **Journey sidebar** (user request 2026-07-16): the YOU ARE HERE NOW
   timeline becomes a persistent right-hand-side journey panel on the PR —
   a vertical stage rail pinned to the right edge of the screen (stages,
   who owns each, elapsed time), always visible while scrolling — instead
   of a widget buried in a tab.
3. **Clear Budget from the PR**: at `budget_check`, a button opens the
   existing clearance wizard pre-filled with the PR and amount. BUD-001
   all-or-nothing gate untouched.

### Phase B — no page-hopping on the happy path (~2 days)
4. **Sourcing panel on the PR**: embed the sourcing case (recommended route,
   basis, Assess → Confirm → Complete buttons) in a Sourcing tab. Direct-low
   becomes genuinely one-page from draft to awarded.
5. **Approver deep-links**: the activity/notification an approver receives
   points at the PR (not the request). Pairs with the on-page Approve.
6. **Pre-submission checklist**: live computed checklist (context, org,
   dimensions, documents, lines, smart questions) shown while drafting, so
   users fix problems before Submit instead of via error roundtrips. The
   server validations remain authoritative.

### Phase C — decision quality (procurement best practice, ~2 days)
7. **DoA preview**: show which approval chain the current total triggers
   ("500k+ → sequential: Budget Approver, Head of Procurement") by reading
   the matrix live — expectation management before submission.
8. **Targeted refusal**: Refuse opens a wizard demanding the correction
   instruction and the stage to return to (Ticket 9.2 targeted-return
   semantics) instead of the generic return-to-start.
9. **Catalogue follow-up loop**: free-text lines get a one-click "Request
   cataloguing" (creates the beast.catalogue.request from the line) and
   fuzzy item suggestions while typing — burns down needs-cataloguing debt.

### Phase D — downstream visibility & metrics (~2 days)
10. **Post-award panel**: PO(s), receipt progress and the read-only invoice
    status surfaced on the PR once contracted (the data exists in
    beast_proc_po / beast_proc_delivery).
11. **Vendor snapshot**: qualification / restriction / rolling score chip
    wherever a vendor enters the flow (tender invitations, award lines).
12. **Cycle-time chips**: per-stage elapsed vs SLA on the timeline
    (submitted→approved days etc.) — the KPI procurement teams manage by;
    data already lives in the timeline events.

## Guardrails (unchanged by all of the above)
Engine remains the sole state mutator; approval decisions keep re-validating
SoD + matrix authority; protected stages, budget gate, seal/envelope rules and
the audit chain are untouched. Everything here is presentation and
navigation over the existing controls.

## Suggested order if approved
A (1–3) → B (4–6) → C (7–9) → D (10–12). Each phase ends with the full suite
green + beast_dev upgrade, one commit per phase.
