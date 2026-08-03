# BEAST PROC Role Guide — Goods Receiver & Closeout

## A. Guide identity

- **Role name:** Goods Receiver & Closeout — one guide covering **two access roles**, both assigned by an administrator:
  - **Goods Receiver / Service Entry Owner** — records and certifies what was actually delivered (goods receipts and service entries) and raises non-conformances.
  - **Closeout Approver** — the **only role that closes a procurement file** (the final closure of the delivery-and-payment cycle).
- **Why two roles, one guide:** receiving and closeout are the same end-of-journey workstream — receipts feed the closure checklist — but the authority is deliberately split. Many people receive; only a Closeout Approver closes. In smaller teams one person may hold both roles, but the closure decision always needs the Closeout Approver role (or a replacement your site has configured — see Section C). If you only receive goods, read Sections A–I and skip the closure steps. If you only approve closures, focus on the Delivery → Closed steps and Section F steps 4–5.

  | | Goods Receiver / Service Entry Owner | Closeout Approver |
  |---|---|---|
  | Records receipts / service entries | Yes | No |
  | Certifies receipts | Yes — never one they submitted | No (Buyers may also certify) |
  | Raises / progresses non-conformances | Yes | No |
  | Evaluates the closure checklist | Can view | Yes |
  | **Close Procurement File** | Never | **Sole authority** (your site's settings decide who holds this power; the standard setup names the Closeout Approver) |
  | Shared menu | **Delivery & Closure** (both roles see it) | |
- **Audience:** warehouse and site staff, event operations staff who confirm services were performed, project owners certifying delivery, and the procurement or finance staff entrusted with final file closure.
- **Current-state as of 2026-08-02.** This guide describes the system as it works today. Where something is planned or depends on your site's settings, the text says so.
- **Related roles:** [Procurement Buyer](04_procurement_buyer.md) (can also certify receipts and sees delivery menus), [PO Issuer](18_po_issuer.md) (upstream), [Vendor Performance Owner](20_vendor_performance_owner.md) (closure scorecard, non-conformance outcomes), [Business Approver](02_business_approver_department_head.md) and the Requester (who confirm a purchase order is complete).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It carries every business need through **one controlled record** — a Purchase Request (PR, "the request") — from the moment someone asks for something until the file is finally closed. Nothing important happens by e-mail or memory. Routing, approvals, funding, competition, contracts, orders, deliveries and closure are all steps on the same record. Each step has an owner and a permanent, uneditable history. The system enforces the rules itself — they are not just what your screens happen to show.

Your site's setup drives the journey. The system moves the request through stages. An approval setup decides who must approve at each stage and value level. Approval authority (who may approve at a given value) is worked out at approval time, never tied to fixed names. No-conflict rules — the system never lets one person hold both sides of a sensitive step — stop the same person playing two conflicting parts; for this guide, the person who *records* a receipt can never be the person who *certifies* it. Tasks and notifications tell each owner when work has arrived. Documents and the permanent history preserve the evidence.

Along the way the one need takes different shapes. The request spawns a **sourcing case** (how procurement will buy), possibly a **tender** (the competition), an **evaluation** and **award** (who wins), a **contract** (if required), a **purchase order (PO)** (the commitment to the vendor), then **receipts** (what actually arrived or was performed), and finally a **procurement closure** (the audited end of the file). A request belongs either to the corporate world of a Business Unit (BU) or to an **event** (a festival such as SoundStorm). Event requests carry event financial details and event-specific controls.

The standard corporate journey is:

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Goods Receiver & Closeout acts across the BEAST PROC journey](published/assets/figures/lifecycle_19.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

(Requests can also loop through Returned, Rejected or Cancelled. Direct and framework routes pass through the middle stages without a tender, and event requests may run a shorter journey — your site's settings decide this.)

**Your part of the map is the end of it.** Everything before the Purchase Order stage was about promising money to a vendor. Your work is about *proving what MDLBEAST actually got*. The receipts you record are the factual basis for vendor payment, for action against a vendor who fails to deliver, and for releasing any leftover budget when the file closes. Acting in-system matters here more than anywhere. A delivery confirmed in a corridor conversation cannot be certified, cannot block payment when it should, and cannot close a file.

## C. Role definition

**Mission.**
- *Goods Receiver:* record truthfully what was delivered or performed against each PO, certify receipts under dual control, and raise a non-conformance whenever delivery falls short.
- *Closeout Approver:* verify the closure checklist is genuinely satisfied, then perform the single, audited act of closing the procurement file.

**Authority / decision rights.**
- Record receipts and, per line, accepted and rejected quantities. The system works out the receipt outcome (Accepted, Partial, Rejected or Conditional) from your line entries.
- Certify a receipt — but **never one you submitted yourself**. This is a no-conflict rule the system enforces itself; it refuses the attempt. A Buyer may also certify.
- Raise, progress and close non-conformances. Closing one needs an evidence document attached.
- Closeout Approver only: press **Close Procurement File** on a ready closure. The system checks who is allowed to close; the standard setup names the Closeout Approver role, system administrators always pass, and your site can point this power at a different role.

**Required inputs:** the issued PO (and its delivery plan and milestones where used), the physical delivery or performed service, inspection evidence where inspection is flagged, vendor delivery documents, and — for closure — the state of non-conformances, the closure scorecard, invoices and open tasks.

**Outputs / evidence:** receipt records (numbered GRN/…), service completion certificates (created when you certify a service receipt), asset references on capital-purchase lines, non-conformance records (numbered NCR/…) with evidence, and the frozen **Closure Pack** document created at closure. Every action is written to the permanent history.

**Visibility.** The **Delivery & Closure** menu and its children are visible to Goods Receiver, Closeout Approver, Buyer, Head of Procurement, Guardian and administrators. Goods Receivers can create and update receipts and receipt lines, create non-conformances, and update delivery plans and milestones. Closeout Approvers can update the closure record.

**Restricted info:** you have no access to sealed tender content, evaluation scores, budget workspaces or system settings. Seeing a menu elsewhere is not permission to act — the system checks your actual authority every time.

**Never do:**
- Never certify your own receipt, or ask someone to "just click certify" without checking — the block is deliberate.
- Never record quantities you did not verify. Corrections are made by a **new** receipt, not by editing — once submitted, a receipt can never be changed.
- Never close a non-conformance without the evidence document — the system refuses.
- Never work around a blocked closure by changing statuses or using admin access. Fix the blocking item instead.
- Never accept over-delivery into the record. A line's received quantity cannot exceed what was ordered minus what was already accepted.

**No-conflict boundaries:** the person who receives can never be the person who certifies. Closing the file is reserved to the Closeout Approver. The *business* confirmation that a PO is complete belongs to the requester (business owner) or a Business Approver — not to you (the **Confirm Completion** button on the PO record).

**Handoffs.** Upstream: the [PO Issuer](18_po_issuer.md) issues the PO; the vendor delivers and acknowledges through the portal. Downstream: the [Vendor Performance Owner](20_vendor_performance_owner.md) (closure scorecard, scorecards for serious non-conformances), Finance (certified receipts underpin invoicing; closure releases leftover reserved budget), and the request itself (closure moves it from Delivery to Closed).

**Delegation/backup:** there is no receiver- or closeout-specific stand-in arrangement. Backup is arranged by giving someone the role through a governed role assignment — dated and recorded in the history. Standing approval-authority stand-ins cover matrix approvals, not these role-gated buttons.

## D. My work and navigation

How work reaches you:

1. **My Role Workspace** (top-level menu) — stage tasks and role tasks appear here with **Claim** / **Complete** buttons. A fallback to-do is also created.
2. **My Notifications** — the in-app notification feed. You are told, for example, when a receipt is certified; critical non-conformances also alert the Head of Procurement automatically.
3. Menu **Delivery & Closure**:
   - **Delivery Tracking (ZDEL01)** — delivery plans and milestones.
   - **Goods Receipt (ZGRN01)** — receipt records; create new receipts here.
   - **Service Completion (ZSCC01)** — service-entry receipts and completion certificates.
   - **Non-Conformance** — the non-conformance register.
   - **Procurement Closure** — closure records (the Closeout Approver's queue).
4. From the PO: **Purchase Orders (BEAST) → PO Readiness & Issuance** shows the PO record an issued order belongs to. It is visible to PO roles and Buyers; receivers normally start from Delivery & Closure.

**Finding a record:** receipt numbers start with GRN/, non-conformance numbers with NCR/. Filter lists by PO, vendor or status. There is one closure per PO — search by the PO reference.

**What lands in my queue, and when:**

| Arrives | Because | Where I see it |
|---|---|---|
| Stage task for Delivery | The request entered the Delivery stage (owner: Goods Receiver) | My Role Workspace |
| Pending receipt to certify | A colleague submitted a receipt | Goods Receipt / Service Completion lists (filter uncertified) |
| Non-conformance movement | Vendor responded / reinspection due | Non-Conformance list |
| Closure to evaluate | Deliveries complete, completion confirmed | Procurement Closure (Closeout Approver) |
| Progress notifications | e.g. a receipt was certified | My Notifications |

**Not yet live:** there is no dedicated receiving workspace in the Command Center. The **Procurement Cases** and **Suppliers & Contracts** tiles open existing lists; the full five-workspace redesign is planned but not available yet.

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Purchase Order | PO issued to vendor; the Buyer may activate a delivery plan | Observe: know what is coming, when, and against which milestones | PO lines, delivery dates, inspection flags | — | Vendor (deliver), me (receive) | PO exceptions (vendor clarify/reject) go to the Buyer | A vendor exception opens a 16-hour follow-up task for the Buyer |
| Delivery (stage owner: Goods Receiver) | Goods arrive / services performed | Record the receipt (**Submit Receipt**); hand to a *different* person to **Certify**; raise a non-conformance for any shortfall | Per line: accepted + rejected = received; reasons on rejections; quantity within the open balance; inspection evidence if flagged; asset reference on capital lines | Receipt (GRN/…); certification in the history; service completion certificate; non-conformance if needed | Vendor Performance Owner (scorecards), Finance (invoicing), Closeout Approver | Rejected lines → non-conformance loop with the vendor; corrections = new receipt | No standard deadline on this stage — your site's settings decide |
| Non-conformance loop (within Delivery) | Delivery variance / defect / failed service | Progress it: **Record Vendor Response** → **Start Correction** → **Ready for Reinspection** → **Accept**/**Reject**/**Escalate** → **Close** | Evidence document before close; severity set honestly | Non-conformance record; a serious-failure scorecard is created automatically when a major or critical one closes | Vendor Performance Owner / Head of Procurement (escalations) | **Escalate** for unresolved issues (a critical non-conformance alerts the Head of Procurement automatically) | Escalation is manual, via **Escalate** |
| PO completion confirmation | All deliveries done | *Not mine*: the requester (business owner) or a Business Approver clicks **Confirm Completion** on the PO record | — | Completion confirmation on the PO record | Closeout Approver | — | — |
| Delivery → Closed (Closeout Approver) | Closure record ready | **Evaluate** the checklist; when Ready, **Close Procurement File** | Deliveries complete; no open non-conformance; approved closure scorecard; invoice rule satisfied; contract obligations done; no open tasks; no open PO changes | Frozen Closure Pack document; PO closed; leftover reserved budget released; request moves to Closed | File closed (an Auditor may review) | The closure stays Blocked until every checklist item passes | No standard deadline — your site's settings decide |

**Not applicable to this role:** every stage from Draft through Contract — you neither act nor approve there. You may be consulted informally on delivery dates during sourcing, but the system gives you no action.

## F. Step-by-step operating guide

The controls in this section, at a glance:

![From issued PO to a closed, frozen procurement file](published/assets/figures/fig_delivery_close.svg)

*Figure — From issued PO to a closed, frozen procurement file.*


### F0. Before anything arrives — read the delivery plan

1. **Trigger:** a PO relevant to your site is issued. You may get a notification or hear from the Buyer.
2. **Where:** **Delivery & Closure → Delivery Tracking**. A delivery plan (one per PO, switched on by the Buyer with **Activate Plan**) lists the milestones. Milestone statuses mirror receipt statuses.
3. **Review:** what is due, when, and where; which lines are flagged for inspection; which lines are capital purchases (they will need asset references at certification).
4. **If no plan exists:** you can still record receipts directly against the PO. Plans are a Buyer tool, not a precondition.
5. **Done when** you know, for each expected delivery, what "conforming" will look like.

> **Control note:** decide *before* the truck arrives who will submit and who will certify. The system refuses to let the submitter certify, and discovering that at 18:00 with a vendor waiting is avoidable.

### F1. Record a receipt (goods or service)

1. **Trigger:** goods arrive at the site or warehouse, or a service milestone is performed. A delivery plan milestone (if one exists) tells you what to expect.
2. **Where:** **Delivery & Closure → Goods Receipt** (or **Service Completion** for services). Create a receipt against the PO, or open the pending one if it exists.
3. **Review:** PO lines and ordered quantities; what was previously accepted; the vendor's delivery note; whether any line is flagged for inspection; whether lines are capital purchases.
4. **Checks the system enforces:**
   - You can only submit a receipt that is still Pending. Once submitted it can never be changed — corrections mean a **new** receipt.
   - Per line, accepted + rejected must equal received. Every rejected quantity needs a reason.
   - Received quantity cannot exceed what was ordered minus what was already accepted. Over-receipt is blocked.
5. **Action:** enter per-line received, accepted and rejected quantities with reasons, attach delivery documents, then press **Submit Receipt**.
6. **System result:** the receipt outcome is worked out — Accepted, Partial, Rejected or Conditional — and the receipt waits for certification. The action is recorded in the history.

> **Control note:** the receipt is the payment-side truth. Rejected quantities recorded here are what later justify withholding payment and pursuing the vendor. Quantities you wave through cannot be un-accepted later, except through the non-conformance route.
7. **Next owner:** a *different* person certifies (F2). If anything was rejected, raise a non-conformance (F3).
8. **Correction/refusal:** wrong figures after submission → record a correcting receipt; do not try to edit. If the vendor disputes quantities, keep the record factual and handle the dispute through the non-conformance or Buyer channel.
9. **Done when** the receipt is submitted with an outcome and every rejection carries a reason.

### F2. Certify a receipt (dual control)

1. **Trigger:** a submitted receipt awaits certification.
2. **Where:** the receipt form (Goods Receipt or Service Completion).
3. **Review:** line quantities against physical reality; inspection evidence where the line is flagged (mandatory); an asset reference on every capital line (mandatory); for services, that the receipt describes what was actually performed.
4. **Checks the system enforces:** the certifier must hold certification authority (in the standard setup: Goods Receiver or Buyer) **and must not be the person who submitted the receipt**. If you try to certify your own receipt, the system shows a no-conflict error and refuses.
5. **Action:** press **Certify**.

> **No-conflict rule:** receiver and certifier must be different people. This is a hard dual control the system applies itself, and it protects *you*: a certified receipt carries two independent names, so neither person alone answers for a payment dispute.
6. **System result:** the certification is written to the permanent history; for service receipts a service completion certificate is created; the result is applied to the delivery-plan milestone; a progress notification goes out.
7. **Next owner:** Finance (invoice matching against certified receipts is a manual process — there is **no automated three-way matching**; receipt lines point at PO lines by a written reference), the Vendor Performance Owner, and eventually the Closeout Approver.
8. **Refusal/escalation:** if you are not satisfied, do not certify. Send it back to the receiver informally and, for real defects, make sure a non-conformance exists. There is no "refuse certification" button — we could not confirm one in the current system; the receipt simply stays uncertified.
9. **Done when** the receipt is certified by someone other than the submitter, with evidence and asset references complete.

### F3. Raise and run a non-conformance

1. **Trigger:** rejected quantities, defects, late or short delivery, or failed service quality.
2. **Where:** **Delivery & Closure → Non-Conformance**. Create the record (numbered NCR/…) referencing the receipt and PO. Set the severity honestly — major and critical severities have downstream consequences.
3. **Lifecycle and buttons** (Open → Vendor Responded → Correction In Progress → Ready for Reinspection → Accepted / Rejected / Escalated → Closed):
   - **Record Vendor Response** when the vendor answers.
   - **Start Correction** when remediation begins.
   - **Ready for Reinspection** when the vendor claims it is fixed.
   - **Accept** or **Reject** after reinspection; **Escalate** if it cannot be resolved at your level.
   - **Close** — only with an evidence document attached. The system refuses otherwise.
4. **Control notes:** closing a **major or critical** non-conformance automatically creates a serious-failure scorecard for the [Vendor Performance Owner](20_vendor_performance_owner.md). A critical non-conformance automatically alerts the Head of Procurement.

> **Control note:** severity is a control input, not a mood. Understating severity to "keep the vendor relationship smooth" suppresses the scorecard and the alert — both exist precisely so that patterns of failure become visible. Set it to the facts.
5. **System result & audit:** every step is tracked on the record. Open non-conformances block closure of the procurement file.
6. **Next owner:** the vendor (respond and correct), the Vendor Performance Owner (performance consequences), the Head of Procurement (escalations).
7. **Done when** the non-conformance is closed with evidence, or formally escalated.

### F4. Prepare closure (Closeout Approver, with the team)

1. **Trigger:** deliveries are complete and the business owner has confirmed PO completion (**Confirm Completion** on the PO record, pressed by the requester or a Business Approver — not by you).
2. **Where:** **Delivery & Closure → Procurement Closure**. One closure record exists per PO.
3. **Action:** press **Evaluate** to run the checklist. The closure lands in Ready or Blocked.
4. **The checklist (the system enforces every item):**
   - all deliveries complete;
   - no open non-conformance;
   - an **approved** closure scorecard — required while the closure-scorecard setting is on, which is the standard setup; your site can turn it off;
   - the invoice rule satisfied — the standard rule accepts either fully invoiced or nothing invoiced; your site can configure a looser or stricter rule;
   - contract obligations done; no open tasks; no open PO changes.
5. **If blocked:** the row names the failing item. Route it to its owner (non-conformance → receiver and vendor; scorecard → Vendor Performance Owner; invoices → Finance; PO change → Buyer). Never force past a block.
6. **Done when** the closure shows Ready.

### F5. Close the procurement file (Closeout Approver only)

1. **Trigger:** the closure record is Ready.
2. **Where:** the closure form.
3. **Checks the system enforces:** the system checks who is allowed to close. In the standard setup that is the Closeout Approver role; administrators pass. The **Close Procurement File** button is *displayed* to Buyers, the Head of Procurement and administrators too, but anyone without the actual authority is refused — seeing a button is not permission.
4. **Action:** press **Close Procurement File**.
5. **System result:** a frozen **Closure Pack** document is created and attached; the PO closes; **leftover reserved budget is released** back to the budget; the request moves from Delivery to Closed (the system nudges it there if needed); everything is recorded in the history.

> **Control note:** closure is financially consequential — releasing the leftover reservation returns money to the budget line for others to use. Close only when the file is genuinely finished. There is no reopen.
>
> **Confidentiality:** the Closure Pack is a frozen record used by auditors. Do not annotate, redact or "tidy" evidence before closure — the pack's value is that it shows exactly what happened.
6. **Next owner:** none — the file is closed. Auditors can review the pack at any time.
7. **Correction:** we could not confirm any reopen action on a closed file in the current system. Corrections after closure go through governed exception channels (Head of Procurement / Guardian oversight).
8. **Done when** the closure shows Closed and the Closure Pack document exists.

### F6. Handle delivery variances

| Variance | What to record | Then |
|---|---|---|
| Short delivery | Receive what arrived (outcome Partial); the open balance stays on the PO | Chase the balance via the Buyer; later drops are new receipts |
| Over-delivery | Receive only up to the open balance (the system blocks more) | Surplus goes back to the vendor commercially, via the Buyer |
| Damaged / non-conforming | Accept the good units, reject the bad **with reasons** and photos | Raise a non-conformance (F3) |
| Wrong item delivered | Do not accept it against the ordered line | Non-conformance and/or Buyer resolution; never "receive as if" |
| Late delivery | Receive factually when it arrives | Lateness is a performance fact — flag it to the Vendor Performance Owner |
| Service under-performed | Record the shortfall in the service entry lines | Non-conformance, with severity matching the contract impact |

1. **Golden rule:** the receipt records what *happened*, the non-conformance records what was *wrong*, and the Buyer handles what happens *commercially*. Keep the three separate and all three honest.
2. **Done when** the record matches physical reality and every problem has a non-conformance or a Buyer thread.

## G. Decision guide

**Goods receipt vs service entry:**

| Situation | Use | Notes |
|---|---|---|
| Physical items delivered | Goods receipt | Count, inspect, record per line |
| Work performed / period of service | Service entry | Certifying creates a service completion certificate |
| Mixed PO (items + services) | Record each against its own lines | The same receipt controls apply to both |
| Milestone-based delivery | One receipt per milestone; the plan tracks progress | Milestones mirror receipt statuses |

**Receipt outcome decision (per line):**

| Situation | Decision | Why |
|---|---|---|
| Quantity and quality conform | Accept the line | Feeds an Accepted or Partial outcome |
| Part conforms, part does not | Accept the good part, reject the rest **with a reason** | The system requires accepted + rejected = received |
| Nothing usable delivered | Reject all, with a reason; raise a non-conformance | Rejected receipt + correction loop |
| Conforms but with reservations (e.g. a document pending) | Record the lines honestly; keep evidence | A Conditional outcome flags follow-up before closure |
| More delivered than the ordered balance | Record only up to the open balance; return the surplus via the Buyer | The system blocks over-receipt |

**Certify or not:**

| Situation | Decision |
|---|---|
| You submitted this receipt | You cannot certify — hand it to another receiver or a Buyer (no-conflict rule) |
| Inspection flagged, no evidence attached | Do not certify; get the evidence first (the system will refuse anyway) |
| Capital line without an asset reference | Do not certify until the asset reference is recorded |
| Doubt about what was performed (services) | Walk the site or verify with the business owner before certifying |

**Non-conformance severity and escalation:**

| Situation | Decision |
|---|---|
| Minor cosmetic issue, vendor fixes fast | Minor severity, normal loop |
| Safety, contractual breach, repeated failure | Major or critical — closing it will create a serious-failure scorecard; expect performance consequences |
| Vendor unresponsive, or a dispute beyond delivery facts | **Escalate** (the Head of Procurement is alerted automatically on critical cases) |

**Closure Ready vs Blocked:** never argue with the checklist — each blocked item has a named owner (Section F4 step 5). If the *setup* seems wrong (for example the scorecard requirement), that is a governance question for the Head of Procurement or your administrator, not a bypass.

**Not my decision:** whether the PO is commercially complete (**Confirm Completion** — business owner or Business Approver); whether a vendor is restricted (Head of Procurement); invoice payment (Finance).

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** The Marketing BU (corporate context) bought 40 office chairs via an RFQ (request for quotation); a PO was issued to vendor "Example Furnishings Co."; delivery came in two drops. Fictional refs: request PR/26/90001, purchase order P09901, receipts GRN/2026/9001–9002.

**Starting state:** the request is at the Purchase Order stage; the PO is issued; the vendor acknowledged it through the portal.

**My actions (Goods Receiver, user "Receiver A"):**
1. First drop: 25 chairs arrive, 2 damaged. In **Goods Receipt** I create GRN/2026/9001: received 25, accepted 23, rejected 2 with reason "transit damage — cracked frames", photos attached. **Submit Receipt** → outcome Partial.
2. I raise non-conformance NCR/2026/9001 (severity minor) for the 2 chairs; the vendor agrees to replace them.
3. "Receiver B" (a different person) reviews and presses **Certify** — I cannot certify my own receipt. The certification is recorded and a progress notification goes out.
4. Second drop: 17 chairs (15 balance + 2 replacements). GRN/2026/9002: received 17, accepted 17. Receiver B submits this one, so **I** certify it.
5. On the non-conformance I click **Record Vendor Response**, then after the replacement **Accept** and **Close**, with the replacement delivery note as evidence.
6. The requester clicks **Confirm Completion** on the PO record (their action, not mine).

**Closeout Approver actions:** opens **Procurement Closure**, presses **Evaluate** — blocked once, because the closure scorecard was not yet approved. After the [Vendor Performance Owner](20_vendor_performance_owner.md) approves it, **Evaluate** again → Ready → **Close Procurement File**. The Closure Pack is created, the leftover budget reservation is released, and the request reaches Closed.

**BU/event context:** corporate; no event details or operational addendum involved. **Route & why:** RFQ — competitive, within the value range your site sets for RFQs.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Vendor | Delivery + delivery note | Receiver A | Receipt GRN/…9001 submitted (Partial) |
| Receiver A | Submitted receipt + non-conformance | Receiver B | Receipt certified; non-conformance Open |
| Vendor | Replacement chairs | Receiver A | Non-conformance closed with evidence |
| Requester | **Confirm Completion** | Closeout Approver | Closure can be evaluated |
| Vendor Performance Owner | Approved closure scorecard | Closeout Approver | Closure Ready |
| Closeout Approver | **Close Procurement File** | — | PO closed, request Closed, reservations released |

**Exception loop:** the damaged chairs (rejection + non-conformance + replacement receipt).
**Confidentiality & no-conflict:** receiver and certifier were different people on both receipts, in both directions; receiving staff saw no tender or budget internals.
**Final result:** file closed with a frozen Closure Pack.
**Common mistake + recovery:** recording all 40 chairs as accepted on drop one "to save time" — the system blocks over-receipt, and falsifying acceptance corrupts payment control. Correct recovery: record only what physically arrived; corrections are new receipts.

### Example 2 — Event framework call-off

**Scenario facts:** A SoundStorm-style event (event context). Site cleaning services are called off under an active framework agreement (MSA — a standing master contract) with vendor "CleanCo Example"; service milestones per event week; a PO from the call-off. Fictional refs: call-off CALL/2026/9007, purchase order P09902, service receipts recorded in **Service Completion**.

**Starting state:** the request carries the event details; the framework call-off is confirmed; the PO is issued; the Buyer activated a delivery plan with weekly milestones. The call-off skipped competition only — receiving and closure controls are untouched.

**My actions (Goods Receiver — event operations):**
1. Week 1 milestone performed. In Service Completion I record the service receipt: performed days, areas covered, HSE checklist attached (the line is flagged for inspection, so evidence is required).
2. **Submit Receipt**; a colleague certifies → a **service completion certificate** is created automatically and the milestone is marked.
3. Week 2: the vendor under-crews two nights. I record the shortfall (accepted the reduced service, rejected the shortfall with a reason) and raise NCR/2026/9010 (major — a contractual service level). The vendor responds and corrects the crewing; **Ready for Reinspection** → **Accept** → **Close**, with the corrected roster as evidence. Closing this **major** non-conformance automatically creates a serious-failure scorecard for the Vendor Performance Owner.
4. The remaining weeks are certified normally; the delivery plan completes when all milestones are accepted.

**Closeout Approver actions:** after the business owner's **Confirm Completion**, **Evaluate** → blocked on the invoice rule (one weekly invoice unposted; the standard rule requires fully invoiced or nothing invoiced — your site can configure this). Finance posts it; **Evaluate** → Ready → **Close Procurement File**. The leftover reservation (unused contingency days) is released back to the event budget.

**BU/event context:** event — receipts and closure behave the same as corporate, but the money released at closure returns to event budget lines. **Route & why:** framework call-off (valid framework coverage; competition skipped only).

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Activated delivery plan | Receiver | Milestones visible |
| Receiver + colleague | Weekly certified service receipts | Finance / Vendor Performance Owner | Milestones accepted; certificates issued |
| Receiver | Major non-conformance closed with evidence | Vendor Performance Owner | Serious-failure scorecard created |
| Business owner | **Confirm Completion** | Closeout Approver | Closure can be evaluated |
| Finance | Invoice posted | Closeout Approver | Closure Ready |
| Closeout Approver | **Close Procurement File** | — | File closed; event budget released |

**Exception loop:** the under-crewed week (variance receipt + major non-conformance).
**Confidentiality & no-conflict:** internal event rate cards and estimates were never part of receiving; receiver and certifier stayed different people every week.
**Final result:** framework call-off closed with certificates and a performance record.
**Common mistake + recovery:** certifying a service week from a verbal "all fine" — recovery: uncertified stays uncertified until evidence exists; walk the site, then certify.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** A high-value staging package started as an RFQ, was escalated to a formal tender (sealed envelopes, committees, an award approval chain), and ended in a multi-line PO to vendor "StageWorks Example" plus a second PO to a specialist rigging vendor — two execution packages under one request. Fictional refs: request PR/26/90055, tender TND/2026/9021, purchase orders P09905/P09906.

**Starting state:** both POs issued; two PO records, two delivery plans, and — important — **two closures** (closure is one per PO).

**My actions (Goods Receiver):**
1. Staging structures arrive in five drops over three weeks. I record a receipt per drop, always certified by a second person. The capital truss items need an **asset reference** on the line before certification.
2. Drop 3 fails inspection (bent load-bearing members). Received quantities recorded, failing units rejected with a reason; NCR/2026/9031 raised as **critical** — the Head of Procurement is alerted automatically.
3. The vendor disputes; **Record Vendor Response**, then **Escalate** — commercial resolution runs above my level (Buyer / Head of Procurement). After the agreed replacement and reinspection: **Ready for Reinspection** → **Accept** → **Close**, with the inspection report attached. Closing the critical non-conformance creates a serious-failure scorecard.
4. The rigging vendor's PO: clean receipts, certified normally.

**Closeout Approver actions:** the rigging closure evaluates Ready early and is closed first. The staging closure stays Blocked for weeks: first the open non-conformance, then an open **PO change** (a material amendment triggered re-approval upstream), then the closure scorecard. Each block names its owner; I chase none of them past the system. When all pass: **Close Procurement File** → Closure Pack frozen, reservations released, and the request reaches Closed once both packages are done.

**BU/event context:** corporate high-value; committees and sealed envelopes governed the award upstream — none of that content is visible to receiving. **Route & why:** tender — value and an approved escalation decided upstream, within your site's configured rules.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Vendor | Five delivery drops | Receiver | Receipt chain (Partial → …) |
| Receiver | Critical non-conformance | Head of Procurement (auto-alerted) / Vendor | Escalated, later Closed |
| Receiver + certifier | Certified capital receipts with asset references | Finance | Payment basis established |
| Buyer | PO change executed/closed | Closeout Approver | Block lifted |
| Vendor Performance Owner | Approved scorecard | Closeout Approver | Closure Ready |
| Closeout Approver | **Close Procurement File** ×2 | — | Both files closed; request Closed |

**Exception loop:** the critical non-conformance escalation, plus a closure blocked on an open PO change.
**Confidentiality & no-conflict:** sealed tender and commercial data never reached the receiving team; receiver and certifier stayed different on every one of seven receipts; closure needed the Closeout Approver's authority even though Buyers could *see* the button.
**Final result:** both packages closed with full evidence chains.
**Common mistake + recovery:** trying to unblock closure by closing the open non-conformance without evidence — the system refuses to close one without an evidence document; the recovery is to finish the vendor correction loop genuinely.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| Error on **Certify**: not allowed | You submitted this receipt (no-conflict rule), or you lack certification authority | Have a different Goods Receiver or a Buyer certify | Receiver/Buyer | Do not swap logins or ask an administrator to certify |
| Cannot submit receipt quantities | accepted + rejected ≠ received, a rejection reason is missing, or the quantity exceeds the open balance | Correct the line entries to the physical truth | Goods Receiver | Never inflate the ordered data or edit the PO |
| Need to fix a submitted receipt | Submitted receipts can never be changed | Record a correcting **new** receipt | Goods Receiver | No direct status or quantity edits |
| **Certify** blocked on a capital line | Missing asset reference | Record the asset reference, then certify | Receiver + Finance/asset owner | — |
| Non-conformance won't close | Evidence document missing | Attach the evidence, then **Close** | Goods Receiver | Never close it "administratively" |
| Closure stuck in Blocked | Open non-conformance / unapproved closure scorecard / invoice rule / open tasks / open PO change / contract obligations | Read the checklist row; route it to its owner (Vendor Performance Owner, Finance, Buyer, Legal) | Closeout Approver (coordinator) | Never edit the closure status; never turn off the scorecard requirement just to pass |
| **Close Procurement File** visible but refused | The button is shown to Buyers and the Head of Procurement too, but the system only lets the configured closer through | The Closeout Approver performs the closure | Closeout Approver | Seeing a button is not permission |
| Invoice ↔ receipt mismatch questions | There is no automated three-way match; receipt lines point at PO lines by a written reference | Reconcile manually with Finance against certified receipts | Finance + Receiver | Don't certify to "make the invoice pass" |
| The request still shows Purchase Order though goods are arriving | Moving the request from Purchase Order to Delivery is a manual step | Ask the Buyer or owner to advance the stage; your receipts are unaffected | Buyer | Don't change request stages directly |
| Delivery plan milestone not updating | Certification not done, or the receipt is not linked to the milestone | Certify the receipt; check the milestone link on the plan | Goods Receiver / Buyer | Don't edit milestone statuses by hand |
| Vendor delivers to the wrong location / too early | Logistics mismatch | Record only what you can verify at your location; coordinate redirection via the Buyer | Buyer | Never receive "on trust" for another site |
| **Confirm Completion** expected from you | It belongs to the requester (business owner) or a Business Approver, not to receiving | Prompt the business owner | Requester / Business Approver | Don't self-confirm business completion |

## J. Checklists and quick reference

**Start of task (receiving):**
- [ ] I know the PO, its open balance per line, and the delivery plan milestones
- [ ] Inspection flags and capital lines identified before the truck arrives
- [ ] Vendor delivery documents in hand

**Before Submit Receipt:**
- [ ] Quantities are what I physically verified
- [ ] accepted + rejected = received on every line; reasons on all rejections
- [ ] Evidence attached (photos, delivery note, HSE/inspection where flagged)

**Before Certify:**
- [ ] I did **not** submit this receipt (no-conflict rule)
- [ ] Inspection evidence present where required; asset references on capital lines
- [ ] Service receipts describe what was actually performed

**Handoff checklist:**
- [ ] A non-conformance raised for every failure, severity honest
- [ ] Serious cases: Vendor Performance Owner aware (a scorecard is created automatically on close)
- [ ] Business owner reminded to **Confirm Completion** when deliveries finish

**Closeout Approver — before Close Procurement File:**
- [ ] Checklist Ready (deliveries, non-conformances, scorecard, invoices, contract obligations, tasks, PO changes)
- [ ] I hold the closure authority; I am not bypassing any blocked row
- [ ] I understand leftover reserved budget will be released on close

**Confidentiality / no-conflict:**
- [ ] Receiver and certifier are different people on every receipt
- [ ] No tender, evaluation or budget internals disclosed through delivery discussions
- [ ] All vendor disputes handled via the non-conformance or Buyer channel, never side agreements

**Receipt data rules at a glance:**
- accepted + rejected = received, per line — always.
- received never exceeds ordered minus previously accepted — over-receipt is blocked.
- Every rejection carries a reason; every inspection-flagged line carries evidence.
- Capital lines need an asset reference before certification.
- Submitted receipts can never be changed; corrections are new receipts.
- Certifier and submitter must be different people.

**Status glossary (role-relevant):**
- Receipt: Pending → Partial / Accepted / Rejected / Conditional
- Non-conformance: Open → Vendor Responded → Correction In Progress → Ready for Reinspection → Accepted / Rejected / Escalated → Closed
- Delivery plan: Draft → Active → Completed
- Closure: Draft → Blocked / Ready → Closed
- Purchase order: Draft, Ready, Created, Issued, Acknowledged, Closed, Cancelled
- Request (end of life): Purchase Order → Delivery → Closed

**Closeout Approver quick card:**
- One closure per PO; it moves Draft → Blocked / Ready → Closed.
- **Evaluate** re-runs the checklist any time; it never closes anything.
- **Close Procurement File** = frozen Closure Pack + PO closed + leftover reservations released + request to Closed.
- Your authority comes from your site's closure setting — the standard setup names your role. Others may see the button; only you (or an administrator) get through.
- If a checklist item looks wrongly set up (the scorecard requirement, the invoice rule), raise it with governance — never close around it.

**Escalation contacts (by role):** delivery variance or commercial dispute → Procurement Buyer; critical non-conformance or vendor escalation → Head of Procurement (alerted automatically); performance consequences → Vendor Performance Owner; invoice or payment blocks → FP&A / Finance; suspected control bypass → Guardian.

**Links:** [PO Issuer](18_po_issuer.md) · [Vendor Performance Owner](20_vendor_performance_owner.md) · [Procurement Buyer](04_procurement_buyer.md) · [Business Approver & Department Head](02_business_approver_department_head.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
