# BEAST PROC Cross-Role Scenarios

![The BEAST PROC journey — one controlled record from need to closure](published/assets/figures/lifecycle_00.svg)

*Figure — the journey every guide is written against.*


This is a pack-wide reference for the BEAST PROC role guide pack. It walks three complete, fictional procurement cycles end to end and shows **who does what, in which order, with which buttons, and what the system records**. Each actor is named by ROLE only — for example "the Requester", "the Buyer" — and every role name links to that role's own guide.

**Current-state as of 2026-08-02.** All three scenarios are fictional worked examples. Where behavior depends on your site's settings, is planned but not built, or could not be confirmed, the text says so plainly.

**The journey backbone** (corporate request, shipped workflow):

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

plus the loop states Returned, Rejected and Cancelled. There is **no** standing "DoA Approval" stage — approval authority (who is allowed to approve at this value) is worked out at decision time, inside the Budget Check and Award stages, by the approval chart. Stage sets are configuration: routes can skip stages, and event requests may run a differently configured workflow without Sourcing or Tendering stages — your site's settings decide.

**Control note:** everywhere in these scenarios, what a role *sees* in menus is presentation only. What a role can *do* is enforced by the system itself — access rights, visibility rules, and no-conflict rules (the system never lets one person hold both sides of a sensitive step). Approval stages only work once your administrator has switched approval-chart rows on — the shipped template rows are off. Monetary boundaries in these scenarios are always "the configured threshold", resolved by the approval chart or the published sourcing-route settings — this guide quotes no invented numbers.

| Scenario | Context | Route | What it demonstrates |
|---|---|---|---|
| 1 | Corporate / Business Unit (BU) | RFQ (competitive) | The ordinary full cycle: intake, approvals, budget, RFQ, evaluation, award, PO, receipt, closeout |
| 2 | Event | Framework call-off (MSA) | Coverage detection, call-off, operational addendum + automated estimation, event dimensions, reconciliation |
| 3 | Event | RFP escalated to formal tender | Returns, lots, qualification blocks, committees, sealed envelopes, conflict-of-interest handling, moderation, a control-heavy award, the contract gate, non-conformance |

---

## Scenario 1 — Simple corporate BU RFQ

An ordinary Business Unit requirement: clear scope, budget available, several qualified suppliers, quotations compared, one winner, purchase order, receipt, closeout.

### 1.1 Scenario facts

| Fact | Value (fictional) |
|---|---|
| Need | Replacement office AV equipment for one BU meeting floor |
| Context | Corporate ("Business Line" = corporate; department set) |
| Estimated value | Inside the configured RFQ value band of the published sourcing-route settings |
| Budget | An exact matching budget line exists with a sufficient available amount |
| Market | Three qualified suppliers on the vendor master — meeting the configured minimum of qualified vendors (shipped default: 3) |
| Route outcome | RFQ recommended and confirmed without deviation |
| Contract | Below the configured formal-contract triggers — no formal contract required; the PO gate passes |
| Roles on stage | Requester, Business Approver/Department Head, FP&A Budget Approver, Buyer, Tender Administrator, Bid Opener, Technical Evaluator, Commercial Evaluator, Committee Chair, Committee Secretary, Award Approver, Legal/Contract Manager, PO Issuer, Vendor, Goods Receiver, Vendor Performance Owner, Closeout Approver |

### 1.2 Stage-by-stage flow

| Step | Stage/state | Actor (role) | Action (exact button where evidenced) | System result / record | Next owner |
|---|---|---|---|---|---|
| 1 | Draft | [Requester](01_requester.md) | Command Center tile **Buy Something**; pick catalogue items into the cart; checkout **Create Request**; complete the justification and department; **Submit** | The request is created with lines (each line carries a spend pool); the checks run; the journey starts; the requester gets an automatic receipt confirmation | Business Approver |
| 2 | Submitted | [Business Approver](02_business_approver_department_head.md) | **Start Business Review** | The stage opens; the approval request is created and the approvers are notified | Business Approver |
| 3 | Business Review (approval; protected) | [Business Approver](02_business_approver_department_head.md) (resolved by the approval chart) | **Claim Approval** then **Approve** | The decision is re-checked against the chart and the no-conflict rules (a requester can never approve their own request); the request advances to Budget Check; Finance is notified | FP&A |
| 4 | Budget Check (approval; protected) | [FP&A Budget Approver](03_budget_approver_fpa.md) | **Clear Budget** → in the clearance workspace **Clear Full Amount** | Every line is reserved against its exact budget line (all-or-nothing); the budget checks pass; Finance had been alerted on entry that clearance was needed | Department Head (authority band) |
| 5 | Budget Check (authority band, same stage) | Department Head (the chart derives them from the department's management chain) | **Approve** on the "DoA Authority" approval request | A second approval opens inside the same stage when your site configures authority-band rows; a standing delegate can stand in if configured; the request advances to Approved | System |
| 6 | Approved (automatic milestone) | System | — (no button) | The milestone is recorded and timelined, then the system passes straight into Sourcing | Buyer |
| 7 | Sourcing | [Buyer](04_procurement_buyer.md) | Sourcing Workbench: **Assess Route** → **Confirm Route** → **Approve Strategy** | The system recommends RFQ from the published value bands; the confirmation is audited; on strategy completion a draft tender and its evaluation record are created automatically; the buyer's worklist is notified | Tender Administrator |
| 8 | Tendering | [Tender Administrator](07_tender_administrator.md) | Author criteria, deadlines, invitations and documents; **Approve Release** → **Release** | The release checks run (published template, future deadline, minimum invitations, criteria weights totalling 100, a controlled document); the content is frozen with a tamper-evident fingerprint; vendors are invited; the request advances to Bidding; the releaser is recorded — they can never open the bids later | Vendors |
| 9 | Bidding | [Vendor](21_vendor_portal_user.md) ×3 | Supplier portal, Invitations page: **Acknowledge Participation**; **Save Cost Sheet**; **Validate & Submit (seals on close)** | Sealed submissions are recorded, versioned and fingerprinted; late bids are flagged and never sealed | Tender Administrator |
| 10 | Bidding → Evaluation | [Tender Administrator](07_tender_administrator.md) (or the deadline, automatically) | **Close Submissions** | Bids seal; the request advances to Evaluation | Committee Chair |
| 11 | Evaluation | [Tender Administrator](07_tender_administrator.md) / [Committee Chair](13_committee_chair.md) | **Constitute** the committee; then the [Bid Opener](08_bid_opener.md) presses **Start Evaluation** | At least 3 members enforced; every member declares any conflict of interest before access; scoring assignments are generated automatically | Evaluators |
| 12 | Evaluation | [Technical Evaluator](10_technical_evaluator.md)s | **My Scoring** — score each assigned criterion per bidder with a mandatory reason | Scores can never be changed once created; evaluators see only their own scores until the evaluation completes | Committee Chair |
| 13 | Evaluation | [Committee Chair](13_committee_chair.md) | **Lock Technical** | Requires every technical assignment scored and any score-variance moderation resolved; commercial data is still sealed | Tender Administrator |
| 14 | Evaluation | [Tender Administrator](07_tender_administrator.md) | **Confirm Qualified** | The qualified set — bidders at or above the technical pass mark (shipped default 70; your site can raise it) — is recorded in the audit trail | Bid Opener |
| 15 | Evaluation | [Bid Opener](08_bid_opener.md) A, then Bid Opener B | **Authorize Opening**; then **Open Commercial Envelopes** | Dual control: the authorizer, the opener and the tender preparer must all be different people — a no-conflict rule; every seal fingerprint is re-verified; each opening is audited; non-qualified envelopes stay sealed forever | Commercial Evaluator / Chair |
| 16 | Evaluation | [Commercial Evaluator](11_commercial_evaluator.md), [Committee Chair](13_committee_chair.md) | Commercial scoring via **My Scoring**; **Compute Ranking**; the committee votes; **Close Voting**; **Endorse & Close**; **Complete**; **Lock (Final)** | The ranking is computed with a mandatory calculation basis per line; the combined weighting applies (governed policy default 60/40 — your site's settings decide); the evaluation locks | Buyer |
| 17 | Evaluation → Award | [Buyer](04_procurement_buyer.md) | Award Center: **Propose (Lowest Compliant)** → **Recommend**; the Chair presses **Endorse**; then **Submit for DoA Approval** | The system checks the recommendation blockers (evaluation locked, committee closed, budget valid, dimensions valid, lines within the qualified set); the request enters the Award approval stage | Award Approver |
| 18 | Award (approval; protected) | [Award Approver](16_award_approver_committees.md) (resolved by the approval chart) | **Approve** | The award locks and can never change; a no-conflict rule prevents the Buyer being the sole final award approver; the request advances to Contract; the requester and buyer are notified | Legal / Contract Manager |
| 19 | Contract | [Legal / Contract Manager](17_legal_contract_manager.md) | **Assess Requirement** | Value and duration are below the configured formal triggers → no formal contract required → the PO gate passes without a signed contract | Buyer / PO Issuer |
| 20 | Contract → Purchase Order | [Buyer](04_procurement_buyer.md) then [PO Issuer](18_po_issuer.md) | **Run Readiness Checklist** → **Create PO** → **Issue PO** | All readiness rows pass (award, contract gate, budget, vendor, dimensions, price drift, dates, tax, capital spend, no blockers); the cleared reservation is consumed into a commitment; issue and commitment are audited. Moving the request's stage banner forward from Contract onward is a manual advance | Vendor |
| 21 | Purchase Order | [Vendor](21_vendor_portal_user.md) | Supplier portal, POs page — acknowledge the PO | The acknowledgement is recorded and confirmed by notification | Goods Receiver |
| 22 | Delivery | [Goods Receiver](19_goods_receiver_closeout.md); certification by the [Buyer](04_procurement_buyer.md) | **Submit Receipt**; then **Certify** | Accepted and rejected quantities per line; the receiver can never certify their own receipt — a no-conflict rule; the certification is audited | Business Approver |
| 23 | Delivery | [Business Approver](02_business_approver_department_head.md) (or the Requester as business owner) | **Confirm Completion** on the PO control | The completion confirmation is recorded — a precondition for closing the PO control | Vendor Performance Owner |
| 24 | Delivery | [Vendor Performance Owner](20_vendor_performance_owner.md) | Scorecard: **Apply KPI Template** → **Submit** → **Approve** | The PO-closure scorecard is approved (nobody may approve a scorecard they scored themselves); the shipped closure checklist requires it — your site can change that | Closeout Approver |
| 25 | Delivery → Closed | [Goods Receiver & Closeout](19_goods_receiver_closeout.md) (Closeout Approver authority) | Closure record: **Evaluate** → **Close Procurement File** | The checklist passes (deliveries complete, no open non-conformance, approved scorecard, invoicing rule, no open tasks or changes); the frozen Closure Pack is generated; remaining reservations are released; the request shows Closed | — (file closed) |

**Control note:** the **Close Procurement File** button is visible to the Buyer and the Head of Procurement on screen, but the authority to close belongs to the Closeout Approver — the system enforces this regardless of who can see the button. Visibility is not authorization.

### 1.3 Role swimlanes

#### Requester — [guide](01_requester.md)
- Opens **Buy Something**, builds the cart from published catalogue items, checks out with **Create Request**.
- States the business justification once on the header; confirms the department and corporate context.
- Presses **Submit**; then tracks progress in **My Requests** and on the request's live approval chain.
- Takes no further action unless the request is returned; is notified at award.

#### Business Approver / Department Head — [guide](02_business_approver_department_head.md)
- Presses **Start Business Review** on the submitted request.
- **Claim Approval** → **Approve** at Business Review (or **Refuse** → "Refuse and Return" for corrections).
- As Department Head, decides the authority-band approval inside Budget Check when your site's chart requires it.
- Later presses **Confirm Completion** on the PO control after delivery.

#### FP&A Budget Approver — [guide](03_budget_approver_fpa.md)
- Is notified on entry to Budget Check; opens **Clear Budget**.
- Reviews the per-line verdicts in the clearance workspace; presses **Clear Full Amount**.
- Approves the Budget Check stage; the reservation then runs automatically (cleared now, consumed at PO).

#### Buyer — [guide](04_procurement_buyer.md)
- Picks up the sourcing case from the worklist; **Assess Route**, **Confirm Route**, **Approve Strategy**.
- After the evaluation locks: **Propose (Lowest Compliant)**, **Recommend**, **Submit for DoA Approval**.
- Runs **Run Readiness Checklist** and **Create PO**; certifies the receipt (**Certify**) as the second pair of eyes.

#### Tender Administrator — [guide](07_tender_administrator.md)
- Authors the RFQ content: criteria, deadlines, invitations, the controlled document.
- **Approve Release** → **Release**; **Close Submissions** at the deadline; **Confirm Qualified** after the technical lock.

#### Bid Opener — [guide](08_bid_opener.md)
- Presses **Start Evaluation** on the tender — the hand-off from tender to evaluation.
- Two different Bid Openers run the ceremony: **Authorize Opening**, then **Open Commercial Envelopes**.

#### Evaluators and committee — [Technical](10_technical_evaluator.md) · [Commercial](11_commercial_evaluator.md) · [Chair](13_committee_chair.md) · [Secretary](14_committee_secretary.md)
- Members declare any conflict of interest; the Chair or Tender Administrator presses **Constitute**.
- Technical Evaluators score in **My Scoring** (a reason is mandatory); the Chair presses **Lock Technical**.
- Commercial Evaluators score after the opening; the Chair presses **Compute Ranking**, runs the vote, **Close Voting**, **Endorse & Close**, **Complete**, **Lock (Final)**; the Secretary maintains the record and closure pack.

#### Award Approver — [guide](16_award_approver_committees.md)
- Decides the Award-stage approval request; a no-conflict rule guarantees the Buyer is never the sole final approver.

#### Legal / Contract Manager — [guide](17_legal_contract_manager.md)
- **Assess Requirement** — records that no formal contract is required at this value and duration, which satisfies the PO gate.

#### PO Issuer — [guide](18_po_issuer.md)
- The only role that presses **Issue PO**; the confirmation re-checks the contract gate, budget validity and the dimension signature at that moment.

#### Vendor — [guide](21_vendor_portal_user.md)
- **Acknowledge Participation**, prices the cost sheet, **Validate & Submit (seals on close)**; later acknowledges the PO on the portal.

#### Goods Receiver, Vendor Performance Owner, Closeout — [guide](19_goods_receiver_closeout.md) · [guide](20_vendor_performance_owner.md)
- Goods Receiver: **Submit Receipt** per delivery.
- Vendor Performance Owner: approves the PO-closure scorecard.
- Closeout authority: **Evaluate** → **Close Procurement File**.

### 1.4 Key records and documents created

- The **request** with its lines (each line: spend pool, catalogue item, financial signature, one reservation).
- **Approval requests**: business review, budget check, authority band, award — each with its decision trail.
- **Budget reservations** (one per line; cleared, then consumed).
- The **sourcing case** (route basis + confirmation record).
- The **tender** (RFQ) with criteria, invitations, the controlled document and the release fingerprint.
- **Sealed bid submissions** (3), each with a tamper-evident fingerprint.
- The **evaluation** with assignments, unchangeable scores and ranking lines; the **committee** with votes and endorsement.
- The **award** (approved, unchangeable) with award lines and calculation basis.
- The **contract assessment** result (no formal contract required).
- The **PO control and purchase order** (issued, acknowledged).
- The **goods receipt**, certification and completion confirmation.
- The **vendor scorecard** (PO-closure trigger), the **closure record and frozen Closure Pack**.
- Throughout: append-only **audit entries**, timeline entries, and in-app notifications.

### 1.5 State transitions chain

- Request: Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed
- Sourcing case: Intake → Route Assessment → Strategy Approval → Completed
- Tender: Draft → Release Approved → Released → Submissions Closed → Evaluation → Awarded
- Bid submission: Draft → Submitted → Sealed (opened bids stay Sealed, with opening markers)
- Evaluation: Not Started → In Progress → Completed → Locked; Committee: Draft → Constituted → Closed
- Award: Draft → Recommended → Endorsed → Approved
- PO control: Draft → Ready → PO Created → Issued → Acknowledged → Closed
- Receipt: Pending → Accepted; Closure: Draft → Ready → Closed
- Reservations: Cleared → Consumed (any remainder Released at closure)

### 1.6 Decisions and audit evidence

| Decision | Decider (role) | Evidence recorded |
|---|---|---|
| Business need is valid | Business Approver | Approval decision + timeline; the no-conflict check on the approval |
| Funds available and coded correctly | FP&A Budget Approver | Per-line reservations; the budget check verdicts stored on the request |
| Authority for the value band | Department Head (chart-derived) | The authority approval request; the delegation basis shown when a standing delegate acted |
| Route = RFQ | Buyer (system-recommended) | The route confirmation audit entry; the route basis on the case |
| Release the RFQ | Tender Administrator | The release content fingerprint; the frozen deadline and threshold snapshots |
| Qualified set | Tender Administrator | The qualified-set confirmation audit entry |
| Open commercial envelopes | Two Bid Openers (dual control) | Audit entries for the authorization and each opening, with seal fingerprints verified |
| Winner | Buyer proposes, Chair endorses, Award Approver approves | Award basis, endorsement, approval decision; ranking lines with calculation basis |
| Accept delivery | Goods Receiver + certifier (different people) | Receipt lines; the certification audit entry |
| Close the file | Closeout authority | Closure checklist results + the frozen Closure Pack |

### 1.7 Return and rework branches

- **Business review refusal**: the approver uses **Refuse** → "Refuse and Return"; the request shows Returned with flagged lines and an instruction, and the requester is notified. The Requester corrects and presses **Submit** — the same journey resumes at the return target; nothing restarts from zero.
- **Budget shortfall**: the clearance workspace shows a per-line verdict (for example "SHORT … — transfer into this line") with in-context remedies: Reserve / **Correct GL** / **Correct Dims** / Create Line / **Request Budget Transfer…** — Finance resolves and re-clears; nobody edits the request's stage directly.
- **Late bid**: stored, flagged late, never sealed or opened; the vendor is notified.
- **Rejected receipt lines**: a rejection reason is mandatory; corrections arrive as a **new** receipt — the old one is never edited.

### 1.8 Confidentiality boundaries

> **Confidentiality:** Technical Evaluators never see commercial envelopes, prices or ranking lines before the technical lock — the system withholds them; this is not just screen design. Vendors see only their own invitation, submissions, clarification answers and addenda. Evaluators see only their own scores until the evaluation completes. The asker's identity in bidder Q&A is never exposed. Non-qualified bidders' commercial envelopes remain sealed forever.

> **No-conflict rules:** the Requester can never approve their own request; the tender preparer can never open bids; the receipt submitter can never certify the same receipt; the Buyer can never be the sole final award approver; a Vendor Performance Owner cannot approve a scorecard they scored themselves.

### 1.9 Final record chain

Request → approval decisions (business, budget, authority) → per-line budget reservations → sourcing case (route basis) → RFQ tender (release fingerprint) → 3 sealed submissions → evaluation (scores, qualified set, dual-control opening, ranking) → committee endorsement → approved award → contract assessment (not required) → PO control + issued PO → vendor acknowledgement → certified receipt → completion confirmation → approved scorecard → closure record + frozen Closure Pack → request Closed. Every link is connected, audited append-only, and reconstructable from the Audit Center by the [Auditor](24_auditor.md).

---

## Scenario 2 — Simple event framework call-off

An event requirement where a Master Service Agreement (MSA — a framework agreement) already covers the need. Competition is skipped — **only** competition. Business authorization, budget, approval authority, contract coverage, the no-conflict rules, PO authority and audit all still apply.

### 2.1 Scenario facts

| Fact | Value (fictional) |
|---|---|
| Need | Site cleaning services for one festival event, dates within the event window |
| Context | Event ("Is this procurement related to an event?" = Yes → the Event becomes mandatory) |
| Event dimension | The event financial dimension is enabled for event context and carried on every line (your site's settings decide the dimension setup) |
| Coverage | An active MSA coverage line covers the item, supplier, price, dates and event applicability — a status the system computes live, never a checkbox |
| Estimated value | Within the coverage ceiling headroom |
| Route outcome | Framework call-off (valid coverage beats value bands) |
| Operational addendum | Required — the event mandates it; the event-profile and spend-pool settings shape its content only |
| Contract | The signed, active framework itself satisfies the PO contract gate |
| Roles on stage | Requester, Business Approver/Department Head, FP&A Budget Approver, Buyer, Vendor, PO Issuer, Goods Receiver, Closeout Approver |

**Control note:** event requests may run a differently configured workflow (a live environment has used an event workflow without Sourcing or Tendering stages, with procurement executed on the linked records). The stage bar you see depends on your site's workflow routing; the *records and controls* below are the same either way.

### 2.2 Stage-by-stage flow

| Step | Stage/state | Actor (role) | Action (exact button where evidenced) | System result / record | Next owner |
|---|---|---|---|---|---|
| 1 | Draft | [Requester](01_requester.md) | **Buy Something** → select the covered catalogue item; answer the event question Yes and pick the Event; **Create Request**; attach the event sourcing-pack documents; **Submit** | The Event locks onto the request; the event dimension fills on every line; the four sourcing-pack document slots are mandatory for event context; receipt is confirmed automatically | Business Approver |
| 2 | Submitted → Business Review | [Business Approver](02_business_approver_department_head.md) | **Start Business Review**; **Claim Approval** → **Approve** | Business authorization is recorded — a call-off never skips this | FP&A |
| 3 | Budget Check | [FP&A Budget Approver](03_budget_approver_fpa.md) | **Clear Budget** → **Clear Full Amount** | The financial signature (company + effective GL account + the budget-keyed dimensions **including the event dimension** + period) must match one budget line exactly; the reservation clears. If the entity runs its budget externally, clearance instead records an external reference plus a signed attestation and may wait for an external budget confirmation — your site's settings decide | Department Head (authority band) |
| 4 | Budget Check (authority band) | Department Head (chart-derived) | **Approve** the "DoA Authority" request | Approval authority is never skipped by a call-off | System |
| 5 | Approved → Sourcing | System, then the [Buyer](04_procurement_buyer.md) | **Assess Route** | Active framework coverage is detected → the system recommends a framework call-off (valid coverage always wins first) | Buyer |
| 6 | Sourcing | [Buyer](04_procurement_buyer.md) | **Confirm Route** → **Approve Strategy** | No deviation, so no deviation approval is needed; completing the strategy **executes the call-off**; the case completes | Buyer |
| 7 | Call-off record | [Buyer](04_procurement_buyer.md) | Framework call-off: **Confirm** | The remaining ceiling is checked in a way that two simultaneous call-offs cannot both slip through; the call-off confirms; a draft PO control is created automatically, anchored to the call-off — the framework coverage acts as the signed contract for the PO gate | Vendor |
| 8 | Operational addendum | [Vendor](21_vendor_portal_user.md) | Portal "Event Operational Addendum" pages: **Save Section** per section (or answer a section "Not applicable") → **Submit Complete Addendum** | The event mandates the addendum; the event-profile and spend-pool settings select the content sections; a governed default template fills any configuration gaps. Where exactly the addendum is enforced for call-offs is configured per deployment — check with your administrator | Internal estimators |
| 9 | Automated estimation | Internal estimation owners (per-section owners, finalized by Procurement — the [Buyer](04_procurement_buyer.md)) | Review the automatically created internal estimate | Submitting the typed addendum automatically creates and opens the internal Operational Estimate and runs the first calculation pass; quantity patterns compute costs from the confidential event pricelist rates; unresolved sections block completion | Buyer |
| 10 | PO readiness | [Buyer](04_procurement_buyer.md) | **Run Readiness Checklist** → **Create PO** | The contract-gate row passes on the framework coverage; the budget row consumes the cleared reservation into a commitment; the dimensions row re-checks the signature live | PO Issuer |
| 11 | PO issue | [PO Issuer](18_po_issuer.md) | **Issue PO** | The PO is confirmed and audited; the vendor is notified | Vendor |
| 12 | Supplier confirmation | [Vendor](21_vendor_portal_user.md) | Supplier portal, POs page — acknowledge the PO | The PO control shows Acknowledged; the acknowledgement is confirmed by notification | Goods Receiver |
| 13 | Delivery | [Goods Receiver](19_goods_receiver_closeout.md) | **Submit Receipt** per service period; a different person presses **Certify** | A service completion certificate is generated on certification; the receiver can never certify their own receipt | Business Approver |
| 14 | Completion | [Business Approver](02_business_approver_department_head.md) or the Requester | **Confirm Completion** | The completion is recorded on the PO control | FP&A / Closeout |
| 15 | Reconciliation | [FP&A Budget Approver](03_budget_approver_fpa.md) | Review Reporting → "Dimension Reconciliation (Finance)" | Vendor-bill lines are checked against the PO's dimensions; bills book to the approved GL account by default (alignment is audited; your site controls the rollout dial). Posting the invoice reduces the open commitment; the invoice mirror on the PO control is read-only | Closeout |
| 16 | Closeout | Closeout authority ([guide](19_goods_receiver_closeout.md)) | **Evaluate** → **Close Procurement File** | The closure checklist passes; the frozen Closure Pack is generated; remaining reservation amounts are released; the framework's remaining ceiling permanently reflects the consumed call-off amount | — |

### 2.3 Role swimlanes

#### Requester — [guide](01_requester.md)
- Answers the event question Yes; the Event becomes mandatory and, once submitted, cannot be silently changed.
- Picks the covered catalogue item in **Buy Something** — "Under MSA" shows as a live, computed coverage status.
- Attaches the event sourcing-pack documents (mandatory in event context); **Submit**; tracks in **My Requests**.

#### Business Approver / Department Head — [guide](02_business_approver_department_head.md)
- Approves Business Review and the authority band exactly as for any request — a call-off does not shorten authorization.
- Confirms completion after delivery.

#### FP&A Budget Approver — [guide](03_budget_approver_fpa.md)
- Clears budget against the event-dimensioned budget line (the event dimension is part of the exact signature).
- Handles the external budget confirmation if the entity runs its budget externally — your site's settings decide.
- Reviews Dimension Reconciliation after billing.

#### Buyer — [guide](04_procurement_buyer.md)
- **Assess Route** (coverage wins), **Confirm Route**, **Approve Strategy** (executes the call-off), call-off **Confirm**.
- Owns readiness and **Create PO**; finalizes the internal estimate produced from the vendor's operational addendum.

#### Vendor — [guide](21_vendor_portal_user.md)
- Completes the typed Event Operational Addendum on the portal (**Save Section**, **Submit Complete Addendum**) — operational facts only; never sees MDLBEAST's internal rates.
- Acknowledges the PO; delivers; responds to any receipt issue.

#### PO Issuer / Goods Receiver / Closeout — [guide](18_po_issuer.md) · [guide](19_goods_receiver_closeout.md)
- The PO Issuer presses **Issue PO** (the confirmation re-checks the framework-as-contract gate).
- The Goods Receiver submits receipts; a different person certifies; the closeout authority closes the file.

### 2.4 Key records and documents created

- The event **request** (Event locked; event dimension on lines; sourcing-pack documents attached).
- Approval decisions (business, budget, authority); a **budget reservation** per line (event-dimensioned) — or an **external budget confirmation** where the entity runs its budget externally.
- The **sourcing case** with a framework call-off basis; the **framework call-off** record consuming coverage headroom.
- The vendor's **Operational Addendum response** (typed, versioned) + the automatically created **internal Operational Estimate** (confidential rates).
- The **PO control and PO** (anchored to the call-off; coverage acts as the signed contract), the vendor's acknowledgement.
- **Receipts + the service completion certificate**, the completion confirmation, the **Dimension Reconciliation** results, the closure record + Closure Pack.

### 2.5 State transitions chain

- Request: the standard backbone, with Tendering / Bidding / Evaluation passed through ungated for a framework route (or absent entirely on an event-configured workflow — your site's settings decide)
- Sourcing case: Intake → Route Assessment → Strategy Approval → Completed
- Framework call-off: Draft → Confirmed → PO Created
- Framework coverage: stays Active with reduced headroom (it would become Exhausted at the ceiling)
- Operational addendum response: section statuses → complete; the estimate is calculated
- PO control: Draft → Ready → PO Created → Issued → Acknowledged → Closed; reservation: Cleared → Consumed

### 2.6 Decisions and audit evidence

| Decision | Decider (role) | Evidence recorded |
|---|---|---|
| Event linkage and scope | Requester + Business Approver | The event question, the locked Event, the sourcing-pack documents, the approval decision |
| Coverage applies | The system (computed) + the Buyer's confirmation | The coverage line match (item, supplier, dates, event applicability, ceiling headroom); the route basis record |
| Funds | FP&A | The exact-signature reservation including the event dimension; or the external confirmation record |
| Call-off execution | Buyer | The call-off confirmation, with the ceiling checked safely against simultaneous call-offs |
| PO issue | PO Issuer | The issue audit entry; the gate satisfied by the framework |
| Delivery accepted | Goods Receiver + certifier | The receipt + service completion certificate |
| Financial truth | FP&A | Commitment consumption, the invoice mirror, Dimension Reconciliation (oversight is flagged when drift exists) |

### 2.7 Return and rework branches

- **Coverage invalid or exhausted** at assessment: the request is flagged "MSA coverage exception — Procurement review required" and proceeds down a normal competitive route instead — never a silent bypass.
- **Incomplete addendum**: unresolved sections block estimate completion; the Vendor is asked to complete them or mark them "Not applicable".
- **Clearance blocked** ("no exact budget line"): Finance corrects the dimensions or funds the line by a governed transfer from the clearance workspace.
- **Receipt dispute**: rejected lines require a reason; a new receipt records the correction.

### 2.8 Confidentiality boundaries

> **Confidentiality:** the Event Operational Pricelist (internal rates) is confidential — hidden from vendors and from Technical Evaluators by design; the vendor describes operational facts, MDLBEAST costs them internally. The vendor sees only its own invitations, addendum, POs and receipts. Budget amounts and reservations are Finance-side records, not portal content.

> **No-conflict rules:** call-off speed changes nothing about separation of duties: the requester never approves their own request, the receiver never certifies their own receipt, and only the PO Issuer confirms the PO.

### 2.9 Final record chain

Event request (event dimension) → approvals (business, budget, authority) → event-dimensioned reservation → sourcing case (framework call-off basis) → call-off (ceiling-checked) → vendor Operational Addendum → automatically calculated internal estimate → PO control (the framework satisfies the contract gate) → issued PO → vendor acknowledgement → receipts + service completion certificate → completion confirmation → invoice reconciliation + Dimension Reconciliation → closure + Closure Pack. The framework's remaining ceiling and the event's cost picture are both permanently updated.

---

## Scenario 3 — Tough RFP escalated to a formal tender (event production infrastructure, multi-lot)

A high-value, high-risk event requirement — production infrastructure in two lots (staging structures; power distribution). The intake is initially incomplete and returned; the system recommends RFP; the organization decides on a **formal tender**, which is a governed route deviation; committees, sealed envelopes, conflict-of-interest handling, moderation and the full award / contract / PO control chain follow.

### 3.1 Scenario facts

| Fact | Value (fictional) |
|---|---|
| Need | Event production infrastructure: Lot A staging structures, Lot B power distribution |
| Context | Event (Event mandatory; event dimension on lines; operational addendum required) |
| Classification | Two spend pools under the same top-level spend domain; that domain supplies the default GL account, the fallback product, the Category Manager, and the sourcing and evaluation profiles |
| Estimated value | Above the configured RFP band; a formal tender is chosen — per policy, a tender at this band is a documented deviation |
| Vendors | Four candidates; one fails qualification, leaving fewer than the configured minimum → release blocks until resolved |
| Evaluation | Two committees (a technical approving committee and a commercial one); an external specialist on the technical committee; the 70-point technical floor (shipped default); the combined ranking at the governed 60/40 default — your site's settings decide |
| Contract | Above the configured formal-contract triggers (shipped default SAR 5,000,000 or 12 months) → full contract review before any PO |
| Delivery | Staged milestones; one delivery raises a receipt variance and a non-conformance |
| Roles on stage | All of Scenario 1, plus the [Category Manager](05_category_manager.md), [Head of Procurement](06_head_of_procurement.md), [Committee Member](12_committee_member.md), [External Reviewer](15_external_reviewer.md), [Guardian](23_guardian_compliance.md) (oversight) and [Auditor](24_auditor.md) (assurance) |

### 3.2 Stage-by-stage flow

| Step | Stage/state | Actor (role) | Action (exact button where evidenced) | System result / record | Next owner |
|---|---|---|---|---|---|
| 1 | Draft → Submitted | [Requester](01_requester.md) | **Buy Something** + free-text "Add a requirement" lines for both lots; event = Yes; **Submit** | Lines carry spend pools; event documents attached; receipt confirmed automatically | Business Approver |
| 2 | Business Review | [Business Approver](02_business_approver_department_head.md) | **Refuse** → "Refuse and Return" with flagged lines and an instruction ("power specifications incomplete") | The request shows Returned; the targeted return is recorded with its mandatory reason; the Requester is notified | Requester |
| 3 | Returned → resume | [Requester](01_requester.md) | Correct the flagged lines and specifications; **Submit** | The same journey resumes at the return target — no restart | Business Approver |
| 4 | Business Review | [Business Approver](02_business_approver_department_head.md) | **Claim Approval** → **Approve** | Business authorization recorded | FP&A |
| 5 | Budget Check | [FP&A Budget Approver](03_budget_approver_fpa.md) | **Clear Budget** → **Clear Full Amount** | Each lot's lines reserve against their own exact budget lines — one account never funds the rest | Department Head (authority band) |
| 6 | Budget Check (authority band) | The Department Head, per the chart band for this value | **Approve** the "DoA Authority" request | The high band is resolved by the approval chart; a standing delegate can stand in — your site's settings decide | System |
| 7 | Approved → Sourcing | System → [Buyer](04_procurement_buyer.md) | — | Compatible lines group into execution packages; here both lots share the same coverage, domain, evaluation mode and need date → one package, one sourcing case | Buyer |
| 8 | Sourcing | [Buyer](04_procurement_buyer.md) | **Assess Route** | The system recommends RFP from the published value bands and the domain profile; the anti-splitting screen runs across the 30-day window (it warns unless your site configures it to block) | Buyer |
| 9 | Sourcing | [Buyer](04_procurement_buyer.md) → deviation approver | Select the tender route; enter the deviation reason; **Confirm Route** | The route deviation is recorded and audited; the approver comes from the deviation rows of the approval chart, defaulting to the [Head of Procurement](06_head_of_procurement.md); oversight is notified of the exception | Buyer |
| 10 | Sourcing | [Buyer](04_procurement_buyer.md) | **Approve Strategy** | The case completes; a draft tender and evaluation are created automatically for the competitive route; the Tender Administrator's task opens | Tender Administrator |
| 11 | Vendor qualification | [Buyer](04_procurement_buyer.md) / [Category Manager](05_category_manager.md) | Vendor Master: **Start Qualification** → **Mark Qualified** for candidates | Unqualified vendors cannot be invited — the system blocks with the QUO-001 message | Tender Administrator |
| 12 | Tendering — authoring | [Tender Administrator](07_tender_administrator.md) | Author the tender: criteria (technical and commercial kinds, weights totalling 100 each — both kinds are mandatory for a tender), sealed RFP parent lines for both lots, controlled documents, the response template, invitations | The content is assembled; criteria freeze at release; the lots appear to vendors as sealed line groups (one workbook worksheet per spend pool) | Chair |
| 13 | Committee constitution | [Committee Chair](13_committee_chair.md) / [Tender Administrator](07_tender_administrator.md) | Load a committee template; every member declares any conflict of interest on their own row; **Constitute** | At least 3 members; exactly one chair and one secretary; the Requester is barred from membership; the [External Reviewer](15_external_reviewer.md) may sit on the technical committee only — never a commercial one | Chair |
| 14 | Conflict-of-interest recusal | A voting [Committee Member](12_committee_member.md) | Declares a conflict of interest on their own member row | The conflicted member is replaced by a declared conflict-free alternate and deactivated — membership history is never erased; constitution cannot proceed with an unresolved conflict | Chair |
| 15 | Release readiness — block | [Tender Administrator](07_tender_administrator.md) | **Approve Release** attempt | One candidate failed qualification → releasable invitations fall below the configured minimum → release **blocks** with the TND-001 message. The honest paths: qualify another vendor, or record a documented minimum-invitation exception, which alerts the Guardian; below-minimum competition also notifies the Head of Procurement | Buyer |
| 16 | Resolution | [Buyer](04_procurement_buyer.md) | Qualify a fourth vendor (**Start Qualification** → **Mark Qualified**), add its invitation | The minimum is met without an exception; the exception path stays available but unused | Tender Administrator |
| 17 | Tendering → Bidding | [Tender Administrator](07_tender_administrator.md) | **Approve Release** → **Release** | The goalposts freeze (minimum invitations, the technical pass mark, the combined weights); the content is sealed with a tamper-evident fingerprint and the releaser is recorded — they are barred from later opening bids; the RFP lines seal; the event's operational addendum setup must be published or release blocks; vendors are invited | Vendors |
| 18 | Invitation + acknowledgement | [Vendor](21_vendor_portal_user.md)s | Portal: **Acknowledge Participation** (or **Decline** with a reason) | Invitation statuses are tracked; acknowledging is a precondition for submitting later | Vendors |
| 19 | Bidder Q&A | [Vendor](21_vendor_portal_user.md) → [Tender Administrator](07_tender_administrator.md) | The vendor presses **Submit Question**; the Tender Administrator publishes the answer | Published answers are visible to all invited vendors; the asker's identity is never exposed | All bidders |
| 20 | Clarification window | [Tender Administrator](07_tender_administrator.md) | **Open Clarification Window** … **Resume Bidding** | The tender toggles between Released and Clarification; new submissions are refused during clarification | Vendors |
| 21 | Formal addendum (deadline extension) | [Tender Administrator](07_tender_administrator.md) | Issue a formal tender addendum with a later submission deadline | The only permitted change to frozen tender content is a future deadline extension carried by an issued addendum; all invited vendors are notified equally and **must acknowledge** the addendum before they can submit | Vendors |
| 22 | Bidding | [Vendor](21_vendor_portal_user.md)s | Complete the required actions per tender: **Acknowledge** addenda, the typed Event Operational Addendum (**Save Section** → **Submit Complete Addendum**), price the sealed RFP lines (**Download Workbook (.xlsx)** / **Import Workbook** or **Save Cost Sheet**), then **Validate & Submit (seals on close)** | Typed responses are validated; submissions are versioned and fingerprinted; each vendor's addendum automatically creates the internal estimate that feeds the Anticipated True Cost | Tender Administrator |
| 23 | Bidding close | The deadline (automatic), or the [Tender Administrator](07_tender_administrator.md) early | **Close Submissions** | Submitted bids seal; late bids are flagged and never sealed; the request advances to Evaluation | Bid Opener |
| 24 | Evaluation start | [Bid Opener](08_bid_opener.md) | **Start Evaluation** | Requires a constituted committee; scoring assignments are generated automatically (every voting member × each criterion of their committee's kind × each bidder) | Technical committee |
| 25 | Technical scoring | [Technical Evaluator](10_technical_evaluator.md)s + the [External Reviewer](15_external_reviewer.md) (on the reviewer portal) | **My Scoring** / portal **Submit Scores** — score with a mandatory reason; evidence required for disqualifying or extreme scores | Unchangeable score rows attributed to each evaluator; the reviewer sees only assigned criteria and bidder identity — never prices | Chair |
| 26 | Missing score / moderation | [Committee Chair](13_committee_chair.md) → the original evaluator | A **Lock Technical** attempt blocks while an assignment is unscored; after completion, a high-variance criterion opens a moderation record; the **original evaluator** resolves it via **Resolve (append revision)** | Nobody — not even the Chair — may overwrite another member's score; revisions are appended by the original evaluator only | Chair |
| 27 | Technical lock | [Committee Chair](13_committee_chair.md) | **Lock Technical** | All assignments scored, moderation clean; the ranking lines (which carry prices) stay hidden from evaluators until this lock | Tender Administrator |
| 28 | Confirm qualified | [Tender Administrator](07_tender_administrator.md) | **Confirm Qualified** | Bidders at or above the frozen technical pass mark (shipped default 70; it can be raised, never lowered) are recorded; one bidder below 70 is eliminated and its commercial envelope will never be opened | Bid Opener |
| 29 | Dual-control opening | [Bid Opener](08_bid_opener.md) A then B | **Authorize Opening**; **Open Commercial Envelopes** | The authorizer, the opener and the release author must all be different people; any divergence from the confirmed set blocks; every seal fingerprint is re-verified (a mismatch aborts and alerts the Guardian); every opening is audited | Commercial committee |
| 30 | Commercial evaluation + ranking | [Commercial Evaluator](11_commercial_evaluator.md)s, [Committee Chair](13_committee_chair.md) | Commercial scoring via **My Scoring**; **Compute Ranking** | Price basis: the cost sheet's Anticipated True Cost (fingerprint-verified) where present; the price criterion is scored automatically from the price ratio when it is flagged as the price criterion, otherwise the committee scores it — your site's settings decide; combined ranking at the governed 60/40 default; currency conversions audited; a calculation basis is mandatory on every ranking line | Committees |
| 31 | Committee ruling | Voting [Committee Member](12_committee_member.md)s → [Committee Chair](13_committee_chair.md) | Each member votes (approve / approve with conditions / return / reject / abstain on conflict; a reason is mandatory); **Close Voting**; **Endorse & Close** | Votes are unchangeable, one per member; the **highest-weight approving committee's decision is the ruling verdict** — lower-weight decisions are advisory; approve-with-conditions spawns evidence-required tasks that block the award recommendation until done | Buyer |
| 32 | Evaluation completion | [Committee Chair](13_committee_chair.md) | **Complete** → **Lock (Final)** | The evaluation locks; the [Committee Secretary](14_committee_secretary.md) generates and freezes the closure pack (**Generate**, **Freeze**, **Distribute**) | Buyer |
| 33 | Recommendation — accept or reasoned override | [Buyer](04_procurement_buyer.md) | **Propose (Lowest Compliant)** to accept the system-proposed basis — or **Propose Basis** for a different, split-by-lot basis with a documented non-lowest justification | Non-lowest awards require a recorded justification and alert oversight automatically. A separate requester-acceptance step could not be confirmed in the current award chain — the Requester is notified when the award is approved | Chair |
| 34 | Award chain | [Buyer](04_procurement_buyer.md) → [Committee Chair](13_committee_chair.md) | **Recommend**; the Chair presses **Endorse** (or **Return to Buyer** with a note); **Submit for DoA Approval** | The recommendation blockers: evaluation locked, committee closed, verdict not "rejected", allocations at 100%, lines within the qualified set, budget and dimension signatures valid, no open condition tasks; the request enters Award | Award Approver |
| 35 | Award approval | [Award Approver](16_award_approver_committees.md) (chart-resolved for the band) | **Approve** | The Buyer can never be the sole final award approver — a no-conflict rule; the award locks and can never change; the request moves to Contract; the requester and buyer are notified | Legal |
| 36 | Contract | [Legal / Contract Manager](17_legal_contract_manager.md) | **Assess Requirement** → **Start Drafting** → **Start Negotiation** → **Internal Approval** → **Send for Signature** → signature confirmation | Above the configured formal triggers → the full contract lifecycle; signature cannot be marked while any review work item (legal, insurance, finance, tax, HSE, information security — as raised) is open (the CTR-001 message); confirming an external signature requires the signed copy and a matching entity | Buyer / PO Issuer |
| 37 | PO readiness — signed-contract gate | [Buyer](04_procurement_buyer.md) | **Run Readiness Checklist** | The contract-gate row fails until the contract is signed with valid coverage (window, ceiling at least the award); once signed → all rows pass → **Create PO** consumes the reservations into commitments | PO Issuer |
| 38 | PO issue | [PO Issuer](18_po_issuer.md) | **Issue PO** | The confirmation re-checks the issuer's authority, the contract gate, budget validity and the dimension signature — the gate re-runs at the moment of confirmation, not just at readiness; the vendor acknowledges on the portal | Vendor / Goods Receiver |
| 39 | Staged delivery + variance | [Goods Receiver](19_goods_receiver_closeout.md) | **Submit Receipt** per milestone; on the second delivery, part of the quantity is rejected with a mandatory reason | Delivery-plan milestones mirror the receipt outcomes; the receipt records accepted versus rejected per line; a non-conformance record is opened for the rejected portion | Vendor / Buyer |
| 40 | Non-conformance loop | [Buyer](04_procurement_buyer.md) / [Goods Receiver](19_goods_receiver_closeout.md) with the [Vendor](21_vendor_portal_user.md) | Non-conformance: **Record Vendor Response** → **Start Correction** → **Ready for Reinspection** → **Accept** → **Close** (closure requires an evidence document) | Closing a major or critical non-conformance automatically spawns a vendor scorecard; critical non-conformances alert oversight | Vendor Performance Owner |
| 41 | Certification + completion | The certifier (a different person from the receiver), then the [Business Approver](02_business_approver_department_head.md) | **Certify** each receipt; **Confirm Completion** | The receiver never certifies their own receipt; inspection evidence is mandatory where flagged; the certification is audited | Vendor Performance Owner |
| 42 | Performance | [Vendor Performance Owner](20_vendor_performance_owner.md) | Scorecards: **Apply KPI Template** → **Submit** → **Approve** | Weights total 100, reasons required; the approver cannot score themselves; a low rolling score flags an improvement plan — the system never auto-restricts a vendor; restriction is a Head-of-Procurement decision | Closeout |
| 43 | Closeout | Closeout authority ([guide](19_goods_receiver_closeout.md)) | **Evaluate** → **Close Procurement File** | The checklist: deliveries complete, **no open non-conformance**, approved closure scorecard, invoicing rule satisfied, contract obligations, no open tasks or PO changes; the frozen Closure Pack; remaining reservations released; the request moves from Delivery to Closed | — |

### 3.3 Role swimlanes

#### Requester — [guide](01_requester.md)
- Submits the two-lot event request; receives the targeted return; corrects the flagged lines; resubmits (the same journey resumes).
- Barred by the no-conflict rules from approving anything on this request and from committee membership.
- Notified when the award is approved; may later confirm completion as the business owner.

#### Business Approver / Department Head — [guide](02_business_approver_department_head.md)
- Returns the incomplete intake with flagged lines and instructions; approves on resubmission.
- Decides the high-band authority approval per the chart; confirms delivery completion at the end.

#### FP&A Budget Approver — [guide](03_budget_approver_fpa.md)
- Clears each lot's lines against their own budget lines; monitors the reservation becoming a commitment and its final release at closure.

#### Buyer — [guide](04_procurement_buyer.md)
- Confirms the route deviation to a formal tender with a documented reason; approves the strategy.
- Drives vendor qualification to clear the minimum-vendor block.
- After the lock: accepts the lowest-compliant basis or proposes a justified alternative; **Recommend**; **Submit for DoA Approval**.
- Runs PO readiness, creates the PO, manages the non-conformance loop commercially.

#### Category Manager — [guide](05_category_manager.md)
- Owns the top-level spend-domain configuration these lots classify under (default GL account, fallback product, profiles); supports vendor qualification and catalogue mapping of vendor-added items.

#### Head of Procurement — [guide](06_head_of_procurement.md)
- Default approver of the route deviation (your site can configure another); notified of below-minimum-vendor exceptions; the only role that could cancel or retender the tender if it failed.

#### Tender Administrator — [guide](07_tender_administrator.md)
- Authors the multi-lot tender (criteria of both kinds, sealed RFP parent lines, documents, invitations); hits and resolves the release block; releases (and is thereby barred from opening bids); runs the Q&A, the clarification window and the deadline-extension addendum; presses **Close Submissions**; records **Confirm Qualified**.

#### Bid Opener — [guide](08_bid_opener.md)
- Presses **Start Evaluation**; two different Bid Openers execute **Authorize Opening** and **Open Commercial Envelopes** — neither may be the person who released the tender.

#### Technical Evaluator — [guide](10_technical_evaluator.md)
- Scores assigned criteria per bidder with reasons, and evidence for extreme scores; resolves their own moderation record by appending a revision; never sees prices, cost sheets, internal rates, or pre-lock rankings.

#### External Reviewer — [guide](15_external_reviewer.md)
- Scores assigned technical criteria on the reviewer portal (**Submit Scores**); technical committees only; sees document titles and bidder identity, never commercial data.

#### Commercial Evaluator — [guide](11_commercial_evaluator.md)
- Scores commercial criteria after the dual-control opening; sees only their own scores until the evaluation completes.

#### Committee Member (voting) — [guide](12_committee_member.md)
- Declares any conflict of interest before access (one member recuses and is replaced by an alternate); scores per assignments; casts one unchangeable, reasoned vote.

#### Committee Chair — [guide](13_committee_chair.md)
- Constitutes the committee; requests moderation (never edits scores); **Lock Technical**; **Compute Ranking**; runs voting to **Close Voting** and **Endorse & Close**; endorses the award or returns it to the Buyer.

#### Committee Secretary — [guide](14_committee_secretary.md)
- Non-voting; maintains the record; **Generate**, **Freeze**, **Distribute** the closure pack.

#### Award Approver — [guide](16_award_approver_committees.md)
- Decides the Award-stage approval for this value band; the no-conflict rule on sole approval is enforced.

#### Legal / Contract Manager — [guide](17_legal_contract_manager.md)
- Runs the full contract lifecycle from **Assess Requirement** through signature; clears the PO gate only with a signed, valid-coverage contract.

#### PO Issuer — [guide](18_po_issuer.md)
- Issues the PO once — and only once — readiness and the signed-contract gate pass.

#### Vendors — [guide](21_vendor_portal_user.md)
- Acknowledge participation and every addendum; ask questions (anonymous to peers); complete the typed operational addendum; price the sealed lot lines by workbook or cost sheet; submit sealed bids; later acknowledge the PO, deliver, and respond to the non-conformance.

#### Goods Receiver, Vendor Performance Owner, Closeout — [guide](19_goods_receiver_closeout.md) · [guide](20_vendor_performance_owner.md)
- Staged receipts with a variance and a non-conformance; certification by a different person; the serious-non-conformance and closure scorecards; the final **Close Procurement File**.

#### Guardian and Auditor — [guide](23_guardian_compliance.md) · [guide](24_auditor.md)
- The Guardian is alerted on the flagged events in this cycle (the route-deviation exception, any minimum-invitation exception, seal mismatches, the non-lowest award). The Auditor can reconstruct the entire cycle, read-only, from the append-only audit trail.

### 3.4 Key records and documents created

- The **request** (event context, two lots as lines under two spend pools) + one targeted return record.
- Approval decisions: business review (refused once, then approved), budget check, authority band, award — plus the **route-deviation approval**.
- **Per-line budget reservations**; later commitments; the final release at closure.
- The **sourcing case** with RFP recommended, tender selected, and the deviation reason and approver.
- **Vendor qualification records** (including one failed candidate and one newly qualified vendor).
- The **tender** with frozen snapshots (minimum invitations, technical pass mark, combined weights), sealed RFP parent lines per lot, controlled documents and the release fingerprint; the **published Q&A**; the **formal addendum** (deadline extension) with acknowledgements.
- Vendor **typed operational addendum responses** + automatically created **internal operational estimates** (Anticipated True Cost inputs).
- **Sealed bid submissions** with fingerprints; the **evaluation** (assignments, unchangeable scores + one moderation revision, the qualified set, the dual-control opening records, ranking lines with calculation bases); **two committees** with conflict declarations, one recusal and replacement, votes, the ruling verdict and the endorsement; the **closure pack** (frozen).
- The **award** (split by lot, approved, unchangeable); the **contract record** with review work items and the signed contract; the **PO control and PO**; the **delivery plan + staged receipts + the non-conformance and its evidence document**; **vendor scorecards**; the **closure record + frozen Closure Pack**.

### 3.5 State transitions chain

- Request: Draft → Submitted → Business Review → Returned → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed
- Sourcing case: Intake → Route Assessment (deviation) → Strategy Approval → Completed
- Tender: Draft → Release Approved → Released → Clarification → Released → Submissions Closed → Evaluation → Awarded
- Bid submissions: Draft → Submitted → Sealed (qualified bids opened under audit, still shown Sealed; the eliminated bidder's commercial envelope never opened)
- Evaluation: Not Started → In Progress → Moderation → In Progress → Completed → Locked; Committees: Draft → Constituted → Closed
- Award: Draft → Recommended → Endorsed → Approved
- Contract: Assessment → Drafting → Negotiation → Internal Approval → Signature → Signed → Active
- PO control: Draft → Ready → PO Created → Issued → Acknowledged → Closed
- Receipts: Pending → Partial → Accepted; Non-conformance: Open → Vendor Responded → Correction In Progress → Ready for Reinspection → Accepted → Closed
- Closure: Draft → Blocked → Ready → Closed

### 3.6 Decisions and audit evidence

| Decision | Decider (role) | Evidence recorded |
|---|---|---|
| Return the intake | Business Approver | Flagged lines + instruction; the return record with its mandatory reason |
| Escalate RFP → formal tender | The Buyer documents; the deviation approver decides (default Head of Procurement — your site can change this) | The deviation reason, the deviation audit entry, the exception notification to oversight |
| Vendor qualified / not qualified | Buyer / Category Manager | The qualification status; the QUO-001 gate blocks unqualified invitations |
| Release despite a short vendor list — NOT taken | (available path) | A documented minimum-invitation exception would be recorded and would alert the Guardian; here the block was resolved by qualifying a fourth vendor |
| Extend the deadline | Tender Administrator | The issued formal addendum with the new deadline; equal notification; per-vendor acknowledgements |
| Conflict-of-interest recusal | The conflicted Committee Member (their own declaration) | The conflict details on the member row; the alternate's substitution; membership history never erased |
| Moderation outcome | The original evaluator (only) | The appended revision row; the Chair's moderation request |
| Qualified set at the 70-point floor | Tender Administrator (recorded confirmation) | The qualified-set confirmation audit entry; the frozen pass-mark snapshot |
| Open commercial envelopes | Two different Bid Openers | Audit entries for the authorization and each opening, with fingerprints verified |
| Ruling verdict | The highest-weight approving committee | Unchangeable votes + the verdict; conditions spawn blocking evidence tasks |
| Award basis (accept vs override) | Buyer | The lowest-compliant proposal, or the documented non-lowest justification + the oversight alert |
| Final award | The Award Approver via the chart | The approval decision; the sole-approver no-conflict rule |
| Contract signature | Legal / Contract Manager | Completed review work items; the signed copy; coverage validation |
| PO issue | PO Issuer | The issue audit entry; the gate re-checked at confirmation |
| Delivery variance | Goods Receiver | The receipt rejection reasons; the non-conformance chain with closure evidence |
| Close the file | Closeout authority | The closure checklist + the frozen Closure Pack |

### 3.7 Return and rework branches

- **Targeted intake return** (steps 2–3): flagged lines + an instruction; resubmission resumes the same journey.
- **Release blocked below minimum vendors** (step 15): resolved by qualifying another vendor; the documented, Guardian-alerted exception is the alternative — never an undocumented bypass.
- **Clarification window**: bidding pauses; submissions are refused until **Resume Bidding**.
- **Moderation**: the evaluation moves into Moderation and back; only the original evaluator appends the revision.
- **The Chair returns the award**: **Return to Buyer** with a mandatory note sends the award back to Draft for a revised basis.
- **Approve-with-conditions**: committee conditions become evidence-required tasks that block **Recommend** until satisfied.
- **Non-conformance**: the rejected delivery portion loops from Open to Closed with an evidence document; the milestone completes only after reinspection acceptance.
- **If the tender itself failed** (not needed here): the governed paths are a formal addendum deadline extension before close, or a Head-of-Procurement **Retender** creating a superseding tender with full lineage — there is no path to quietly reopen a closed tender.

### 3.8 Confidentiality boundaries

> **Confidentiality:** sealed-envelope separation is absolute: no commercial content before the technical lock, the recorded qualification confirmation, and the dual-control ceremony; the eliminated bidder's commercial envelope is never opened — permanently. Technical Evaluators and the External Reviewer never see prices, cost sheets, pre-lock rankings, or the confidential Event Operational Pricelist. Vendors see only their own invitation, submissions, receipts and the published answers; Q&A askers stay anonymous. Evaluators see only their own scores until completion. Committee deliberation records live in the closure pack, distributed by the Secretary — never on vendor-visible screens.

> **No-conflict rules:** the requester never approves and never sits on the committee; the tender releaser never opens bids; the opening authorizer and executor are different people; nobody overwrites another evaluator's score; the Buyer is never the sole final award approver; the receiver never certifies their own receipt; a scorecard approver never scores themselves. The system enforces all of these; several alert the Guardian when someone tries.

### 3.9 Final record chain

Event request (two lots) → targeted return + resubmission → approvals (business, budget, authority band) → per-line reservations → sourcing case with the approved route deviation (RFP → tender) → qualification records → the multi-lot tender (frozen snapshots, sealed lot lines, release fingerprint) → Q&A + clarification window + the acknowledged deadline-extension addendum → typed operational addenda + internal estimates → sealed submissions → the evaluation (unchangeable scores, a moderation revision, the 70-point qualified set, the dual-control opening, ranking with calculation bases) → committee votes + the ruling verdict + endorsement + the frozen closure pack → the award (accepted or overridden basis, endorsed, authority-approved with the sole-approver rule enforced) → the signed contract (review items complete, coverage valid) → the PO (readiness + the signed-contract gate, issuer-confirmed) → staged receipts + the closed non-conformance + certifications → the completion confirmation → approved scorecards → the closure record + frozen Closure Pack → the request Closed. Every decision names its decider, reason and evidence in the append-only audit trail.

---

**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
