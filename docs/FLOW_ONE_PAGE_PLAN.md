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

## Bucket list — UI/UX comparison & remediation project (user request 2026-07-16, **PASS 1 DONE** — see docs/UIUX_VISUAL_REPORT.md; remaining passes listed there)

Full visual remediation of every BEAST PROC screen against the approved
reference UI in the handoff blueprint (Ticket §3 UX/ECC Standards, PART 1A
screen build script F.1–F.34, PART 1B Complete Screen Atlas / SA.1–SA.105
coverage matrix). Backend logic and workflows are DONE and must not be
rebuilt — this is presentation only.

Approach (agreed):
1. Drive the app with Playwright; screenshot every implemented screen at a
   consistent desktop resolution (harness already exists from the tour
   recording: tools-side login/warm-boot pattern).
2. Screen-by-screen gap analysis BEFORE code: shell, header/command bar,
   navigation, object-page structure, tabs, form grouping, field alignment
   and density, tables/worklists, status indicators, timeline/"YOU ARE HERE
   NOW", search/filter/report layouts, button hierarchy, empty/loading/
   validation/error states.
3. Build a reusable BEAST design system in beast_proc_theme (design tokens:
   typography, spacing, colors, borders; shared components: form controls,
   buttons, status badges, tabs, tables, toolbars, search-help dialogs,
   timelines, messages/alerts) — never style screens independently; native
   Odoo components first, extended consistently.
4. No business logic in XML/CSS/JS; no breakage of models, permissions,
   actions, workflows or the automated suite (273 green).
5. Verify each updated screen in the browser; add Playwright
   screenshot-based regression tests for the critical screens.
6. Document unavoidable Odoo-platform differences.
7. Deliverable: browser screenshots of the updated implementation + a final
   visual comparison report (screen · original issue · reference behavior ·
   implemented correction · remaining limitation · evidence).

UI rules to honor: dense-but-readable enterprise layout; consistent field
widths/alignment; clear separation header/actions/workflow/content/audit;
primary vs secondary vs destructive button hierarchy; no oversized cards or
whitespace deserts; key transaction info visible without scrolling; tables
with filtering/grouping/sorting/column selection/drill-down; timeline,
status and current responsibility immediately understandable; validation
messages state problem + required action; desktop enterprise is the primary
target. Retain the approved SAP ECC-style visual language while behaving
like a coherent modern Odoo application.

## Bucket list — UX corrections batch (user request 2026-07-16, NOT STARTED)

1. **Budget-check verdict as an alert/popup** — when the Budget Validation
   Engine blocks (or warns), surface it as a dialog/alert at the moment of
   action, not only in the Budget Validation tab. **DONE** (display
   notification on Validate Budget, sticky on non-pass; blocking verdicts
   were already popups via BUD-001; budget lines/reservations color-coded
   with live availability).
2. **Approval matrix org scope = hr.department** — the matrix org/department **DONE** (department participates in resolution; shown on matrix views).
   scope becomes an hr.department m2o and participates in resolution (a row
   applies only when the PR's department matches, empty = all). Note: the
   PR's own department is already hr.department; the matrix bridge has a
   department_id column but resolution still matches the org_unit_ref char.
3. **Role-based self-assignment on approvals** — beyond the existing **PARTIAL**: role-based rows (approver_group_id) already let ANY role member decide in single mode — a dedicated claim/assign-to-me mechanic remains open.
   approver-role resolution (approver_group_id), unassigned/open approval
   "tickets" should be visible to every member of the role with a CLAIM
   action, so people can assign themselves.
4. **Color-code open vs closed tickets** — list decorations everywhere **DONE** (PR list: bold in-flight / muted closed / colored terminal states; reservations + confirmations colored by state).
   requests/PRs appear: open/in-flight vs decided/closed at a glance.
5. **PR form header** — the header (h1) shows the PR sequence number only; **DONE**.
   requester moves down to a normal grouped field (today it renders as an
   oversized sub-header).
6. **context_type → "Business Line"** — rename the field label and make the **DONE** ("Corporate (day-to-day operations)" / "Event production").
   two options self-explanatory (e.g. "Corporate (day-to-day)" vs
   "Event production").
7. **Validate Budget button visibility** — hidden in draft; appears from
   submission onward (when a verdict is actionable).
8. **Attachment tally** — the four sourcing-pack document slots must count **DONE** (slots register as controlled documents on upload; counter live).
   into the PR's Documents smart button / attachment o2m (uploads currently
   register as controlled documents only at submission).
9. **beast.budget.version defaults** — visible default values for `code`
   and `name` (e.g. FY-based suggestion) so new versions never start blank.
   **DONE** (delivered with the budget-line auto-generation batch).

## Bucket list — auto-generated budget lines from the reservation (user request 2026-07-16, **DONE — commit follows this doc update**)

Replace hand-built budget lines with FIND-OR-CREATE from the clearance
coordinates, driven by budgetary positions:

- On beast.budget.reservation: user picks GL and/or AA level 1 / level 2 +
  period. The system first MATCHES an existing beast.budget.line; only when
  nothing matches does it materialize one.
- Auto-generated line: name composed from budgetary position + analytic
  codes + FY; analytic accounts attached below; period set.
- Planned AMOUNT never comes from the reservation itself (no circular
  self-funding): it pulls from the governing Odoo crossovered.budget line —
  resolved GL → budgetary position (account.budget.post) → Odoo budget line
  for that analytic + period. No Odoo budget → fall back to the external
  attestation path (unchanged gate), or explicit FP&A amount entry.
- Budgetary-position side benefits to wire in: "unbudgeted GL" legality
  check (no position contains the GL → warn/block per ZBUD02 policy);
  actuals attribution stays automatic once mapped.
- Governance: line-materialization audited (BUD-LINE-AUTOCREATE); optional
  maker-checker toggle in ZBUD02 for newly created lines; duplicate
  prevention via match-first.


## Bucket list — items added 2026-07-16 (second batch)

- **External budget evidence mandate** — **DONE**: with
  `beast_budget.external_evidence_required` = True (ON in dev), external
  clearances demand an uploaded evidence document, the confirmation opens
  PENDING and routes to a configurable approver group
  (`beast_budget.external_approver_group`, default Budget Approver); the
  reservation stays draft (gate blocks) until approval; rejection voids it.
  Mandate off = historical direct clearance (shipping default for
  compatibility). The old always-optional evidence field is now the mandated
  document.
- **Per-role launchpad** — **DONE**: BEAST PROC → My Launchpad — every
  screen the user's roles allow, as cards resolved through the same
  server-side T-code gating as the palette, plus a "My Reports" section
  (published reports, report security governs).
- **Journey sidebar** — **DONE**: the YOU ARE HERE NOW timeline is a sticky
  right-hand rail on the PR (Phase A2), with the Next-Action banner (Phase
  A1) at the top of the form stating who acts next and what blocks.

## Remaining open (not executed in this pass)
- UI/UX comparison & remediation project (full Playwright visual pass) —
  large, staged separately.
- One-page flow phases B/C/D items 4-12. **ALL DONE 2026-07-16** (suite
  301 green): sourcing panel on the PR (proxied case actions), approver
  to-dos land on the PR, pre-submission checklist, DoA preview,
  targeted refusal wizard (correction + return stage), catalogue
  follow-up loop (one-click request + similar-item hints), post-award
  panel (POs/invoice status/receipt progress), vendor snapshot chips
  (invitations + award lines), cycle-time chips on the journey rail.
- Claim/assign-to-me mechanic on role-based approvals (see item 3). **DONE** (Claim / Release Claim on BEAST requests, single-mode role tickets; claimed-by tracked; released members blocked with a clear message). **EXTENDED 2026-07-16**: claiming is now MANDATORY for unassigned multi-member role tickets — decision buttons hidden and server-refused until claimed (assigned-approver-only decisions).

## Bucket list — items added 2026-07-16 (third batch, ALL DONE + MoF)

4. **MoF static/dynamic value groups + department + specificity** — **DONE**:
   rules pick a value group; STATIC fixes one account of the group and
   auto-sets it on matching PRs (live onchange + submission); DYNAMIC keeps
   the domain behavior; department condition added (hr.department); value
   resolution is MOST-SPECIFIC-WINS (global < applicability <
   applicability + department), strictness merge unchanged.

1. **Approval-matrix config surface + claim semantics** — **DONE** — make ZAPR01 clearly
   express EITHER a role OR a named approver (constraint), change
   `beast.approval.matrix.mode` default from `sequential` to `single` (two
   approvers on one stage were silently becoming a required chain instead of
   a claimable pool), auto-stamp `claimed_by_id` on single-approver requests
   (named user → visibly assigned), and seed ACTIVE demo rows exercising all
   three semantics (claim pool / assigned user / sequential chain) with the
   role assignments to back them.

2. **Sourcing workbench optimization (procurement)** — **DONE**:
   per-category assessment (worst category decides market depth, frameworks
   must cover all categories, anti-splitting on shared categories);
   best-framework ranking (headroom/expiry/vendor score); SAR conversion
   once SAR is an active currency (R-011); route deviation authority via
   ZAPR01 stage_code 'route_deviation' (HoP fallback); category-affinity
   buyer assignment; anti_splitting_policy param warn|block.

3. **Framework coverage ↔ Juro link** — **DONE** (user: integration exists,
   map it): beast.contract.index gains agreement_type; a FRAMEWORK
   agreement reported SIGNED by Juro derives/refreshes an ACTIVE
   beast.framework.coverage row (vendor/company/validity/ceiling from the
   contract, categories from the PR lines, idempotent per contract,
   INT-JURO-COVERAGE audited). Still open: wire consumed_amount to
   call-offs (later phase).
