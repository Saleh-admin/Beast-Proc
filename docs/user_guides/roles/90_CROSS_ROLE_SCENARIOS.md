# BEAST PROC Cross-Role Scenarios

This is a pack-wide reference for the BEAST PROC role guide pack. It walks three complete, fictional procurement cycles end to end and shows **who does what, in which order, with which buttons, and what the system records**. Each actor is named by ROLE only — for example "the Requester", "the Buyer" — and every role name links to that role's own guide.

**Current-state as of 2026-08-02.** All three scenarios are fictional worked examples. Behavioral claims are tagged where status could be doubted: **[Current]** (live behavior), **[Configuration-dependent]** (behavior exists but is driven by configuration a site administrator controls), **[Planned]** (target state, not live), **[Not evidenced]** (not confirmed in the current system).

**The canonical lifecycle backbone** (corporate Purchase Request, seeded workflow):

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

plus the loop states `returned`, `rejected`, `cancelled`. There is **no** standing `doa_approval` stage — Delegation of Authority (DoA) is resolved at approval time inside the `budget_check` and `awarded` approval stages by the Approval Matrix **[Current]**. Stage sets are workflow *data*: routes can skip stages, and event-context requests may run a different configured workflow without sourcing/tendering stages **[Configuration-dependent]**.

**Control note:** everywhere in these scenarios, what a role *sees* in menus is presentation only. What a role can *do* is enforced server-side by access rights, record rules, Segregation-of-Duties (SoD) rules, and Python gates. Approval stages only work once the site administrator has activated Approval Matrix rows — the shipped template rows are inactive **[Configuration-dependent]**. Monetary boundaries in these scenarios are always "the configured threshold", resolved by the Approval Matrix or the published sourcing-route configuration — this guide quotes no invented numbers.

| Scenario | Context | Route | What it demonstrates |
|---|---|---|---|
| 1 | Corporate / Business Unit (BU) | RFQ (competitive) | The ordinary full cycle: intake, approvals, budget, RFQ, evaluation, award, PO, receipt, closeout |
| 2 | Event | Framework call-off (MSA) | Coverage detection, call-off, operational addendum + automated estimation, event dimensions, reconciliation |
| 3 | Event | RFP escalated to formal tender | Returns, lots, qualification blocks, committees, sealed envelopes, COI, moderation, SoD-heavy award, contract gate, NCR |

---

## Scenario 1 — Simple corporate BU RFQ

An ordinary Business Unit requirement: clear scope, budget available, several qualified suppliers, quotations compared, one winner, purchase order, receipt, closeout.

### 1.1 Scenario facts

| Fact | Value (fictional) |
|---|---|
| Need | Replacement office AV equipment for one BU meeting floor |
| Context | Corporate ("Business Line" = corporate; department set) **[Current]** |
| Estimated value | Inside the configured RFQ value band of the published SOURCING.ROUTES configuration **[Configuration-dependent]** |
| Budget | An exact matching budget line exists with sufficient available amount |
| Market | Three qualified suppliers on the vendor master (meets the configured minimum of qualified vendors, seeded 3) **[Configuration-dependent]** |
| Route outcome | `rfq` recommended and confirmed without deviation |
| Contract | Below the configured formal-contract triggers — no formal contract required; PO gate passes **[Configuration-dependent]** |
| Roles on stage | Requester, Business Approver/Department Head, FP&A Budget Approver, Buyer, Tender Administrator, Bid Opener, Technical Evaluator, Commercial Evaluator, Committee Chair, Committee Secretary, Award Approver, Legal/Contract Manager, PO Issuer, Vendor, Goods Receiver, Vendor Performance Owner, Closeout Approver |

### 1.2 Stage-by-stage flow

| Step | Stage/state | Actor (role) | Action (exact button where evidenced) | System result / audit | Next owner |
|---|---|---|---|---|---|
| 1 | PR `draft` | [Requester](01_requester.md) | Command Center tile **Buy Something**; pick catalogue items into the cart; checkout **Create Request**; complete justification + department; **Submit** | PR created with lines (each line carries a spend pool); validations run; workflow BEAST.PR starts; NTF-101 confirms receipt **[Current]** | Business Approver |
| 2 | `submitted` | [Business Approver](02_business_approver_department_head.md) | **Start Business Review** | Stage entered; approval request opened and approvers notified (NTF-102) | Business Approver |
| 3 | `business_review` (approval, protected) | [Business Approver](02_business_approver_department_head.md) (matrix-resolved) | **Claim Approval** then **Approve** | Decision re-validated against the matrix and SoD (requester can never approve own request); PR advances to `budget_check`; NTF-103 | FP&A |
| 4 | `budget_check` (approval, protected) | [FP&A Budget Approver](03_budget_approver_fpa.md) | **Clear Budget** → in the clearance workspace **Clear Full Amount** | Every line reserved against its exact budget line (all-or-nothing); Budget Validation Engine verdicts pass; NTF-109 had flagged clearance needed on entry | Department Head (DoA) |
| 5 | `budget_check` (DoA band, same stage) | Department Head (derived by the matrix, `approver_source=department_head`) | **Approve** on the "DoA Authority" approval request | Second approval opens inside the same stage when DoA-band matrix rows exist; standing delegate substitution applies if configured; PR advances to `approved` **[Configuration-dependent]** | System |
| 6 | `approved` (auto-advance milestone) | System | — (no button) | Milestone recorded and timelined, then the engine passes straight into `sourcing` **[Current]** | Buyer |
| 7 | `sourcing` | [Buyer](04_procurement_buyer.md) | Sourcing Workbench: **Assess Route** → **Confirm Route** → **Approve Strategy** | Engine recommends `rfq` from the published value bands; confirmation audited (`SRC-ROUTE-CONFIRM`); on strategy completion a draft Tender and its Evaluation record are auto-created (`SRC-EVAL-AUTOGEN`); buyer worklist intake NTF-106 | Tender Administrator |
| 8 | `tendering` | [Tender Administrator](07_tender_administrator.md) | Author criteria/deadlines/invitations/documents; **Approve Release** → **Release** | Release preconditions checked (published template, future deadline, minimum invitations, criteria weights = 100, controlled document); content SHA-256 hashed; vendors invited (NTF-114); PR auto-advances to `bidding`; release author recorded for SoD | Vendors |
| 9 | `bidding` | [Vendor](21_vendor_portal_user.md) ×3 | Portal `/vendor/beast/invitations`: **Acknowledge Participation**; **Save Cost Sheet**; **Validate & Submit (seals on close)** | Sealed submissions recorded (`SUB-RECEIVED`), versioned, hash-fingerprinted; late bids flagged and never sealed | Tender Administrator |
| 10 | `bidding` → `evaluation` | [Tender Administrator](07_tender_administrator.md) (or deadline cron) | **Close Submissions** | Bids sealed; PR advances to `evaluation` | Committee Chair |
| 11 | `evaluation` | [Tender Administrator](07_tender_administrator.md) / [Committee Chair](13_committee_chair.md) | **Constitute** the committee; then [Bid Opener](08_bid_opener.md) presses **Start Evaluation** | Quorum ≥ 3 enforced; COI declared by all members before access; scoring assignments auto-generated | Evaluators |
| 12 | `evaluation` | [Technical Evaluator](10_technical_evaluator.md)s | **My Scoring** — score each assigned criterion per bidder with a mandatory reason | Scores immutable once created; evaluators see only their own scores until completion **[Current]** | Committee Chair |
| 13 | `evaluation` | [Committee Chair](13_committee_chair.md) | **Lock Technical** | Requires every technical assignment scored and variance moderation clean; commercial data still sealed | Tender Administrator |
| 14 | `evaluation` | [Tender Administrator](07_tender_administrator.md) | **Confirm Qualified** | The qualified set (bidders at or above the technical pass threshold, seeded default 70) is recorded — audit `EVA-QUAL-CONFIRM` **[Configuration-dependent]** | Bid Opener |
| 15 | `evaluation` | [Bid Opener](08_bid_opener.md) A, then Bid Opener B | **Authorize Opening**; then **Open Commercial Envelopes** | Dual control: authorizer ≠ executor ≠ tender preparer (SOD-02); every seal hash re-verified; `OPEN-BID` audit per submission; non-qualified envelopes stay sealed forever | Commercial Evaluator / Chair |
| 16 | `evaluation` | [Commercial Evaluator](11_commercial_evaluator.md), [Committee Chair](13_committee_chair.md) | Commercial scoring via **My Scoring**; **Compute Ranking**; committee votes; **Close Voting**; **Endorse & Close**; **Complete**; **Lock (Final)** | Ranking computed with mandatory calculation basis per line; combined weighting applies (governed policy default 60/40) **[Configuration-dependent]**; evaluation locked (`EVA-LOCK`) | Buyer |
| 17 | `evaluation` → `awarded` | [Buyer](04_procurement_buyer.md) | Award Center: **Propose (Lowest Compliant)** → **Recommend**; Chair **Endorse**; then **Submit for DoA Approval** | Recommend blockers checked (evaluation locked, committee closed, budget valid, dimensions valid, lines within qualified set); PR enters the `awarded` approval stage | Award Approver |
| 18 | `awarded` (approval, protected) | [Award Approver](16_award_approver_committees.md) (matrix-resolved) | **Approve** | Award locked `approved` (immutable); SOD-05 prevents the Buyer being the sole final award approver; PR advances to `contracted`; requester + buyer notified (NTF-107) | Legal / Contract Manager |
| 19 | `contracted` | [Legal / Contract Manager](17_legal_contract_manager.md) | **Assess Requirement** | Value/duration below the configured formal triggers → no formal contract required → the PO gate passes without a signed contract **[Configuration-dependent]** | Buyer / PO Issuer |
| 20 | `contracted` → `po_issued` | [Buyer](04_procurement_buyer.md) then [PO Issuer](18_po_issuer.md) | **Run Readiness Checklist** → **Create PO** → **Issue PO** | All readiness rows pass (AWARD, GATE, BUDGET, VENDOR, DIMENSIONS, PRICE, DATES, TAX, CAPEX, NO_BLOCKERS); cleared reservation consumed into a commitment (`BUD-COMMIT`); `PO-ISSUED`; NTF-111. The PR banner advance from `contracted` onward is a manual stage advance **[Current]** | Vendor |
| 21 | `po_issued` | [Vendor](21_vendor_portal_user.md) | Portal `/vendor/beast/pos` — acknowledge the PO | Acknowledgement recorded; NTF-112 | Goods Receiver |
| 22 | `delivered` | [Goods Receiver](19_goods_receiver_closeout.md); certification by the [Buyer](04_procurement_buyer.md) | **Submit Receipt**; then **Certify** | Per-line accepted/rejected quantities; receiver ≠ certifier enforced (SoD); `REC-CERTIFIED`; NTF-113 | Business Approver |
| 23 | `delivered` | [Business Approver](02_business_approver_department_head.md) (or the Requester as business owner) | **Confirm Completion** on the PO control | Completion confirmation recorded — a precondition for closing the PO control | Vendor Performance Owner |
| 24 | `delivered` | [Vendor Performance Owner](20_vendor_performance_owner.md) | Scorecard: **Apply KPI Template** → **Submit** → **Approve** | PO-closure scorecard approved (self-scoring blocked by SoD); default closure checklist requires it **[Configuration-dependent]** | Closeout Approver |
| 25 | `delivered` → `closed` | [Goods Receiver & Closeout](19_goods_receiver_closeout.md) (Closeout Approver authority) | Closure record: **Evaluate** → **Close Procurement File** | Checklist passes (deliveries complete, no open NCR, approved scorecard, invoice rule, no open tasks/changes); frozen Closure Pack document generated; remaining reservations released; PR advances to `closed` **[Current]** | — (file closed) |

**Control note:** the **Close Procurement File** button is visible to the Buyer and Head of Procurement on screen, but the server-side authority for closing is the Closeout Approver (configured authority key) — visibility is not authorization **[Current]**.

### 1.3 Role swimlanes

#### Requester — [guide](01_requester.md)
- Opens **Buy Something**, builds the cart from published catalogue items, checkout **Create Request**.
- States the business justification once on the header; confirms department and corporate context.
- Presses **Submit**; then tracks progress in **My Requests** and the live approval chain on the PR.
- Takes no further action unless the PR is returned; is notified at award (NTF-107).

#### Business Approver / Department Head — [guide](02_business_approver_department_head.md)
- Presses **Start Business Review** on the submitted PR.
- **Claim Approval** → **Approve** at business review (or **Refuse** → "Refuse and Return" for corrections).
- As Department Head, decides the DoA-band approval inside `budget_check` when matrix rows require it.
- Later presses **Confirm Completion** on the PO control after delivery.

#### FP&A Budget Approver — [guide](03_budget_approver_fpa.md)
- Receives NTF-109 on entry to `budget_check`; opens **Clear Budget**.
- Reviews per-line verdicts in the clearance workspace; presses **Clear Full Amount**.
- Approves the budget-check stage; reservation lifecycle (cleared → consumed at PO) then runs automatically.

#### Buyer — [guide](04_procurement_buyer.md)
- Picks up the sourcing case (NTF-106); **Assess Route**, **Confirm Route**, **Approve Strategy**.
- After evaluation lock: **Propose (Lowest Compliant)**, **Recommend**, **Submit for DoA Approval**.
- Runs **Run Readiness Checklist** and **Create PO**; certifies the receipt (**Certify**) as the second pair of eyes.

#### Tender Administrator — [guide](07_tender_administrator.md)
- Authors the RFQ content: criteria, deadlines, invitations, controlled document.
- **Approve Release** → **Release**; **Close Submissions** at deadline; **Confirm Qualified** after technical lock.

#### Bid Opener — [guide](08_bid_opener.md)
- Presses **Start Evaluation** on the tender (the tender→evaluation hand-off).
- Two different Bid Openers run the ceremony: **Authorize Opening**, then **Open Commercial Envelopes**.

#### Evaluators and committee — [Technical](10_technical_evaluator.md) · [Commercial](11_commercial_evaluator.md) · [Chair](13_committee_chair.md) · [Secretary](14_committee_secretary.md)
- Members declare COI; the Chair/Tender Administrator presses **Constitute**.
- Technical Evaluators score in **My Scoring** (reason mandatory); Chair presses **Lock Technical**.
- Commercial Evaluators score after opening; Chair presses **Compute Ranking**, runs the vote, **Close Voting**, **Endorse & Close**, **Complete**, **Lock (Final)**; the Secretary maintains the record and closure pack.

#### Award Approver — [guide](16_award_approver_committees.md)
- Decides the `awarded`-stage approval request; SOD-05 guarantees the Buyer is never the sole final approver.

#### Legal / Contract Manager — [guide](17_legal_contract_manager.md)
- **Assess Requirement** — records that no formal contract is required at this value/duration, which satisfies the PO gate.

#### PO Issuer — [guide](18_po_issuer.md)
- The only role that presses **Issue PO**; the underlying PO confirmation re-checks the contract gate, budget validity and dimension signature **[Current]**.

#### Vendor — [guide](21_vendor_portal_user.md)
- **Acknowledge Participation**, prices the cost sheet, **Validate & Submit (seals on close)**; later acknowledges the PO on the portal.

#### Goods Receiver, Vendor Performance Owner, Closeout — [guide](19_goods_receiver_closeout.md) · [guide](20_vendor_performance_owner.md)
- Goods Receiver: **Submit Receipt** per delivery.
- Vendor Performance Owner: approves the PO-closure scorecard.
- Closeout authority: **Evaluate** → **Close Procurement File**.

### 1.4 Key records and documents created

- **Purchase Request (PR)** with lines (each line: spend pool, catalogue item, financial signature, one reservation).
- **Approval requests**: business review, budget check, DoA band, award — each with its decision trail.
- **Budget reservations** (one per line, cleared → consumed).
- **Sourcing case** (route basis + confirmation audit).
- **Tender** (RFQ) with criteria, invitations, controlled document, release hash.
- **Sealed bid submissions** (3), each with a SHA-256 fingerprint.
- **Evaluation** with assignments, immutable scores, ranking lines; **Committee** with votes and endorsement.
- **Award** (approved, immutable) with award lines and calculation basis.
- **Contract assessment** result (no formal contract required).
- **PO control + purchase order** (issued, acknowledged).
- **Receipt (GRN)**, certification, completion confirmation.
- **Vendor scorecard** (po_closure trigger), **Closure record + frozen Closure Pack document**.
- Throughout: append-only **audit events**, timeline entries, and in-app notifications.

### 1.5 State transitions chain

- PR: `draft → submitted → business_review → budget_check → approved → sourcing → tendering → bidding → evaluation → awarded → contracted → po_issued → delivered → closed`
- Sourcing case: `intake → route_assessment → strategy_approval → completed`
- Tender: `draft → approved_release → released → submission_closed → evaluation → awarded`
- Bid submission: `draft → submitted → sealed` (opened bids remain state `sealed` with opening markers) **[Current]**
- Evaluation: `not_started → in_progress → completed → locked`; Committee: `draft → constituted → closed`
- Award: `draft → recommended → endorsed → approved`
- PO control: `draft → ready → po_created → issued → acknowledged → closed`
- Receipt: `pending → accepted`; Closure: `draft → ready → closed`
- Reservations: `cleared → consumed` (remainder `released` at closure)

### 1.6 Decisions and audit evidence

| Decision | Decider (role) | Evidence recorded |
|---|---|---|
| Business need is valid | Business Approver | Approval decision + timeline; SoD check `PR-APPROVE` |
| Funds available and coded correctly | FP&A Budget Approver | Per-line reservations; Budget Validation verdicts stored on the PR |
| DoA authority for the value band | Department Head (matrix-derived) | DoA approval request; delegation basis shown when a standing delegate acted |
| Route = RFQ | Buyer (engine-recommended) | `SRC-ROUTE-CONFIRM` audit; route basis on the case |
| Release the RFQ | Tender Administrator | Release content hash; frozen deadline/threshold snapshots |
| Qualified set | Tender Administrator | `EVA-QUAL-CONFIRM` audit |
| Open commercial envelopes | Two Bid Openers (dual control) | `EVA-OPEN-AUTH`, `OPEN-BID` per submission with seal hash verification |
| Winner | Buyer proposes, Chair endorses, Award Approver approves | Award basis, endorsement, approval decision; ranking lines with calculation basis |
| Accept delivery | Goods Receiver + certifier (different users) | Receipt lines, `REC-CERTIFIED` |
| Close the file | Closeout authority | Closure checklist results + frozen Closure Pack |

### 1.7 Return and rework branches

- **Business review refusal**: the approver uses **Refuse** → "Refuse and Return"; the PR moves to `returned` with flagged lines and an instruction (NTF-105). The Requester corrects and presses **Submit** — the same workflow instance resumes at the return target; nothing restarts from zero **[Current]**.
- **Budget shortfall**: the clearance workspace shows a per-line verdict (e.g. "SHORT … — transfer into this line") with in-context remedies: Reserve / **Correct GL** / **Correct Dims** / Create Line / **Request Budget Transfer…** — FP&A resolves and re-clears; nobody edits the PR state directly.
- **Late bid**: stored, flagged late, never sealed or opened; the vendor is notified.
- **Rejected receipt lines**: mandatory rejection reason; corrections arrive as a **new** receipt (append-only), not an edit.

### 1.8 Confidentiality boundaries

> **Confidentiality:** Technical Evaluators never see commercial envelopes, prices, or ranking lines before technical lock — enforced by record rules, not screen design. Vendors see only their own invitation, submissions, clarification answers and addenda. Evaluators see only their own scores until the evaluation completes. The asker's identity in bidder Q&A is never exposed. Non-qualified bidders' commercial envelopes remain sealed forever. **[Current]**

> **SoD:** the Requester can never approve their own request; the tender preparer can never open bids; the receipt submitter can never certify the same receipt; the Buyer can never be the sole final award approver (SOD-05); a Vendor Performance Owner cannot approve a scorecard they scored themselves.

### 1.9 Final record chain

PR → approval decisions (business, budget, DoA) → per-line budget reservations → sourcing case (route basis) → RFQ tender (release hash) → 3 sealed submissions → evaluation (scores, qualified set, dual-control opening, ranking) → committee endorsement → approved award → contract assessment (not required) → PO control + issued PO → vendor acknowledgement → certified receipt → completion confirmation → approved scorecard → closure record + frozen Closure Pack → PR `closed`. Every link is connected, append-only audited, and reconstructable from the Audit Center by the [Auditor](24_auditor.md).

---

## Scenario 2 — Simple event framework call-off

An event-context requirement where a Master Service Agreement (MSA / framework) already covers the need. Competition is skipped — **only** competition. Business authorization, budget, DoA, contract coverage, SoD, PO authority and audit all still apply **[Current]**.

### 2.1 Scenario facts

| Fact | Value (fictional) |
|---|---|
| Need | Site cleaning services for one festival event, dates within the event window |
| Context | Event ("Is this procurement related to an event?" = Yes → Event mandatory) **[Current]** |
| Event dimension | L9 EVENT financial dimension enabled for event context and carried on every line **[Configuration-dependent]** |
| Coverage | An active MSA framework coverage line covers the item, supplier, price, dates and event applicability — a computed status, never a checkbox **[Current]** |
| Estimated value | Within the coverage ceiling headroom |
| Route outcome | `framework_calloff` (coverage precedence beats value bands) **[Current]** |
| Operational addendum | Required — the event mandates it; the Event-Profile × Spend-Pool matrix shapes its content only **[Current]** |
| Contract | The signed/active framework itself satisfies the PO contract gate **[Current]** |
| Roles on stage | Requester, Business Approver/Department Head, FP&A Budget Approver, Buyer, Vendor, PO Issuer, Goods Receiver, Closeout Approver |

**Control note:** event PRs may run a differently configured workflow (a live environment has used an event workflow without sourcing/tendering stages, with procurement executed at object level). The stage bar you see depends on the workflow route configuration; the *objects and controls* below are the same either way **[Configuration-dependent]**.

### 2.2 Stage-by-stage flow

| Step | Stage/state | Actor (role) | Action (exact button where evidenced) | System result / audit | Next owner |
|---|---|---|---|---|---|
| 1 | PR `draft` | [Requester](01_requester.md) | **Buy Something** → select the covered catalogue item; answer the event question Yes and pick the Event; **Create Request**; attach the event sourcing-pack documents; **Submit** | Event locked on the PR; L9 EVENT dimension populated on lines; the four sourcing-pack document slots are mandatory for event context **[Current]**; NTF-101 | Business Approver |
| 2 | `submitted` → `business_review` | [Business Approver](02_business_approver_department_head.md) | **Start Business Review**; **Claim Approval** → **Approve** | Business authorization recorded — a call-off never skips this **[Current]** | FP&A |
| 3 | `budget_check` | [FP&A Budget Approver](03_budget_approver_fpa.md) | **Clear Budget** → **Clear Full Amount** | The financial signature (company + effective GL + budget-keyed dimensions **including L9 EVENT** + period) must match one budget line exactly; reservation cleared. If the entity's budget operating mode resolves to *external*, clearance instead records an external reference + attestation and may await an External Budget Confirmation approval **[Configuration-dependent]** | Department Head (DoA) |
| 4 | `budget_check` (DoA band) | Department Head (matrix-derived) | **Approve** the "DoA Authority" request | DoA is never skipped by a call-off **[Current]** | System |
| 5 | `approved` → `sourcing` | System, then [Buyer](04_procurement_buyer.md) | **Assess Route** | Active framework coverage detected → route `framework_calloff` recommended (coverage precedence is first) **[Current]** | Buyer |
| 6 | `sourcing` | [Buyer](04_procurement_buyer.md) | **Confirm Route** → **Approve Strategy** | No deviation, so no deviation approval needed; strategy completion **executes the call-off**; case `completed` | Buyer |
| 7 | Call-off object | [Buyer](04_procurement_buyer.md) | Framework call-off: **Confirm** | Ceiling headroom checked under a row lock; call-off `confirmed`; a draft PO control is auto-created anchored to the call-off — the framework coverage acts as the signed contract for the PO gate **[Current]** | Vendor |
| 8 | Operational addendum | [Vendor](21_vendor_portal_user.md) | Portal "Event Operational Addendum" pages: **Save Section** per section (or "Answer this section Not applicable") → **Submit Complete Addendum** | The event mandates the addendum; profile × pool matrix selects the content sections; the governed default template fills configuration gaps **[Current]**. The enforcement gate location for call-offs is configured per deployment **[Configuration-dependent]** | Internal estimators |
| 9 | Automated estimation | Internal estimation owners (per-section owners, finalized by Procurement — the [Buyer](04_procurement_buyer.md)) | Review the auto-created internal estimate | Submitting the typed addendum response auto-creates/opens the internal Operational Estimate and runs the first derivation pass; quantity-driver patterns compute costs from confidential event pricelist rates; unresolved sections block completion **[Current]** | Buyer |
| 10 | PO readiness | [Buyer](04_procurement_buyer.md) | **Run Readiness Checklist** → **Create PO** | GATE row passes on framework coverage; BUDGET row consumes the cleared reservation into a commitment (`BUD-COMMIT`); DIMENSIONS row re-resolves the signature live | PO Issuer |
| 11 | PO issue | [PO Issuer](18_po_issuer.md) | **Issue PO** | PO confirmed (`PO-ISSUED`, NTF-111); vendor notified | Vendor |
| 12 | Supplier confirmation | [Vendor](21_vendor_portal_user.md) | Portal `/vendor/beast/pos` — acknowledge the PO | PO control `acknowledged`; NTF-112 | Goods Receiver |
| 13 | Delivery | [Goods Receiver](19_goods_receiver_closeout.md) | **Submit Receipt** per service period; certifier (different user) presses **Certify** | Service completion certificate generated on certification; receiver ≠ certifier SoD; NTF-113 | Business Approver |
| 14 | Completion | [Business Approver](02_business_approver_department_head.md) or the Requester | **Confirm Completion** | Completion recorded on the PO control | FP&A / Closeout |
| 15 | Reconciliation | [FP&A Budget Approver](03_budget_approver_fpa.md) | Review Reporting → "Dimension Reconciliation (Finance)" | Vendor-bill journal lines checked against PO dimension levels; bills book to the approved GL by default (audited alignment, rollout dial) **[Configuration-dependent]**. Invoice posting reduces the open commitment; the invoice mirror on the PO control is read-only **[Current]** | Closeout |
| 16 | Closeout | Closeout authority ([guide](19_goods_receiver_closeout.md)) | **Evaluate** → **Close Procurement File** | Closure checklist passes; frozen Closure Pack; remaining reservation amounts released; coverage headroom on the framework permanently reflects the consumed call-off amount | — |

### 2.3 Role swimlanes

#### Requester — [guide](01_requester.md)
- Answers the event question Yes; the Event becomes mandatory and, once submitted, cannot be silently changed.
- Picks the covered catalogue item in **Buy Something** — "Under MSA" shows as a computed coverage status.
- Attaches the event sourcing-pack documents (mandatory in event context); **Submit**; tracks in **My Requests**.

#### Business Approver / Department Head — [guide](02_business_approver_department_head.md)
- Approves business review and the DoA band exactly as for any PR — the call-off does not shorten authorization.
- Confirms completion after delivery.

#### FP&A Budget Approver — [guide](03_budget_approver_fpa.md)
- Clears budget against the event-dimensioned budget line (L9 EVENT is part of the exact signature).
- Handles the External Budget Confirmation approval if the entity operates in external budget mode **[Configuration-dependent]**.
- Reviews Dimension Reconciliation after billing.

#### Buyer — [guide](04_procurement_buyer.md)
- **Assess Route** (coverage wins), **Confirm Route**, **Approve Strategy** (executes the call-off), call-off **Confirm**.
- Owns readiness and **Create PO**; finalizes the internal estimate produced from the vendor's operational addendum.

#### Vendor — [guide](21_vendor_portal_user.md)
- Completes the typed Event Operational Addendum on the portal (**Save Section**, **Submit Complete Addendum**) — operational facts only; never sees MDLBEAST internal rates.
- Acknowledges the PO; delivers; responds to any receipt issue.

#### PO Issuer / Goods Receiver / Closeout — [guide](18_po_issuer.md) · [guide](19_goods_receiver_closeout.md)
- PO Issuer presses **Issue PO** (the confirmation re-checks the framework-as-contract gate).
- Goods Receiver submits receipts; a different user certifies; the closeout authority closes the file.

### 2.4 Key records and documents created

- Event-context **PR** (Event locked; L9 EVENT on lines; sourcing-pack documents attached).
- Approval decisions (business, budget/DoA); **budget reservation** per line (event-dimensioned) — or an **External Budget Confirmation** in external mode **[Configuration-dependent]**.
- **Sourcing case** with route basis `framework_calloff`; **framework call-off** record consuming coverage headroom.
- Vendor **Operational Addendum response** (typed, versioned) + auto-created **internal Operational Estimate** (confidential rates).
- **PO control + PO** (anchored to the call-off; coverage acts as the signed contract), vendor acknowledgement.
- **Receipts + service completion certificate**, completion confirmation, **Dimension Reconciliation** results, closure record + Closure Pack.

### 2.5 State transitions chain

- PR: standard backbone, with tendering/bidding/evaluation passed through ungated for a framework route (or absent entirely on an event-configured workflow) **[Configuration-dependent]**
- Sourcing case: `intake → route_assessment → strategy_approval → completed`
- Framework call-off: `draft → confirmed → po_created`
- Framework coverage: stays `active`, headroom reduced (would become `exhausted` at ceiling)
- Operational addendum response: section statuses → complete; estimate derived
- PO control: `draft → ready → po_created → issued → acknowledged → closed`; reservation `cleared → consumed`

### 2.6 Decisions and audit evidence

| Decision | Decider (role) | Evidence recorded |
|---|---|---|
| Event linkage and scope | Requester + Business Approver | Event question, locked Event, sourcing-pack documents, approval decision |
| Coverage applies | System (computed) + Buyer confirmation | Coverage line match (item, supplier, dates, event applicability, ceiling headroom); route basis audit |
| Funds | FP&A | Exact-signature reservation incl. L9 EVENT; or external confirmation record |
| Call-off execution | Buyer | Call-off confirm under row-locked ceiling check |
| PO issue | PO Issuer | `PO-ISSUED`; gate satisfied by the framework |
| Delivery accepted | Goods Receiver + certifier | Receipt + service completion certificate |
| Financial truth | FP&A | Commitment consumption, invoice mirror, Dimension Reconciliation (guardian-flagged when drift exists) |

### 2.7 Return and rework branches

- **Coverage invalid or exhausted** at assessment: the request is flagged "MSA coverage exception — Procurement review required" and proceeds down a normal competitive route instead — never a silent bypass **[Current]**.
- **Incomplete addendum**: sections left unresolved block estimate completion; the Vendor is asked to complete or mark sections "Not applicable".
- **Clearance blocked** ("no exact budget line"): FP&A corrects dimensions or funds the line by governed transfer from the clearance workspace.
- **Receipt dispute**: rejected lines require a reason; a new receipt records the correction.

### 2.8 Confidentiality boundaries

> **Confidentiality:** the Event Operational Pricelist (internal rates) is confidential — hidden from vendors and from Technical Evaluators by design; the vendor describes operational facts, MDLBEAST costs them internally **[Current]**. The vendor sees only its own invitations, addendum, POs and receipts. Budget amounts and reservations are Finance-side records, not portal content.

> **SoD:** call-off speed changes nothing about segregation: requester ≠ approver, receiver ≠ certifier, and only the PO Issuer confirms the PO.

### 2.9 Final record chain

Event PR (L9 EVENT) → approvals (business, budget, DoA) → event-dimensioned reservation → sourcing case (`framework_calloff` basis) → call-off (ceiling-checked) → vendor Operational Addendum → auto-derived internal estimate → PO control (framework satisfies the contract gate) → issued PO → vendor acknowledgement → receipts + service completion certificate → completion confirmation → invoice reconciliation + Dimension Reconciliation → closure + Closure Pack. The framework's remaining ceiling and the event's cost picture are both permanently updated.

---

## Scenario 3 — Tough RFP escalated to a formal tender (event production infrastructure, multi-lot)

A high-value, high-risk event requirement — production infrastructure in two lots (staging structures; power distribution). The intake is initially incomplete and returned; the engine recommends RFP; the organization decides on a **formal tender**, which is a governed route deviation; committees, sealed envelopes, COI, moderation and the full award/contract/PO control chain follow.

### 3.1 Scenario facts

| Fact | Value (fictional) |
|---|---|
| Need | Event production infrastructure: Lot A staging structures, Lot B power distribution |
| Context | Event (Event mandatory; L9 EVENT dimension; operational addendum required) **[Current]** |
| Classification | Two spend pools under the same L1 spend domain; the L1 domain supplies the default GL, fallback product, Category Manager and sourcing/evaluation profile **[Current]** |
| Estimated value | Above the configured RFP band; formal tender chosen — per policy, tender at this band is a documented deviation **[Configuration-dependent]** |
| Vendors | Four candidates; one fails qualification, leaving fewer than the configured minimum → release blocks until resolved |
| Evaluation | Two committees (Technical approving + Commercial); external specialist on the technical committee; 70 technical floor (seeded default); combined ranking at the governed 60/40 default **[Configuration-dependent]** |
| Contract | Above the configured formal-contract triggers (shipped default SAR 5,000,000 or 12 months) → full contract review before any PO **[Configuration-dependent]** |
| Delivery | Staged milestones; one delivery raises a receipt variance and an NCR |
| Roles on stage | All of Scenario 1, plus [Category Manager](05_category_manager.md), [Head of Procurement](06_head_of_procurement.md), [Committee Member](12_committee_member.md), [External Reviewer](15_external_reviewer.md), [Guardian](23_guardian_compliance.md) (oversight), [Auditor](24_auditor.md) (assurance) |

### 3.2 Stage-by-stage flow

| Step | Stage/state | Actor (role) | Action (exact button where evidenced) | System result / audit | Next owner |
|---|---|---|---|---|---|
| 1 | `draft` → `submitted` | [Requester](01_requester.md) | **Buy Something** + free-text "Add a requirement" lines for both lots; event = Yes; **Submit** | Lines carry spend pools; event documents attached; NTF-101 | Business Approver |
| 2 | `business_review` | [Business Approver](02_business_approver_department_head.md) | **Refuse** → "Refuse and Return" with flagged lines + instruction ("power specifications incomplete") | PR state `returned`; targeted return recorded (`WF-RETURN`); NTF-105 to the Requester **[Current]** | Requester |
| 3 | `returned` → resume | [Requester](01_requester.md) | Correct the flagged lines and specifications; **Submit** | Same workflow instance resumes at the return target (`WF-RESUME`) — no restart | Business Approver |
| 4 | `business_review` | [Business Approver](02_business_approver_department_head.md) | **Claim Approval** → **Approve** | Business authorization recorded | FP&A |
| 5 | `budget_check` | [FP&A Budget Approver](03_budget_approver_fpa.md) | **Clear Budget** → **Clear Full Amount** | Each lot's lines reserve against their own exact budget lines (one account never funds the rest) **[Current]** | Department Head (DoA) |
| 6 | `budget_check` (DoA band) | Department Head, per the matrix band for this value | **Approve** the "DoA Authority" request | High band resolved by the Approval Matrix; standing delegate substitution possible **[Configuration-dependent]** | System |
| 7 | `approved` → `sourcing` | System → [Buyer](04_procurement_buyer.md) | — | Compatible lines group into execution packages; here both lots share coverage/L1/evaluation-mode/need-date signature → one package, one sourcing case **[Current]** | Buyer |
| 8 | `sourcing` | [Buyer](04_procurement_buyer.md) | **Assess Route** | Engine recommends `rfp` from the published value bands and L1 profile; anti-splitting screen runs across the 30-day window (warn-only unless configured to block) **[Configuration-dependent]** | Buyer |
| 9 | `sourcing` | [Buyer](04_procurement_buyer.md) → deviation approver | Select route `tender`; enter the deviation reason; **Confirm Route** | Route deviation recorded and audited (`SRC-ROUTE-DEVIATION`); approver resolved from `route_deviation` matrix rows, defaulting to the [Head of Procurement](06_head_of_procurement.md) **[Configuration-dependent]**; exception notification NTF-130 | Buyer |
| 10 | `sourcing` | [Buyer](04_procurement_buyer.md) | **Approve Strategy** | Case `completed`; draft Tender + Evaluation auto-created for the competitive route; Tender Administrator task opened | Tender Administrator |
| 11 | Vendor qualification | [Buyer](04_procurement_buyer.md) / [Category Manager](05_category_manager.md) | Vendor Master: **Start Qualification** → **Mark Qualified** for candidates | Unqualified vendors cannot be invited (QUO-001 gate on invitations) **[Current]** | Tender Administrator |
| 12 | `tendering` — authoring | [Tender Administrator](07_tender_administrator.md) | Author the tender: criteria (technical + commercial kinds, weights totalling 100 each — both kinds mandatory for a tender), sealed RFP parent lines for both lots, controlled documents, response template, invitations | Content assembled; criteria frozen at release; lots appear to vendors as sealed line groups (one workbook worksheet per spend pool) **[Current]** | Chair |
| 13 | Committee constitution | [Committee Chair](13_committee_chair.md) / [Tender Administrator](07_tender_administrator.md) | Load a committee template; every member declares COI (the COI Declare action on their own row); **Constitute** | Quorum ≥ 3; exactly one chair + one secretary; the PR Requester is barred from membership; the [External Reviewer](15_external_reviewer.md) may sit on the technical committee only — never a commercial committee **[Current]** | Chair |
| 14 | COI recusal | A voting [Committee Member](12_committee_member.md) | Declares a conflict of interest on their own member row | Conflicted member replaced by a declared conflict-free alternate and deactivated — membership is append-only; constitution cannot proceed with an unresolved conflict **[Current]** | Chair |
| 15 | Release readiness — block | [Tender Administrator](07_tender_administrator.md) | **Approve Release** attempt | One candidate failed qualification → releasable invitations below the configured minimum snapshot → release **blocked** (TND-001). The honest paths: qualify another vendor, or record a documented minimum-invitation exception, which is guardian-flagged; below-minimum competitive situations also notify the Head of Procurement (NTF-131) **[Current]** | Buyer |
| 16 | Resolution | [Buyer](04_procurement_buyer.md) | Qualify a fourth vendor (**Start Qualification** → **Mark Qualified**), add its invitation | Minimum met without an exception; the exception path remains available but unused | Tender Administrator |
| 17 | `tendering` → `bidding` | [Tender Administrator](07_tender_administrator.md) | **Approve Release** → **Release** | Snapshots frozen (minimum invitations, technical pass threshold, combined weights); content SHA-256 hash sealed (`TND-RELEASE` — the release author is barred from later opening bids, SOD-02); RFP lines sealed (`TND-RFP-LINES-SEAL`); the event's operational addendum resolution must be published or release blocks **[Current]**; vendors invited (NTF-114) | Vendors |
| 18 | Invitation + acknowledgement | [Vendor](21_vendor_portal_user.md)s | Portal: **Acknowledge Participation** (or **Decline** with reason) | Invitation states tracked; acknowledgement is a precondition chain for later submission | Vendors |
| 19 | Bidder Q&A | [Vendor](21_vendor_portal_user.md) → [Tender Administrator](07_tender_administrator.md) | Vendor **Submit Question**; Tender Administrator publishes the answer | Published answers visible to all invited vendors of the tender; the asker's identity is never exposed **[Current]** | All bidders |
| 20 | Clarification window | [Tender Administrator](07_tender_administrator.md) | **Open Clarification Window** … **Resume Bidding** | Tender toggles `released ↔ clarification`; new submissions are refused during clarification **[Current]** | Vendors |
| 21 | Formal addendum (deadline extension) | [Tender Administrator](07_tender_administrator.md) | Issue a formal tender addendum with a later submission deadline | The only permitted change to frozen tender fields is a future submission-deadline extension carried by an issued addendum; all invited vendors are notified equally and **must acknowledge** the addendum before they can submit **[Current]** | Vendors |
| 22 | Bidding | [Vendor](21_vendor_portal_user.md)s | Complete required actions per tender: **Acknowledge** addenda, typed Event Operational Addendum (**Save Section** → **Submit Complete Addendum**), price the sealed RFP lines (**Download Workbook (.xlsx)** / **Import Workbook** or **Save Cost Sheet**), then **Validate & Submit (seals on close)** | Typed responses validated; submissions versioned + hash-fingerprinted (`SUB-RECEIVED`); each vendor's addendum submission auto-creates the internal estimate feeding Anticipated True Cost **[Current]** | Tender Administrator |
| 23 | `bidding` close | Deadline cron (or [Tender Administrator](07_tender_administrator.md) early) | **Close Submissions** | Submitted bids sealed; late bids flagged, never sealed; PR advances to `evaluation` | Bid Opener |
| 24 | Evaluation start | [Bid Opener](08_bid_opener.md) | **Start Evaluation** | Requires a constituted committee; scoring assignments auto-generated (every voting member × criterion of their committee's kind × bidder) | Technical committee |
| 25 | Technical scoring | [Technical Evaluator](10_technical_evaluator.md)s + [External Reviewer](15_external_reviewer.md) (at `/reviewer/beast`) | **My Scoring** / portal **Submit Scores** — score + mandatory reason; evidence required for disqualifying or extreme scores | Immutable score rows attributed to each evaluator; the reviewer sees only assigned criteria and bidder identity — never prices **[Current]** | Chair |
| 26 | Missing score / moderation | [Committee Chair](13_committee_chair.md) → original evaluator | **Lock Technical** attempt blocks while an assignment is unscored; after completion, a high-variance criterion opens a moderation record; the **original evaluator** resolves it via **Resolve (append revision)** | SOD-04: neither the Chair nor anyone else may overwrite another member's score — revision rows are appended by the original evaluator only **[Current]** | Chair |
| 27 | Technical lock | [Committee Chair](13_committee_chair.md) | **Lock Technical** | All assignments scored, moderation clean; ranking lines (which carry prices) stay hidden from evaluators until this lock **[Current]** | Tender Administrator |
| 28 | Confirm qualified | [Tender Administrator](07_tender_administrator.md) | **Confirm Qualified** | Bidders at/above the frozen technical pass threshold (seeded default 70; raisable, never lowerable) recorded — `EVA-QUAL-CONFIRM`; one bidder below 70 is eliminated and its commercial envelope will never be opened **[Current]** | Bid Opener |
| 29 | Dual-control opening | [Bid Opener](08_bid_opener.md) A then B | **Authorize Opening**; **Open Commercial Envelopes** | Authorizer ≠ executor ≠ release author (SOD-02); confirmed-set divergence blocks; every seal hash re-verified (mismatch aborts with a guardian alert); `OPEN-BID` per submission | Commercial committee |
| 30 | Commercial evaluation + ranking | [Commercial Evaluator](11_commercial_evaluator.md)s, [Committee Chair](13_committee_chair.md) | Commercial scoring via **My Scoring**; **Compute Ranking** | Price basis: cost-sheet Anticipated True Cost (fingerprint-verified) where present; the price criterion is auto-scored from the price ratio when flagged as the price criterion, otherwise committee-scored **[Configuration-dependent]**; combined ranking at the governed 60/40 default; FX conversions audited; mandatory calculation basis per ranking line | Committees |
| 31 | Committee ruling | Voting [Committee Member](12_committee_member.md)s → [Committee Chair](13_committee_chair.md) | Each member votes (approve / approve with conditions / return / reject / abstain-conflict, reason mandatory); **Close Voting**; **Endorse & Close** | Votes immutable, one per member; the **highest-weight approving committee's decision is the ruling verdict** — lower-weight decisions are advisory; approve-with-conditions spawns evidence-required tasks that block award recommendation until done **[Current]** | Buyer |
| 32 | Evaluation completion | [Committee Chair](13_committee_chair.md) | **Complete** → **Lock (Final)** | `EVA-LOCK`; the [Committee Secretary](14_committee_secretary.md) generates and freezes the closure pack (**Generate**, **Freeze**, **Distribute**) | Buyer |
| 33 | Recommendation — accept or reasoned override | [Buyer](04_procurement_buyer.md) | **Propose (Lowest Compliant)** to accept the system-proposed basis — or **Propose Basis** for a different, split-by-lot basis with a documented non-lowest justification | Non-lowest awards require a recorded justification and raise exception notification NTF-132 to oversight **[Current]**. A separate requester-acceptance step is **[Not evidenced]** in the current award chain — the Requester is notified at award approval (NTF-107) | Chair |
| 34 | Award chain | [Buyer](04_procurement_buyer.md) → [Committee Chair](13_committee_chair.md) | **Recommend**; Chair **Endorse** (or **Return to Buyer** with a note); **Submit for DoA Approval** | Recommend blockers: evaluation locked, committee closed, verdict not rejected, allocations 100%, lines within the qualified set, budget + dimension signatures valid, no open condition tasks **[Current]**; PR enters `awarded` | Award Approver |
| 35 | `awarded` approval (SOD-05) | [Award Approver](16_award_approver_committees.md) (matrix-resolved for the band) | **Approve** | SOD-05: the Buyer can never be the sole final award approver; award locked `approved` (immutable); PR → `contracted`; NTF-107 | Legal |
| 36 | `contracted` | [Legal / Contract Manager](17_legal_contract_manager.md) | **Assess Requirement** → **Start Drafting** → **Start Negotiation** → **Internal Approval** → **Send for Signature** → signature confirmation | Above the configured formal triggers → full contract lifecycle; signature cannot be marked until all review work items (legal/insurance/finance/tax/HSE/infosec as raised) are done (CTR-001); external signature confirmation requires the signed copy and entity match **[Current]** | Buyer / PO Issuer |
| 37 | PO readiness — signed-contract gate | [Buyer](04_procurement_buyer.md) | **Run Readiness Checklist** | GATE row fails until the contract is signed with valid coverage (window, ceiling ≥ award); once signed → all rows pass → **Create PO** consumes reservations into commitments | PO Issuer |
| 38 | PO issue | [PO Issuer](18_po_issuer.md) | **Issue PO** | Confirmation re-checks issuer role, contract gate, budget validity and dimension signature — the gate is re-run at the moment of confirmation, not just at readiness **[Current]**; NTF-111; vendor acknowledges on the portal (NTF-112) | Vendor / Goods Receiver |
| 39 | Staged delivery + variance | [Goods Receiver](19_goods_receiver_closeout.md) | **Submit Receipt** per milestone; on the second delivery, part of the quantity is rejected with a mandatory reason | Delivery plan milestones mirror receipt outcomes; the receipt records accepted vs rejected per line; a Non-Conformance Report (NCR) is opened for the rejected portion | Vendor / Buyer |
| 40 | NCR loop | [Buyer](04_procurement_buyer.md) / [Goods Receiver](19_goods_receiver_closeout.md) with the [Vendor](21_vendor_portal_user.md) | NCR: **Record Vendor Response** → **Start Correction** → **Ready for Reinspection** → **Accept** → **Close** (closure requires an evidence document) | Closing a major/critical NCR automatically spawns a serious-NCR vendor scorecard **[Current]**; critical NCRs raise exception notification NTF-133 | Vendor Performance Owner |
| 41 | Certification + completion | Certifier (different user from the receiver), then [Business Approver](02_business_approver_department_head.md) | **Certify** each receipt; **Confirm Completion** | Receiver ≠ certifier SoD; inspection evidence mandatory where flagged; `REC-CERTIFIED` | Vendor Performance Owner |
| 42 | Performance | [Vendor Performance Owner](20_vendor_performance_owner.md) | Scorecards: **Apply KPI Template** → **Submit** → **Approve** | Weights total 100, reasons required; approver cannot self-score (SoD); a low rolling score flags an improvement plan — the system never auto-restricts a vendor; restriction is a Head-of-Procurement decision **[Current]** | Closeout |
| 43 | Closeout | Closeout authority ([guide](19_goods_receiver_closeout.md)) | **Evaluate** → **Close Procurement File** | Checklist: deliveries complete, **no open NCR**, approved closure scorecard, invoice rule satisfied, contract obligations, no open tasks or PO changes; frozen Closure Pack; remaining reservations released; PR `delivered → closed` | — |

### 3.3 Role swimlanes

#### Requester — [guide](01_requester.md)
- Submits the two-lot event PR; receives the targeted return (NTF-105); corrects flagged lines; resubmits (same instance resumes).
- Excluded by SoD from approving anything on this PR and barred from committee membership.
- Notified when the award is approved (NTF-107); may later confirm completion as the business owner.

#### Business Approver / Department Head — [guide](02_business_approver_department_head.md)
- Returns the incomplete intake with flagged lines and instructions; approves on resubmission.
- Decides the high-band DoA approval per the matrix; confirms delivery completion at the end.

#### FP&A Budget Approver — [guide](03_budget_approver_fpa.md)
- Clears each lot's lines against their own budget lines; monitors reservation → commitment conversion and final release at closure.

#### Buyer — [guide](04_procurement_buyer.md)
- Confirms the route deviation to `tender` with a documented reason; approves strategy.
- Drives vendor qualification to clear the minimum-vendor block.
- After lock: accepts the lowest-compliant basis or proposes a justified alternative; **Recommend**; **Submit for DoA Approval**.
- Runs PO readiness, creates the PO, manages the NCR loop commercially.

#### Category Manager — [guide](05_category_manager.md)
- Owns the L1 spend-domain configuration these lots classify under (default GL, fallback product, profiles); supports vendor qualification and catalogue mapping of vendor-added items.

#### Head of Procurement — [guide](06_head_of_procurement.md)
- Default approver of the route deviation **[Configuration-dependent]**; receives below-minimum-vendor exceptions (NTF-131); the only role that could cancel or retender the tender if it failed.

#### Tender Administrator — [guide](07_tender_administrator.md)
- Authors the multi-lot tender (criteria both kinds, sealed RFP parent lines, documents, invitations); hits and resolves the release block; releases (becoming SOD-02-barred from opening); runs Q&A, the clarification window, the deadline-extension addendum, and **Close Submissions**; records **Confirm Qualified**.

#### Bid Opener — [guide](08_bid_opener.md)
- Presses **Start Evaluation**; two different Bid Openers execute **Authorize Opening** and **Open Commercial Envelopes** — neither may be the release author.

#### Technical Evaluator — [guide](10_technical_evaluator.md)
- Scores assigned criteria per bidder with reasons and evidence for extreme scores; resolves their own moderation record by appending a revision; never sees prices, cost sheets, internal rates, or pre-lock rankings.

#### External Reviewer — [guide](15_external_reviewer.md)
- Scores assigned technical criteria at `/reviewer/beast` (**Submit Scores**); technical committees only; sees document titles and bidder identity, never commercial data.

#### Commercial Evaluator — [guide](11_commercial_evaluator.md)
- Scores commercial criteria after the dual-control opening; own scores only until the evaluation completes.

#### Committee Member (voting) — [guide](12_committee_member.md)
- Declares COI before access (one member recuses and is replaced by an alternate); scores per assignments; casts one immutable, reasoned vote.

#### Committee Chair — [guide](13_committee_chair.md)
- Constitutes the committee; requests moderation (never edits scores — SOD-04); **Lock Technical**; **Compute Ranking**; runs voting to **Close Voting** and **Endorse & Close**; endorses the award or returns it to the Buyer.

#### Committee Secretary — [guide](14_committee_secretary.md)
- Non-voting; maintains the record; **Generate**, **Freeze**, **Distribute** the closure pack.

#### Award Approver — [guide](16_award_approver_committees.md)
- Decides the `awarded`-stage approval for this value band; SOD-05 enforced.

#### Legal / Contract Manager — [guide](17_legal_contract_manager.md)
- Runs the full contract lifecycle from **Assess Requirement** through signature; clears the PO gate only with a signed, valid-coverage contract.

#### PO Issuer — [guide](18_po_issuer.md)
- Issues the PO once — and only once — readiness and the signed-contract gate pass.

#### Vendors — [guide](21_vendor_portal_user.md)
- Acknowledge participation and every addendum; ask questions (anonymous to peers); complete the typed operational addendum; price the sealed lot lines by workbook or cost sheet; submit sealed bids; later acknowledge the PO, deliver, and respond to the NCR.

#### Goods Receiver, Vendor Performance Owner, Closeout — [guide](19_goods_receiver_closeout.md) · [guide](20_vendor_performance_owner.md)
- Staged receipts with a variance and an NCR; certification by a different user; serious-NCR and closure scorecards; final **Close Procurement File**.

#### Guardian and Auditor — [guide](23_guardian_compliance.md) · [guide](24_auditor.md)
- The Guardian is alerted on guardian-flagged events in this cycle (route deviation exception, any minimum-invitation exception, seal mismatches, non-lowest award). The Auditor can reconstruct the entire cycle read-only from the append-only audit trail.

### 3.4 Key records and documents created

- **PR** (event context, two lots as lines under two spend pools) + one targeted return record.
- Approval decisions: business review (refused once, then approved), budget check, DoA band, award — plus the **route deviation approval**.
- **Per-line budget reservations**; later commitments; final release at closure.
- **Sourcing case** with recommended `rfp`, selected `tender`, deviation reason + approver.
- **Vendor qualification records** (including one failed candidate and one newly qualified vendor).
- **Tender** with frozen snapshots (minimum invitations, technical threshold, combined weights), sealed RFP parent lines per lot, controlled documents, release hash; **clarifications** (published Q&A); **formal addendum** (deadline extension) with acknowledgements.
- Vendor **typed operational addendum responses** + auto-created **internal operational estimates** (Anticipated True Cost inputs).
- **Sealed bid submissions** with fingerprints; **evaluation** (assignments, immutable scores + one moderation revision, qualified set, dual-control opening audits, ranking lines with calculation bases); **two committees** with COI declarations, one recusal/replacement, votes, ruling verdict, endorsement; **closure pack** (frozen).
- **Award** (split by lot, approved, immutable); **contract index** with review work items and signed contract; **PO control + PO**; **delivery plan + staged receipts + NCR + evidence document**; **vendor scorecards**; **closure record + frozen Closure Pack**.

### 3.5 State transitions chain

- PR: `draft → submitted → business_review → returned → business_review → budget_check → approved → sourcing → tendering → bidding → evaluation → awarded → contracted → po_issued → delivered → closed`
- Sourcing case: `intake → route_assessment` (deviation) `→ strategy_approval → completed`
- Tender: `draft → approved_release → released → clarification → released → submission_closed → evaluation → awarded`
- Bid submissions: `draft → submitted → sealed` (qualified bids opened under audit, state remains `sealed`; the eliminated bidder's commercial envelope never opened)
- Evaluation: `not_started → in_progress → moderation → in_progress → completed → locked`; Committees: `draft → constituted → closed`
- Award: `draft → recommended → endorsed → approved`
- Contract: `assessment → drafting → negotiation → internal_approval → signature → signed → active`
- PO control: `draft → ready → po_created → issued → acknowledged → closed`
- Receipts: `pending → partial → accepted`; NCR: `open → vendor_responded → correction_in_progress → ready_reinspection → accepted → closed`
- Closure: `draft → blocked → ready → closed`

### 3.6 Decisions and audit evidence

| Decision | Decider (role) | Evidence recorded |
|---|---|---|
| Return the intake | Business Approver | Flagged lines + instruction; `WF-RETURN` with mandatory reason |
| Escalate RFP → formal tender | Buyer documents; deviation approver decides (default Head of Procurement) | Deviation reason, `SRC-ROUTE-DEVIATION` audit, NTF-130 exception notification **[Configuration-dependent]** |
| Vendor qualified / not qualified | Buyer / Category Manager | Qualification status; QUO-001 blocks unqualified invitations |
| Release despite short vendor list — NOT taken | (available path) | A documented minimum-invitation exception would be recorded and guardian-flagged; here the block was resolved by qualifying a fourth vendor **[Current]** |
| Extend the deadline | Tender Administrator | Issued formal addendum with the new deadline; equal notification; per-vendor acknowledgements |
| COI recusal | The conflicted Committee Member (own declaration) | COI fields on the member row; alternate substitution; append-only membership |
| Moderation outcome | Original evaluator (only) | Appended revision row; Chair's moderation request; SOD-04 |
| Qualified set at 70 floor | Tender Administrator (recorded confirmation) | `EVA-QUAL-CONFIRM`; frozen threshold snapshot |
| Open commercial envelopes | Two different Bid Openers | `EVA-OPEN-AUTH` + `OPEN-BID` with hash verification |
| Ruling verdict | Highest-weight approving committee | Immutable votes + verdict; conditions spawn blocking evidence tasks |
| Award basis (accept vs override) | Buyer | Lowest-compliant proposal, or documented non-lowest justification + NTF-132 |
| Final award | Award Approver via the matrix | Approval decision; SOD-05 |
| Contract signature | Legal / Contract Manager | Completed review work items; signed copy; coverage validation |
| PO issue | PO Issuer | `PO-ISSUED`; gate re-checked at confirmation |
| Delivery variance | Goods Receiver | Receipt rejection reasons; NCR chain with closure evidence |
| Close the file | Closeout authority | Closure checklist + frozen Closure Pack |

### 3.7 Return and rework branches

- **Targeted intake return** (step 2–3): flagged lines + instruction; resubmission resumes the same instance.
- **Release blocked below minimum vendors** (step 15): resolved by qualifying another vendor; the documented, guardian-flagged exception is the alternative — never an undocumented bypass.
- **Clarification window**: bidding pauses (`clarification`); submissions refused until **Resume Bidding**.
- **Moderation**: the evaluation moves to `moderation` and back; only the original evaluator appends the revision.
- **Chair returns the award**: **Return to Buyer** with a mandatory note sends the award back to `draft` for a revised basis.
- **Approve-with-conditions**: committee conditions become evidence-required tasks that block **Recommend** until satisfied.
- **NCR**: the rejected delivery portion loops `open → … → closed` with an evidence document; the milestone completes only after reinspection acceptance.
- **If the tender itself failed** (not needed here): the governed paths are a formal addendum deadline extension before close, or a Head-of-Procurement **Retender** creating a superseding tender with lineage — there is no path to quietly reopen a closed tender **[Current]**.

### 3.8 Confidentiality boundaries

> **Confidentiality:** sealed-envelope separation is absolute: no commercial content before technical lock, recorded qualification confirmation, and the dual-control ceremony; the eliminated bidder's commercial envelope is never opened — permanently. Technical Evaluators and the External Reviewer never see prices, cost sheets, rankings pre-lock, or the confidential Event Operational Pricelist. Vendors see only their own invitation, submissions, receipts and published answers; Q&A askers stay anonymous. Evaluators see only their own scores until completion. Committee deliberation records live in the closure pack, distributed by the Secretary — not in vendor-visible surfaces. **[Current]**

> **SoD:** requester ≠ approver and requester never sits on the committee; tender release author ≠ bid opener (SOD-02); opening authorizer ≠ executor; no one overwrites another evaluator's score (SOD-04); Buyer ≠ sole final award approver (SOD-05); receiver ≠ certifier; scorecard approver ≠ self-scorer. All are server-enforced; several are guardian-flagged on breach attempts.

### 3.9 Final record chain

Event PR (two lots) → targeted return + resubmission → approvals (business, budget, DoA band) → per-line reservations → sourcing case with approved route deviation (RFP → tender) → qualification records → multi-lot tender (frozen snapshots, sealed lot lines, release hash) → Q&A + clarification window + acknowledged deadline-extension addendum → typed operational addenda + internal estimates → sealed submissions → evaluation (immutable scores, moderation revision, 70-floor qualified set, dual-control opening, ranking with calculation bases) → committee votes + ruling verdict + endorsement + frozen closure pack → award (accepted/overridden basis, endorsed, DoA-approved under SOD-05) → signed contract (review items complete, coverage valid) → PO (readiness + signed-contract gate, issuer-confirmed) → staged receipts + closed NCR + certifications → completion confirmation → approved scorecards → closure record + frozen Closure Pack → PR `closed`. Every decision names its decider, reason and evidence in the append-only audit trail.

---

**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
