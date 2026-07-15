# Master Ticket V-2608 — Structured Digest

Digest of `ticket_extracted.txt` (13,412 lines, extracted from the Master Ticket docx). Line references point into that file for deep lookup during implementation. The Ticket is authority level 3 (below client decisions D1–D10 and law/policy).

## 1. Document structure (line refs)

Main blueprint:
- §1 Executive Summary/Scope — L84 · §2 Global Design Principles — L111 (2.1 Protected Invariants L134) · §3 UX/ECC Standards — L137 · §4 Architecture/Systems of Record — L186 · §5 Roles, Security, SoD — L242 (5.2 SoD L295) · §6 Configuration/Workflow/Rules — L313 (6.2 tech model L334) · §7 Common Transaction Services — L352 (7.1 Timeline L353) · §8 Master Data Model — L410 (8.2 Financial L456) · §9 Flows 9.1–9.17 — L463–2861 · §10 Fast Track/Guardian — L2862 · §11 Configuration Center — L2973 · §12 Reporting — L3081 · §13 Integrations — L3282 (13.1 event model L3311) · §14 Notifications/SLA — L3333 · §15 Dashboards — L3361 · §16 Workplan — L3393 (16.2 build sequence L3421) · §17 Testing/Acceptance — L3465 (17.2 E2E L3487, 17.3 DoD L3511) · §18 Appendices — L3535 (18.1 T-codes L3536, 18.2 Statuses L3619, 18.3 Error standard L3642).

Supplements:
- PART 1A Screen build script F.1–F.34 — L3664–5559
- PART 2A: Canonical Role Catalogue (~48 fine-grained roles) L5617, Email templates L5666, Report catalogue L5699, UAT scenarios L5723, **SA.1–SA.105 screen coverage matrix** L5774–6438
- PART 1B Complete Screen Atlas (per-SA specs) — L6439–11984
- PART 3A Catalogues — L11985: A. Notification/Task catalogue NTF-001…054+ L11987 · B. Email templates BP_* L12510 · C. Ready reports ZREP-*/ZREP-360-* L12527 · D. Immutable Audit Event Catalogue AUD-<family>-nnn (~60 codes, families AUTH…INT) L13013 · E. Technical model supplement L13203 · F. Final acceptance checklist (26 items) L13371 · Open decisions L13398.

## 2. Roles & SoD

**22 canonical roles (§5):** Requester · Business Approver · Procurement Buyer · Category Manager · Head/Director of Procurement · FP&A Reviewer/Budget Approver · Tender Administrator · Bid Opener · Technical Evaluator · Commercial Evaluator · Committee Chairperson · Committee Secretary · Award Approver · Legal/Contract Manager · PO Approver/Issuer · Goods Receiver/Service Entry Owner · Vendor Performance Owner · Emergency Fast Track User · Overrider · Guardian (≤3 named users/rule) · System Administrator · Auditor. (Expanded ~48-role catalogue at L5617 for fine-grained screen access.)

**SoD seed rules (§5.2):** requester-approves-own-PR → block/reroute · preparer-opens-own-bid → block, require Bid Opener · tech-evaluator-sees-price-pre-lock → hide + log attempt · evaluator-edits-other's-score → block (Chair may request moderation, never overwrite) · buyer-sole-final-award-approver → block · FT-user-is-sole-Guardian → warn/block unless approved exception · config maker publishes own sensitive change → block.

## 3. Flows 9.1–9.17 (one line + key control each; full detail at line refs)

| Flow | L | Essence | Hard controls |
|---|---|---|---|
| 9.1 PR capture | 468 | One Corporate XOR Event context; catalogue multi-select; smart questions; derived financial mapping; submit freezes snapshot | Exactly one context; no unresolved catalogue request; mandatory questions/docs; submission freezes catalogue/question/config versions |
| 9.2 Business approval | 611 | Matrix-resolved approver; Approve/Return(line-targeted)/Reject | No self-approve; material change → reapproval; targeted return doesn't reopen unrelated data |
| 9.3 Budget | 738 | Internal or external mode → same "Cleared" outcome; full-amount all-or-nothing; reservation official/provisional | **No partial clearance**; duplicate/concurrent reservation check; PR keeps original budget version |
| 9.4 Sourcing route | 879 | Engine recommends route (value/urgency/coverage); framework priority; deviation = reason + approval | Anti-splitting; min qualified vendors (default 3); recommendation shows rule basis |
| 9.5 Qualification/invitation | 1020 | AVL check; provisional vendor onboarding; min-count exception via Head of Procurement | Only qualified vendors; restricted/suspended blocked; invite events tracked |
| 9.6 Tender prep/release | 1154 | Versioned response templates; envelope assignment; committee+COI; freeze at release | Weights=100; no commercial fields in technical envelope; addendum required to change released content |
| 9.7 Bid submission | 1295 | Acknowledge → clarify (portal only, equal answers) → structured response → seal on submit → deadline close | Sealed/immutable final; versioned revisions; BEAST clock late rule |
| 9.8 Technical evaluation | 1434 | COI before access; independent scoring w/ reason; variance → moderation (originals kept) | No commercial data visible; evidence for disqualification/extreme scores; quorum |
| 9.9 Commercial/combined | 1575 | Open only qualified vendors; normalization (documented); combined ranking visible basis | Opening event immutable; no post-release weight changes; arithmetic reconciles |
| 9.10 Committee/closure pack | 1713 | Quorum (3/5/7 configurable, odd recommended); vote w/ mandatory reason; Chair endorses, can't replace votes; pack frozen | Abstain-for-conflict; attachment mandates; distribution access-logged |
| 9.11 Award | 1856 | System proposes basis, **never auto-awards**; non-lowest justification mandatory; BAFO/split (allocations=100%); DoA approval; immutable award record | Budget fully cleared; vendor qualified/unrestricted; conditions become blocking tasks |
| 9.12 Contract/Juro gate | 2008 | Formal-contract triggers (>SAR 5M, >12mo, multi-event, recurring, framework, vendor request, legal call); coverage validation; **PO blocked until signed** | Coverage exact match (not keyword); FT may parallelize reviews, never bypass signature |
| 9.13 PO | 2153 | Readiness checklist → PO draft from frozen references (no retyping) → **procurement-only issuance** → vendor ack | Per D9: no PO approval cycle; readiness + gate + issuer group only |
| 9.14 Delivery/GRN/service | 2297 | Execution plan; GRN full/partial/rejected/conditional; service entry; milestone evidence; operational completion | Receiver authorization; qty/value ≤ permitted; Capex asset fields; no completion with open critical milestone |
| 9.15 NCR/amendment | 2442 | NCR severity/evidence; impact assessment; administrative vs material vs fundamental change; new PO version, original immutable | No informal material change; beyond-threshold → higher authority (per D9: PR re-approval); severity drives Guardian alert |
| 9.16 Vendor performance | 2582 | Trigger-based scorecards; weighted criteria (=100); engagement + rolling scores; classification Preferred→Removal | No self-scoring; restriction/suspension independent approval; low score = soft flag (D10) |
| 9.17 Invoice status/closure | 2722 | Read-only Odoo invoice status; closure blocked by unresolved items; closure pack; release reservations, archive | No invoice processing in BEAST; quarterly open-PO aging report |

## 4. Status sets (§18.2, L3619)

- Config: Draft, Under Review, Approved, Active, Superseded, Closed
- PR: Draft, Submitted, Business Review, Budget Check, Approved, Sourcing, Tendering, Evaluation, Awarded, Contracted, PO Issued, Delivered, Closed, Returned, Rejected, Cancelled
- Task: Open, In Progress, Completed, Overdue, Cancelled
- Tender: Draft, Approved for Release, Released, Clarification, Submission Closed, Evaluation, Awarded, Cancelled
- Submission: Draft, Submitted, Validated, Sealed, Late, Rejected, Withdrawn
- Evaluation: Not Started, In Progress, Moderation, Completed, Locked
- Contract: Assessment, Drafting, Negotiation, Internal Approval, Signature, Signed, Active, Expired, Terminated
- Receipt: Pending, Partial, Accepted, Rejected, Conditional
- NCR: Open, Vendor Responded, Correction in Progress, Ready for Reinspection, Accepted, Rejected, Escalated, Closed
- Fast Track: Draft, Pending Approval, Approved, Active, Expired, Post-Use Review, Closed, Rejected
- Integration event: Queued, Processing, Success, Failed, Retry, Dead Letter
- Dev progress: Not Started, In Development, Blocked, Under Review, Completed, Approved

## 5. T-codes (§18.1, L3536)

ZHOME Command Center · ZMYW01 My Role Workspace · ZPR01 Create PR · ZPR04 PR List · ZPR05 PR Monitoring · ZCAT01 Catalogue Workbench · ZCAT02 Catalogue Admin · ZCAT03 Catalogue Approval Queue · ZBUD01 Budget Control Center · ZFUND01 FP&A Funding Clearance · ZSRC01 Sourcing Workbench · ZVND01 Vendor Master & Qualification · ZTND01 Tender Monitor · ZTND02 Template Builder · ZTND03 Field/Template Simulator · ZBID01 Bid Management · ZEVAL01 Evaluation Center · ZAWD01 Award Center · ZCTR01 Contract Register & Juro Index · ZPO01 POs & PO Readiness · ZDEL01 Delivery Tracking · ZGRN01 Goods Receipt · ZSCC01 Service Completion/COC · ZSCO01 Vendor Scorecard · ZFAST01 Emergency Fast Track · ZGDN01 Guardian Center · ZEXC01 Exception Register · ZBRE01 Policy Breach Register · ZAUD01 Audit Center · ZREP01 Reporting Center · ZRPTB01 Report Builder · ZCFG01 Configuration Center · ZUSR01 User Config · ZROL01 Role Config · ZWF01 Workflow Builder · ZAPR01 Approval Matrix · ZSOD01 SoD Config · ZSLA01 SLA & Escalation · ZPOL01 Policy/Threshold Config · ZMOF01 Financial/MoF Config. (Screen Atlas adds `ZBP_*` per-screen codes; flow 9.17 references ZCLOSE01.)

## 6. Screens

- **F.1–F.34** (PART 1A, L3667): Home; PR context; BU/Event request; Catalogue Workbench; New Item Request; Requirement/Smart Questions; FD & Cost-String Router; PR Review/Submit; Business Approval; Budget Outside; Budget Inside; Procurement Intake; Route Assessment; Sourcing Event Builder; Proposal Template Builder; Vendor Master/Qualification; Vendor Selection/Invitation; Vendor Portal/Clarifications/Submission; Technical Eval; Commercial Eval; Committee Voting/Closure; Award; Contract Operating Modes; PO Readiness/Issuance; Vendor Ack/Execution; GRN/Service/Milestones; NCR/PO Change; Vendor Performance; Invoice Status/Closure; Fast Track/Guardian; Config Center; Reporting Center; Report Builder; Audit Center/Integration Monitoring.
- **SA.1–SA.105** (matrix L5774, detailed specs L6439–11984): global services (notifications, tasks, comments, attachments, timeline, F4, validation dialogs) SA.1–10; master data SA.11–15; catalogue SA.16–19; PR SA.20–23; budget SA.24–33; sourcing SA.34–36; tender SA.37–42/49–52; vendor SA.43–48; committee/eval SA.53–59; award SA.60–62; contract SA.63–72; PO/execution SA.73–83; Fast Track/Guardian SA.84–86; config SA.87–94; reporting/audit/integration SA.95–105.

## 7. Catalogues (PART 3A)

- **NTF-001…054+** notification/task catalogue (L11987): trigger, recipients, channels, template, mandatory content per code.
- **BP_*** email templates (L12510): BP_TASK_ASSIGNMENT, BP_APPROVAL_REQUEST, BP_TENDER_INVITATION, BP_GUARDIAN_ALERT, BP_REPORT_READY, …
- **AUD-<family>-nnn** immutable audit event catalogue (~60 codes, L13013); families: AUTH SEC CFG MD CAT PR CTRL FD BUD WF APR TASK COMM DOC SRC VND TND SUB OPEN EVA COM AWD CTR PO EXEC REC NCR PERF ODOO CLOSE FT GDN NOT REP INT.
- **ZREP-*** ready reports (24 at L3223) + **ZREP-360-*** extended package (L12527).

## 8. Hard invariants beyond the spec summary

- Config-first: **no named user hardcoded in Python/XML/JS** (§11.5); no hardcoded thresholds/roles/routes/scoring/recipients/report access.
- No opaque automation: no auto-award/auto-approval; recommendations show rule basis + calculation.
- Every visible button executes a real action or is labeled simulation in non-prod (§17.3 DoD).
- Committee 3/5/7 configurable; every vote needs reason; abstain-for-conflict supported.
- Integrations idempotent + retry-safe (payload-hash duplicate prevention, dead letter).
- Final mandate (L13411): no omission/consolidation/functional substitution without written Product-Owner-approved change request; raise questions rather than silently simplify.

## 9. Open decisions pending MDLBEAST (L13398)

EN-only vs bilingual; browsers/tablet; attachment size/AV/retention; retention periods; privacy classifications/redaction; internal e-sign provider; Teams method; Saudi calendars/Ramadan SLA pauses; FX rate source; historic migration scope; pre-qualification participation stop-gate; warranty/hypercare/source-ownership.
