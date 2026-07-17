# BEAST PROC — Ticket V-2608 Final Merge Plan

**Method (2026-07-16).** The controlling specification
(`BEAST_PROC_Master_End_to_End_Odoo_Development_Ticket_V2608_Revised- Final.docx`,
verified content-identical to `docs/handoff/ticket_extracted.txt`, 13,411
lines) was reviewed line by line by ten parallel auditors — sections 1–8,
the seventeen 9.x flows in five slices, sections 10–12 and 13–18, PART 1A
(F.1–F.34) and PART 1B (SA.1–SA.105) — each classifying every normative
requirement against the current 17-module implementation as
IMPLEMENTED / PARTIAL / MISSING / DEVIATES / UI-ONLY. Full per-section
registers are archived in the session scratchpad (`registers/R1..R10`);
this document is the consolidated register and the execution order.

**Merge rule (user directive).** The ticket takes priority over the current
build, EXCEPT specific UI prescriptions — those are adopted only where
flow-necessary.

**Overall verdict.** The platform core is sound: workflow engine +
append-only hash-chained audit + timeline, config maker-checker, approval
matrix + SoD (all 7 seeded pairs), the full PR→award→contract→PO→delivery→
closure chain, sealed-envelope tendering, evaluation immutability,
fast-track + guardian fan-out, semantic reporting layer, and all 40
canonical T-codes with resolving actions. Statuses match 8/10 domains
exactly and the error-message standard matches exactly. The dominant gaps
are: (1) the notification engine is dead code, (2) there is no integration
event backbone, (3) a master-data request family is entirely absent, and
(4) a long tail of blocking validations and governance sub-models the
ticket mandates per flow.

---

## A. EXECUTION BATCHES (ordered; each ends suite-green → commit → dev refresh)

> **PROGRESS (2026-07-17):** Batches 1, 2, 3 and 4 are COMPLETE, Batch 5.1
> landed (suite 365 green, Playwright gate 14/14 per commit). Notable
> platform fixes along the way: the 'returned' record state was
> unreachable through the engine (returns now park the record editable and
> resubmission resumes the SAME instance); the one-award-per-tender SQL
> constraint became a partial LIVE-award index so re-award works; per-
> decision delegation is recognized by the matrix-authority check. In
> Batch 4.4 the standalone technical/commercial PDF reports were folded
> into Batch 7's report catalogue.
>
> **UPDATE (2026-07-17, later):** Batches 5, 6 complete; 7.1, 7.2 slice 1
> (compare/transport/sensitive-access), 7.3 (24-report catalogue +
> execution log), 7.4 (ZHOME KPIs + global search) and 8.1/8.2
> (comments/mentions, doc validation/scan, task delegate/extend) done;
> 8.3 mapped in docs/E2E_SCENARIOS.md. Suite 401 green. REMAINING:
> 7.2 slice 2 (FT policy surface, guardian ack_mode, FT multi-skip +
> Simulate Route, exception-register groups), 7.5 (FD router/crosswalk,
> smart-question resolution, field-definition waiver B-2), and the B-10
> XLSX round-trip decision.
>
> **UPDATE (2026-07-17, final):** 7.5 done (FD source router + crosswalk
> COST-001 fallback, smart-question set resolution, config-fix request)
> and 7.2 slice 2 done (guardian ack_mode any/lead/all + lead constraint
> + per-rule ack SLA, FT `guardian_ack_satisfied`, original-route
> snapshot frozen at approval, read-only Simulate Route + FT-SIMULATE
> audit, exception-register category/root-cause/remediation group).
> Suite 405 green; Playwright gate 14/14. **The merge plan's code work
> is COMPLETE.** Outstanding items are the two user decisions only:
> B-10 (offline XLSX round-trip for templates/bids: build or waive) and
> B-2 (formal `beast.field.definition` model vs documented waiver).

### BATCH 1 — Platform backbone (prerequisite for many flows)
1.1 **Make the notification engine LIVE** — `beast.notification.rule.fire()`
    has zero call sites. Wire it into the engine (WF-ENTER per stage,
    WF-RETURN, WF-DONE), the approvals bridge (APR-REQUESTED/APPROVED/
    REFUSED), award (AWD-APPROVED, exceptional award), FT/guardian
    (FT-GUARDIAN-ALERT), PO (PO-ISSUED, PO-ACK), receipts (REC-CERTIFY),
    budget (BUD-CLEARANCE-NEEDED, BUD-EXTERNAL-PENDING), NCR critical.
    Seed the full §14.2 catalogue: action-required, FYI, WARNING class
    (SLA approaching, reservation/contract expiry, incomplete committee)
    and EXCEPTION class (fast track, override, deviation, <3 vendors,
    exceptional award). [R7#2-3, R8#2]
1.2 **Notification inbox + delivery tracking** — `beast.notification`
    (+recipient rows, read/unread, deep link) fed by fire(); delivery
    attempts recorded per channel (inapp/email; teams stub) so failures
    queue instead of vanishing. [SA.1/SA.2]
1.3 **Integration event backbone** — `beast.integration.event`
    (event_key/idempotency, source/target, payload_hash, status
    Queued→Sent→Failed→Dead-Letter, attempt_count, next_retry, business
    object link) + retry cron + ZINT monitor screen (audit half exists at
    ZAUD01). Route Juro webhook sync + mail dispatch + BP-SEC-001 events
    through it. [§13.1, SA.105, F.34]
1.4 **SLA engine upgrade** — per-company `resource.calendar` (+ holidays)
    replacing the hardcoded Sun–Thu constants; pre-breach REMINDER
    thresholds; multi-level escalation ladder; task priority field.
    [§14.3, R2#8, R1#9]
1.5 **Security-refusal audit** — unauthorized T-code resolve/open emits
    BP-SEC-001 error + SEC audit event. [F.1/3713]

### BATCH 2 — Budget & PR lifecycle controls (flow 9.1–9.3 + SA.22-33)
2.1 Reservation expiry (field + gate at route confirmation/strategy
    completion) and SoD on internal clearance (clearer ≠ requester).
2.2 External reservation indicative before/after balance from prior active
    confirmations; currency equality guard in matching; per-entity/context
    effective-dated budget MODE config (registry row, not one global param).
2.3 Eligible-line MATCH SCORE ranking with recommended-vs-override(+reason,
    logged) in the clearance wizard; Budget-Config task on
    no-active-version block; reconciliation shortfall creates a blocking
    task instead of only raising.
2.4 PR targeted return v2 — persist flagged line/field refs; RE-LOCK
    unrelated content on 'returned'; materiality note. PR amendment /
    version comparison (controlled post-approval amendment with
    reapproval). Governed PR SPLIT action (no partial clearance
    workaround). Apply-Common-Details line wizard; context-flip onchange
    clears incompatible org/event keys.
2.5 **Capex sub-form** (asset class, tag, custodian, location,
    ready-for-use, useful life) on classification + mandatory asset ref at
    receipt certification. [R1#1, R5#3]

### BATCH 3 — Master data request family (SA.11–15, F.3)
3.1 `beast.master.request` — request new Corporate BU / Event / dimension
    value: duplicate check → business owner → FP&A → finance master data →
    PUBLISH creates the FD value; reactivation variant; audit throughout.
3.2 `beast.access.request` — request access to BU/Event with grant/revoke.
3.3 Wire the F.2 buttons on the PR (Request New BU / New Event / Access).

### BATCH 4 — Tender/evaluation/award governance (flows 9.5–9.11)
4.1 Release gates: min-invitations vs snapshot (or recorded exception,
    guardian-flagged), mandatory tender-document checklist, freeze
    technical threshold + scoring scale into the release hash.
4.2 **Bid OPENING ceremony** — dual-control authorization, checksum
    verification against seal, immutable opening log, commercial gate.
4.3 Submission: numeric/totals validation; downloadable validation-error
    report; invitation preview/resend/cancel; invite-by-email + provisional
    vendor onboarding (+dedupe by email/tax id).
4.4 Evaluation: config variance tolerance auto-flagging moderation;
    commercial FX conversion to evaluation currency; BOQ line × vendor
    comparison grid; standalone technical & commercial reports;
    approved-correction reopen.
4.5 Committee/closure pack: conditions/returns spawn SLA+evidence blocking
    tasks; configurable attachment mandate on votes; pack criteria/tasks/
    audit sections; distribution list + per-recipient access/ack log.
4.6 Award: conditions tracker gating contract/PO; first-class NO-AWARD +
    re-award; guardian flag on non-lowest/fast-tracked awards; propose per
    basis (lowest-compliant/best-value); endorsement return/reject; DoA
    decision set extension (conditions/clarification/no-award/delegate);
    open-blocker guard at recommend; per-decision Delegate on approvals.

### BATCH 5 — Contract & PO execution (flows 9.12–9.15, SA.67-81)
5.1 Contract operating-mode selector (juro/internal/external/future/
    po_only); **external contract confirmation** so non-Juro signed
    contracts can pass check_po_gate; exact legal-entity validation +
    scope/rates fields; signed Juro doc stored as controlled document.
5.2 Reviewer work-item kinds (finance/tax/hse/infosec) + gate on open
    reviews; Juro index search wizard; contract lifecycle actions
    (renewal/notice/termination) + expiry/notice cron + ceiling-usage.
5.3 PO readiness rows (price/dates/tax/capex); ack decisions
    (accept/clarify/reject+reason, mobilization date); persisted open
    qty/value balances; Business-Owner completion confirm.
5.4 **PO change-control impact engine** — administrative/material/
    fundamental classification, multi-domain impact assessment
    (budget/contract/award/sourcing/DoA/qualification), fundamental →
    new-PR spawn; award/sourcing integrity + contract-amendment triggers;
    PO cancellation coordination (impact/legal/budget release/residuals
    before close). Unified stage-aware route-change record.
5.5 Closure: authority gate (closeout approver role), open-task/amendment
    check in the checklist, archive on close.

### BATCH 6 — Vendor performance (flow 9.16, SA.83)
6.1 `beast.vendor.improvement.plan` (actions/owners/milestones/monitoring/
    vendor acknowledgement/review outcome) + restriction linkage.
6.2 Scorecard: trigger cron + event hooks (quarterly/anniversary/
    milestone/event/po-closure); assigned-evaluator restriction; evidence
    mandate; versioned locked KPI template; engagement score + risk
    rating; classification changes role-gated; explicit Renew action on
    qualification.

### BATCH 7 — Config center & reporting depth (§11–12, SA.89-104)
7.1 Configuration SIMULATOR (resolver wizard: sample entity/BU/category/
    value/risk/user → resolved fields, stages, owners, approvals, SoD
    conflicts, SLAs, notifications, report access).
7.2 Version COMPARE (side-by-side rule diff), export/transport package
    (IDs+deps+checksums), sensitive-config access audit, status set
    reconcile (published↔Active, add closed), fasttrack policy config
    surface, guardian ack_mode (any/lead/all) + lead guardian + per-rule
    SLA, FT structured multi-skip/parallel selection + Simulate Route +
    original-route snapshot, structured exception-register field groups.
7.3 Reporting: seed the 24 named reports (+delivery/task/management
    datasets, category taxonomy); builder depth (parameters, governed
    calculated fields, per-field format/drill, recurring schedule +
    distribution + failure owner); report execution/export log model +
    auditor viewer; restricted-field-strip audit; query limits with
    auto-async fallback; engagement 360 + domain 360 selector.
7.4 ZHOME: missing KPIs (Pending Budget Resolution, Open POs + aging,
    Committed Spend, SLA Compliance), monetary rollups, Active-Contracts
    tile fix; dashboard controls (global search across PR/PO/vendor/
    contract/tender/award, filters, refresh timestamp, saved variants);
    Change-Role switch.
7.5 FD router: source-mode (odoo/fd-master/crosswalk) + crosswalk engine,
    Request-Config-Fix task action, rule-explanation panel; smart-question
    sets resolvable by category/context/config; beast.field.definition
    (or formal waiver, see B-2).

### BATCH 8 — Collaboration & docs polish
8.1 `beast.comment`/`beast.mention` + convert-to-task + vendor-visible
    flag (ticket bans stock chatter as the collaboration surface).
8.2 Document validation_status + virus_scan_status; task assignment
    history + delegate/extend actions.
8.3 Map the 23 mandatory E2E scenarios to named tests; fill missing ones.

---

## B. DEVIATIONS REQUIRING SIGN-OFF (ticket text vs deliberate build decisions)

| # | Ticket says | Build does | Recommendation |
|---|---|---|---|
| B-1 | §3/§1 [107] exact ECC GUI shell (menu bar, command bar, left tree, status bar) — "non-negotiable" | Client decision D6: standard Odoo Enterprise UI + tokens/theme | KEEP build (user's merge rule: UI-specific unless flow-necessary); record sign-off |
| B-2 | §6 [345] `beast.field.definition` config model | fields_view_get + fd.dimension registry (imperative) | Implement lightweight model in Batch 7.5 OR sign a formal waiver |
| B-3 | 9.13 [2248-2255] PO-level approval route | Client decision D9: all approvals at PR; PO has issuer gate only | KEEP build; record sign-off |
| B-4 | SA.67-69 clause review / redline / signatory route in BEAST | D8/R-004: Juro owns authoring, redlines, signature | KEEP build; external-confirmation path added in Batch 5.1 covers non-Juro mode |
| B-5 | §18.2 config statuses Draft/Under Review/Approved/Active/Superseded/Closed | draft/validated/simulated/under_review/approved/published/superseded | Map published↔Active + add closed (Batch 7.2) |
| B-6 | §6 [349] sod.rule with role_a/role_b columns | action-pair rules matched per acting user (stronger) | KEEP engine; add optional role columns for reporting only |
| B-7 | §7 [361-386] single timeline event table w/ hash | timeline + hash-chained audit split (two tables) | KEEP split; add source/target object linkage (Batch 8) |
| B-8 | PR status list (16 states) | +doa_approval (user-directed extension, 2026-07-16) | KEEP; document as approved extension |
| B-9 | PART 1B: 105 fine-grained ZBP_* screen codes | 40 workbench T-codes covering the same surfaces | KEEP coarse codes; alias table only if audit requires |
| B-10 | 9.6/9.7 offline XLSX round-trip for templates/bids | online portal only | DECISION NEEDED: build XLSX export/import (substantial) or waive |
| B-11 | PART 2A 46-role catalogue | 22 role groups | Extend only where a flow demands a distinct authority; else map |
| B-12 | §16 progress-record model, §17 cutover scripts | documentation artifacts | Treat as docs, not code |

---

## C. STATUS SUMMARY BY TICKET SECTION

- §1–2 principles: largely IMPLEMENTED (capex [461] the notable MISS → 2.5)
- §3 UX shell: DEVIATES per D6 (B-1)
- §4 architecture/systems of record: IMPLEMENTED
- §5 roles/SoD: IMPLEMENTED (stage reviewer/escalation columns → 1.4/7.2)
- §6 config engine: IMPLEMENTED core; simulator/compare/transport → 7.1/7.2
- §7 common services: IMPLEMENTED core; comments model + doc fields → 8
- §8 data model: IMPLEMENTED except capex + field.definition
- §9 flows: 9.1-9.4 strong (gaps → Batch 2), 9.5-9.9 strong (→ Batch 4),
  9.10-9.13 strong (→ Batches 4/5), 9.14-9.17 strong (→ Batches 5/6)
- §10 fast track/guardian: core IMPLEMENTED; config/ack-mode/register
  structure → 7.2
- §11 config center: lifecycle IMPLEMENTED; simulator+compare+transport →
  Batch 7
- §12 reporting: semantic layer IMPLEMENTED; catalogue/builder/audit
  depth → 7.3
- §13 integrations: Juro bridge live; EVENT BACKBONE MISSING → 1.3
- §14 notifications/SLA: engine DEAD → 1.1/1.2/1.4
- §15 dashboards: tiles partial → 7.4
- §16–17: documentation + test-mapping → 8.3
- §18 appendices: T-codes 40/40 ✓, error standard ✓, statuses 8/10 ✓

Execution starts with Batch 1 (this session). Every batch lands with the
full 17-module suite green, one commit per numbered item where separable,
and a beast_dev upgrade so testing continues throughout.
