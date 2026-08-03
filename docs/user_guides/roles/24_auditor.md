# BEAST PROC Role Guide — Auditor (Read-Only Assurance)

## A. Guide identity

- **Role name:** Auditor (Read-Only Assurance). The system displays it as **Auditor**.
- **Your access role:** your access role in the system is called **Auditor**. An administrator assigns it.
- **Audience:** internal audit and assurance staff who trace what happened, verify controls operated, and report — without ever acting in the procurement flow.
- **Purpose of this guide:** where the evidence lives, what the audit trail records at each lifecycle stage, how to trace a procurement end to end, and the honest shape of the auditor's access.
- **Current-state as-of 2026-08-02.** Examples are fictional.
- **Related roles/aliases:** the [Guardian](23_guardian_compliance.md) is alerted in real time and owes reviews; the Auditor examines the record after the fact and owes independence. There is no separate "read-only user" role — the Auditor is that persona.

**An honest note on how auditor access works.** The Auditor role carries only **two permissions of its own**: read-only access to the **Override Log** and the **Report Execution Log**. Everything else the auditor reads — requests, tenders, evaluations, awards, POs, and the full audit trail — rides on the **shared baseline access every internal BEAST user has**, plus auditor-specific *menu* visibility (the Audit Center, the registers, the platform logs). Two consequences follow. First, your read reach is broad because the baseline is broad — not because of a bespoke auditor permission set. Second, that baseline technically includes write access in several places. Read-only assurance is therefore a matter of **role discipline plus attribution**: every write anywhere is attributed and audited, so an auditor who acts on a transaction destroys their own independence, visibly. Do not act; trace.

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It runs every purchase as **one controlled record from need to closure**. A Business Unit (BU) employee raises a Purchase Request (PR — a request to buy). The request is approved on business merit and funded against an exact budget line. It is sourced by the configured route, competed where policy demands competition, evaluated by committees under sealed-envelope discipline, awarded, contracted where value or duration requires it, turned into a Purchase Order (PO), delivered, receipted and closed. Nothing decision-relevant is supposed to happen outside the system — and for the auditor that is the point: what happened *is* what the record says happened.

The typical corporate request journey is:

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Auditor acts across the BEAST PROC journey](published/assets/figures/lifecycle_24.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

Returned, Rejected and Cancelled are the correction and exit loops. Non-competitive routes (direct purchase, framework call-off) pass through the tender stages without stopping. Event-context requests may follow a differently configured journey — your site's settings decide this.

The control architecture you audit against: only the **workflow engine** moves records between stages (the system refuses a direct edit). The **approval matrix** resolves who approves at each stage and value band, with approval authority applied at approval time rather than as a stage. The **no-conflict engine** — the system never lets one person hold both sides of a sensitive step — consults the audit trail itself before allowing a sensitive action, and records every attempt it blocks. **Tasks with deadlines** route the work; **documents** attach as controlled evidence; **notifications** inform. Configuration itself is versioned, fingerprinted and made by one person but approved by another — policy changes are as traceable as transactions.

Above all: the **audit trail can only grow, for everyone including administrators** — entries can be added, never edited or deleted. The workflow timeline and the Override Log work the same way. Sealed bids carry digital fingerprints (a hash — a code that changes if the content changes) taken at release and at submission, and re-verified at the opening ceremony; each opening writes a permanent entry carrying the sealed content's fingerprint. Your assurance work rests on evidence no role can retroactively edit.

Vocabulary: **PR** (requester hub) → **sourcing case** (buyer execution) → **tender/RFQ/RFP** (competition) → **award** → **contract** → **PO** → **receipt** → **closeout**; each request is **corporate** or **event** context, exactly one.

## C. Role definition

- **Mission:** provide independent assurance that BEAST PROC's controls operated — right people, right sequence, right evidence, exceptions governed — by tracing the permanent record.
- **Authority / decision rights:** read and trace; report findings. You take **no** procurement decisions, approve nothing, and change no data.
- **Required inputs:** an audit scope (record set, period, control family), and access to the assurance surfaces (§D).
- **Outputs / evidence:** audit findings and working papers referencing record numbers, audit entries and timestamps — produced outside the transaction records. Your platform footprint should be reads only; note that opening sensitive configuration is itself recorded.
- **Visibility:** via menus opened to the Auditor: the **"Audit Center"**; the platform section of Configuration (the screen-code registry, "SLA & Notifications", "Error Codes", the **"Override Log"**, the **"Report Execution Log"**, "Integration Monitor"); **"Comments"**; the **Budget** area; **"Fast Track & Oversight"** (fast tracks, recovery reviews, the Exception and Breach registers); **"Documents"** ("Document Log", "Scope Packages"); the **"Reporting Center"** and **"Dimension Reconciliation (Finance)"**. Records reachable from those, and from baseline surfaces such as the Purchase Requests list, are readable under the shared baseline access described in §A.
- **Restricted information:** data-level rules still bind you. Sealed commercial envelope content is visible only to a specific set of roles (tender admin, bid opener, buyer, chair, administrator) — the Auditor is **not** in that set, so pre-opening commercial content is not yours to read; you audit its *fingerprints and entries* instead. Confidential internal event rate cards are likewise closed to you.
- **Never-do actions:** never edit, approve, or advance anything; never ask for sealed content "for testing"; never use another role you may hold to complete an audit step (keep your own duties separated); never audit by e-mail — findings reference in-system evidence.
- **No-conflict boundaries:** you stay outside every operational conflict pair by staying read-only. If you hold a second operational role, do not audit transactions you acted on.
- **Upstream handoffs:** audit plans, guardian escalations, management requests.
- **Downstream handoffs:** findings to management; control-defect items to the [System Administrator](25_system_administrator.md) (configuration) or the [Head of Procurement](06_head_of_procurement.md) (authority/behaviour); real-time concerns to the [Guardian](23_guardian_compliance.md).
- **Delegation/backup:** none specific; an administrator grants the role to another user via the role assignment screen — the grant itself is audited.

> **Control note:** menu visibility is not authorisation, in both directions — some data you may read has no menu, and a visible menu never proves a write right. Your assurance statements should cite the server-side controls (access rules, data-level rules, server checks), which is what this guide describes.

## D. My work and navigation

1. **"Audit Center"** (root menu; auditors and administrators) — the audit trail register. Filter by record type, record, action, user, date, and guardian flag.
2. **Per-record Audit/Timeline** — every transaction form carries Documents and Audit buttons and a Timeline page; the fastest way to trace one record end to end.
3. **"Override Log"** (in the platform section of Configuration) — every governed override: the record, what was overridden, old and new value, reason, user, timestamp. Entries can only be added, never changed.
4. **"Report Execution Log"** (same section) — who ran which report, and when; no one can edit or delete it.
5. **"Fast Track & Oversight"** — fast tracks, Emergency Recovery Reviews, the **"Exception Register"** and **"Breach Register"**.
6. **"Comments"** and **"Documents ▸ Document Log"** — the narrative and evidence layers.
7. **"Reporting Center"** and **"Dimension Reconciliation (Finance)"** — cross-record analytics; the reconciliation compares PO line dimensions with the posted vendor-bill accounting lines (a clean run returns zero rows).
8. **Finding a record:** use the **Purchase Requests** list (the PR monitoring board is for buyers, the Head of Procurement and Guardians, not you) and the Audit Center's filters; the Command Center's global search also works.

### What the audit trail records (the vocabulary you will trace)

- **Intake and approval:** each submission; each approval decision; every workflow movement in, back or forward — each with a reason where a reason is mandatory; approval deadlocks and their escalation.
- **Budget:** clearance actions and the no-conflict check that the requester never clears their own request; the commitment of funds when the PO confirms; guardian-flagged cross-GL transfers; duplicate-coding warnings.
- **Sourcing:** route confirmations and changes; confirmed route deviations; suspected order-splitting patterns; auto-generated evaluation setups.
- **Tender:** the release — the anchor for the "preparer never opens" rule — with the release content fingerprinted and the goalposts frozen (minimum invitations, technical threshold, combined weights); the sealing of pricing lines; every bid received, with its validation report; addendum and clarification events.
- **Evaluation and opening:** evaluator assignments; every score, attributed — including external reviewers; the confirmation of the qualified list; the opening authorisation; **each envelope opening, carrying the sealed content's fingerprint**; the commercial phase opening; cost-sheet openings; currency conversions; the technical lock; weight deviations; qualified-list divergences; seal mismatches; attempts to reach sealed content; cost-sheet tamper signals.
- **Award → PO → delivery:** the award chain; PO issue; amendments beyond tolerance; receipt certification.
- **Security, roles and configuration:** blocked no-conflict attempts; role grants and changes; the full configuration lifecycle (validation, approval, publication, supersession, sensitive reads, comparisons, exports); every governed override (guardian-flagged); financial-dimension deviations.
- **Emergency:** the emergency initiation; each skipped stage; late approval decisions; guardian alerts, acknowledgements and escalations; the opening and closing of recovery reviews.

### The short codes on Audit Center rows

Audit entries carry a short code in the Action column — you filter by these, so here are the ones you will use most. Each is just a label for a plain event:

| Code you will see | What it records |
|---|---|
| PR-SUBMIT / PR-APPROVE | A request was submitted / an approval was decided |
| BUD-CLEAR / BUD-COMMIT | Budget was cleared for a request / money was committed at PO confirmation |
| SRC-BUYER-ASSIGN | A buyer took ownership of the sourcing case |
| TND-RELEASE | The tender was released (content fingerprinted, goalposts frozen) |
| OPEN-BID | A sealed envelope was opened (with the sealed content's fingerprint) |
| EVA-SCORE | A score was saved, attributed to the scorer |
| EVA-WEIGHTS-DEVIATION | A tender released with weights different from policy |
| AWD-APPROVE / PO-ISSUED | The award was approved / the purchase order was issued |
| SEC-SOD-HIT | A no-conflict rule blocked an attempt |
| OVERRIDE | A governed override was recorded (always guardian-flagged) |
| GDN-REVIEW | A guardian completed a review |
| CFG-ACCESS | Someone read a sensitive configuration record |

## E. Role stage map

Every row is **observation-only** — the auditor acts at no stage.

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Draft → Submitted | Intake assurance | Trace the submission; justification stated once on the header | Mandatory dimensions enforced at submit; configuration snapshot stamped | Working-paper reference | — (record owner) | n/a | n/a |
| Business Review / Budget Check | Approval and funding assurance | Trace approval decisions against the matrix; check for blocked no-conflict attempts; reservation exists and matches | Requester ≠ approver; requester ≠ budget clearer; delegation basis shown where used | Finding notes | — | n/a | n/a |
| Sourcing | Route assurance | Trace the route confirmation; deviation reason + approver on any deviation; order-splitting patterns | Route policy version referenced; deviation authority appropriate | Finding notes | — | n/a | n/a |
| Tendering / Bidding | Competition assurance | Verify the release fingerprint and frozen goalposts; addenda acknowledged; the receipt-and-seal chain per bid | Minimum invitations met or exception documented; clarifications published equally | Finding notes | — | n/a | n/a |
| Evaluation | Ceremony assurance | Reconcile lock → qualified list confirmed → opening authorised → each opening's fingerprint → commercial phase; scores unchangeable, moderation the only change path | Two-person opening (authoriser ≠ executor ≠ preparer); non-qualified envelopes never opened | Finding notes | — | n/a | n/a |
| Award | Award assurance | Non-lowest justification; committee verdict; the buyer was not the sole approver | Evidence-required tasks closed before the recommendation | Finding notes | — | n/a | n/a |
| Contract / Purchase Order | Commitment assurance | Contract gate before the PO; PO issued by a PO Issuer; the reservation consumed at confirmation | PO amount vs award; amendments within tolerance or flagged | Finding notes | — | n/a | n/a |
| Delivery / Closed | Completion assurance | Receipt certified by a different person than the receiver; closure checklist; remaining reservations released | Non-conformances closed with evidence | Finding notes | — | n/a | n/a |
| Exceptions (any stage) | Exception assurance | Override Log matched to its flagged audit entries; the fast-track chain; recovery-review closure quality | Reasons substantive; authorities correct | Finding notes | Guardian / Head of Procurement for live concerns | n/a | n/a |

## F. Step-by-step operating guide

The controls in this section, at a glance:

![Exceptions are fast but never dark: guardian alerts and an append-only audit trail](published/assets/figures/fig_oversight.svg)

*Figure — Exceptions are fast but never dark: guardian alerts and an audit trail that can only grow.*


Although you never act on records, each assurance routine has a defined procedure.

### F.1 Trace one procurement end to end

1. **Trigger:** a record is sampled or flagged.
2. **Where:** open the request from the **Purchase Requests** list; use its **Timeline** page and **Audit** button; widen the view in the **"Audit Center"** filtered to the request, then follow references to the sourcing case, tender, evaluation, award, contract, PO control, receipts and closure.
3. **What to verify:** the stage sequence matches the workflow timeline (an entry per stage entered, with reasons on returns); each approval was decided by a matrix-resolved user (never the requester); the budget reservation lifecycle (cleared → consumed at PO, or released on rejection); the route basis; the competition evidence; the ceremony chain; the award justification; the contract gate before PO confirmation; the receipt handled by two different people; the closure checklist.
4. **Output:** a working-paper trail of entry references and timestamps.
5. **Done when** every stage transition has an attributed driver and every mandatory reason exists.

### F.2 Verify a sealed-bid opening (integrity chain)

1. **Where:** the tender and its evaluation record; the Audit Center filtered to the tender.
2. **Steps:** (a) find the release entry — note the release content's fingerprint and the frozen goalpost values (minimum invitations, technical pass threshold, combined weights); (b) per bid, find the receipt entry and the sealed version chain — late bids are flagged, never sealed; (c) confirm the sequence: technical lock → qualified list confirmed → opening authorised by one Bid Opener → each envelope opened by a **different** Bid Opener (neither being the releaser), each opening carrying the sealed content's fingerprint → commercial phase opened; (d) confirm no opening entry exists for any non-qualified bidder — their envelopes stay sealed forever; (e) treat any seal mismatch, qualified-list divergence or sealed-content access attempt as a control event with its own disposition trail.
3. **Done when** the submit-time fingerprints reconcile with the opening-time fingerprints and the three-identity opening control holds.

### F.3 Audit the exception population

1. **Where:** the **"Override Log"**, **"Exception Register"**, **"Breach Register"**, fast tracks, recovery reviews.
2. **Steps:** match every Override Log row to its guardian-flagged audit entry; test the quality of reasons; for each fast track, verify the chain — emergency initiated → Head of Procurement decision inside 24 hours (or a late decision plus its breach entry) → guardian alert and acknowledgement → skips only over skippable stages → post-use review closed → recovery review closed with an explanation per fast track.
3. **Done when** the exception population is complete, attributed, reasoned and reviewed — with findings raised for hollow reasons or unreviewed entries.

### F.4 Audit roles and configuration change

1. **Where:** the Audit Center (role grants and changes; the configuration lifecycle entries). The "Configuration Versions" screen is for the Head of Procurement and administrators — request extracts, or use the audit entries, if the menu is not visible to you.
2. **Steps:** verify role grants trace to role assignments (not silent permission edits); delegated assignments carry reasons; configuration versions moved Draft → Validated → Simulated → Under Review → Approved → Published with the **maker never their own checker** — a blocking no-conflict rule; published versions carry integrity fingerprints; reads of sensitive configuration are themselves logged.
3. **Done when** every authority in force traces to an audited grant, and every policy value in force traces to a published, checker-approved version.

### F.5 Financial reconciliation review

1. **Where:** the **"Reporting Center"** → **"Dimension Reconciliation (Finance)"**; the **"Report Execution Log"**.
2. **Steps:** a clean reconciliation run returns zero rows; divergences name the dimension level, the documents and the values, and are guardian-flagged where drift exists. Check the Report Execution Log for who ran what — the log itself is tamper-resistant (no one can edit or delete it).
3. **Done when** divergences are dispositioned or raised as findings.

## G. Decision guide

### G.1 Classifying what you find

| Observation | Classification | Route to |
|---|---|---|
| Exception with authority + reason + flag + review | Governed exception — the system working | Note; assess the pattern only |
| Exception missing reason quality or review | Finding — oversight lapse | Guardian / Head of Procurement |
| A blocked attempt (no-conflict rule, sealed-content access) | Control effective; assess intent | Guardian; Head of Procurement if deliberate |
| A wrong shipped setting driving noise (e.g. the weights setting at 70/30 vs the 60/40 policy) | Configuration defect | System Administrator |
| An authority resolved to an unexpected group | Check the authority settings — gated actions resolve their groups from configuration, defaulting to the shipped roles | System Administrator |
| Data changed without an audit entry | Should not be possible on governed paths — treat as a priority finding; verify the method | System Administrator + management |
| A business decision you disagree with, controls intact | Not an audit finding | Management commentary at most |

### G.2 What "approved" must mean before you accept it

An approval is sound only when all of: the decider was resolved from the matrix (or is a documented delegate, with the basis shown); the decider is not the requester; the decision was re-validated against the matrix at decision time; and the stage advanced through the engine. A notification or e-mail thread proves nothing on its own.

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** the quarterly sample includes fictional PR/26/00650 — a corporate IT-peripherals RFQ, three quotes, awarded to the lowest bidder, delivered and closed.

**Starting state:** request Closed; you have the reference only.

**Your actions:**
1. Open the request → Timeline: Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract (pass-through) → Purchase Order → Delivery → Closed, each stage entry attributed.
2. Approvals: business review decided by the department's matrix-resolved approver; the requester nowhere in the decision set — the engine excluded them up front, so no blocked attempt even needed recording.
3. Budget: reservation cleared in Budget Check, consumed at PO confirmation; amounts consistent.
4. Competition: the RFQ route came from the published route policy; three invitations; a receipt entry for each quote.
5. Award: lowest compliant bidder selected — no non-lowest justification required; PO issued by a PO Issuer; receipt certified by a different user than the receiver; closure checklist complete, residual reservation released.

**BU/event context:** corporate — no event dimension, no operational addendum obligations.
**Route + why:** RFQ by value band under the published sourcing-routes configuration (your site's settings decide the bands).

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Auditor | Timeline + Audit Center trace assembled | Working papers | No exceptions |
| Auditor | Budget lifecycle reconciled (cleared → consumed) | Working papers | Clean |
| Auditor | Sample conclusion "controls operated" | Audit management | Sample closed |

**Exception/correction loop:** one return early in the file — business review returned the request for a corrected quantity, reason recorded, resubmitted. A correction loop with a reason is evidence of control, not a finding.
**Confidentiality & independence:** you read decision evidence only; you touched nothing.
**Final result:** clean file; a ten-minute trace, because every entry was attributed.
**Common mistake + recovery:** flagging the return loop as an exception. Recovery: classify reasoned returns as normal control operation; findings need a *missing* control, not a used one.

### Example 2 — Event framework call-off

**Scenario facts:** management asks whether framework call-offs during a fictional festival "skipped controls". You sample an event request that called off cleaning services under a framework agreement (MSA — master services agreement).

**Starting state:** request Closed; call-off, PO and receipts complete.

**Your actions:**
1. Confirm what a call-off may skip: **competition only** — never business approval, budget, approval authority, vendor eligibility, PO authority or audit. That is the assurance question.
2. Trace: event context set with the mandatory Event dimension; business and budget approvals present and attributed; coverage was a *computed* status from an active framework coverage line (contracted supplier, item, validity, ceiling headroom) — not a checkbox.
3. Verify the call-off consumed ceiling headroom and the confirm action was buyer-authorised; the PO control's readiness checklist passed (award/coverage gate, budget, vendor, dimensions).
4. Verify the tender stages were passed through, not silently skipped: the timeline shows the framework call-off route with an open pass-through of Tendering, Bidding and Evaluation — the route decision itself is the audited control.
5. Event-specific check: the request carried its event controls. Note that event workflow variants are configuration — verify against the workflow definition in force rather than assuming the corporate stage bar.

**BU/event context:** event — Event dimension mandatory; the confidential internal rate cards were correctly invisible to you and to evaluators; you audited their *controls*, not their contents.
**Route + why:** framework call-off — active framework coverage takes precedence in the route assessment.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Auditor | Coverage computation + ceiling evidence traced | Working papers | Skip scope confirmed lawful |
| Auditor | Approval + budget chain verified intact | Working papers | "Skipped controls" claim refuted |
| Auditor | Report: the call-off skipped competition only | Management | Assurance delivered |

**Exception/correction loop:** one line initially failed coverage (exhausted ceiling) and was correctly diverted to the normal competitive route as a coverage exception needing Procurement review — you cite it as the control demonstrating the gate works.
**Confidentiality & independence:** internal rate data never accessed; no vendor-facing data disclosed.
**Final result:** a finding of *no* finding, precisely evidenced.
**Common mistake + recovery:** asserting "call-offs bypass approval" from the shortened stage bar. Recovery: read the route semantics — the pass-through applies to competition stages; the approvals and funding evidence sit in the trail.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** a whistle-blower alleges the fictional stage-infrastructure tender was "opened early for a favoured bidder". The RFQ had escalated to a formal tender with committees and sealed envelopes.

**Starting state:** tender in Award; the allegation on your desk.

**Your actions:**
1. **Release integrity:** find the release entry; record the release fingerprint and the frozen goalposts (minimum invitations; technical pass threshold; combined-weights snapshot).
2. **Submission integrity:** per bidder, the receipt entry and the sealed version chain; the alleged favourite submitted twice — the superseded version is flagged, and the sealed final version carries its fingerprint.
3. **Sequence:** the technical scores (each attributed and unchangeable — one moderation record present, resolved by the original evaluator) → technical lock → the qualified list confirmed and recorded → opening authorised by Bid Opener A → envelopes opened by Bid Opener B, each entry carrying a fingerprint that matches the seal → commercial phase opened. The timestamps show the openings happened *after* the lock and the confirmation — the "early opening" claim fails on the clock and the fingerprints.
4. **Two-person control:** releaser ≠ authoriser ≠ executor; a blocked-attempt entry shows the releaser once *tried* to start the opening and the no-conflict rule stopped them — the control fired.
5. **Non-qualified check:** one bidder scored below the technical pass threshold; no opening entry exists for them — envelope sealed forever, as required.
6. **Award:** the non-lowest recommendation carried a documented justification (the system refuses to record one without it) and the guardian notification, with a recorded review; committee verdict approved; award approved by a matrix-resolved authority, not the buyer alone.
7. Conclude: allegation unsupported; one coaching observation (the blocked opening attempt) already dispositioned by the Guardian.

**BU/event context:** corporate multi-package; committee conflict-of-interest declarations verified on the membership rows.
**Route + why:** escalated to a formal tender — the rigour that produced exactly the evidence needed to test the allegation.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Auditor | Fingerprint reconciliation, submit-time vs opening-time | Working papers | Integrity confirmed |
| Auditor | Sequence + two-person identities verified | Working papers | "Early opening" refuted |
| Auditor | Blocked-attempt disposition cross-checked with the Guardian review | Guardian | Concurrence noted |
| Auditor | Report with entry citations | Management | Allegation closed |

**Exception/correction loop:** the moderation record is the file's correction loop — a chair-requested score revision resolved by the original evaluator, leaving both the original and the revision visible.
**Confidentiality & independence:** you verified envelope *fingerprints and entries*; you never viewed sealed commercial content — the access rules do not include the Auditor in the envelope group, and your conclusion did not need the contents.
**Final result:** an evidence-complete refutation, delivered without touching a single record.
**Common mistake + recovery:** requesting sealed content to "double-check". Recovery: the integrity question is answered by fingerprint reconciliation and the entry chain; if contents ever genuinely matter, that is a management/legal decision through governed channels — not an auditor read.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Must NOT be bypassed |
|---|---|---|---|---|
| A menu you expect is missing (e.g. "Configuration Versions", the PR monitoring board) | Those menus are opened to other roles; auditor visibility is a specific list | Use the Audit Center, the Purchase Requests list, or request an extract; ask the administrator if the gating looks wrong | System Administrator | Menu gating is presentation — don't request role grants just to see a screen |
| Cannot read sealed commercial rows | The envelope rules exclude the Auditor by design | Audit the fingerprints and the opening entries instead | — | Envelope discipline |
| Need to correct a wrong audit entry | Impossible — the trail can only grow, for everyone | The correction is a *new* entry by the acting role; note both in findings | Acting role | Grow-only trail |
| An action seems to lack an audit entry | Wrong filter (looking at the wrong record type), or the action is screen presentation only | Search the related records (tender vs evaluation vs submission); if genuinely ungoverned, raise a priority finding | Auditor → System Administrator | Never conclude from one filter |
| A notification you expected by e-mail never arrived | Rules ship on the in-app channel; e-mail needs a rule switched to e-mail with a template — your site's settings decide this | Check "SLA & Notifications"; absence of e-mail is not absence of control | System Administrator | — |
| Tempted to fix bad data found mid-audit | Baseline access technically allows some writes (§A) | Never — report it; the owning role corrects through governed paths; any write by you is attributed and compromises independence | Owning role | Auditor independence |
| Weights-deviation noise across many tenders | The shipped weights setting (70/30) vs the 60/40 policy | Classify as a configuration defect, not tender misconduct; each tender's own frozen snapshot governs it | System Administrator | Frozen snapshots |

## J. Checklists and quick reference

### Start-of-task checklist
- [ ] Scope defined: records, period, control families
- [ ] Independence check: did I act (under any role) on any in-scope record?
- [ ] Audit Center filters saved for the scope

### Per-record trace checklist
- [ ] Every stage transition attributed, with reasons on returns
- [ ] Approvals: matrix-resolved decider, requester excluded, delegation basis shown where used
- [ ] Budget: reservation lifecycle reconciled (cleared → consumed or released)
- [ ] Competition: route basis, invitations, seal chain, ceremony order, fingerprints reconciled
- [ ] Exceptions: reason + authority + guardian flag + review, for every one
- [ ] Closure: two-person receipt, non-conformances closed, reservations released

### Handoff checklist
- [ ] Configuration defects → System Administrator, with entry citations
- [ ] Authority/behaviour findings → Head of Procurement
- [ ] Live risks → Guardian (real-time oversight)
- [ ] Findings reference record numbers + entries + timestamps, never screenshots alone

### Confidentiality / independence checklist
- [ ] No sealed or confidential-rate content viewed or requested
- [ ] Zero writes to transaction data
- [ ] Working papers stored outside transaction records
- [ ] Dual-role conflicts declared before the engagement

### Status glossary (role-relevant)
| Term | Meaning |
|---|---|
| Audit entry | A permanent row in the audit trail — anyone can add, no one can edit or delete, including administrators |
| Guardian flag | Marks an entry for Guardian review (exceptions, security events) |
| Blocked attempt | The no-conflict engine stopped a conflicted action — the attempt itself is the record |
| Release/seal fingerprint | Digital fingerprints taken at release and at submission, re-verified at opening |
| Override Log | The grow-only register of governed overrides (one of your two auditor-specific permissions) |
| Report Execution Log | Who ran which report, and when (your other auditor-specific permission) |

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
