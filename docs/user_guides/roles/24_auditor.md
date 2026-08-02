# BEAST PROC Role Guide — Auditor (Read-Only Assurance)

## A. Guide identity

- **Role name:** Auditor (Read-Only Assurance). System display name: **Auditor**.
- **System group:** `beast_proc_core.group_role_auditor` (implies `beast_proc_core.group_beast_user`). **[Current]**
- **Audience:** internal audit and assurance staff who trace what happened, verify controls operated, and report — without ever acting in the procurement flow.
- **Purpose of this guide:** where the evidence lives, what the append-only audit trail records at each lifecycle stage, how to trace a procurement end to end, and the honest shape of the auditor's access.
- **Current-state as-of 2026-08-02.** Examples are fictional.
- **Related roles/aliases:** the [Guardian](23_guardian_compliance.md) is alerted in real time and owes reviews; the Auditor examines the record after the fact and owes independence. There is no separate "read-only user" role — the Auditor is that persona.

**An honest note on how auditor access works.** The Auditor group carries only **two access rows of its own**: read-only access to the **Override Log** and the **Report Execution Log**. Everything else the auditor reads — requests, tenders, evaluations, awards, POs, and the full audit trail — rides on the **shared baseline access of every internal BEAST user** (`group_beast_user`, which the Auditor group implies), plus auditor-specific *menu* visibility (Audit Center, registers, platform logs). **[Current]** Two consequences follow: (1) your read reach is broad because the baseline is broad — not because of a bespoke auditor permission set; (2) the baseline technically includes write access on several models. Read-only assurance is therefore a matter of **role discipline plus attribution**: every write anywhere is attributed and audited, so an auditor who acts on a transaction destroys their own independence visibly. Do not act; trace.

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It runs every purchase as **one controlled record from need to closure**: a Business Unit (BU) employee raises a Purchase Request (PR); the request is approved on business merit, funded against an exact budget line, sourced by the configured route, competed where policy demands competition, evaluated by committees under sealed-envelope discipline, awarded, contracted where value or duration requires it, turned into a Purchase Order (PO), delivered, receipted and closed. Nothing decision-relevant is supposed to happen outside the system — and for the auditor that is the point: what happened *is* what the record says happened.

The typical corporate PR journey is:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

with `returned`, `rejected` and `cancelled` as correction/exit loops. Non-competitive routes (direct purchase, framework call-off) pass through the tender stages without stopping; event-context PRs may run a differently configured workflow **[Configuration-dependent]**.

The control architecture you audit against: a **workflow engine** is the sole mutator of record states (a direct state write raises an error); the **Approval Matrix** resolves who approves at each stage and value band, with Delegation of Authority (DoA) applied at approval time rather than as a stage; a **Segregation of Duties (SoD) engine** consults the audit trail itself before allowing conflicted actions, and writes a `SEC-SOD-HIT` event when it blocks one; **tasks with SLAs** route the work; **documents** attach as controlled evidence; **notifications** inform. Configuration itself is versioned, checksummed and maker-checker controlled — policy changes are as traceable as transactions.

Above all: the **audit trail (`beast.audit.event`) is append-only for everyone, including administrators** — the access model grants create-only, never write or delete; the workflow timeline and the Override Log are equally append-only. **[Current]** Sealed bids carry SHA-256 hashes taken at release and at submission, re-verified at the opening ceremony; each opening writes an immutable `OPEN-BID` event carrying the sealed payload hash. Your assurance work rests on evidence that no role can retroactively edit.

Vocabulary: **PR** (requester hub) → **sourcing case** (buyer execution) → **tender/RFQ/RFP** (competition) → **award** → **contract** → **PO** → **receipt** → **closeout**; each request is **corporate** or **event** context, exactly one.

## C. Role definition

- **Mission:** provide independent assurance that BEAST PROC's controls operated: right people, right sequence, right evidence, exceptions governed — by tracing the append-only record.
- **Authority / decision rights:** read and trace; report findings. You take **no** procurement decisions, approve nothing, and change no data.
- **Required inputs:** an audit scope (record set, period, control family), and access to the assurance surfaces (§D).
- **Outputs / evidence:** audit findings and working papers referencing record IDs, audit event codes and timestamps — produced outside the transaction records (your platform footprint should be reads, which for sensitive configuration are themselves audited as `CFG-ACCESS` **[Current]**).
- **Visibility:** via menus gated to the Auditor: **"Audit Center"**; **Configuration ▸ Platform & Integrations** ("T-Code Registry", "SLA & Notifications", "Error Codes", **"Override Log"**, **"Report Execution Log"**, "Integration Monitor"); **"Comments"**; the **Budget** tree; **"Fast Track & Oversight"** (fast tracks, ERRs, Exception/Breach registers); **"Documents"** ("Document Log", "Scope Packages"); **"Reporting Center"** and **"Dimension Reconciliation (Finance)"**. **[Current]** Records reachable from those and from baseline surfaces (PR lists, etc.) are readable per the shared baseline access described in §A.
- **Restricted information:** record rules still bind you. Sealed commercial envelope rows are visible to the full-access group set (tender admin, bid opener, buyer, chair, admin) — the Auditor group is **not** in that set, so pre-opening commercial content is not yours to read; you audit its *hashes and events* instead. **[Current]** Event Operational Pricelists (confidential internal rates) likewise have no auditor access row. **[Current]**
- **Never-do actions:** never edit, approve, or advance anything; never ask for sealed content "for testing"; never use another role you may hold to complete an audit step (separation of your own duties); never audit-by-email — findings reference in-system evidence.
- **SoD boundaries:** you are outside every operational SoD pair by staying read-only. If you hold a second operational role, do not audit transactions you acted on.
- **Upstream handoffs:** audit plans, guardian escalations, management requests.
- **Downstream handoffs:** findings to management; control-defect items to the [System Administrator](25_system_administrator.md) (configuration) or the [Head of Procurement](06_head_of_procurement.md) (authority/behaviour); real-time concerns to the [Guardian](23_guardian_compliance.md).
- **Delegation/backup:** none specific; grant the role to another user via the role assignment register (audited `SEC-ROLE-GRANT`). **[Current]**

> **Control note:** menu visibility is not authorization, in both directions — some data you may read has no menu, and a visible menu never proves a write right. Your assurance statements should cite the server-side controls (access rows, record rules, Python gates), which is what this guide describes.

## D. My work and navigation

1. **"Audit Center"** (root menu, seq 90; auditor/admin) — the audit event register. Filter by model, record, action code, user, date, guardian flag. **[Current]**
2. **Per-record Audit/Timeline** — every transaction form carries Documents/Audit stat buttons and a Timeline page; the fastest way to trace one record end to end. **[Current]**
3. **"Override Log"** (Configuration ▸ Platform & Integrations) — every governed override: model, record, action code, old/new value, reason, user, timestamp. Append-only. **[Current]**
4. **"Report Execution Log"** (same section) — who ran which report definitions, when; no write/delete for anyone. **[Current]**
5. **"Fast Track & Oversight"** — fast tracks, Emergency Recovery Reviews, **"Exception Register"**, **"Breach Register"**. **[Current]**
6. **"Comments"** and **"Documents ▸ Document Log"** — the narrative and evidence layers. **[Current]**
7. **"Reporting Center"** and **"Dimension Reconciliation (Finance)"** — cross-record analytics; the reconciliation compares PO line dimensions with posted vendor-bill journal lines (clean run = zero rows). **[Current]**
8. **Finding a record:** "Purchase Requests (ZPR04)", "PR Monitoring (ZPR05)" is buyer/HoP/guardian-gated — use ZPR04 and the Audit Center's model/record filters; Command Center global search also works.

### The audit-event vocabulary you will trace **[Current]**

- **Intake/approval:** `PR-SUBMIT`, `PR-APPROVE`, `WF-ENTER` / `WF-RETURN` / `WF-RESUME` (workflow movements, each with reason where mandatory), `APR-DEADLOCK-ESCALATED`.
- **Budget:** clearance events and `BUD-CLEAR` SoD checks (SOD-08), `BUD-COMMIT` at PO confirmation, `BUD-TRANSFER-XGL` (guardian-flagged cross-GL transfers), `BUD-DUP-SIGNATURE`.
- **Sourcing:** `SRC-ROUTE-CONFIRM` / `SRC-ROUTE-SET`, `SRC-ROUTE-DEVIATION`, `SRC-ANTISPLIT`, `SRC-EVAL-AUTOGEN`.
- **Tender:** `TND-RELEASE` (SoD anchor for SOD-02; release content is SHA-256 hashed with frozen goalposts — min invitations, technical threshold, combined weights), `TND-RFP-LINES-SEAL`, `SUB-RECEIVED` (every bid, with validation report), addendum/clarification events.
- **Evaluation/opening:** `EVA-TECH-ASSIGN`, `EVA-SCORE` (every score, attributed — including external reviewers), `EVA-QUAL-CONFIRM`, `EVA-OPEN-AUTH`, **`OPEN-BID` per submission with the sealed payload hash**, `EVA-COMM-OPEN`, `OPEN-COSTSHEET`, `EVA-FX-CONVERT`, `EVA-LOCK`, `EVA-WEIGHTS-DEVIATION`, `EVA-QUAL-DIVERGENCE`, `SUB-SEAL-MISMATCH`, `SEC-ENVELOPE-ATTEMPT`, `SEC-COSTSHEET-TAMPER`.
- **Award → PO → delivery:** award chain events, `PO-ISSUED`, `PO-AMEND-BEYOND-TOLERANCE`, `REC-CERTIFIED`.
- **Security/roles/config:** `SEC-SOD-HIT` (blocked SoD attempts), `SEC-ROLE-GRANT` / `SEC-ROLE-CHANGE` (role assignment changes), `CFG-VALIDATE/-APPROVE/-PUBLISH/-SUPERSEDE/-ACCESS/-COMPARE/-EXPORT` (configuration lifecycle), `OVERRIDE` (guardian-flagged), `FD-L2-DEVIATION` and the other FD-* audit codes.
- **Emergency:** `PR-EMERGENCY-INIT`, `FT-SKIP` per skipped stage, `FT-APPROVE-LATE`, `GDN-ALERT/-ACK/-ESCALATE`, `ERR-OPEN` / `ERR-CLOSE`.

## E. Role stage map

Every row is **observation-only** — the auditor acts at no stage.

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| draft → submitted | Intake assurance | Trace `PR-SUBMIT`; justification stated once on header | Mandatory dimensions enforced at submit; config snapshot stamped | Working-paper reference | — (record owner) | n/a | n/a |
| business_review / budget_check | Approval & funding assurance | Trace approval decisions vs matrix; `SEC-SOD-HIT` absence/presence; reservation exists and matches | Requester ≠ approver (SOD-01); requester ≠ budget clearer (SOD-08); DoA basis shown | Finding notes | — | n/a | n/a |
| sourcing | Route assurance | Trace `SRC-ROUTE-CONFIRM`; deviation reason + approver on `SRC-ROUTE-DEVIATION`; `SRC-ANTISPLIT` patterns | Route policy version referenced; deviation authority appropriate | Finding notes | — | n/a | n/a |
| tendering / bidding | Competition assurance | Verify `TND-RELEASE` hash + frozen goalposts; addenda acknowledged; `SUB-RECEIVED`/seal chain per bid | Min invitations met or documented exception; clarifications published equally | Finding notes | — | n/a | n/a |
| evaluation | Ceremony assurance | Reconcile lock → `EVA-QUAL-CONFIRM` → `EVA-OPEN-AUTH` → `OPEN-BID` hashes → `EVA-COMM-OPEN`; scores immutable, moderation as only change path | Dual control (authorizer ≠ executor ≠ preparer, SOD-02); non-qualified envelopes never opened | Finding notes | — | n/a | n/a |
| awarded | Award assurance | Non-lowest justification; committee verdict; SOD-05 (buyer not sole approver) | Evidence-required tasks closed before recommendation | Finding notes | — | n/a | n/a |
| contracted / po_issued | Commitment assurance | Contract gate before PO; `PO-ISSUED` by PO Issuer; `BUD-COMMIT` consumed reservation | PO amount vs award; amendments within tolerance or flagged | Finding notes | — | n/a | n/a |
| delivered / closed | Completion assurance | `REC-CERTIFIED` with receiver ≠ certifier; closure checklist; remaining reservations released | NCRs closed with evidence | Finding notes | — | n/a | n/a |
| exceptions (any stage) | Exception assurance | Override Log ↔ `OVERRIDE` audits; EPA chain; ERR closure quality | Reasons substantive; authorities correct | Finding notes | Guardian / HoP for live concerns | n/a | n/a |

## F. Step-by-step operating guide

Although you never act on records, each assurance routine has a defined procedure.

### F.1 Trace one procurement end to end

1. **Trigger:** a record is sampled or flagged.
2. **Where:** open the PR from "Purchase Requests (ZPR04)"; use its **Timeline** page and **Audit** stat button; widen in **"Audit Center"** filtered by the PR, then follow references to the sourcing case, tender, evaluation, award, contract, PO control, receipts and closure.
3. **What to verify:** the state sequence matches the workflow timeline (`WF-ENTER` per stage, reasons on `WF-RETURN`); each approval was decided by a matrix-resolved user (never the requester); the budget reservation lifecycle (`cleared` → `consumed` at PO, or `released` on reject); the route basis; competition evidence; the ceremony chain; award justification; the contract gate before PO confirmation; receipt SoD; closure checklist.
4. **Output:** working-paper trail of event IDs and timestamps.
5. **Done when** every state transition has an attributed driver and every mandatory reason exists.

### F.2 Verify a sealed-bid opening (integrity chain)

1. **Where:** the tender and its evaluation record; Audit Center filtered to the tender.
2. **Steps:** (a) find `TND-RELEASE` — note the release content hash and the frozen snapshot values (minimum invitations, technical pass threshold, combined weights); (b) per bid, find `SUB-RECEIVED` and the sealed version chain — late bids flagged, never sealed; (c) confirm the sequence technical lock → `EVA-QUAL-CONFIRM` → `EVA-OPEN-AUTH` (one Bid Opener) → `OPEN-BID` per submission (a **different** Bid Opener, neither being the releaser) each carrying the sealed payload hash → `EVA-COMM-OPEN`; (d) confirm no `OPEN-BID` exists for any non-qualified bidder — their envelopes stay sealed forever; (e) treat any `SUB-SEAL-MISMATCH`, `EVA-QUAL-DIVERGENCE` or `SEC-ENVELOPE-ATTEMPT` as a control event with its own disposition trail.
3. **Done when** submit-time hashes reconcile with opening-time hashes and the three-identity dual control holds.

### F.3 Audit the exception population

1. **Where:** **"Override Log"**, **"Exception Register"**, **"Breach Register"**, fast tracks, ERRs.
2. **Steps:** reconcile every Override Log row to its guardian-flagged `OVERRIDE` audit event; test reason quality; for each fast track, verify the chain `PR-EMERGENCY-INIT` → HoP decision inside 24h (or `FT-APPROVE-LATE` + breach entry) → guardian `GDN-ALERT`/`GDN-ACK` → `FT-SKIP` only over skippable stages → post-use review closed → ERR closed with per-EPA explanations.
3. **Done when** the exception population is complete, attributed, reasoned and reviewed — findings raised for hollow reasons or unreviewed entries.

### F.4 Audit roles and configuration change

1. **Where:** Audit Center (`SEC-ROLE-GRANT`, `SEC-ROLE-CHANGE`, `CFG-*` events); "Configuration Versions" is HoP/admin-gated — request extracts or use the audit events if the menu is not visible to you **[Current]**.
2. **Steps:** verify role grants trace to role assignments (not silent group edits); delegated assignments carry reasons; configuration versions moved Draft → Validated → Simulated → Under Review → Approved → Published with **maker ≠ checker** (SOD-07); published versions carry checksums; sensitive-config reads logged as `CFG-ACCESS`.
3. **Done when** every authority in force traces to an audited grant and every policy value in force traces to a published, checker-approved version.

### F.5 Financial reconciliation review

1. **Where:** **"Reporting Center"** → **"Dimension Reconciliation (Finance)"**; **"Report Execution Log"**.
2. **Steps:** a clean reconciliation run returns zero rows; divergences name the dimension level, documents and values, and are guardian-flagged where drift exists. Check the Report Execution Log for who ran what — the log itself is tamper-resistant (no write/delete). **[Current]**
3. **Done when** divergences are dispositioned or raised as findings.

## G. Decision guide

### G.1 Classifying what you find

| Observation | Classification | Route to |
|---|---|---|
| Exception with authority + reason + flag + review | Governed exception — system working | Note; assess pattern only |
| Exception missing reason quality or review | Finding — oversight lapse | Guardian / Head of Procurement |
| Blocked attempt (`SEC-SOD-HIT`, `SEC-ENVELOPE-ATTEMPT`) | Control effective; assess intent | Guardian; HoP if deliberate |
| Wrong seeded value driving noise (e.g. weights parameter 70,30 vs policy 60/40) | Configuration defect | System Administrator **[Configuration-dependent]** |
| Authority resolved to unexpected group | Check authority parameters — action gates are configuration-resolvable, defaulting to shipped groups | System Administrator **[Configuration-dependent]** |
| Data changed without an audit event | Should not be possible for governed paths — treat as priority finding, verify method | System Administrator + management |
| Business decision you disagree with, controls intact | Not an audit finding | Management commentary at most |

### G.2 What "approved" must mean before you accept it

An approval is sound only when all of: the decider was matrix-resolved (or a documented delegate with the basis shown), the decider ≠ requester, the decision re-validated against the matrix at decision time, and the stage advanced by the engine — the notification or e-mail thread proves nothing on its own.

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** quarterly sample includes fictional PR/26/00650 — a corporate IT-peripherals RFQ, three quotes, awarded to the lowest bidder, delivered and closed.

**Starting state:** PR `closed`; you have the reference only.

**Your actions:**
1. Open the PR → Timeline: `draft → submitted → business_review → budget_check → approved → sourcing → tendering → bidding → evaluation → awarded → contracted (pass-through) → po_issued → delivered → closed`, each `WF-ENTER` attributed.
2. Approvals: business review decided by the department's matrix-resolved approver; requester nowhere in the decision set (SOD-01 clean — no `SEC-SOD-HIT` needed because the engine excluded the requester up front).
3. Budget: reservation `cleared` in `budget_check`, `consumed` at PO confirmation (`BUD-COMMIT`); amounts consistent.
4. Competition: route `rfq` from the published route policy; three invitations; `SUB-RECEIVED` for each quote.
5. Award: lowest compliant selected — no non-lowest justification required; PO issued by a PO Issuer (`PO-ISSUED`); receipt certified by a different user than the receiver; closure checklist complete, residual reservation released.

**BU/event context:** corporate — no event dimension, no operational addendum obligations.
**Route + why:** `rfq` by value band under the published SOURCING.ROUTES configuration **[Configuration-dependent]**.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Auditor | Timeline + Audit Center trace assembled | Working papers | No exceptions |
| Auditor | Budget lifecycle reconciled (`cleared`→`consumed`) | Working papers | Clean |
| Auditor | Sample conclusion "controls operated" | Audit management | Sample closed |

**Exception/correction loop:** one `WF-RETURN` early in the file — business review returned the PR for a corrected quantity, reason recorded, resubmitted via resume. A correction loop with a reason is evidence of control, not a finding.
**Confidentiality & SoD:** you read decision evidence only; you touched nothing.
**Final result:** clean file; ten-minute trace because every event was attributed.
**Common mistake + recovery:** flagging the return loop as an exception. Recovery: classify reasoned returns as normal control operation; findings need a *missing* control, not a used one.

### Example 2 — Event framework call-off

**Scenario facts:** management asks whether framework call-offs during a fictional festival "skipped controls". You sample an event PR that called off cleaning services under an MSA.

**Starting state:** PR `closed`; call-off, PO and receipts complete.

**Your actions:**
1. Confirm what a call-off may skip: **competition only** — never business approval, budget, DoA, vendor eligibility, PO authority or audit. That is the assurance question. **[Current]**
2. Trace: event context set with the mandatory Event dimension; business and budget approvals present and attributed; coverage was a *computed* status from an active framework coverage line (contracted supplier, item, validity, ceiling headroom) — not a checkbox.
3. Verify the call-off consumed ceiling headroom and the confirm action was buyer-authorised; the PO control's readiness checklist passed (award/coverage gate, budget, vendor, dimensions).
4. Verify the tender stages were passed through, not silently skipped: the timeline shows the route as `framework_calloff` with the ungated pass-through of tendering/bidding/evaluation — the route decision itself is the audited control (`SRC-ROUTE-CONFIRM`).
5. Event-specific check: the PR carried its event controls; note that event-workflow variants are configuration — verify against the workflow definition in force rather than assuming the corporate stage bar **[Configuration-dependent]**.

**BU/event context:** event — Event dimension mandatory; confidential internal rates (Event Operational Pricelists) were correctly invisible to you and to evaluators; you audited their *controls*, not their contents.
**Route + why:** `framework_calloff` — active MSA coverage takes precedence in route assessment.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Auditor | Coverage computation + ceiling evidence traced | Working papers | Skip-scope confirmed lawful |
| Auditor | Approval + budget chain verified intact | Working papers | "Skipped controls" claim refuted |
| Auditor | Report: call-off skipped competition only | Management | Assurance delivered |

**Exception/correction loop:** one line initially failed coverage (exhausted ceiling) and was correctly diverted to the normal competitive route as an "MSA coverage exception — Procurement review required" — you cite it as the control demonstrating the gate works.
**Confidentiality & SoD:** internal rate data never accessed; no vendor-facing data disclosed.
**Final result:** finding of *no* finding, precisely evidenced.
**Common mistake + recovery:** asserting "call-offs bypass approval" from the shortened stage bar. Recovery: read the route semantics — the pass-through applies to competition stages; approvals and funding evidence sit in the trail.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** a whistle-blower alleges the fictional stage-infrastructure tender was "opened early for a favoured bidder". The RFQ had escalated to a formal tender with committees and sealed envelopes.

**Starting state:** tender `awarded`; allegation on your desk.

**Your actions:**
1. **Release integrity:** find `TND-RELEASE`; record the release hash and frozen goalposts (min invitations; technical pass threshold; combined weights snapshot).
2. **Submission integrity:** per bidder, `SUB-RECEIVED` + sealed version chain; the alleged favourite submitted twice — the superseded version is flagged, the sealed final version carries its hash.
3. **Sequence:** technical scores (`EVA-SCORE`, each attributed, immutable — one moderation record present, resolved by the original evaluator) → technical lock → `EVA-QUAL-CONFIRM` (recorded qualified set) → `EVA-OPEN-AUTH` by Bid Opener A → `OPEN-BID` events by Bid Opener B, each with a payload hash matching the seal → `EVA-COMM-OPEN`. Timestamps show the openings happened *after* lock and confirmation — the "early opening" claim fails on the clock and the hashes.
4. **Dual control & SoD:** releaser ≠ authorizer ≠ executor; a `SEC-SOD-HIT` shows the releaser once *attempted* to start the opening and was blocked (SOD-02) — the control fired.
5. **Non-qualified check:** one bidder scored below the technical pass threshold; no `OPEN-BID` event exists for them — envelope sealed forever, as required.
6. **Award:** non-lowest recommendation carried a documented justification (THR-001-enforced) and the guardian notification (NTF-132) with a recorded review; committee verdict approved; award approval by matrix-resolved authority, not the buyer alone (SOD-05).
7. Conclude: allegation unsupported; one coaching observation (the blocked SOD-02 attempt) already dispositioned by the Guardian.

**BU/event context:** corporate multi-package; committee COI declarations verified on the membership rows.
**Route + why:** escalated `tender` — the rigour that produced exactly the evidence needed to test the allegation.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Auditor | Hash reconciliation submit-time vs opening-time | Working papers | Integrity confirmed |
| Auditor | Sequence + dual-control identities verified | Working papers | "Early opening" refuted |
| Auditor | `SEC-SOD-HIT` disposition cross-checked with Guardian review | Guardian | Concurrence noted |
| Auditor | Report with event-ID citations | Management | Allegation closed |

**Exception/correction loop:** the moderation record is the file's correction loop — a chair-requested score revision resolved by the original evaluator, leaving both the original and revision rows visible.
**Confidentiality & SoD:** you verified envelope *hashes and events*; you never viewed sealed commercial content — the record-rule set does not include the Auditor in the full-envelope group, and your conclusion did not need the contents. **[Current]**
**Final result:** evidence-complete refutation, delivered without touching a single record.
**Common mistake + recovery:** requesting sealed content to "double-check". Recovery: the integrity question is answered by hash reconciliation and the event chain; if contents ever genuinely matter, that is a management/legal decision through governed channels — not an auditor read.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Must NOT be bypassed |
|---|---|---|---|---|
| A menu you expect is missing (e.g. "Configuration Versions", "PR Monitoring") | Those menus are gated to other roles; auditor visibility is a specific list | Use Audit Center events, ZPR04, or request an extract; ask the administrator if the gating looks wrong | System Administrator | Menu gating is presentational — don't request group grants just to see a screen |
| Cannot read sealed commercial rows | Envelope record rules exclude the Auditor group by design | Audit hashes and `OPEN-BID`/`EVA-COMM-OPEN` events instead | — | Envelope discipline |
| Need to correct a wrong audit event | Impossible — the trail is append-only for everyone | The correction is a *new* event by the acting role; note both in findings | Acting role | Append-only trail |
| An action seems to lack an audit event | Wrong filter (model vs related model), or the action is UI-only presentation | Search the related models (tender vs evaluation vs submission); if genuinely ungoverned, raise a priority finding | Auditor → System Administrator | Never conclude from one filter |
| Notification absent for an event you expected mailed | Rules ship in-app channel; e-mail requires a rule switched to email/both with a template **[Configuration-dependent]** | Check "SLA & Notifications"; absence of e-mail is not absence of control | System Administrator | — |
| Tempted to fix bad data found mid-audit | Baseline access technically allows some writes (§A) | Never — report it; the owning role corrects through governed paths; any write by you is attributed and compromises independence | Owning role | Auditor independence |
| `EVA-WEIGHTS-DEVIATION` noise across many tenders | Seeded weights parameter (70,30) vs policy 60/40 | Classify as configuration defect, not tender misconduct; each tender's own frozen snapshot governs it | System Administrator | Frozen snapshots |

## J. Checklists and quick reference

### Start-of-task checklist
- [ ] Scope defined: records, period, control families
- [ ] Independence check: did I act (under any role) on any in-scope record?
- [ ] Audit Center filters saved for the scope

### Per-record trace checklist
- [ ] Every state transition attributed (`WF-ENTER`/`WF-RETURN` + reasons)
- [ ] Approvals: matrix-resolved decider, requester excluded, delegation basis shown where used
- [ ] Budget: reservation lifecycle reconciled (cleared → consumed/released)
- [ ] Competition: route basis, invitations, seal chain, ceremony order, hashes reconciled
- [ ] Exceptions: reason + authority + guardian flag + review, for every one
- [ ] Closure: receipt SoD, NCRs closed, reservations released

### Handoff checklist
- [ ] Configuration defects → System Administrator, with event citations
- [ ] Authority/behaviour findings → Head of Procurement
- [ ] Live risks → Guardian (real-time oversight)
- [ ] Findings reference record IDs + event codes + timestamps, never screenshots alone

### Confidentiality / SoD checklist
- [ ] No sealed or confidential-rate content viewed or requested
- [ ] Zero writes to transaction data
- [ ] Working papers stored outside transaction records
- [ ] Dual-role conflicts declared before the engagement

### Status glossary (role-relevant)
| Term | Meaning |
|---|---|
| Audit event | Append-only `beast.audit.event` row — create-only for all roles including admin |
| Guardian flag | Marks an event for Guardian review (exceptions, security hits) |
| `SEC-SOD-HIT` | The SoD engine blocked a conflicted action — the attempt itself is the record |
| Release/seal hash | SHA-256 fingerprints at release and submission, re-verified at opening |
| Override Log | Append-only register of governed overrides (one of your two auditor-specific access rows) |
| Report Execution Log | Who ran which report, when (your other auditor-specific access row) |

### Escalation contacts (by role)
- Configuration and access defects → **System Administrator**
- Procurement authority/behaviour findings → **Head of Procurement**
- Real-time oversight and exception review → **Guardian**
- Budget/reconciliation questions → **Budget Approver (FP&A)**

### Links
[Guardian (Compliance Oversight)](23_guardian_compliance.md) · [System Administrator](25_system_administrator.md) · [Overrider](22_exception_authority_overrider.md) · [Head of Procurement](06_head_of_procurement.md) · [Bid Opener](08_bid_opener.md) · [Budget Approver (FP&A)](03_budget_approver_fpa.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
