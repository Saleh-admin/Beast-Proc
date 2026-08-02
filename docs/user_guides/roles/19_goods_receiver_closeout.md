# BEAST PROC Role Guide — Goods Receiver & Closeout

## A. Guide identity

- **Role name:** Goods Receiver & Closeout — one guide covering **two system groups**:
  - `beast_proc_core.group_role_goods_receiver` — display name **Goods Receiver / Service Entry Owner**. Records and certifies what was actually delivered (goods receipts and service entries) and raises non-conformances. **[Current]**
  - `beast_proc_core.group_role_closeout_approver` — display name **Closeout Approver**. The **sole role that closes a procurement file** (final closure of the delivery-and-payment cycle). **[Current]**
- **Why two groups, one guide:** receiving and closeout are the same end-of-lifecycle workstream — receipts feed the closure checklist — but the authority is deliberately split. Many people receive; only a Closeout Approver closes. In smaller teams one person may hold both groups, but the *closure decision* always requires the Closeout Approver group (or a configured replacement — see Section C). If you only receive goods, read Sections A–I and skip the closure steps; if you only approve closures, focus on stages `delivered → closed` and Section F steps 4–5.

  | | Goods Receiver / Service Entry Owner | Closeout Approver |
  |---|---|---|
  | Records receipts / service entries | Yes (create + write) | No |
  | Certifies receipts | Yes — never one they submitted | No (Buyers may also certify) |
  | Raises / progresses NCRs | Yes | No |
  | Evaluates the closure checklist | Can view | Yes |
  | **Close Procurement File** | Never | **Sole authority** (configured key `closure.approve`) |
  | Shared menu | **Delivery & Closure** (both groups see it) | |
- **Audience:** warehouse/site staff, event operations staff who confirm services were performed, project owners certifying delivery, and the procurement/finance staff entrusted with final file closure.
- **Current-state as of 2026-08-02.** Behavior is described as implemented on the `additional-changes` branch. Planned or configurable behavior is tagged.
- **Related roles:** [Procurement Buyer](04_procurement_buyer.md) (can also certify receipts and sees delivery menus), [PO Issuer](18_po_issuer.md) (upstream), [Vendor Performance Owner](20_vendor_performance_owner.md) (closure scorecard, non-conformance outcomes), [Business Approver](02_business_approver_department_head.md) and the Requester (PO completion confirmation).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It carries every business need through **one controlled record** — a Purchase Request (PR) — from the moment someone asks for something until the file is finally closed. Nothing important happens by e-mail or memory: routing, approvals, funding, competition, contracts, orders, deliveries and closure are all steps on the same record, each with an owner, an audit trail, and rules the system enforces on the server (not just in the screens you happen to see).

The journey is configuration-driven. A **workflow engine** moves the PR through stages; an **approval matrix** decides who must approve at each approval stage and value band; **Delegation of Authority (DoA)** is resolved at approval time, not hard-coded to names; **segregation of duties (SoD)** rules stop the same person from playing two conflicting parts (for this guide, the person who *records* a receipt cannot be the person who *certifies* it); tasks and notifications tell each owner when work has arrived; and documents and an append-only audit trail preserve the evidence.

Along the way the one need takes different shapes: the PR (the requester's record) spawns a **sourcing case** (how procurement will buy), possibly a **tender** (the competition), an **evaluation** and **award** (who wins), a **contract** (if required), a **purchase order (PO)** (the commitment to the vendor), then **receipts** (what actually arrived or was performed) and finally a **procurement closure** (the audited end of the file). A PR belongs either to the corporate world of a Business Unit (BU) or to an **event** (a festival such as SoundStorm); event PRs carry event financial dimensions and event-specific controls.

The canonical corporate lifecycle is:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

(with `returned`, `rejected` and `cancelled` loops; direct and framework routes pass through the middle stages without tender activity, and event PRs may run a shorter configured workflow **[Configuration-dependent]**).

**Your part of the map is the end of it.** Everything before `po_issued` was about promising money to a vendor; your work is about *proving what MDLBEAST actually got*. Receipts you record are the factual basis for vendor payment, for non-conformance action against the vendor, and for releasing any leftover budget when the file closes. Acting in-system matters here more than anywhere: a delivery confirmed in a corridor conversation cannot be certified, cannot block payment when it should, and cannot close a file.

## C. Role definition

**Mission.**
- *Goods Receiver:* record truthfully what was delivered or performed against each PO, certify receipts under dual control, and raise a non-conformance report (NCR) whenever delivery does not conform.
- *Closeout Approver:* verify the closure checklist is genuinely satisfied and perform the single, audited act of closing the procurement file.

**Authority / decision rights.**
- Record receipts and per-line accepted/rejected quantities; the receipt outcome (`accepted`, `partial`, `rejected`, `conditional`) is computed from your line entries. **[Current]**
- Certify a receipt — but **never one you submitted yourself** (server-enforced SoD, code `SOD-REC`, via `assert_different_user`). A Buyer may also certify. **[Current]**
- Raise, progress and close NCRs (closing needs evidence attached). **[Current]**
- Closeout Approver only: execute **Close Procurement File** on a ready closure. Server-side this action resolves the configured authority key `closure.approve`, whose shipped default is the Closeout Approver group; system administrators always pass. **[Current]** / **[Configuration-dependent]** (a site can re-point the authority key).

**Required inputs:** the issued PO (and its delivery plan/milestones where used), the physical delivery or performed service, inspection evidence where inspection is flagged, vendor delivery documents, and — for closure — the state of NCRs, the closure scorecard, invoices and open tasks.

**Outputs / evidence:** receipt records (sequence `GRN/…`), service completion certificates (generated on certifying service receipts), asset references on CAPEX lines, NCR records (sequence `NCR/…`) with evidence, and the frozen **Closure Pack** document generated at closure. Every action writes audit events (e.g. `REC-CERTIFIED`). **[Current]**

**Visibility.** Menu **Delivery & Closure** and its children are visible to Goods Receiver, Closeout Approver, Buyer, Head of Procurement, Guardian and admin. Server access: Goods Receivers can create/write receipts and receipt lines and create NCRs, and update delivery plans/milestones; Closeout Approvers hold write access on the procurement closure record. **[Current]**

**Restricted info:** you have no role-specific access to sealed tender content, evaluation scores, budget workspaces or configuration registries; menu visibility elsewhere is not authorization — server rules govern. **[Current]**

**Never do:**
- Never certify your own receipt, or ask someone to "just click certify" without checking — the block is deliberate.
- Never record quantities you did not verify; corrections are made by a **new** receipt, not by editing (receipts are append-only once submitted). **[Current]**
- Never close an NCR without the evidence document — the system refuses. **[Current]**
- Never bypass a blocked closure by editing states or via admin access; fix the blocking item.
- Never accept over-delivery into the record: a line's received quantity cannot exceed ordered minus previously accepted. **[Current]**

**SoD boundaries:** receiver ≠ certifier (`SOD-REC`); closure is reserved to the Closeout Approver authority; the *business* confirmation that a PO is complete belongs to the requester (business owner) or a Business Approver — not to you (button **Confirm Completion** on the PO control). **[Current]**

**Handoffs.** Upstream: [PO Issuer](18_po_issuer.md) issues the PO; the vendor delivers and acknowledges via the portal. Downstream: [Vendor Performance Owner](20_vendor_performance_owner.md) (closure scorecard, serious-NCR scorecards), Finance (certified receipts underpin invoicing; closure releases remaining budget reservations), and the PR itself (closure advances the PR from `delivered` to `closed`).

**Delegation/backup:** there is no receiver- or closeout-specific delegation record. Backup is arranged by granting the group through governed role assignments (`beast.role.assignment`, effective-dated and audited). **[Current]** Standing DoA delegates apply to approval-matrix approvals, not to these role-gated buttons.

## D. My work and navigation

How work reaches you:

1. **My Role Workspace** (top-level menu) — stage tasks and role tasks appear here with **Claim** / **Complete** buttons; a fallback Odoo activity (to-do) is also created. **[Current]**
2. **My Notifications** — in-app notification feed (e.g. NTF-113 "Receipt certified — delivery progress" informs progress; critical NCRs raise NTF-133 to the Head of Procurement). **[Current]**
3. Menu **Delivery & Closure**:
   - **Delivery Tracking (ZDEL01)** — delivery plans and milestones.
   - **Goods Receipt (ZGRN01)** — receipt records; create new receipts here.
   - **Service Completion (ZSCC01)** — service-entry receipts and completion certificates.
   - **Non-Conformance** — NCR register.
   - **Procurement Closure** — closure records (Closeout Approver's queue).
4. From the PO: **Purchase Orders (BEAST) → PO Readiness & Issuance (ZPO01)** shows the PO control an issued order belongs to (visible to PO roles/buyers; receivers normally start from Delivery & Closure). **[Current]**

**Finding a record:** receipts are numbered `GRN/…`, NCRs `NCR/…`; filter lists by PO, vendor or state. Closures are one-per-PO-control — search by the PO reference.

**What lands in my queue, and when:**

| Arrives | Because | Where I see it |
|---|---|---|
| Stage task "delivered" | The PR entered the `delivered` stage (owner group: Goods Receiver) **[Current]** | My Role Workspace |
| Pending receipt to certify | A colleague submitted a receipt | Goods Receipt / Service Completion lists (filter uncertified) |
| NCR movement | Vendor responded / reinspection due | Non-Conformance list |
| Closure to evaluate | Deliveries complete, completion confirmed | Procurement Closure (Closeout Approver) |
| Progress notifications | e.g. NTF-113 "Receipt certified — delivery progress" | My Notifications |

**Not yet live:** there is no dedicated "receiving workspace" in the Command Center; the **Procurement Cases** and **Suppliers & Contracts** tiles open existing list views, and the full five-workspace redesign is a design target only. **[Planned]**

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| `po_issued` | PO issued to vendor; delivery plan may be activated (by Buyer) | Observe: know what is coming, when, and against which milestones | PO lines, delivery dates, inspection flags | — | Vendor (deliver), me (receive) | PO exceptions (vendor clarify/reject) go to the Buyer | Vendor-exception follow-up opens a 16-hour Buyer task **[Current]** |
| `delivered` (stage owner: Goods Receiver) | Goods arrive / services performed | Record receipt (**Submit Receipt**); hand to a *different* user to **Certify**; raise NCR on any non-conformance | Per line: accepted + rejected = received; rejection reasons; qty ≤ ordered − previously accepted; inspection evidence if flagged; asset ref on CAPEX lines | Receipt `GRN/…`; `REC-CERTIFIED` audit; service completion certificate; NCR if needed | Vendor Performance Owner (scorecards), Finance (invoicing), Closeout Approver | Rejected lines → NCR loop with vendor; corrections = new receipt | No seeded SLA on this stage **[Configuration-dependent]** |
| NCR loop (within `delivered`) | Delivery variance / defect / failed service | Progress NCR: **Record Vendor Response** → **Start Correction** → **Ready for Reinspection** → **Accept**/**Reject**/**Escalate** → **Close** | Evidence document before close; severity set honestly | NCR record; serious-NCR scorecard auto-spawned on closing major/critical NCRs | Vendor Performance Owner / Head of Procurement (escalations) | **Escalate** for unresolved issues (critical NCR notifies Head of Procurement, NTF-133) | Escalation is manual via **Escalate** **[Current]** |
| PO completion confirmation | All deliveries done | *Not mine*: the requester (business owner) or a Business Approver clicks **Confirm Completion** on the PO control | — | Completion confirmation on PO control | Closeout Approver | — | — |
| `delivered → closed` (Closeout Approver) | Closure record ready | **Evaluate** the checklist; when `ready`, **Close Procurement File** | Deliveries complete; no open NCR; approved closure scorecard; invoice rule satisfied; contract obligations done; no open tasks; no open PO changes | Frozen Closure Pack document; PO control closed; remaining budget reservations released; PR advances to `closed` | File closed (Auditor may review) | Closure stays `blocked` until every checklist item passes | No seeded SLA **[Configuration-dependent]** |

**Not applicable to this role:** all stages from `draft` through `contracted` — you neither act nor approve there. You may be consulted informally on delivery dates during sourcing, but the system gives you no action.

## F. Step-by-step operating guide

### F0. Before anything arrives — read the delivery plan

1. **Trigger:** a PO relevant to your site/scope is issued (you may receive a notification or hear from the Buyer).
2. **Where:** **Delivery & Closure → Delivery Tracking (ZDEL01)**. A delivery plan (one per PO control, activated by the Buyer with **Activate Plan**) lists milestones; milestone states mirror receipt states. **[Current]**
3. **Review:** what is due, when, at which location; which lines are flagged for inspection; which lines are CAPEX (they will need asset references at certification).
4. **If no plan exists:** receipts can still be recorded directly against the PO; plans are a Buyer tool, not a precondition. **[Current]**
5. **Done when** you know, per expected delivery, what "conforming" will look like.

> **Control note:** decide *before* the truck arrives who will submit and who will certify. The system will refuse a certify by the submitter (`SOD-REC`), and discovering that at 18:00 with a vendor waiting is avoidable.

### F1. Record a receipt (goods or service)

1. **Trigger:** goods arrive at site/warehouse, or a service milestone is performed. A delivery plan milestone (if the Buyer activated a plan) tells you what is expected.
2. **Where:** **Delivery & Closure → Goods Receipt (ZGRN01)** (or **Service Completion (ZSCC01)** for services); create a receipt against the PO, or open the pending receipt if one exists.
3. **Review:** PO lines and quantities ordered; what was previously accepted; the vendor's delivery note; whether any line is flagged for inspection; whether lines are CAPEX.
4. **Control checks the system enforces:**
   - A receipt is submitted only from `pending`; once submitted it is append-only — corrections mean a **new** receipt. **[Current]**
   - Per line, accepted + rejected must equal received; every rejected quantity needs a reason. **[Current]**
   - Received quantity cannot exceed ordered minus previously accepted (over-receipt blocked). **[Current]**
5. **Action:** enter per-line received/accepted/rejected quantities and reasons, attach delivery documents, then press **Submit Receipt**.
6. **System result:** the receipt outcome is computed — `accepted`, `partial`, `rejected` or `conditional` — and the receipt awaits certification; the action is audited.

> **Control note:** the receipt is the payment-side truth. Rejected quantities recorded here are what later justify withholding payment and pursuing the vendor; quantities you wave through cannot be un-accepted later except by the NCR route.
7. **Next owner:** a *different* user certifies (F2). If anything was rejected, raise an NCR (F3).
8. **Correction/refusal:** wrong figures after submission → record a correcting receipt; do not attempt to edit. If the vendor disputes quantities, keep the record factual and handle the dispute through the NCR/Buyer channel.
9. **Done when** the receipt is submitted with a computed outcome and all rejections carry reasons.

### F2. Certify a receipt (dual control)

1. **Trigger:** a submitted receipt awaits certification.
2. **Where:** the receipt form (ZGRN01/ZSCC01).
3. **Review:** line quantities vs physical reality; inspection evidence where the line is flagged (mandatory); CAPEX lines carry an asset reference (mandatory); service receipts describe what was actually performed.
4. **Control checks:** the certifier must hold the configured `receipt.certify` authority (shipped default: Goods Receiver or Buyer) **and must not be the user who submitted the receipt** — the server raises the SoD error if you try to certify your own receipt. **[Current]**
5. **Action:** press **Certify**.

> **SoD:** receiver ≠ certifier is a hard, server-side dual control (`assert_different_user`, code `SOD-REC`). It protects *you*: a certified receipt carries two independent names, so neither person alone answers for a payment dispute.
6. **System result:** `REC-CERTIFIED` audit event; for service receipts a service completion certificate is generated; the result is applied to the delivery-plan milestone; notification NTF-113 informs progress. **[Current]**
7. **Next owner:** Finance (invoice matching against certified receipts is procedural — there is **no automated 3-way-match engine**; receipt lines reference PO lines by a text reference **[Current]**), Vendor Performance Owner, and eventually the Closeout Approver.
8. **Refusal/escalation:** if you are not satisfied, do not certify — send it back to the receiver informally and, for real defects, ensure an NCR exists. There is no in-form "refuse certification" button; the receipt simply stays uncertified. **[Not evidenced]** (no dedicated refusal action found).
9. **Done when** the receipt is certified by a user other than the submitter, with evidence and asset references complete.

### F3. Raise and run a non-conformance (NCR)

1. **Trigger:** rejected quantities, defects, late/short delivery, or failed service quality.
2. **Where:** **Delivery & Closure → Non-Conformance**; create the NCR (sequence `NCR/…`) referencing the receipt/PO; set severity honestly (major/critical severities have downstream consequences).
3. **Lifecycle and buttons** (states `open → vendor_responded → correction_in_progress → ready_reinspection → accepted / rejected / escalated → closed`):
   - **Record Vendor Response** when the vendor answers.
   - **Start Correction** when remediation begins.
   - **Ready for Reinspection** when the vendor claims it is fixed.
   - **Accept** or **Reject** after reinspection; **Escalate** if it cannot be resolved at your level.
   - **Close** — only with an evidence document attached (the system refuses otherwise). **[Current]**
4. **Control notes:** closing a **major or critical** NCR automatically spawns a *serious-NCR* vendor scorecard for the [Vendor Performance Owner](20_vendor_performance_owner.md); a critical NCR raises exception notification NTF-133 to the Head of Procurement. **[Current]**

> **Control note:** severity is a control input, not a mood. Understating severity to "keep the vendor relationship smooth" suppresses the serious-NCR scorecard and the HoP alert — both exist precisely so that patterns of failure become visible. Set it to the facts.
5. **System result & audit:** every transition is tracked on the record; open NCRs block closure of the procurement file.
6. **Next owner:** vendor (respond/correct), Vendor Performance Owner (performance consequences), Head of Procurement (escalations).
7. **Done when** the NCR is closed with evidence, or formally escalated.

### F4. Prepare closure (Closeout Approver, with the team)

1. **Trigger:** deliveries complete and the business owner has confirmed PO completion (**Confirm Completion** on the PO control, by the requester or a Business Approver — not by you). **[Current]**
2. **Where:** **Delivery & Closure → Procurement Closure**; one closure record exists per PO control.
3. **Action:** press **Evaluate** to run the checklist. The closure lands in `ready` or `blocked`.
4. **The checklist (server-enforced):** **[Current]**
   - all deliveries complete;
   - no open NCR;
   - an **approved** closure (`po_closure`) scorecard — required while the switch `beast_delivery.require_closure_scorecard` is on (default on) **[Configuration-dependent]**;
   - invoice rule satisfied — default `fully_invoiced_or_none` (either fully invoiced or nothing invoiced; sites may configure `any` or `paid_only`) **[Configuration-dependent]**;
   - contract obligations done; no open tasks; no open PO changes.
5. **If blocked:** the row names the failing item. Route it to its owner (NCR → receiver/vendor loop; scorecard → Vendor Performance Owner; invoices → Finance; PO change → Buyer). Never force past a block.
6. **Done when** the closure shows `ready`.

### F5. Close the procurement file (Closeout Approver only)

1. **Trigger:** closure record in `ready`.
2. **Where:** the closure form.
3. **Control checks:** the server resolves authority key `closure.approve` — shipped default the Closeout Approver group; admins pass. Note the form button **Close Procurement File** is *displayed* to Buyer/Head of Procurement/admin as well, but a user without the resolved authority is refused server-side (menu/button visibility is not authorization). **[Current]**
4. **Action:** press **Close Procurement File**.
5. **System result:** a frozen **Closure Pack** document is generated and attached; the PO control closes; **remaining budget reservations are released** back to the budget; the PR is advanced `delivered → closed` (defensively, if not already there); everything is audited. **[Current]**

> **Control note:** closure is financially consequential — releasing the remaining reservation returns money to the budget line for others to use. Close only when the file is genuinely finished; there is no evidenced reopen.
>
> **Confidentiality:** the Closure Pack is a frozen record used by auditors. Do not annotate, redact or "tidy" evidence before closure — the pack's value is that it is exactly what happened.
6. **Next owner:** none — the file is closed. Auditors can review the pack at any time.
7. **Correction:** there is no reopen action on a closed procurement file in evidence; corrections after closure follow governed exception channels (Head of Procurement / Guardian oversight). **[Not evidenced]**
8. **Done when** the closure state is `closed` and the Closure Pack document exists.

### F6. Handle delivery variances

| Variance | What to record | Then |
|---|---|---|
| Short delivery | Receive what arrived (outcome `partial`); the open balance stays on the PO | Chase the balance via the Buyer; later drops are new receipts |
| Over-delivery | Receive only up to ordered − previously accepted (the system blocks more) | Surplus back to the vendor commercially via the Buyer |
| Damaged / non-conforming | Accept the good units, reject the bad **with reasons** and photos | Raise an NCR (F3) |
| Wrong item delivered | Do not accept it against the ordered line | NCR and/or Buyer resolution; never "receive as if" |
| Late delivery | Receive factually when it arrives | Lateness is a performance fact — flag it to the Vendor Performance Owner |
| Service under-performed | Record the shortfall in the service entry lines | NCR with severity per contract impact |

1. **Golden rule:** the receipt records what *happened*, the NCR records what was *wrong*, the Buyer handles what happens *commercially*. Keep the three separate and all three honest.
2. **Done when** the record matches physical reality and every wrongness has an NCR or a Buyer thread.

## G. Decision guide

**Goods receipt vs service entry:**

| Situation | Use | Notes |
|---|---|---|
| Physical items delivered | Goods receipt (ZGRN01, type goods) | Count, inspect, record per line |
| Work performed / period of service | Service entry (ZSCC01, type service) | Certification generates a service completion certificate **[Current]** |
| Mixed PO (items + services) | Record each against its own lines | Same receipt controls apply to both types |
| Milestone-based delivery | Receipt per milestone; the plan tracks progress | Milestones mirror receipt states |

**Receipt outcome decision (per line):**

| Situation | Decision | Why |
|---|---|---|
| Quantity and quality conform | Accept the line | Outcome contributes to `accepted`/`partial` |
| Part conforms, part does not | Accept the good part, reject the rest **with reason** | System requires accepted + rejected = received |
| Nothing usable delivered | Reject all, with reason; raise NCR | Rejected receipt + NCR loop |
| Conforms but with reservations (e.g. pending document) | Conditional outcome via honest line entries; keep evidence | `conditional` flags follow-up before closure |
| More delivered than ordered balance | Record only up to the open balance; return the surplus commercially via the Buyer | Over-receipt is blocked server-side |

**Certify or not:**

| Situation | Decision |
|---|---|
| You submitted this receipt | You cannot certify — hand to another receiver or a Buyer (SoD `SOD-REC`) |
| Inspection flagged, no evidence attached | Do not certify; obtain evidence first (system will refuse anyway) |
| CAPEX line without asset reference | Do not certify until the asset ref is recorded |
| Doubt about what was performed (services) | Walk the site / verify with the business owner before certifying |

**NCR severity and escalation:**

| Situation | Decision |
|---|---|
| Minor cosmetic/short-shelf issue, vendor fixes fast | Minor NCR, normal loop |
| Safety, contractual breach, repeated failure | Major/critical — closing it will spawn a serious-NCR scorecard; expect performance consequences |
| Vendor unresponsive or dispute beyond delivery facts | **Escalate** (Head of Procurement is notified on critical NCRs) |

**Closure ready vs blocked:** never argue with the checklist — each blocked item has a named owner (Section F4 step 5). If the *configuration* seems wrong (e.g. scorecard switch), that is a governance question for the Head of Procurement / administrator, not a bypass.

**Not my decision:** whether the PO is commercially complete (**Confirm Completion** — business owner / Business Approver); whether a vendor is restricted (Head of Procurement); invoice payment (Finance).

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** The Marketing BU (corporate context) bought 40 office chairs via an RFQ; PO issued to vendor "Example Furnishings Co."; delivery in two drops. Fictional refs: PR/26/90001, PO control with purchase order P09901, receipts GRN/2026/9001–9002.

**Starting state:** PR at `po_issued`; PO control `issued`; vendor acknowledged the PO via the portal.

**My actions (Goods Receiver, user "Receiver A"):**
1. First drop: 25 chairs arrive, 2 damaged. In **Goods Receipt (ZGRN01)** I create GRN/2026/9001: received 25, accepted 23, rejected 2 with reason "transit damage — cracked frames", photos attached. **Submit Receipt** → outcome `partial`.
2. I raise NCR/2026/9001 (severity minor) for the 2 chairs; the vendor agrees to replace.
3. "Receiver B" (a different user) reviews and presses **Certify** — I cannot certify my own receipt (SoD). `REC-CERTIFIED` fires; NTF-113 informs progress.
4. Second drop: 17 chairs (15 balance + 2 replacements). GRN/2026/9002: received 17, accepted 17. Receiver B submits this one, so **I** certify it.
5. On the NCR I click **Record Vendor Response**, then after the replacement **Accept** and **Close** with the replacement delivery note as evidence.
6. The requester clicks **Confirm Completion** on the PO control (their action, not mine).

**Closeout Approver actions:** opens **Procurement Closure**, presses **Evaluate** — blocked once (closure scorecard not yet approved). After the [Vendor Performance Owner](20_vendor_performance_owner.md) approves the `po_closure` scorecard, **Evaluate** again → `ready` → **Close Procurement File**. Closure Pack generated; leftover budget reservation released; PR reaches `closed`.

**BU/event context:** corporate; no event dimensions or operational addendum involved. **Route & why:** RFQ (competitive, within the configured RFQ value band **[Configuration-dependent]**).

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Vendor | Delivery + delivery note | Receiver A | Receipt GRN/…9001 submitted (`partial`) |
| Receiver A | Submitted receipt + NCR | Receiver B | Receipt certified; NCR `open` |
| Vendor | Replacement chairs | Receiver A | NCR closed with evidence |
| Requester | **Confirm Completion** | Closeout Approver | Closure evaluable |
| Vendor Performance Owner | Approved closure scorecard | Closeout Approver | Closure `ready` |
| Closeout Approver | **Close Procurement File** | — | PO closed, PR `closed`, reservations released |

**Exception loop:** the damaged chairs (rejection + NCR + replacement receipt).
**Confidentiality & SoD:** receiver ≠ certifier enforced both directions across the two receipts; receiving staff saw no tender or budget internals.
**Final result:** file closed with a frozen Closure Pack.
**Common mistake + recovery:** recording all 40 chairs as accepted on drop one "to save time" — over-receipt is blocked, and falsifying acceptance corrupts payment control. Correct recovery: record only what physically arrived; corrections are new receipts.

### Example 2 — Event framework call-off

**Scenario facts:** SoundStorm-style event (event context). Site cleaning services are called off under an active framework (MSA) with vendor "CleanCo Example"; service milestones per event week; PO from the call-off. Fictional refs: call-off CALL/2026/9007, PO control P09902, service receipts via **Service Completion (ZSCC01)**.

**Starting state:** PR carries the Event dimension; framework call-off confirmed; PO issued; delivery plan activated by the Buyer with weekly milestones. The call-off skipped competition only — receiving and closure controls are untouched. **[Current]**

**My actions (Goods Receiver — event operations):**
1. Week 1 milestone performed. In ZSCC01 I record the service receipt: performed days, areas covered, HSE checklist attached (inspection evidence — the line is flagged).
2. **Submit Receipt**; a colleague certifies → a **service completion certificate** is generated automatically and the milestone is marked. **[Current]**
3. Week 2: the vendor under-crews two nights. I record the shortfall (accepted reduced service units, rejected the shortfall with reason) and raise NCR/2026/9010 (major — contractual service level). The vendor responds, corrects crewing; **Ready for Reinspection** → **Accept** → **Close** with the corrected roster as evidence. Closing this **major** NCR auto-spawns a serious-NCR scorecard for the Vendor Performance Owner.
4. Remaining weeks certified normally; delivery plan completes when all milestones are accepted.

**Closeout Approver actions:** after the business owner's **Confirm Completion**, **Evaluate** → blocked on the invoice rule (one weekly invoice unposted; default rule `fully_invoiced_or_none` **[Configuration-dependent]**). Finance posts it; **Evaluate** → `ready` → **Close Procurement File**. Budget reservation remainder (unused contingency days) is released back to the event budget.

**BU/event context:** event — receipts and closure behave the same as corporate, but the money released at closure returns to event-dimensioned budget lines. **Route & why:** framework call-off (valid MSA coverage; competition skipped only).

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Activated delivery plan | Receiver | Milestones visible |
| Receiver + colleague | Weekly certified service receipts | Finance / VPO | Milestones accepted; certificates issued |
| Receiver | Major NCR closed with evidence | Vendor Performance Owner | Serious-NCR scorecard spawned |
| Business owner | **Confirm Completion** | Closeout Approver | Closure evaluable |
| Finance | Invoice posted | Closeout Approver | Closure `ready` |
| Closeout Approver | **Close Procurement File** | — | File closed; event budget released |

**Exception loop:** the under-crewed week (variance receipt + major NCR).
**Confidentiality & SoD:** internal event rate cards and estimates were never part of receiving; receiver ≠ certifier held every week.
**Final result:** framework call-off closed with certificates and a performance record.
**Common mistake + recovery:** certifying a service week from a verbal "all fine" — recovery: uncertified stays uncertified until evidence exists; walk the site, then certify.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** A high-value staging package started as an RFQ, was escalated to a formal tender (sealed envelopes, committees, award chain), and ended in a multi-line PO to vendor "StageWorks Example" plus a second PO to a specialist rigging vendor (two execution packages under one PR). Fictional refs: PR/26/90055, tender TND/2026/9021, POs P09905/P09906.

**Starting state:** both POs issued; two PO controls, two delivery plans, and — important — **two closures** (closure is one per PO control).

**My actions (Goods Receiver):**
1. Staging structures arrive in five drops over three weeks; I record a receipt per drop, always certified by a second user. CAPEX truss items require an **asset reference** on the line before certification. **[Current]**
2. Drop 3 fails inspection (bent load-bearing members). Received quantities recorded, failing units rejected with reason; NCR/2026/9031 raised **critical** — NTF-133 alerts the Head of Procurement automatically. **[Current]**
3. Vendor disputes; **Record Vendor Response**, then **Escalate** — commercial resolution runs above my level (Buyer/HoP). After agreed replacement and reinspection: **Ready for Reinspection** → **Accept** → **Close** with the inspection report attached. The critical NCR's closure spawns a serious-NCR scorecard.
4. Rigging vendor's PO: clean receipts, certified normally.

**Closeout Approver actions:** the rigging PO closure evaluates `ready` early and is closed first. The staging closure stays `blocked` for weeks: open NCR, then an open **PO change** (a material amendment triggered re-approval upstream), then the closure scorecard. Each block names its owner; I chase none of them past the system. When all pass: **Close Procurement File** → Closure Pack frozen, reservations released, PR reaches `closed` when both packages are done.

**BU/event context:** corporate high-value; committees and sealed envelopes governed the award upstream — none of that content is visible to receiving. **Route & why:** tender (value band + escalation deviation, approved upstream **[Configuration-dependent]**).

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Vendor | Five delivery drops | Receiver | Receipts GRN chain (`partial` → …) |
| Receiver | Critical NCR | Head of Procurement (NTF-133) / Vendor | NCR `escalated`, later `closed` |
| Receiver + certifier | Certified CAPEX receipts with asset refs | Finance | Payment basis established |
| Buyer | PO change executed/closed | Closeout Approver | Block lifted |
| Vendor Performance Owner | Approved scorecard | Closeout Approver | Closure `ready` |
| Closeout Approver | **Close Procurement File** ×2 | — | Both files closed; PR `closed` |

**Exception loop:** critical NCR escalation + closure blocked on an open PO change.
**Confidentiality & SoD:** sealed tender/commercial data never reached the receiving team; receiver ≠ certifier held on every one of seven receipts; closure required the Closeout Approver authority even though buyers could *see* the button.
**Final result:** both packages closed with full evidence chains.
**Common mistake + recovery:** trying to "close out" by cancelling the open NCR without evidence to unblock closure — the system refuses closing an NCR without an evidence document; recovery is to finish the vendor correction loop genuinely.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| Error on **Certify**: not allowed | You submitted this receipt (SoD `SOD-REC`), or you lack the `receipt.certify` authority | Have a different Goods Receiver or a Buyer certify | Receiver/Buyer | Do not swap logins or ask admin to certify |
| Cannot submit receipt quantities | accepted + rejected ≠ received, missing rejection reason, or qty exceeds ordered − previously accepted | Correct the line entries to the physical truth | Goods Receiver | Never inflate "ordered" data or edit the PO |
| Need to fix a submitted receipt | Receipts are append-only after submission | Record a correcting **new** receipt | Goods Receiver | No direct state/quantity edits |
| **Certify** blocked on a CAPEX line | Missing asset reference | Record the asset ref, then certify | Receiver + Finance/asset owner | — |
| NCR won't close | Evidence document missing | Attach the evidence, then **Close** | Goods Receiver | Never close "administratively" |
| Closure stuck in `blocked` | Open NCR / unapproved closure scorecard / invoice rule / open tasks / open PO change / contract obligations | Read the checklist row; route to its owner (VPO, Finance, Buyer, Legal) | Closeout Approver (coordinator) | Never edit closure state; never disable the scorecard switch just to pass **[Configuration-dependent]** |
| **Close Procurement File** visible but refused | Button is shown to Buyer/HoP too, but the server authority `closure.approve` resolves to Closeout Approver | The Closeout Approver performs the closure | Closeout Approver | Menu/button visibility is not authorization |
| Invoice ↔ receipt mismatch questions | There is no automated 3-way match engine; receipt lines reference PO lines by text reference | Reconcile manually with Finance against certified receipts | Finance + Receiver | Don't certify to "make the invoice pass" |
| PR still shows `po_issued` though goods are being received | Advance from `po_issued` to `delivered` is manual on the PR | Ask the Buyer/owner to advance the stage; receipts themselves are unaffected | Buyer | Don't write PR states directly |
| Delivery plan milestone not updating | Certification not done, or receipt not linked to the milestone | Certify the receipt; verify the milestone linkage on the plan | Goods Receiver / Buyer | Don't edit milestone states by hand |
| Vendor delivers to the wrong location / too early | Logistics mismatch | Record only what you can verify at your location; coordinate redirection via the Buyer | Buyer | Never receive "on trust" for another site |
| **Confirm Completion** expected from you | It belongs to the requester (business owner) or a Business Approver, not receiving | Prompt the business owner | Requester / Business Approver | Don't self-confirm business completion |

## J. Checklists and quick reference

**Start of task (receiving):**
- [ ] I know the PO, its open balance per line, and the delivery plan milestones
- [ ] Inspection flags and CAPEX lines identified before the truck arrives
- [ ] Vendor delivery documents in hand

**Before Submit Receipt:**
- [ ] Quantities are what I physically verified
- [ ] accepted + rejected = received on every line; reasons on all rejections
- [ ] Evidence attached (photos, delivery note, HSE/inspection where flagged)

**Before Certify:**
- [ ] I did **not** submit this receipt (SoD)
- [ ] Inspection evidence present where required; asset refs on CAPEX lines
- [ ] Service receipts describe what was actually performed

**Handoff checklist:**
- [ ] NCRs raised for every non-conformance, severity honest
- [ ] Serious NCRs: Vendor Performance Owner aware (scorecard auto-spawns on close)
- [ ] Business owner reminded to **Confirm Completion** when deliveries finish

**Closeout Approver — before Close Procurement File:**
- [ ] Checklist `ready` (deliveries, NCRs, scorecard, invoices, contract obligations, tasks, PO changes)
- [ ] I hold the closure authority; I am not bypassing any blocked row
- [ ] I understand remaining budget reservations will be released on close

**Confidentiality / SoD:**
- [ ] Receiver ≠ certifier on every receipt
- [ ] No tender, evaluation or budget internals disclosed through delivery discussions
- [ ] All vendor disputes handled via NCR/Buyer, never side agreements

**Receipt data rules at a glance:**
- accepted + rejected = received, per line — always.
- received ≤ ordered − previously accepted — over-receipt blocked.
- Every rejection carries a reason; every inspection-flagged line carries evidence.
- CAPEX lines need an asset reference before certification.
- Submitted receipts are append-only; corrections are new receipts.
- Certifier ≠ submitter (`SOD-REC`).

**Status glossary (role-relevant):**
- Receipt: `pending` → `partial` / `accepted` / `rejected` / `conditional`
- NCR: `open` → `vendor_responded` → `correction_in_progress` → `ready_reinspection` → `accepted`/`rejected`/`escalated` → `closed`
- Delivery plan: `draft` → `active` → `completed`
- Closure: `draft` → `blocked`/`ready` → `closed`
- PO control: `draft, ready, po_created, issued, acknowledged, closed, cancelled`
- PR (end of life): `po_issued` → `delivered` → `closed`

**Closeout Approver quick card:**
- One closure per PO control; states `draft → blocked/ready → closed`.
- **Evaluate** re-runs the checklist any time; it never closes anything.
- **Close Procurement File** = frozen Closure Pack + PO closed + remaining reservations released + PR to `closed`.
- Your authority is the configured `closure.approve` key (shipped default: your group). Others may see the button; only you (or admin) pass server-side. **[Current]**
- If a checklist item looks wrongly configured (scorecard switch, invoice rule), raise it with governance — never close around it. **[Configuration-dependent]**

**Escalation contacts (by role):** delivery variance/commercial dispute → Procurement Buyer; critical NCR / vendor escalation → Head of Procurement (auto-notified via NTF-133); performance consequences → Vendor Performance Owner; invoice/payment blocks → FP&A / Finance; suspected control bypass → Guardian.

**Links:** [PO Issuer](18_po_issuer.md) · [Vendor Performance Owner](20_vendor_performance_owner.md) · [Procurement Buyer](04_procurement_buyer.md) · [Business Approver & Department Head](02_business_approver_department_head.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
