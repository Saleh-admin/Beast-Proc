# BEAST PROC Role & Stage Matrix

**Purpose:** the master map of the BEAST PROC lifecycle — which role is accountable at every stage, who supports, what the entry/exit gates are, and where the critical handoffs happen. Every role links to its own guide. Current-state as of **2026-08-02**, branch `additional-changes`.

**How to read the tags:** **[Current]** = live behavior in the codebase · **[Configuration-dependent]** = the behavior exists but is driven by seeded configuration (workflow stages, approval matrix rows, authority parameters, route bands) that a site administrator can change · **[Planned]** = target state, not built · **[Not evidenced]** = could not be confirmed from the evidence base.

> **Control note:** stage names, owners, SLAs and approval points below reflect the **seeded** BEAST.PR workflow and shipped defaults. Workflow stages are configuration data, not code **[Configuration-dependent]** — a deployment can rename, re-own, add or remove non-protected stages via the Workflow Designer (ZWFD01). All approval-matrix template rows ship **inactive**: until a deployment activates matrix rows, entering an approval stage raises APR-001. Treat every "who approves" statement as the shipped default.

---

## 1. Master matrix — corporate PR chain (workflow BEAST.PR)

The canonical lifecycle strip (route-dependent stages may pass through; returned/rejected/cancelled loops described below):

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

The PR (`beast.proc.request`) state is written **exclusively by the workflow engine**; nobody edits state directly **[Current]**. `doa_approval` survives only as an approval **band code** — DoA is resolved at approval time, not as a stage **[Current]**.

| Stage (code) | Accountable role | Supporting roles | What happens | Entry / exit gates | Guides |
|---|---|---|---|---|---|
| `draft` | [Requester](01_requester.md) | [Category Manager](05_category_manager.md) (new-item requests), [Buyer](04_procurement_buyer.md) (add-vendor tasks) | Requester builds the request via **Buy Something** (catalogue-first cart + free-text lines), states the business justification once, sets Business Line (corporate/event), recommends vendors (considered-only) | Exit: **Submit** — mandatory line dimensions (FD-001), spend pool on every line, event/department context keys, event doc slots (event context) **[Current]** | 01 |
| `submitted` | [Business Approver](02_business_approver_department_head.md) (stage owner, SLA 16h) | [Buyer](04_procurement_buyer.md) / [Head of Procurement](06_head_of_procurement.md) (hold the **Start Business Review** button) **[Current]** | Receipt confirmed (NTF-101); stage task opens for the Business Approver group | Exit: human hand-off button **Start Business Review** | 02, 04 |
| `business_review` (approval, protected) | [Business Approver / Department Head](02_business_approver_department_head.md) | [Requester](01_requester.md) (answers returns) | Matrix-resolved approval; department-head derivation walks `hr.department` manager chain; standing DoA delegates substitute **[Configuration-dependent]** | Entry: active matrix row exists (else APR-001). Exit: approve → `budget_check`; refuse → `returned` with target + instructions. SoD: requester can never approve own PR | 02 |
| `budget_check` (approval, protected) | [Budget Approver (FP&A)](03_budget_approver_fpa.md) | [Requester](01_requester.md) (corrections), [Head of Procurement](06_head_of_procurement.md) (deadlock escalation pool) | Per-line budget clearance (exact signature match, all-or-nothing), validation engine verdicts, transfers for shortfalls; then FP&A approval; a **DoA band follow-on approval** (band code `doa_approval`) opens within this stage when matrix band rows exist **[Configuration-dependent]** | Entry: no reservation → `BUD-CLEARANCE-NEEDED` + FP&A to-dos. Exit: every line cleared + allocations balanced + validation passes + approval(s) decided | 03, 02 |
| `approved` (auto-advance) | [Buyer](04_procurement_buyer.md) (nominal owner) | — | A recorded milestone, not a waiting room: state written, timelined, audited, engine passes straight to `sourcing` **[Current]** | Automatic — no task, no wait | 04 |
| `sourcing` | [Buyer](04_procurement_buyer.md) | [Category Manager](05_category_manager.md), [Head of Procurement](06_head_of_procurement.md) (route-deviation approver, default), [Guardian](23_guardian_compliance.md) (anti-splitting audit) | Execution packages created from compatible lines; sourcing case per package: intake → route assessment (SOURCING.ROUTES config bands) → route confirmation (deviation needs reason + approval) → strategy approval; framework call-offs execute here **[Configuration-dependent]** bands | Exit: every sourcing case `completed`/`cancelled` (≥1 must exist); fast-track may bypass. Buyer notified on entry (NTF-106) | 04, 05, 06 |
| `tendering` | [Tender Administrator](07_tender_administrator.md) | [Buyer](04_procurement_buyer.md), [Head of Procurement](06_head_of_procurement.md) (cancel/retender), [Vendor](21_vendor_portal_user.md) (invited) | Competitive routes only: draft tender authored (criteria, invitations, documents, operational addendum resolution for event PRs), **Approve Release**, then **Release** (content hash + frozen goalposts: min invitations, 70 floor, combined weights) | Exit: tender released → PR auto-advances to `bidding`. Release preconditions: published template, future deadline, weights = 100 per kind, min invitations, ≥1 controlled document (TND-001). Direct/framework routes pass through ungated | 07, 06 |
| `bidding` | [Tender Administrator](07_tender_administrator.md) | [Vendor](21_vendor_portal_user.md) (sealed submissions, Q&A, addendum acks), [Category Manager](05_category_manager.md) (vendor-added item requests) | Vendors acknowledge, ask clarifications (askers anonymous), acknowledge addenda, submit sealed multi-envelope bids + cost sheets; cron or Tender Admin closes submissions; bids seal (SHA-256) | Exit: tender in `submission_closed` (or later) → PR `evaluation` | 07, 21 |
| `evaluation` | [Committee Chair](13_committee_chair.md) (stage owner) | [Tender Admin](07_tender_administrator.md) (constitute, Confirm Qualified), [Bid Opener](08_bid_opener.md) (Start Evaluation, opening ceremony), [Technical](10_technical_evaluator.md)/[Commercial Evaluators](11_commercial_evaluator.md), [Committee Members](12_committee_member.md), [Secretary](14_committee_secretary.md), [External Reviewer](15_external_reviewer.md) | Committee constituted (COI + quorum ≥3), technical scoring → technical lock → **Confirm Qualified** (recorded set) → dual-control commercial opening → ranking → committee vote → ruling verdict → chair endorsement | Exit: evaluation `completed/locked` + committee `closed` + engagement verdict ≠ rejected. Non-qualified commercial envelopes stay sealed forever | 13, 08, 10, 11, 12, 14, 15 |
| `awarded` (approval, protected) | [Award Approver](16_award_approver_committees.md) **[Configuration-dependent]** (matrix rows ship inactive) | [Buyer](04_procurement_buyer.md) (propose/recommend), [Committee Chair](13_committee_chair.md) (endorse), [Head of Procurement](06_head_of_procurement.md) (No Award), Procurement Committees (subcontract thresholds) | Award chain: propose → recommend (buyer; non-lowest needs justification, THR-001) → endorse (chair) → **Submit for DoA Approval** → matrix approval locks the award | Entry: evaluation ready + budget valid + FD signature valid + allocations 100% + no open evidence-required committee tasks + subcontract gate. Exit: approval decision → `contracted` | 16, 04, 13 |
| `contracted` (protected) | [Legal / Contract Manager](17_legal_contract_manager.md) | [Buyer](04_procurement_buyer.md), [Vendor](21_vendor_portal_user.md) (signature) | Contract index: assessment (formal triggers: SAR 5M / 12 months, configurable) → drafting → negotiation → internal approval → signature → signed/active; framework contracts feed coverage | Exit to `po_issued` is **manual advance only** — no programmatic driver found **[Not evidenced]** whether intended. PO gate (`check_po_gate`) enforced downstream at PO confirm | 17 |
| `po_issued` | [PO Issuer](18_po_issuer.md) | [Buyer](04_procurement_buyer.md) (readiness, Create PO), [Vendor](21_vendor_portal_user.md) (acknowledge), [Business Approver](02_business_approver_department_head.md)/[Requester](01_requester.md) (Confirm Completion) | PO readiness checklist (award, contract gate, budget, vendor, dimensions, price drift, dates, tax, CAPEX, subcontract) → Create PO → **Issue PO** (PO Issuer only; contract + budget + FD gates re-checked at confirm; consumes budget reservations). No PO approval cycle (D9) **[Current]** | Exit to `delivered`: manual advance **[Not evidenced]** as automatic | 18, 04 |
| `delivered` | [Goods Receiver](19_goods_receiver_closeout.md) | [Buyer](04_procurement_buyer.md) (may certify), [Vendor Performance Owner](20_vendor_performance_owner.md) (NCR/scorecards), [Vendor](21_vendor_portal_user.md) | Receipts (GRN/service entry), certify (receiver ≠ certifier SoD), non-conformance loop, delivery plan milestones | Exit: procurement closure advances PR to `closed` defensively | 19, 20 |
| `closed` | [Closeout Approver](19_goods_receiver_closeout.md) | [Buyer](04_procurement_buyer.md), [Vendor Performance Owner](20_vendor_performance_owner.md) (closure scorecard), [Budget Approver](03_budget_approver_fpa.md) (reservations released) | Closure checklist (deliveries complete, no open NCR, closure scorecard, invoice rule, obligations, no open tasks/PO changes) → **Close Procurement File** → frozen Closure Pack; remaining reservations released | Terminal (also the workflow `exit_state`) | 19 |

### Loop / terminal states (not stages)

| State | Written by | Meaning | Who acts next |
|---|---|---|---|
| `returned` | Approval refusal or amendment (`return_to`, mandatory reason) | PR shows `returned` while the instance already points at the target stage; flagged lines + return instruction on the PR | [Requester](01_requester.md) corrects and re-**Submit**s — the same workflow instance resumes **[Current]** |
| `rejected` | `reject` (mandatory reason) — also where an admin cancel of an **in-flight** PR lands | Instance cancelled; budget reservations released | Requester starts over with a new PR |
| `cancelled` | `action_cancel` — only on a PR with **no running instance** (draft) | Withdrawn before workflow start | — |

---

## 2. Event PR chain — workflow BEAST.PR-EVENT

Event-context PRs on the live environment run a **separate workflow definition, BEAST.PR-EVENT** — this definition is **database configuration, not a repo seed** (the only seeded definition is BEAST.PR) **[Configuration-dependent]**.

| Aspect | Behavior | Tag |
|---|---|---|
| Definition | `BEAST.PR-EVENT`, selected by a `beast.workflow.route` row for event context | **[Configuration-dependent]** |
| Sourcing / tendering stages | **Not present** — procurement execution is object-level (sourcing cases, tenders, awards run as linked objects without dedicated PR stages) | **[Current]** on the live landscape |
| Award approval | Happens at the `awarded` approval stage | **[Current]** on the live landscape |
| Full stage roster, owners, SLAs | Not evidenced in the repo — inspect **Configuration → Governance & Workflow → Workflows / Workflow Designer (ZWFD01)** on your environment before quoting it | **[Not evidenced]** |
| Route resolution | Routes pointing at retired/inactive definitions are skipped with a warning (live fix `28d6b78`) | **[Current]** |

> **Control note:** never promise requesters an identical stage bar for event and corporate PRs. Event PRs additionally require the event financial dimension (L9 EVENT), the four sourcing-pack document slots, and an Operational Addendum on any tender (the event mandates it; the spend pool only shapes content) **[Current]**.

---

## 3. Role × stage matrix (R/A/S/O legend)

**Legend:** **A** = Accountable (owns the stage outcome/decision) · **R** = Responsible (performs the work) · **S** = Support (contributes, consulted, or fallback authority) · **O** = Observe (visibility/oversight only) · **–** = not involved. Where seeded configuration drives the assignment it is the shipped default **[Configuration-dependent]**.

### 3.1 Intake & Approval

| Role | draft | submitted | business_review | budget_check (+DoA band) | approved |
|---|---|---|---|---|---|
| [Requester](01_requester.md) | A/R | O | O (answers returns) | O / S (corrections) | – |
| [Business Approver & Dept Head](02_business_approver_department_head.md) | – | A (stage owner) | A/R | S (DoA band approver) | – |
| [Budget Approver (FP&A)](03_budget_approver_fpa.md) | – | – | – | A/R | – |
| [Procurement Buyer](04_procurement_buyer.md) | S (add-vendor tasks) | S (advance button) | – | – | A (nominal, auto) |
| [Category Manager](05_category_manager.md) | S (item requests) | – | – | – | – |
| [Head of Procurement](06_head_of_procurement.md) | – | S (advance button) | S (delegates) | S (deadlock pool) | – |
| [Tender Administrator](07_tender_administrator.md) | – | – | – | – | – |
| [Bid Opener](08_bid_opener.md) | – | – | – | – | – |
| [Fast-Track User](09_fasttrack_user.md) | S (emergency request) | – | – | – | – |
| [Technical Evaluator](10_technical_evaluator.md) | – | – | – | – | – |
| [Commercial Evaluator](11_commercial_evaluator.md) | – | – | – | – | – |
| [Committee Member](12_committee_member.md) | – | – | – | – | – |
| [Committee Chair](13_committee_chair.md) | – | – | – | – | – |
| [Committee Secretary](14_committee_secretary.md) | – | – | – | – | – |
| [External Reviewer](15_external_reviewer.md) | – | – | – | – | – |
| [Award Approver & Committees](16_award_approver_committees.md) | – | – | – | – | – |
| [Legal / Contract Manager](17_legal_contract_manager.md) | – | – | – | – | – |
| [PO Issuer](18_po_issuer.md) | – | – | – | – | – |
| [Goods Receiver & Closeout](19_goods_receiver_closeout.md) | – | – | – | – | – |
| [Vendor Performance Owner](20_vendor_performance_owner.md) | – | – | – | – | – |
| [Vendor Portal User](21_vendor_portal_user.md) | – | – | – | – | – |
| [Exception Authority](22_exception_authority_overrider.md) | S (governed dim. override) | – | – | – | – |
| [Guardian](23_guardian_compliance.md) | O (emergency inits) | – | – | O (deadlock escalations) | – |
| [Auditor](24_auditor.md) | O | O | O | O | O |
| [System Administrator](25_system_administrator.md) | – | – | S (config only) | S (config only) | – |

### 3.2 Sourcing & Tender

| Role | sourcing | tendering | bidding |
|---|---|---|---|
| [Requester](01_requester.md) | O (package progress) | O | O |
| [Business Approver & Dept Head](02_business_approver_department_head.md) | – | – | – |
| [Budget Approver (FP&A)](03_budget_approver_fpa.md) | O | – | – |
| [Procurement Buyer](04_procurement_buyer.md) | A/R | S | S |
| [Category Manager](05_category_manager.md) | S | – | S (vendor-added items) |
| [Head of Procurement](06_head_of_procurement.md) | S (route deviation) | S (cancel/retender) | S |
| [Tender Administrator](07_tender_administrator.md) | – | A/R | A/R |
| [Bid Opener](08_bid_opener.md) | – | – | O |
| [Fast-Track User](09_fasttrack_user.md) | S (EPA skip) | S (EPA skip) | S (EPA skip) |
| [Technical Evaluator](10_technical_evaluator.md) | – | – | – |
| [Commercial Evaluator](11_commercial_evaluator.md) | – | – | – |
| [Committee Member](12_committee_member.md) | – | – | – |
| [Committee Chair](13_committee_chair.md) | – | – | – |
| [Committee Secretary](14_committee_secretary.md) | – | – | – |
| [External Reviewer](15_external_reviewer.md) | – | – | – |
| [Award Approver & Committees](16_award_approver_committees.md) | – | – | – |
| [Legal / Contract Manager](17_legal_contract_manager.md) | – | – | – |
| [PO Issuer](18_po_issuer.md) | – | – | – |
| [Goods Receiver & Closeout](19_goods_receiver_closeout.md) | – | – | – |
| [Vendor Performance Owner](20_vendor_performance_owner.md) | – | – | – |
| [Vendor Portal User](21_vendor_portal_user.md) | – | O (invited) | R (sealed bids, Q&A, acks) |
| [Exception Authority](22_exception_authority_overrider.md) | – | – | – |
| [Guardian](23_guardian_compliance.md) | O (anti-split, deviations) | O (min-invite exceptions) | O (envelope attempts) |
| [Auditor](24_auditor.md) | O | O | O |
| [System Administrator](25_system_administrator.md) | – | – | – |

### 3.3 Evaluation & Award

| Role | evaluation | awarded |
|---|---|---|
| [Requester](01_requester.md) | – (excluded from committee, SoD) | O (notified NTF-107) |
| [Business Approver & Dept Head](02_business_approver_department_head.md) | – | – |
| [Budget Approver (FP&A)](03_budget_approver_fpa.md) | – | S (budget re-validated) |
| [Procurement Buyer](04_procurement_buyer.md) | S (Confirm Template) | R (propose/recommend/BAFO/submit) |
| [Category Manager](05_category_manager.md) | – | – |
| [Head of Procurement](06_head_of_procurement.md) | S (mark awarded on tender) | S (No Award) |
| [Tender Administrator](07_tender_administrator.md) | R (constitute, Confirm Qualified) | – |
| [Bid Opener](08_bid_opener.md) | R (Start Evaluation; dual-control ceremony) | – |
| [Fast-Track User](09_fasttrack_user.md) | S (EPA skip) | – |
| [Technical Evaluator](10_technical_evaluator.md) | R (technical scoring) | – |
| [Commercial Evaluator](11_commercial_evaluator.md) | R (post-lock scoring, ranking) | – |
| [Committee Member](12_committee_member.md) | R (scoring + ruling vote) | – |
| [Committee Chair](13_committee_chair.md) | A (stage owner; lock, moderation, endorse) | R (endorse / return to buyer) |
| [Committee Secretary](14_committee_secretary.md) | S (closure packs, minutes) | – |
| [External Reviewer](15_external_reviewer.md) | R (assigned technical scoring only) | – |
| [Award Approver & Committees](16_award_approver_committees.md) | – | A (matrix approval) **[Configuration-dependent]**; committees S (subcontract 30–50% / >50%) |
| [Legal / Contract Manager](17_legal_contract_manager.md) | – | – |
| [PO Issuer](18_po_issuer.md) | – | – |
| [Goods Receiver & Closeout](19_goods_receiver_closeout.md) | – | – |
| [Vendor Performance Owner](20_vendor_performance_owner.md) | – | – |
| [Vendor Portal User](21_vendor_portal_user.md) | – (clarification window closed) | – |
| [Exception Authority](22_exception_authority_overrider.md) | – | – |
| [Guardian](23_guardian_compliance.md) | O (seal mismatch, qualification divergence, weight deviation) | O (non-lowest award NTF-132) |
| [Auditor](24_auditor.md) | O | O |
| [System Administrator](25_system_administrator.md) | – | – |

### 3.4 Contract, PO, Delivery & Close

| Role | contracted | po_issued | delivered | closed |
|---|---|---|---|---|
| [Requester](01_requester.md) | O | S (Confirm Completion) | O | O |
| [Business Approver & Dept Head](02_business_approver_department_head.md) | – | S (Confirm Completion) | – | – |
| [Budget Approver (FP&A)](03_budget_approver_fpa.md) | – | S (reservation consumed) | – | O (reservations released) |
| [Procurement Buyer](04_procurement_buyer.md) | S | R (readiness, Create PO) | S (may certify) | S |
| [Category Manager](05_category_manager.md) | – | – | – | – |
| [Head of Procurement](06_head_of_procurement.md) | S | S | S | S |
| [Tender Administrator](07_tender_administrator.md) | – | – | – | – |
| [Bid Opener](08_bid_opener.md) | – | – | – | – |
| [Fast-Track User](09_fasttrack_user.md) | – | – | – | – |
| [Technical Evaluator](10_technical_evaluator.md) | – | – | – | – |
| [Commercial Evaluator](11_commercial_evaluator.md) | – | – | – | – |
| [Committee Member](12_committee_member.md) | – | – | – | – |
| [Committee Chair](13_committee_chair.md) | – | – | – | – |
| [Committee Secretary](14_committee_secretary.md) | – | – | – | – |
| [External Reviewer](15_external_reviewer.md) | – | – | – | – |
| [Award Approver & Committees](16_award_approver_committees.md) | – | – | – | – |
| [Legal / Contract Manager](17_legal_contract_manager.md) | A/R | S (PO gate re-checked) | – | S (obligations check) |
| [PO Issuer](18_po_issuer.md) | – | A (Issue PO — sole confirm authority) | – | – |
| [Goods Receiver & Closeout](19_goods_receiver_closeout.md) | – | – | A/R (receive, certify) | A (Close Procurement File) |
| [Vendor Performance Owner](20_vendor_performance_owner.md) | – | – | S (NCR, scorecards) | S (closure scorecard) |
| [Vendor Portal User](21_vendor_portal_user.md) | S (signature) | S (acknowledge PO) | S (delivery, NCR response) | – |
| [Exception Authority](22_exception_authority_overrider.md) | – | – | – | – |
| [Guardian](23_guardian_compliance.md) | O (terminations) | O (amendments beyond tolerance) | O (critical NCR NTF-133) | O |
| [Auditor](24_auditor.md) | O | O | O | O |
| [System Administrator](25_system_administrator.md) | – | – | – | – |

### 3.5 Exception & oversight lanes (cross-stage)

| Role | Fast-track (EPA) | Governed override | Guardian review / ERR | Config governance | Audit |
|---|---|---|---|---|---|
| [Requester](01_requester.md) | S (Emergency request button) | – | – | – | – |
| [Head of Procurement](06_head_of_procurement.md) | A (Approve & Activate, 24h) | – | – | S (governance menus) | – |
| [Fast-Track User](09_fasttrack_user.md) | R (EPA record, execute skip) | – | – | – | – |
| [Exception Authority](22_exception_authority_overrider.md) | – | A/R (override + reason) | – | – | – |
| [Guardian](23_guardian_compliance.md) | A (post-use review close) | O (flagged alerts) | A/R (ERR close) | – | – |
| [Budget Approver (FP&A)](03_budget_approver_fpa.md) | – | – | – | S (Finance Setup) | – |
| [Auditor](24_auditor.md) | O | O | O | O | A/R (read-only assurance) |
| [System Administrator](25_system_administrator.md) | – | S (technical) | – | A (SOD-07: maker ≠ publisher) | – |

---

## 4. Domain state machines summary

Each linked object has its own state machine beside the PR spine. Owning roles are shipped defaults **[Configuration-dependent]** via authority parameters.

| State machine (model) | States | Owning role(s) | Guide |
|---|---|---|---|
| Sourcing case (`beast.sourcing.case`) | 5: `intake, route_assessment, strategy_approval, completed, cancelled` | [Buyer](04_procurement_buyer.md); deviation → matrix/[HoP](06_head_of_procurement.md) | 04 |
| Tender (`beast.tender.event`) | 9: `draft, approved_release, released, clarification, submission_closed, evaluation, awarded, superseded, cancelled` | [Tender Admin](07_tender_administrator.md); Start Evaluation → [Bid Opener](08_bid_opener.md); cancel/retender/mark-awarded → [HoP](06_head_of_procurement.md) | 07, 08, 06 |
| Bid submission (`beast.bid.submission`) | 7: `draft, submitted, validated, sealed, late, rejected, withdrawn` (`validated`/`rejected` have no writer in code **[Not evidenced]** in use) | [Vendor](21_vendor_portal_user.md) submits; system seals | 21 |
| Vendor invitation | 5: `draft, invited, acknowledged, declined, cancelled` | [Tender Admin](07_tender_administrator.md) / [Vendor](21_vendor_portal_user.md) | 07, 21 |
| Evaluation (`beast.evaluation`) | 5: `not_started, in_progress, moderation, completed, locked` | [Chair](13_committee_chair.md), [Bid Opener](08_bid_opener.md) (start/ceremony), evaluators | 13, 08, 10, 11 |
| Committee (`beast.committee`) | 3: `draft, constituted, closed` (+ vote decisions `approve, approve_conditions, return, reject, abstain_conflict`) | [Chair](13_committee_chair.md), [Tender Admin](07_tender_administrator.md) (constitute), members vote | 13, 12, 14 |
| Award (`beast.award`) | 6: `draft, recommended, endorsed, approved, no_award, cancelled` | [Buyer](04_procurement_buyer.md) → [Chair](13_committee_chair.md) → [Award Approver](16_award_approver_committees.md); No Award → [HoP](06_head_of_procurement.md) | 16, 04, 13 |
| Contract (`beast.contract.index`) | 9: `assessment, drafting, negotiation, internal_approval, signature, signed, active, expired, terminated` | [Legal / Contract Manager](17_legal_contract_manager.md) | 17 |
| PO control (`beast.po.control`) | 7: `draft, ready, po_created, issued, acknowledged, closed, cancelled` (+ PO change: `draft, assessed, executed, rejected`) | [Buyer](04_procurement_buyer.md) (readiness/create), [PO Issuer](18_po_issuer.md) (issue) | 18, 04 |
| Receipt (`beast.receipt`) | 5: `pending, partial, accepted, rejected, conditional` | [Goods Receiver](19_goods_receiver_closeout.md); certify: receiver or buyer, never the same person as receiver | 19 |
| Non-conformance (`beast.nonconformance`) | 8: `open, vendor_responded, correction_in_progress, ready_reinspection, accepted, rejected, escalated, closed` | [Goods Receiver](19_goods_receiver_closeout.md), [Vendor Performance Owner](20_vendor_performance_owner.md) | 19, 20 |
| Closure (`beast.procurement.closure`) | 4: `draft, blocked, ready, closed` | [Closeout Approver](19_goods_receiver_closeout.md) | 19 |
| Fast-track EPA (`beast.fasttrack`) | 8: `draft, pending_approval, approved (transient), active, expired, post_use_review, closed, rejected` | [Fast-Track User](09_fasttrack_user.md) → [HoP](06_head_of_procurement.md) → named [Guardian](23_guardian_compliance.md) | 09, 06, 23 |
| Emergency Recovery Review (`beast.err`) | 2: `open, closed` | [Guardian](23_guardian_compliance.md) | 23 |
| Budget reservation / transfer / external confirmation | 4: `draft, cleared, released, consumed` / 3: `draft, done, cancelled` / 3: `pending, approved, rejected` | [Budget Approver (FP&A)](03_budget_approver_fpa.md) | 03 |
| Vendor scorecard / qualification | 3: `draft, submitted, approved`; qualification `unqualified, in_progress, qualified, expired` | [Vendor Performance Owner](20_vendor_performance_owner.md), [Buyer](04_procurement_buyer.md); restriction decisions → [HoP](06_head_of_procurement.md) | 20, 04, 06 |

Full per-state meaning and "who acts" tables: [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md).

---

## 5. Handoff register — the critical baton passes

Every handoff below leaves evidence (audit event, notification, or frozen artifact). If the expected evidence is missing, stop and escalate — never reconstruct a handoff by editing records.

| # | From (role) | Trigger / action | To (role) | Evidence produced |
|---|---|---|---|---|
| H1 | [Requester](01_requester.md) | **Submit** on the PR — workflow BEAST.PR starts (or resumes after return) | [Business Approver](02_business_approver_department_head.md) | Workflow instance + timeline; NTF-101 (requester receipt), NTF-102 (approvers) |
| H2 | [Business Approver](02_business_approver_department_head.md) | **Approve** at business_review | [Budget Approver (FP&A)](03_budget_approver_fpa.md) | Approval decision on the request; NTF-103; stage task closes |
| H3 | [Budget Approver (FP&A)](03_budget_approver_fpa.md) | Clearance complete + approval (+ DoA band follow-on decided) — `approved` auto-advances | [Buyer](04_procurement_buyer.md) | Cleared reservations per line; validation summary on PR; NTF-106 buyer worklist intake |
| H4 | [Buyer](04_procurement_buyer.md) | **Approve Strategy** on a competitive sourcing case — draft tender spawned automatically | [Tender Administrator](07_tender_administrator.md) | Draft `beast.tender.event` + Tender Admin task; `SRC-EVAL-AUTOGEN` (evaluation auto-created) |
| H5 | [Tender Administrator](07_tender_administrator.md) | **Release** the tender (after **Approve Release**) | [Vendor](21_vendor_portal_user.md) | SHA-256 release content hash; frozen goalposts snapshot; `TND-RELEASE` audit (SoD anchor); NTF-114 |
| H6 | [Vendor](21_vendor_portal_user.md) | Sealed bid submission before deadline | [Tender Administrator](07_tender_administrator.md) | `SUB-RECEIVED` audit; sealed envelope hash; submission receipt on portal |
| H7 | System cron or [Tender Admin](07_tender_administrator.md) | **Close Submissions** — bids seal; PR → evaluation | [Bid Opener](08_bid_opener.md) | Sealed submissions; tender `submission_closed` |
| H8 | [Bid Opener](08_bid_opener.md) | **Start Evaluation** on the tender (the tender→evaluation hand-off button) | [Committee Chair](13_committee_chair.md) + evaluators | Evaluation `in_progress`; assignments auto-generated |
| H9 | [Technical](10_technical_evaluator.md)/[Commercial evaluators](11_commercial_evaluator.md) → [Chair](13_committee_chair.md) | All technical scores in, moderation clean → **Lock Technical** | [Tender Administrator](07_tender_administrator.md) | `technical_locked`; frozen assignments; score audit trail |
| H10 | [Tender Administrator](07_tender_administrator.md) | **Confirm Qualified** — recorded qualified-vendor set (70-floor gate) | [Bid Opener](08_bid_opener.md) | `EVA-QUAL-CONFIRM` audit; confirmed set is the ONLY set the ceremony may open |
| H11 | [Bid Opener](08_bid_opener.md) (authorizer) | **Authorize Opening**, then a **different** Bid Opener runs **Open Commercial Envelopes** (dual control; preparer barred, SOD-02) | [Commercial Evaluator](11_commercial_evaluator.md) / [Chair](13_committee_chair.md) | `EVA-OPEN-AUTH`, per-submission `OPEN-BID` with seal-hash verification, `EVA-COMM-OPEN` |
| H12 | [Committee](12_committee_member.md) ruling vote + [Chair](13_committee_chair.md) endorsement | Voting closed, engagement verdict recorded, evaluation completed/locked | [Buyer](04_procurement_buyer.md) | Ranking lines with calculation basis; committee decision; closure pack |
| H13 | [Buyer](04_procurement_buyer.md) → [Chair](13_committee_chair.md) | **Recommend** → **Endorse** → **Submit for DoA Approval** (PR → awarded) | [Award Approver](16_award_approver_committees.md) | Award basis; non-lowest justification (THR-001) if applicable; NTF-132 to Guardian when non-lowest |
| H14 | [Award Approver](16_award_approver_committees.md) | Approval decision locks the award (immutable) — PR → contracted | [Legal / Contract Manager](17_legal_contract_manager.md) | Approved award record; NTF-107 (requester + buyer) |
| H15 | [Legal / Contract Manager](17_legal_contract_manager.md) | Contract signed (Juro sync or **Confirm External Signature**) — PO gate becomes passable | [PO Issuer](18_po_issuer.md) / [Buyer](04_procurement_buyer.md) | Signed contract index; coverage validation; `check_po_gate` passes |
| H16 | [Buyer](04_procurement_buyer.md) | **Run Readiness Checklist** → **Create PO**; then PO Issuer **Issue PO** (sole confirm authority; consumes reservation) | [Vendor](21_vendor_portal_user.md) | Readiness checklist results; `PO-ISSUED`; BUD-COMMIT; NTF-111/NTF-112 (acknowledgement) |
| H17 | [Goods Receiver](19_goods_receiver_closeout.md) | **Submit Receipt** → **Certify** (certifier ≠ receiver, `SOD-REC`) | [Closeout Approver](19_goods_receiver_closeout.md) / [Vendor Performance Owner](20_vendor_performance_owner.md) | `REC-CERTIFIED`; service completion certificate; milestone updates |
| H18 | [Closeout Approver](19_goods_receiver_closeout.md) | **Close Procurement File** (checklist green) | [Budget Approver (FP&A)](03_budget_approver_fpa.md) (releases), [Auditor](24_auditor.md) | Frozen Closure Pack document; reservations released; PR `closed` |
| H19 | [Requester](01_requester.md) (Emergency request) → [Head of Procurement](06_head_of_procurement.md) (**Approve & Activate**, 24h deadline) → named [Guardian](23_guardian_compliance.md) (post-use review + ERR at event close) | Emergency lane (EPA) — runs beside any stage | — | `PR-EMERGENCY-INIT`; exception-register entry per activation; `FT-SKIP` per skipped stage; `FT-APPROVE-LATE` breach entry when late; `ERR-OPEN`/`ERR-CLOSE` |

---

## 6. Reading list

- Per-role guides: files `01_…` to `25_…` linked throughout this matrix.
- End-to-end walkthroughs across roles: [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md).
- Every state, verdict, error code and route: [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md).
- What could not be evidenced: [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md).

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
