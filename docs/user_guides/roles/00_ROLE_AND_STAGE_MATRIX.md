# BEAST PROC Role & Stage Matrix

**Purpose:** the master map of the BEAST PROC journey — which role owns each stage, who supports, what must be true to enter and leave it, and where the critical handoffs happen. Every role links to its own guide. Current-state as of **2026-08-02**.

**A note on defaults:** everything below describes the system as shipped. Stage names, owners, timers and approval points are configuration your administrator can change — where that matters, we say so.

> **Control note:** workflow stages are configuration, not fixed code. A deployment can rename, re-own, add or remove non-protected stages in the Workflow Designer. All approval-chart template rows ship switched **off**: until your administrator switches rows on, entering an approval stage shows a message (it mentions APR-001) meaning no approver is configured yet. Treat every "who approves" statement below as the shipped default — your site's settings decide.

---

## 1. Master matrix — the corporate request journey

The full journey (some routes skip stages; the Returned / Rejected / Cancelled loops are described below):

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

Only the workflow itself moves a request from stage to stage — nobody edits the stage directly. There is no separate "DoA Approval" stage: approval authority (who is allowed to approve at this value) is worked out at decision time, inside the Budget Check and Award stages.

| Stage | Accountable role | Supporting roles | What happens | Entry / exit gates | Guides |
|---|---|---|---|---|---|
| Draft | [Requester](01_requester.md) | [Category Manager](05_category_manager.md) (new-item requests), [Buyer](04_procurement_buyer.md) (add-vendor tasks) | The requester builds the request in **Buy Something** (catalogue-first cart plus free-text lines), states the business justification once, sets the business line (corporate or event), and may recommend vendors (considered only, never binding) | Exit: **Submit** — every line needs its financial dimensions and a spend pool; event requests also need the event details and document slots. A missing dimension blocks with an on-screen message (FD-001) | 01 |
| Submitted | [Business Approver](02_business_approver_department_head.md) (stage owner; 16-hour timer) | [Buyer](04_procurement_buyer.md) / [Head of Procurement](06_head_of_procurement.md) (hold the **Start Business Review** button) | Receipt is confirmed to the requester automatically; a task opens for the business approvers | Exit: someone presses **Start Business Review** | 02, 04 |
| Business Review (approval; protected) | [Business Approver / Department Head](02_business_approver_department_head.md) | [Requester](01_requester.md) (answers returns) | The approval chart decides who approves. Where it points at the department head, the system finds them from the department's management chain; a standing delegate can stand in — your site's settings decide | Entry: an active approval-chart row must exist (otherwise the APR-001 message). Exit: approve → Budget Check; refuse → Returned, with a target stage and instructions. No-conflict rule: a requester can never approve their own request | 02 |
| Budget Check (approval; protected) | [Budget Approver (FP&A)](03_budget_approver_fpa.md) | [Requester](01_requester.md) (corrections), [Head of Procurement](06_head_of_procurement.md) (deadlock escalation pool) | Finance clears every line against its exact budget line (all-or-nothing), the budget checks give their verdicts, and transfers cover shortfalls; then FP&A approves. If your site configures a follow-on authority approval for the value band, it opens inside this same stage | Entry: if nothing is reserved yet, Finance receives to-dos to clear the budget. Exit: every line cleared, allocations balanced, checks passed, and every approval decided | 03, 02 |
| Approved (automatic) | [Buyer](04_procurement_buyer.md) (nominal owner) | — | A recorded milestone, not a waiting room: the milestone is written, timelined and audited, then the system passes straight to Sourcing | Automatic — no task, no wait | 04 |
| Sourcing | [Buyer](04_procurement_buyer.md) | [Category Manager](05_category_manager.md), [Head of Procurement](06_head_of_procurement.md) (route-deviation approver by default), [Guardian](23_guardian_compliance.md) (watches for order-splitting) | Compatible lines group into execution packages; each package gets a sourcing case: intake → route assessment (value bands from the published route settings — your site configures the bands) → route confirmation (a deviation needs a reason and an approval) → strategy approval. Framework call-offs execute here | Exit: every sourcing case finished or cancelled (at least one must exist); the emergency lane may bypass. The buyer is notified on entry | 04, 05, 06 |
| Tendering | [Tender Administrator](07_tender_administrator.md) | [Buyer](04_procurement_buyer.md), [Head of Procurement](06_head_of_procurement.md) (cancel / retender), [Vendor](21_vendor_portal_user.md) (invited) | Competitive routes only: the tender is authored (criteria, invitations, documents; event requests also resolve the operational addendum), then **Approve Release** and **Release**. Release freezes the content with a tamper-evident fingerprint and locks the goalposts: minimum invitations, the 70-point technical floor, the score weightings | Exit: tender released → the request moves to Bidding automatically. Release checks: a published template, a future deadline, weights totalling 100 per kind, the minimum invitations, at least one controlled document (blocked with the TND-001 message otherwise). Direct and framework routes pass through without a gate | 07, 06 |
| Bidding | [Tender Administrator](07_tender_administrator.md) | [Vendor](21_vendor_portal_user.md) (sealed submissions, Q&A, addendum acknowledgements), [Category Manager](05_category_manager.md) (vendor-added item requests) | Vendors acknowledge, ask questions (askers stay anonymous to other bidders), acknowledge addenda, and submit sealed multi-envelope bids with cost sheets. Submissions close automatically at the deadline, or the Tender Administrator closes them early; every bid seals with a tamper-evident fingerprint | Exit: submissions closed → the request moves to Evaluation | 07, 21 |
| Evaluation | [Committee Chair](13_committee_chair.md) (stage owner) | [Tender Admin](07_tender_administrator.md) (constitute, Confirm Qualified), [Bid Opener](08_bid_opener.md) (Start Evaluation, opening ceremony), [Technical](10_technical_evaluator.md) / [Commercial Evaluators](11_commercial_evaluator.md), [Committee Members](12_committee_member.md), [Secretary](14_committee_secretary.md), [External Reviewer](15_external_reviewer.md) | The committee is constituted (conflict-of-interest declarations; at least 3 members), technical scoring runs and locks, the qualified bidders are confirmed as a recorded set, two different people open the commercial envelopes, ranking is computed, the committee votes, the ruling verdict is recorded, and the chair endorses | Exit: evaluation completed and locked, committee closed, and the verdict is not "rejected". Non-qualified bidders' commercial envelopes stay sealed forever | 13, 08, 10, 11, 12, 14, 15 |
| Award (approval; protected) | [Award Approver](16_award_approver_committees.md) (shipped chart rows are off — your site activates them) | [Buyer](04_procurement_buyer.md) (propose / recommend), [Committee Chair](13_committee_chair.md) (endorse), [Head of Procurement](06_head_of_procurement.md) (No Award), Procurement Committees (subcontracting bands) | The award chain: the buyer proposes and recommends (a non-lowest choice needs a written justification), the chair endorses, then **Submit for DoA Approval** — the approval decision locks the award | Entry: evaluation ready, budget still valid, dimensions valid, allocations at 100%, no open evidence-required committee tasks, and the subcontracting gate passed. Exit: approval decision → Contract | 16, 04, 13 |
| Contract (protected) | [Legal / Contract Manager](17_legal_contract_manager.md) | [Buyer](04_procurement_buyer.md), [Vendor](21_vendor_portal_user.md) (signature) | The contract lane: assessment (a formal contract is required above the configured triggers — shipped default SAR 5,000,000 or 12 months) → drafting → negotiation → internal approval → signature → signed and active. Framework contracts feed coverage | Moving on to Purchase Order is a manual advance — we could not confirm an automatic driver in the current system. The contract gate itself is enforced later, when the purchase order is confirmed | 17 |
| Purchase Order | [PO Issuer](18_po_issuer.md) | [Buyer](04_procurement_buyer.md) (readiness, Create PO), [Vendor](21_vendor_portal_user.md) (acknowledge), [Business Approver](02_business_approver_department_head.md) / [Requester](01_requester.md) (Confirm Completion) | The buyer runs the readiness checklist (award, contract gate, budget, vendor, dimensions, price drift, dates, tax, capital spend, subcontracting), then **Create PO**. Only the PO Issuer presses **Issue PO** — the contract, budget and dimension gates are re-checked at that moment, and the cleared budget reservation is consumed. There is no separate PO approval cycle | Moving on to Delivery is a manual advance — we could not confirm it happens automatically | 18, 04 |
| Delivery | [Goods Receiver](19_goods_receiver_closeout.md) | [Buyer](04_procurement_buyer.md) (may certify), [Vendor Performance Owner](20_vendor_performance_owner.md) (non-conformances, scorecards), [Vendor](21_vendor_portal_user.md) | Receipts (goods receipt or service entry), certification (the certifier must be a different person from the receiver — a no-conflict rule), the non-conformance loop, and delivery-plan milestones | Exit: closing the procurement file moves the request to Closed | 19, 20 |
| Closed | [Closeout Approver](19_goods_receiver_closeout.md) | [Buyer](04_procurement_buyer.md), [Vendor Performance Owner](20_vendor_performance_owner.md) (closure scorecard), [Budget Approver](03_budget_approver_fpa.md) (reservations released) | The closure checklist runs (deliveries complete, no open non-conformance, closure scorecard, invoicing rule, obligations, no open tasks or PO changes) → **Close Procurement File** → a frozen Closure Pack is generated and remaining reservations are released | Final stage — the journey ends here | 19 |

### Returned, Rejected, Cancelled — the loop states

| State | How it happens | What it means | Who acts next |
|---|---|---|---|
| Returned | An approver refuses and returns the request (target stage and reason are mandatory) | The request shows Returned; the flagged lines and the return instructions appear on it | The [Requester](01_requester.md) corrects and presses **Submit** again — the same journey resumes where it left off, nothing restarts |
| Rejected | A refusal with a mandatory reason — this is also where an administrator's cancellation of an in-flight request lands | The journey ends; budget reservations are released | The requester starts over with a new request if the need remains |
| Cancelled | The requester withdraws the request while it is still in Draft, before the journey starts | Withdrawn — nothing ever ran | — |

---

## 2. The event request journey

On the live environment, event requests run a **separate workflow** from corporate ones. That event workflow exists as site configuration — only the corporate workflow ships built in. Check your own environment before quoting its stages.

| Aspect | Behavior |
|---|---|
| Definition | A separate event workflow, chosen by a routing rule whenever the request is for an event. It is site configuration, not part of the shipped product |
| Sourcing / tendering stages | Not present on the live setup — sourcing cases, tenders and awards run as linked records without dedicated stages on the request |
| Award approval | Happens at the Award approval stage, as for corporate requests |
| Full stage list, owners, timers | We could not confirm these from the product itself — inspect **Configuration → Governance & Workflow → Workflows / Workflow Designer** on your environment before quoting them |
| Routing | Routing rules that point at retired workflows are skipped with a warning |

> **Control note:** never promise requesters an identical stage bar for event and corporate requests. Event requests additionally require the event financial dimension on every line, the four sourcing-pack document slots, and an operational addendum on any tender — the event itself mandates the addendum; the spend pool only shapes its content.

---

## 3. Role × stage matrix (R/A/S/O legend)

**Legend:** **A** = Accountable (owns the stage outcome/decision) · **R** = Responsible (performs the work) · **S** = Support (contributes, consulted, or fallback authority) · **O** = Observe (visibility/oversight only) · **–** = not involved. Where configuration drives an assignment, the entry shows the shipped default — your site's settings decide.

### 3.1 Intake & Approval

| Role | Draft | Submitted | Business Review | Budget Check (incl. authority band) | Approved |
|---|---|---|---|---|---|
| [Requester](01_requester.md) | A/R | O | O (answers returns) | O / S (corrections) | – |
| [Business Approver & Dept Head](02_business_approver_department_head.md) | – | A (stage owner) | A/R | S (authority-band approver) | – |
| [Budget Approver (FP&A)](03_budget_approver_fpa.md) | – | – | – | A/R | – |
| [Procurement Buyer](04_procurement_buyer.md) | S (add-vendor tasks) | S (advance button) | – | – | A (nominal, automatic) |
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
| [Exception Authority](22_exception_authority_overrider.md) | S (governed dimension override) | – | – | – | – |
| [Guardian](23_guardian_compliance.md) | O (emergency initiations) | – | – | O (deadlock escalations) | – |
| [Auditor](24_auditor.md) | O | O | O | O | O |
| [System Administrator](25_system_administrator.md) | – | – | S (configuration only) | S (configuration only) | – |

### 3.2 Sourcing & Tender

| Role | Sourcing | Tendering | Bidding |
|---|---|---|---|
| [Requester](01_requester.md) | O (package progress) | O | O |
| [Business Approver & Dept Head](02_business_approver_department_head.md) | – | – | – |
| [Budget Approver (FP&A)](03_budget_approver_fpa.md) | O | – | – |
| [Procurement Buyer](04_procurement_buyer.md) | A/R | S | S |
| [Category Manager](05_category_manager.md) | S | – | S (vendor-added items) |
| [Head of Procurement](06_head_of_procurement.md) | S (route deviation) | S (cancel / retender) | S |
| [Tender Administrator](07_tender_administrator.md) | – | A/R | A/R |
| [Bid Opener](08_bid_opener.md) | – | – | O |
| [Fast-Track User](09_fasttrack_user.md) | S (emergency skips) | S (emergency skips) | S (emergency skips) |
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
| [Vendor Portal User](21_vendor_portal_user.md) | – | O (invited) | R (sealed bids, Q&A, acknowledgements) |
| [Exception Authority](22_exception_authority_overrider.md) | – | – | – |
| [Guardian](23_guardian_compliance.md) | O (anti-splitting, deviations) | O (minimum-invitation exceptions) | O (envelope attempts) |
| [Auditor](24_auditor.md) | O | O | O |
| [System Administrator](25_system_administrator.md) | – | – | – |

### 3.3 Evaluation & Award

| Role | Evaluation | Award |
|---|---|---|
| [Requester](01_requester.md) | – (barred from the committee — no-conflict rule) | O (notified when the award is approved) |
| [Business Approver & Dept Head](02_business_approver_department_head.md) | – | – |
| [Budget Approver (FP&A)](03_budget_approver_fpa.md) | – | S (budget re-validated) |
| [Procurement Buyer](04_procurement_buyer.md) | S (Confirm Template) | R (propose / recommend / re-pricing round / submit) |
| [Category Manager](05_category_manager.md) | – | – |
| [Head of Procurement](06_head_of_procurement.md) | S (mark awarded on the tender) | S (No Award) |
| [Tender Administrator](07_tender_administrator.md) | R (constitute, Confirm Qualified) | – |
| [Bid Opener](08_bid_opener.md) | R (Start Evaluation; dual-control ceremony) | – |
| [Fast-Track User](09_fasttrack_user.md) | S (emergency skips) | – |
| [Technical Evaluator](10_technical_evaluator.md) | R (technical scoring) | – |
| [Commercial Evaluator](11_commercial_evaluator.md) | R (post-lock scoring, ranking) | – |
| [Committee Member](12_committee_member.md) | R (scoring + ruling vote) | – |
| [Committee Chair](13_committee_chair.md) | A (stage owner; lock, moderation, endorse) | R (endorse / return to buyer) |
| [Committee Secretary](14_committee_secretary.md) | S (closure packs, minutes) | – |
| [External Reviewer](15_external_reviewer.md) | R (assigned technical scoring only) | – |
| [Award Approver & Committees](16_award_approver_committees.md) | – | A (approval-chart decision — shipped rows are off); committees S (subcontracting 30–50% / above 50%) |
| [Legal / Contract Manager](17_legal_contract_manager.md) | – | – |
| [PO Issuer](18_po_issuer.md) | – | – |
| [Goods Receiver & Closeout](19_goods_receiver_closeout.md) | – | – |
| [Vendor Performance Owner](20_vendor_performance_owner.md) | – | – |
| [Vendor Portal User](21_vendor_portal_user.md) | – (clarification window closed) | – |
| [Exception Authority](22_exception_authority_overrider.md) | – | – |
| [Guardian](23_guardian_compliance.md) | O (seal mismatches, qualification divergence, weighting deviations) | O (alerted on non-lowest awards) |
| [Auditor](24_auditor.md) | O | O |
| [System Administrator](25_system_administrator.md) | – | – |

### 3.4 Contract, Purchase Order, Delivery & Close

| Role | Contract | Purchase Order | Delivery | Closed |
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
| [PO Issuer](18_po_issuer.md) | – | A (Issue PO — the only confirm authority) | – | – |
| [Goods Receiver & Closeout](19_goods_receiver_closeout.md) | – | – | A/R (receive, certify) | A (Close Procurement File) |
| [Vendor Performance Owner](20_vendor_performance_owner.md) | – | – | S (non-conformances, scorecards) | S (closure scorecard) |
| [Vendor Portal User](21_vendor_portal_user.md) | S (signature) | S (acknowledge PO) | S (delivery, non-conformance response) | – |
| [Exception Authority](22_exception_authority_overrider.md) | – | – | – | – |
| [Guardian](23_guardian_compliance.md) | O (terminations) | O (amendments beyond tolerance) | O (critical non-conformances) | O |
| [Auditor](24_auditor.md) | O | O | O | O |
| [System Administrator](25_system_administrator.md) | – | – | – | – |

### 3.5 Exception & oversight lanes (cross-stage)

| Role | Emergency fast-track | Governed override | Guardian review / post-event review | Configuration governance | Audit |
|---|---|---|---|---|---|
| [Requester](01_requester.md) | S (Emergency request button) | – | – | – | – |
| [Head of Procurement](06_head_of_procurement.md) | A (Approve & Activate, 24-hour deadline) | – | – | S (governance menus) | – |
| [Fast-Track User](09_fasttrack_user.md) | R (emergency record, execute skips) | – | – | – | – |
| [Exception Authority](22_exception_authority_overrider.md) | – | A/R (override + reason) | – | – | – |
| [Guardian](23_guardian_compliance.md) | A (post-use review close) | O (flagged alerts) | A/R (post-event review close) | – | – |
| [Budget Approver (FP&A)](03_budget_approver_fpa.md) | – | – | – | S (Finance Setup) | – |
| [Auditor](24_auditor.md) | O | O | O | O | A/R (read-only assurance) |
| [System Administrator](25_system_administrator.md) | – | S (technical) | – | A (a configuration change is never published by its own maker — no-conflict rule) | – |

---

## 4. Linked records and their statuses — summary

Beside the request itself, each linked record moves through its own statuses. The owners shown are the shipped defaults — your site's settings decide.

| Record | Statuses | Owning role(s) | Guide |
|---|---|---|---|
| Sourcing case | 5: Intake, Route Assessment, Strategy Approval, Completed, Cancelled | [Buyer](04_procurement_buyer.md); deviations → the configured approver, default [Head of Procurement](06_head_of_procurement.md) | 04 |
| Tender | 9: Draft, Release Approved, Released, Clarification, Submissions Closed, Evaluation, Awarded, Superseded, Cancelled | [Tender Admin](07_tender_administrator.md); Start Evaluation → [Bid Opener](08_bid_opener.md); cancel / retender / mark awarded → [Head of Procurement](06_head_of_procurement.md) | 07, 08, 06 |
| Bid submission | 7: Draft, Submitted, Validated, Sealed, Late, Rejected, Withdrawn ("Validated" and "Rejected" exist in the list, but we could not confirm anything currently sets them) | [Vendor](21_vendor_portal_user.md) submits; the system seals | 21 |
| Vendor invitation | 5: Draft, Invited, Acknowledged, Declined, Cancelled | [Tender Admin](07_tender_administrator.md) / [Vendor](21_vendor_portal_user.md) | 07, 21 |
| Evaluation | 5: Not Started, In Progress, Moderation, Completed, Locked | [Chair](13_committee_chair.md), [Bid Opener](08_bid_opener.md) (start / ceremony), evaluators | 13, 08, 10, 11 |
| Committee | 3: Draft, Constituted, Closed (vote choices: approve, approve with conditions, return, reject, abstain on conflict) | [Chair](13_committee_chair.md), [Tender Admin](07_tender_administrator.md) (constitute), members vote | 13, 12, 14 |
| Award | 6: Draft, Recommended, Endorsed, Approved, No Award, Cancelled | [Buyer](04_procurement_buyer.md) → [Chair](13_committee_chair.md) → [Award Approver](16_award_approver_committees.md); No Award → [Head of Procurement](06_head_of_procurement.md) | 16, 04, 13 |
| Contract | 9: Assessment, Drafting, Negotiation, Internal Approval, Signature, Signed, Active, Expired, Terminated | [Legal / Contract Manager](17_legal_contract_manager.md) | 17 |
| PO control | 7: Draft, Ready, PO Created, Issued, Acknowledged, Closed, Cancelled (PO changes: Draft, Assessed, Executed, Rejected) | [Buyer](04_procurement_buyer.md) (readiness / create), [PO Issuer](18_po_issuer.md) (issue) | 18, 04 |
| Receipt | 5: Pending, Partial, Accepted, Rejected, Conditional | [Goods Receiver](19_goods_receiver_closeout.md); certified by the receiver's colleague or the buyer — never by the receiver themselves | 19 |
| Non-conformance | 8: Open, Vendor Responded, Correction In Progress, Ready for Reinspection, Accepted, Rejected, Escalated, Closed | [Goods Receiver](19_goods_receiver_closeout.md), [Vendor Performance Owner](20_vendor_performance_owner.md) | 19, 20 |
| Closure | 4: Draft, Blocked, Ready, Closed | [Closeout Approver](19_goods_receiver_closeout.md) | 19 |
| Emergency fast-track | 8: Draft, Pending Approval, Approved (momentary), Active, Expired, Post-Use Review, Closed, Rejected | [Fast-Track User](09_fasttrack_user.md) → [Head of Procurement](06_head_of_procurement.md) → named [Guardian](23_guardian_compliance.md) | 09, 06, 23 |
| Post-event emergency review | 2: Open, Closed | [Guardian](23_guardian_compliance.md) | 23 |
| Budget reservation / transfer / external confirmation | 4: Draft, Cleared, Released, Consumed · 3: Draft, Done, Cancelled · 3: Pending, Approved, Rejected | [Budget Approver (FP&A)](03_budget_approver_fpa.md) | 03 |
| Vendor scorecard / qualification | 3: Draft, Submitted, Approved; qualification: Unqualified, In Progress, Qualified, Expired | [Vendor Performance Owner](20_vendor_performance_owner.md), [Buyer](04_procurement_buyer.md); restriction decisions → [Head of Procurement](06_head_of_procurement.md) | 20, 04, 06 |

Full per-status meaning and "who acts" tables: [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md).

---

## 5. Handoff register — the critical baton passes

Every handoff below leaves evidence: an audit entry, a notification, or a frozen document. If the expected evidence is missing, stop and escalate — never reconstruct a handoff by editing records.

| # | From (role) | Trigger / action | To (role) | Evidence produced |
|---|---|---|---|---|
| H1 | [Requester](01_requester.md) | **Submit** on the request — the journey starts (or resumes after a return) | [Business Approver](02_business_approver_department_head.md) | The running journey and its timeline; an automatic receipt confirmation to the requester and a notification to the approvers |
| H2 | [Business Approver](02_business_approver_department_head.md) | **Approve** at Business Review | [Budget Approver (FP&A)](03_budget_approver_fpa.md) | The approval decision on the request; a notification to Finance; the stage task closes |
| H3 | [Budget Approver (FP&A)](03_budget_approver_fpa.md) | Clearance complete + approvals decided — Approved passes through automatically | [Buyer](04_procurement_buyer.md) | Cleared reservations on every line; the validation summary on the request; the buyer's worklist notification |
| H4 | [Buyer](04_procurement_buyer.md) | **Approve Strategy** on a competitive sourcing case — a draft tender is created automatically | [Tender Administrator](07_tender_administrator.md) | The draft tender and the Tender Administrator's task; the evaluation record created alongside it |
| H5 | [Tender Administrator](07_tender_administrator.md) | **Release** the tender (after **Approve Release**) | [Vendor](21_vendor_portal_user.md) | The frozen content fingerprint and goalposts snapshot; an audit entry naming the releaser — the anchor for the rule that the releaser can never open bids; invitation notifications |
| H6 | [Vendor](21_vendor_portal_user.md) | Sealed bid submitted before the deadline | [Tender Administrator](07_tender_administrator.md) | An audit entry for the submission; the sealed envelope's fingerprint; a submission receipt on the portal |
| H7 | The deadline (automatic) or the [Tender Admin](07_tender_administrator.md) | **Close Submissions** — bids seal; the request moves to Evaluation | [Bid Opener](08_bid_opener.md) | Sealed submissions; the tender shows Submissions Closed |
| H8 | [Bid Opener](08_bid_opener.md) | **Start Evaluation** on the tender — the hand-off from tender to evaluation | [Committee Chair](13_committee_chair.md) + evaluators | The evaluation shows In Progress; scoring assignments generated automatically |
| H9 | [Technical](10_technical_evaluator.md) / [Commercial evaluators](11_commercial_evaluator.md) → [Chair](13_committee_chair.md) | All technical scores in, moderation clean → **Lock Technical** | [Tender Administrator](07_tender_administrator.md) | The technical lock; frozen assignments; the score audit trail |
| H10 | [Tender Administrator](07_tender_administrator.md) | **Confirm Qualified** — the qualified-bidder set is recorded (the 70-point floor) | [Bid Opener](08_bid_opener.md) | An audit entry recording the confirmed set — the ONLY set the opening ceremony may open |
| H11 | [Bid Opener](08_bid_opener.md) (authorizer) | **Authorize Opening**, then a **different** Bid Opener presses **Open Commercial Envelopes** (dual control; the tender preparer is barred — a no-conflict rule) | [Commercial Evaluator](11_commercial_evaluator.md) / [Chair](13_committee_chair.md) | Audit entries for the authorization and for every opened envelope, each with its seal fingerprint re-verified |
| H12 | [Committee](12_committee_member.md) ruling vote + [Chair](13_committee_chair.md) endorsement | Voting closed, verdict recorded, evaluation completed and locked | [Buyer](04_procurement_buyer.md) | Ranking lines with their calculation basis; the committee decision; the closure pack |
| H13 | [Buyer](04_procurement_buyer.md) → [Chair](13_committee_chair.md) | **Recommend** → **Endorse** → **Submit for DoA Approval** (the request enters Award) | [Award Approver](16_award_approver_committees.md) | The award basis; the written justification where a non-lowest bidder was chosen (the system requires it and alerts oversight) |
| H14 | [Award Approver](16_award_approver_committees.md) | The approval decision locks the award — it can never change — and the request moves to Contract | [Legal / Contract Manager](17_legal_contract_manager.md) | The approved award record; notifications to the requester and the buyer |
| H15 | [Legal / Contract Manager](17_legal_contract_manager.md) | Contract signed (e-signature sync or **Confirm External Signature**) — the PO gate becomes passable | [PO Issuer](18_po_issuer.md) / [Buyer](04_procurement_buyer.md) | The signed contract record; coverage validation; the PO gate now passes |
| H16 | [Buyer](04_procurement_buyer.md) | **Run Readiness Checklist** → **Create PO**; then the PO Issuer presses **Issue PO** (the only confirm authority; consumes the reservation) | [Vendor](21_vendor_portal_user.md) | The readiness checklist results; audit entries for the issue and the budget commitment; acknowledgement notifications |
| H17 | [Goods Receiver](19_goods_receiver_closeout.md) | **Submit Receipt** → **Certify** (the certifier must be a different person — a no-conflict rule) | [Closeout Approver](19_goods_receiver_closeout.md) / [Vendor Performance Owner](20_vendor_performance_owner.md) | The certification audit entry; the service completion certificate; milestone updates |
| H18 | [Closeout Approver](19_goods_receiver_closeout.md) | **Close Procurement File** (checklist green) | [Budget Approver (FP&A)](03_budget_approver_fpa.md) (releases), [Auditor](24_auditor.md) | The frozen Closure Pack document; released reservations; the request shows Closed |
| H19 | [Requester](01_requester.md) (emergency request) → [Head of Procurement](06_head_of_procurement.md) (**Approve & Activate**, 24-hour deadline) → named [Guardian](23_guardian_compliance.md) (post-use review, plus the post-event review at event close) | The emergency lane — runs beside any stage | — | Audit entries for the initiation, every skipped stage, any late-approval breach, and the review's opening and closure; an exception-register entry per activation |

---

## 6. Reading list

- Per-role guides: guides 01 to 25, linked throughout this matrix.
- End-to-end walkthroughs across roles: [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md).
- Every status, verdict, error code and route: [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md).
- What could not be evidenced: [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md).

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
