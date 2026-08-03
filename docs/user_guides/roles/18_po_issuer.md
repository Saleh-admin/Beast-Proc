# BEAST PROC Role Guide — PO Issuer

## A. Guide identity

- **Role name:** PO Issuer (Procurement).
- **System group mapping:** your access role in the system is called **PO Issuer (Procurement)**. An administrator assigns it. It **includes the Procurement Buyer role**: every PO Issuer is also a [Procurement Buyer](04_procurement_buyer.md) with the buyer's full working surface, plus baseline BEAST access.
- **Audience:** procurement staff authorized to issue purchase orders (POs) to vendors.
- **Purpose:** explain the PO control record, the readiness checklist, the confirmation rule (only PO Issuers and administrators can confirm BEAST POs), the signed-contract gate re-check, vendor acknowledgement, and what is — and is not — automated around PO issuance.
- **Current-state as of 2026-08-02.** Some behavior depends on your site's settings, which an administrator can change. This guide says so wherever that matters.
- **Related roles/aliases:** "PO Officer". A deliberate design decision sits in the role itself: only role holders issue POs, and the PO has **no approval cycle of its own** — control comes from the readiness gates and role authority, not another approval chain. Neighbouring guides: [Legal / Contract Manager](17_legal_contract_manager.md) (upstream gate), [Goods Receiver & Closeout](19_goods_receiver_closeout.md) (downstream), [Budget Approver (FP&A)](03_budget_approver_fpa.md).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It carries every purchase from first need to final closure as **one controlled record** — a Purchase Request (PR). Nothing is approved by email. Nothing is bought outside the system. Every decision leaves an audit trail. A requester states a need once. The system routes the request through approvals, budget clearance, sourcing, tendering, evaluation, award, contract, PO, delivery and closeout.

The routing comes from configuration, not fixed code. A workflow decides the stages. An approval matrix decides who approves at each approval step, by value band, department and context. Approval authority — who is allowed to approve at this value — is worked out at the moment of each approval. No-conflict rules — the system never lets one person hold both sides of a sensitive step — block dangerous combinations. Stage owners get tasks with deadlines. Documents, comments, notifications and a tamper-proof audit trail hang off the same record.

The chain of documents matters. The **PR** captures the need. A **sourcing case** decides the route: framework call-off, direct, RFQ (request for quotation), RFP (request for proposal) or tender. A **tender** collects sealed bids. An **evaluation** scores them. An **award** records the winner. A **contract** (when policy requires one) is signed before the **PO** goes out. **Receipts** prove delivery, and a **closeout** ends the file. Requests carry a business context — corporate (a Business Unit) or event (a festival such as SoundStorm).

The full corporate journey is:

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the PO Issuer acts across the BEAST PROC journey](published/assets/figures/lifecycle_18.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

There is no separate approval-authority stage — the system works out who holds authority at the moment each approval is decided. Routes can skip stages; requests can loop back through Returned, Rejected or Cancelled; event requests may follow a different configured journey.

For you specifically: the PO is where the organization becomes **externally committed** — money is committed against budget, and a vendor gains an enforceable expectation. That is why only the PO Issuer role (or an administrator) can confirm a BEAST PO, and why the confirm button re-runs the contract, budget and financial-coding gates at the moment of commitment rather than trusting an earlier check. The PO content itself comes from the frozen awarded package — never from re-scaled requester estimates. Acting in-system is what keeps the committed order identical to what was approved.

## C. Role definition

- **Mission:** turn an approved, contract-cleared award (or framework call-off) into an issued PO — and refuse to issue until every readiness control passes.
- **Authority / decision rights:**
  - **Issue POs.** The **"Issue PO"** button on the PO control is reserved for your role. Your site's settings can redirect this authority; your role holds it by default.
  - **The confirmation rule:** confirming any BEAST-originated purchase order requires the PO Issuer role or an administrator. The system enforces this check itself — it is not a menu setting. It applies no matter which screen or path attempts the confirmation.
  - Data rights: you can edit the PO control (not create one — controls are born from the award or call-off flow), fully manage readiness checklist items, and read the contract register. Plus everything a buyer can do, because your role includes the buyer role.
- **Required inputs:** an approved award or confirmed framework call-off; a passing readiness checklist; a signed contract (or a recorded "not required" assessment, or valid framework coverage); a cleared budget reservation; valid financial coding.
- **Outputs / evidence:** the issued PO; an audit entry; an automatic "PO issued" notification; vendor acknowledgement records; readiness results stored per run.
- **Visibility:** menu **Purchase Orders (BEAST) → "PO Readiness & Issuance (ZPO01)"** and "PO Change Control" (visible to PO issuers, buyers, the Head of Procurement, the Guardian and administrators); plus the buyer surface (Sourcing, Award, Vendors, Delivery and so on).
- **Restricted info:** none special; sealed tender content follows the tender rules, not your role.
- **Never-do actions:** confirm a PO with a failing gate; ask an administrator to confirm "as an exception"; edit PO lines to match an invoice (change control exists for that); create commitments outside the system.
- **No-conflict boundaries:** no built-in rule pairs PO issuance with another action. The structural separations are: the award was approved under approval authority (with the rule that the buyer cannot give the final award approval); completion confirmation belongs to the requester or business approver, not you; and receipt certification requires the receiver and the certifier to be different people. Because your role includes buyer, you may be both the case buyer and the issuer — the system permits this; the award-side approval is the compensating control.
- **Upstream handoffs:** [Legal / Contract Manager](17_legal_contract_manager.md) (signed contract or assessment), [Budget Approver (FP&A)](03_budget_approver_fpa.md) (cleared reservation), [Award Approver](16_award_approver_committees.md) (approved award).
- **Downstream handoffs:** the vendor (acknowledgement via the portal), then [Goods Receiver & Closeout](19_goods_receiver_closeout.md).
- **Delegation/backup:** no issuer-specific delegation tool. Backup = another role holder, granted through an audited role assignment.

## D. My work and navigation

1. **PO worklist.** **BEAST PROC → Purchase Orders (BEAST) → "PO Readiness & Issuance (ZPO01)"** — PO controls by state (Draft, Ready, PO Created, Issued, Acknowledged, Closed). Filter for PO Created (awaiting issue) and Issued (awaiting acknowledgement).
2. **Buttons on the PO control:** **"Run Readiness Checklist"** (buyer, PO issuer, admin) · **"Create PO"** (buyer, admin) · **"Issue PO"** (**PO Issuer only**) · **"Confirm Completion"** (business approver) · **"Close"** / **"Cancel"** (buyer, PO issuer, admin).
3. **Tasks & notifications.** Stage tasks in **"My Role Workspace"**; **"My Notifications"** carries the issue and vendor-acknowledgement notices; a vendor exception response opens a buyer task with a 16-working-hour deadline. The Command Center shows the finance-gated tiles "Open POs" and "Oldest PO (days)".
4. **Change control.** The **"PO Change Control"** menu holds amendment and change records.
5. **Finding a record:** from the request form (the PO control links to its request and award), or by PO reference in ZPO01.

> **Control note:** menus only control what you see. The real control is the confirmation rule the system enforces, plus the gates inside it.


### What it looks like

![A purchase order control — the readiness checklist that must fully pass before the order can be issued](published/assets/screens/po_form.png)

*Screenshot — A purchase order control — the readiness checklist that must fully pass before the order can be issued.*

*All screenshots come from a demonstration system — names, numbers and records are sample data; your screen will show your own.*

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Contract | Contract cleared; PO control awaiting readiness and creation | **"Run Readiness Checklist"**; the buyer (often you, via the included role) clicks **"Create PO"** | All readiness rows pass (see F.1) | Control Ready then PO Created; the cleared reservation is consumed | You (issue) | Send the failing row to its owner (Legal / FP&A / Buyer / vendor) — never skip | We could not confirm any default deadline on this step |
| Contract / Purchase Order boundary | PO awaiting issue | **"Issue PO"** — runs the protected confirmation with all gates | Issuer role; contract gate re-check; budget valid; financial coding valid; control state | PO confirmed and audited; vendor notified; state Issued | Vendor (acknowledge) | A failed confirmation names the gate in its message (CTR-001, BUD-001, FD-001 or APR-001) | — |
| Purchase Order | Vendor acknowledgement / exceptions | Monitor acknowledgement; handle accept / clarify / reject responses | An exception keeps the state Issued and opens a 16-working-hour buyer task | State Acknowledged on acceptance; notification sent | [Goods Receiver & Closeout](19_goods_receiver_closeout.md) | Clarify or negotiate; change control for real changes | 16-working-hour task on vendor exceptions |
| Purchase Order (changes) | An amendment beyond tolerance opens a change record | Assess and execute PO changes with the buyer | Classification (administrative / material / fundamental / cancellation) | Change record states; the Guardian is alerted beyond tolerance | Business Approver (material re-approval) / Legal | A material change returns the request to Business Review | — |
| Delivery / Closed | Completion + closure | **"Close"** after completion is confirmed (the requester or business approver confirms, not you) | Completion confirmed; balances | Control Closed | Closeout Approver | — | — |

**Not applicable to this role:** Draft through Award — intake, approvals, budget, sourcing, tendering, evaluation and award reach you only through the buyer role you also hold, not as PO Issuer.

**Stage-advance caveat:** nothing in the system automatically moves the request itself from Contract to Purchase Order to Delivery when a PO is issued or goods arrive. We could not confirm any automatic advance — movement appears to rely on a manual workflow step. Treat the request's stage strip as possibly lagging, and treat the PO control (not the request stage) as the operational truth for order status.

## F. Step-by-step operating guide

The controls in this section, at a glance:

![From issued PO to a closed, frozen procurement file](published/assets/figures/fig_delivery_close.svg)

*Figure — From issued PO to a closed, frozen procurement file.*


### F.1 Run readiness and create the PO

1. **Trigger:** award approved and the request in Contract — a draft PO control exists from the award flow (or from a confirmed framework call-off, which creates one automatically).
2. **Where:** open the control in **ZPO01**.
3. **Action:** click **"Run Readiness Checklist"**. Rows evaluated:

| Row | Passes when |
|---|---|
| Award | The award is approved |
| Contract gate | The signed-contract gate passes (see [Legal / Contract Manager](17_legal_contract_manager.md)) |
| Budget | A cleared or consumed budget reservation exists |
| Vendor | The vendor passes qualification and restriction checks (invitable) |
| Financial coding | A live re-check of the financial coding finds no missing or invalid values |
| Price | The PO price matches the awarded baseline within tolerance — the tolerance ships as **zero** (exact match); your site can change it |
| Dates / tax / capital items | Dates coherent; tax set; capital lines carry what Finance needs |
| No blockers | No open blocking items |
| Subcontracting | Any declared subcontracting has its required approval (see [Award Approver & Committees](16_award_approver_committees.md)) |

4. All rows pass → state Ready. Click **"Create PO"** (a buyer-level action): the purchase order is created from the **frozen awarded package** — either detailed awarded items or consolidated spend-domain lines, both reconciling to the identical award amount. Consolidation never mixes different financial codings, and a blank price blocks rather than becoming zero. State PO Created; the cleared budget reservation is consumed into a commitment and audited.
5. **Done when** the control shows PO Created and the draft PO exists.

### F.2 Issue the PO (the confirmation rule in action)

1. **Trigger:** control at PO Created.
2. **Action:** click **"Issue PO"**. This runs the protected confirmation, which enforces, in order:
   - **(1) The issuer rule** — you must hold the PO Issuer role (or be an administrator). Anyone else gets a role error message (the APR-001 family).
   - **(2) The signed-contract gate, re-checked at confirmation** — the contract may have changed since readiness; a failure shows the CTR-001 message with the required action. For call-offs, the framework coverage counts as the signed agreement.
   - **(3) Budget validity** (a BUD-001 message on failure) and **(4) financial coding** (an FD-001 message on failure), both re-checked at this point.
   - **(5) The control-state check**, and then the commitment is recorded.
   - Depending on a site setting, an older extra approval step may also run; it runs by default — check with your administrator.
3. **Required reason/comment:** none for a clean issue — the gates are the evidence.
4. **System result + audit:** state Issued; the issue is audited; the vendor is notified and the PO becomes visible on the vendor portal (vendors see PO controls only once Issued, Acknowledged or Closed).
5. **Next owner:** the vendor.
6. **Correction/refusal:** if any gate fails, stop and route to the owning role — Legal (the CTR-001 message), FP&A (BUD-001), the requester or buyer for financial coding (FD-001). Never ask an administrator to confirm past a red gate. An administrator *can* technically confirm — which is precisely why doing so is an audit finding, not a workaround.
7. **Done when** the control shows Issued and the vendor notification is out.

### F.3 Vendor acknowledgement

1. The vendor opens their portal, finds the PO, and responds: acknowledge/accept, request clarification, or reject.
2. Acceptance → control Acknowledged; a "vendor acknowledged" notification fires.
3. Clarification or rejection → the control **stays Issued** and a buyer task opens with a 16-working-hour deadline. Resolve by clarification, or by a real change through change control — never by quietly editing the issued PO.
4. **Done when** the control is Acknowledged (or the exception task is resolved with a documented outcome).

### F.4 Changes after issue

1. Amendments are snapshotted. Drift beyond the amendment tolerance (ships as 10%; your site can change it) alerts the Guardian and drafts a **material** change record — it warns and records, it does not block.
2. Change records move Draft → Assessed → Executed or Rejected: run **"Assess Impact"**, then **"Execute"**. The classification decides the consequence: administrative = recorded; **material = the request returns to Business Review for re-approval** (and a contract amendment opens when a formal contract exists); fundamental = a new request is created; cancellation = a coordinated teardown (budget released, Legal tasked, control cancelled).
3. **Done when** the change record is Executed and its consequences (re-approval, amendment, new request) are visibly under way.

### F.5 Confirm completion and close the control

1. **Trigger:** deliveries and receipts are complete against the PO (the [Goods Receiver](19_goods_receiver_closeout.md) owns receipts and certification).
2. **Completion confirmation is not yours:** the **"Confirm Completion"** button belongs to the requester (business owner) or a Business Approver — the person who needed the goods confirms the need was met.
3. **Action:** once completion is confirmed, **"Close"** the control (buyer, PO issuer or admin). The system refuses to close without a completion confirmation, except through the closure flow itself.
4. **Beyond the control:** the procurement **file** closes separately — the Closeout Approver runs the closure record (deliveries complete, no open non-conformances, scorecard, invoice rule, contract obligations, no open tasks or PO changes), which also releases any remaining budget reservation. Your Closed control is one of its inputs.
5. **Done when** the control shows Closed and the closure record (owned by [Goods Receiver & Closeout](19_goods_receiver_closeout.md)) can proceed.

### F.6 What is NOT automated — read before relying on it

- **There is no 3-way-match engine.** The system does not automatically match PO ↔ receipt ↔ invoice. The nearest controls are: the strict price readiness row (PO vs award), the amendment tolerance (PO drift), receipt open-balance tracking, and a **read-only invoice view** (invoices are visible, not reconciled by the system). Receipt lines are matched to PO lines by a typed-in line reference, not a firm system link — keep those references disciplined. Closure applies an invoice rule (default: fully invoiced or none) as a checklist item. Any matching discipline beyond that is your manual practice.
- **The request's stage does not advance by itself after issue.** Nothing moves it from Contract to Purchase Order to Delivery, and we could not confirm whether that is intended. Use the PO control state as the truth; expect the request strip to be moved manually, and don't panic when it lags.
- **Completion and closure are not yours alone:** completion confirmation belongs to the requester or business approver (**"Confirm Completion"**); final file closure belongs to the [Closeout Approver](19_goods_receiver_closeout.md).

## G. Decision guide

### G.1 Issue / hold / escalate

| Situation | Decision | Why |
|---|---|---|
| All readiness rows pass; contract gate green | Issue | — |
| Contract-gate row red | Hold → [Legal / Contract Manager](17_legal_contract_manager.md) | Contract-signed-before-PO is the platform rule; the confirmation re-checks it anyway |
| Budget row red / reservation missing | Hold → [Budget Approver (FP&A)](03_budget_approver_fpa.md) | A commitment must consume a cleared reservation |
| Price row red (any drift — the tolerance ships as zero) | Hold → the buyer reconciles the PO to the frozen award | The PO must equal what was approved; your site sets the tolerance |
| Vendor row red (restriction or qualification) | Hold → vendor governance ([Head of Procurement](06_head_of_procurement.md) lifts restrictions) | Never issue to an ineligible vendor |
| Subcontracting row red | Hold → the required subcontract authority | See the committee bands |
| Vendor requests clarification after issue | Keep it Issued; work the 16-working-hour task | The states handle exceptions without unwinding anything |
| Vendor demands changed terms | Change control (assess → execute) | Material changes re-enter approval; silent edits are prohibited |
| Business cancels after issue | Cancellation via change control | Coordinated teardown: budget released, Legal tasked, everything audited |

### G.2 Contract vs direct-to-PO (issuer's view)

| Signal on the file | Meaning for you |
|---|---|
| Assessment recorded: "formal contract required", register entry Signed or Active | Gate passes; issue normally |
| Assessment recorded: "not required" | Gate passes on the assessment; PO terms govern |
| Framework call-off under valid coverage | The coverage **is** the signed agreement; the call-off confirmation created your draft control |
| No assessment at all | Gate fails — send it to Legal; do not improvise |

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** a corporate (Business Unit) AV-equipment purchase, RFQ route, award approved to "Vendor Alfa" at SAR 380,000; Legal recorded "no formal contract required". **Starting state:** request in Contract; PO control Draft.

**Your actions:**
1. Open the control in **ZPO01**; click **"Run Readiness Checklist"** — award, contract gate (passes on the recorded assessment), budget, vendor, financial coding, price (exact match), dates/tax/capital, no blockers, subcontracting all green → Ready.
2. Click **"Create PO"** — the PO is built from the frozen awarded package (detailed items); the reservation is consumed → PO Created.
3. Click **"Issue PO"** — the issuer check (you hold the role), the contract gate re-check, and the budget and financial-coding re-checks all pass → Issued; the vendor is notified.
4. Vendor Alfa acknowledges on the portal → Acknowledged.

**BU/event context:** corporate; no event coding. **Route + why:** RFQ per your site's published value bands.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Legal | "Not required" assessment | **PO Issuer** | contract-gate row PASS |
| **PO Issuer** | Readiness → Create PO → Issue PO (audited) | Vendor | control Issued |
| Vendor | Portal acknowledgement | Goods Receiver | control Acknowledged |

**Exception loop:** the first readiness run fails the price row — the draft PO carried a rounded unit price. The buyer corrects the PO to the awarded figure; the re-run passes. You never widen the tolerance to pass one order.

> **Confidentiality & no-conflict:** you issued but did not confirm completion — that stays with the requester or business approver.

**Final result:** a committed order identical to the approved award. **Common mistake + recovery:** editing PO lines after issue to satisfy the vendor's invoice — undo nothing silently; raise a change record and let the classification drive re-approval.

### Example 2 — Event framework call-off

**Scenario facts:** SoundStorm (event context). Cleaning services called off under the active "CleanCo 966" MSA for SAR 600,000. The call-off confirmation automatically created a draft PO control; the coverage record acts as the signed contract. CleanCo has an approved 35% subcontract with an HSE-induction condition.

**Your actions:**
1. Open the auto-created control. Note the anchor: this control hangs off the **call-off**, not an award — exactly one of the two anchors is ever set.
2. **"Run Readiness Checklist"**: the contract gate passes via the framework coverage; subcontracting passes because the Procurement Committee approval exists; the financial coding resolves the event values (Event / Sub-Event) live.
3. **"Create PO"** then **"Issue PO"** — the confirmation re-checks the coverage as the signed agreement and re-validates the event financial coding.
4. CleanCo acknowledges on the portal.

**BU/event context:** event values are mandatory in the financial coding; a missing event value would have failed that row with the FD-001 message.

**Route + why:** framework call-off — valid coverage takes precedence over all other route logic. Competition is skipped; the control gates are not.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Call-off confirmed (ceiling headroom locked at that moment) | **PO Issuer** | draft control auto-created |
| **PO Issuer** | Readiness → Issue (coverage = signed agreement) | Vendor | control Issued |
| Vendor | Acknowledge | Goods Receiver | Acknowledged |

**Exception loop:** had the MSA ceiling been nearly spent, the call-off confirmation itself would have refused (the headroom check) — nothing for you to force at the PO layer. The need re-routes competitively, or Legal amends the ceiling.

> **Confidentiality & no-conflict:** an unmet HSE condition would have surfaced as a blocking item — conditions attached by committees are yours to respect, not to waive.

**Final result:** a fast, fully gated call-off PO. **Common mistake + recovery:** treating "the MSA exists" as the gate — the gate reads **coverage validity** (window, ceiling, applicability), not the mere existence of a contract. If coverage is Expired or Exhausted, route to Legal.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** staging structures, escalated to a formal tender; award approved to "SteelStage Co" at SAR 6,200,000; formal contract signed (see [Legal / Contract Manager](17_legal_contract_manager.md) Example 3); an Executive-Committee-approved subcontract exception on one line. The buyer chose a **consolidated** PO presentation — spend-domain lines reconciling exactly to the award, with the detailed schedule attached and unchangeable.

**Your actions:**
1. **"Run Readiness Checklist"** — the first run fails the contract gate: the insurance review item on the contract was reopened after an amendment. Route to Legal; wait for Signed plus re-validated coverage; re-run → all green, Ready.
2. **"Create PO"** — consolidated lines; consolidation could not mix financial codings; a blank price would block (never become zero). The reservation (adjusted to the award amount at approval) is consumed → PO Created.
3. **"Issue PO"** — the issuer check, the contract gate re-check **at confirmation** (this is where a between-times contract change would be caught), plus the budget and financial-coding checks → Issued; the vendor is notified.
4. SteelStage requests clarification on delivery windows via the portal → the control stays Issued; a 16-working-hour buyer task opens; the buyer clarifies; the vendor accepts → Acknowledged.
5. Two months in, site changes add about 8% of scope. Beyond the 10% tolerance? No — 8% is within tolerance, so it is snapshotted and recorded. A later cumulative drift beyond tolerance drafts a **material** change: **"Assess Impact"** → **"Execute"** → the request returns to Business Review and a contract amendment opens for Legal. You re-issue nothing until re-approval completes.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Legal | Contract Signed, coverage valid | **PO Issuer** | contract gate PASS |
| **PO Issuer** | Issue PO (gates re-checked at confirmation) | Vendor | Issued |
| Vendor | Clarification → buyer task → accept | Goods Receiver | Acknowledged |
| Buyer + **PO Issuer** | Material change executed | Business Approver / Legal | request → Business Review; contract amendment opened |

**Exception loop:** the reopened-review gate failure at step 1 is the designed loop — the re-check at confirmation exists precisely because contracts change between readiness and issue.

> **Confidentiality & no-conflict:** the award was approved under proper authority, with the rule that keeps the buyer from being the final award approver. Your issuance rests on that chain — you add the commitment control, not another approval.

**Final result:** a 6.2m commitment that stayed equal to its approved award through issue and change. **Common mistake + recovery:** assuming the request moved to Purchase Order automatically — it did not (we could not confirm any automatic advance). Report status from the PO control, and have the stage advanced through the normal workflow action rather than editing the state.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| Confirmation blocked: role error | The acting user lacks the PO Issuer role — the rule working as intended | A PO Issuer performs the issue; grant membership only via an audited role assignment | [System Administrator](25_system_administrator.md) | Never confirm via admin "to save time" |
| Confirmation blocked with the CTR-001 message | The contract gate failed at confirmation (something changed since readiness) | Route to Legal; re-issue after Signed plus valid coverage | [Legal / Contract Manager](17_legal_contract_manager.md) | Don't loosen the gate |
| Confirmation blocked with the BUD-001 message | The reservation is missing or invalid at the PO checkpoint | FP&A re-clears; re-run readiness | [Budget Approver (FP&A)](03_budget_approver_fpa.md) | No commitment without cleared budget |
| Confirmation blocked with the FD-001 message | A missing or invalid financial-coding value on a line | Correct the coding through the governed paths; re-check | Buyer / FP&A | Never hand-edit financial coding downstream |
| Price row fails on trivial rounding | The tolerance ships as zero — exact match required | Reconcile the PO to the award exactly; tolerance changes are an administrator and policy decision | Buyer / Admin | Don't change the setting per order |
| Vendor never acknowledges | Portal access or a dispute | Check the vendor's portal user link; work the buyer task; escalate to vendor governance | Buyer / [Vendor Performance Owner](20_vendor_performance_owner.md) | Don't mark acknowledged on the vendor's behalf |
| Vendor rejects the PO | Terms dispute | Keep it Issued; resolve via clarification or change control | Buyer + **PO Issuer** | No silent line edits |
| Invoice ≠ PO ≠ receipt | No 3-way-match engine exists | Reconcile manually using the invoice view and receipt open balances; keep the typed-in PO-line references disciplined | Buyer / Finance | Don't "fix" the PO to match the invoice |
| Request stage stuck at Contract though the PO is issued | Nothing advances the stage automatically (we could not confirm this is intended) | Advance through the normal workflow action; treat the PO control as truth meanwhile | Buyer / Admin | Never write the request state directly |
| PO must be cancelled | — | A cancellation change record: budget released, Legal tasked, control cancelled — coordinated and audited | Buyer + **PO Issuer** | No out-of-system cancellation |

## J. Checklists and quick reference

### Start-of-task checklist
- [ ] Anchor identified: award or framework call-off (never both).
- [ ] Award approved / call-off confirmed; request in Contract.
- [ ] Contract position known: a signed register entry, a "not required" assessment, or valid coverage.

### Before-issue checklist
- [ ] The readiness run is **fresh** (re-run after any upstream change).
- [ ] All rows pass — especially the contract gate, budget, price (exact), financial coding and subcontracting.
- [ ] The PO content equals the frozen awarded package; no blank prices.
- [ ] I hold the issuing authority myself (no borrowed sessions).

### Handoff checklist
- [ ] Vendor notified and portal access confirmed.
- [ ] Acknowledgement tracked; exception tasks worked within their deadlines.
- [ ] Goods Receiver aware of the delivery plan and milestones.
- [ ] Completion confirmation left to the requester or business approver.

### Confidentiality / no-conflict checklist
- [ ] No confirmation past a red gate, by anyone, ever.
- [ ] Changes go through change control; material changes re-enter approval.
- [ ] Administrator help requested only to fix causes, never to force outcomes.

### Status glossary (role-relevant subset)
| Object | State | Meaning |
|---|---|---|
| PO control | Draft | Born from the award or call-off flow; readiness not yet passed |
| PO control | Ready | Every readiness row passed |
| PO control | PO Created | The purchase order exists (from the frozen awarded package); the reservation is consumed |
| PO control | Issued | Confirmed and transmitted — the organization is committed |
| PO control | Acknowledged | The vendor accepted on the portal |
| PO control | Closed / Cancelled | Completed and closed / coordinated teardown |
| PO change | Draft, Assessed, Executed, Rejected | The classification decides the consequence (F.4) |
| Budget reservation | Draft, Cleared, Released, Consumed | Cleared holds budget; Consumed = the PO commitment |
| Contract register entry | Assessment … Signed, Active, Expired, Terminated | The gate needs Signed or Active (or a "not required" assessment) |
| Framework call-off | Draft, Confirmed, PO Created, Cancelled | Confirmation is refused once a PO exists |
| Request (your span) | Contract → Purchase Order → Delivery → Closed | Stage advance after Contract is manual — we could not confirm any automatic driver |

### Escalation contacts (by role)
- Contract gate failures → [Legal / Contract Manager](17_legal_contract_manager.md)
- Budget / reservation issues → [Budget Approver (FP&A)](03_budget_approver_fpa.md)
- Vendor eligibility / restrictions → [Head of Procurement](06_head_of_procurement.md)
- Subcontract approvals → [Award Approver & Procurement Committees](16_award_approver_committees.md)
- Tolerance and setting questions → [System Administrator](25_system_administrator.md)
- Anything that smells like gate-dodging → [Guardian](23_guardian_compliance.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
