# BEAST PROC Role Guide — PO Issuer

## A. Guide identity

- **Role name:** PO Issuer (Procurement).
- **System group mapping:** `beast_proc_core.group_role_po_issuer` — "PO Issuer (Procurement)". **Implies `group_role_buyer`** (and therefore `group_beast_user`): every PO Issuer is also a [Procurement Buyer](04_procurement_buyer.md) with the buyer's full working surface. **[Current]**
- **Audience:** procurement staff authorized to issue purchase orders (POs) to vendors.
- **Purpose:** explain the PO control record, the readiness checklist, the confirmation invariant (only PO Issuers/administrators confirm BEAST POs), the signed-contract gate re-check, vendor acknowledgement, and what is — and is not — automated around PO issuance.
- **Current-state as-of 2026-08-02.** Behavior marked **[Configuration-dependent]** is driven by seeded configuration an administrator can change.
- **Related roles/aliases:** "PO Officer". Design note carried in the role definition itself: "Only members issue POs; the PO has no approval cycle (design decision D9)" — control is exercised through readiness gates and role authority, not another approval chain. **[Current]** Neighbouring guides: [Legal / Contract Manager](17_legal_contract_manager.md) (upstream gate), [Goods Receiver & Closeout](19_goods_receiver_closeout.md) (downstream), [Budget Approver (FP&A)](03_budget_approver_fpa.md).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It carries every purchase from the first business need to final closure as **one controlled record** — a Purchase Request (PR) — so that nothing is approved by email, nothing is bought outside the system, and every decision leaves an audit trail. A requester states a need once; the system routes the request through configured approvals, budget clearance, sourcing, tendering, evaluation, award, contract, PO, delivery and closeout.

The routing is **configuration-driven, not hard-coded**: a workflow definition decides the stages; an approval matrix decides who approves at each approval stage by value band, department and context; Delegation of Authority (DoA) is resolved at approval time; Segregation of Duties (SoD) rules block dangerous combinations; stage owners get tasks with SLAs; documents, comments, notifications and an append-only audit trail hang off the same record.

The chain of documents matters: the **PR** captures the need; a **sourcing case** decides the route (framework call-off, direct, RFQ, RFP or tender); a **tender** collects sealed bids; an **evaluation** scores them; an **award** records the winner; a **contract** (when policy requires one) is signed before the **PO** is issued; **receipts** evidence delivery; a **closeout** ends the file. Requests carry a business context — corporate (Business Unit (BU)) or event (a festival such as SoundStorm).

The canonical corporate lifecycle is:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

(There is no separate DoA stage: `doa_approval` survives only as an approval band code — DoA resolves at approval time. **[Current]**) Routes can skip stages; `returned` / `rejected` / `cancelled` loops exist; event PRs may run a different configured workflow. **[Configuration-dependent]**

For you specifically: the PO is where the organization becomes **externally committed** — money is committed against budget, and a vendor gains an enforceable expectation. That is why the platform's protected invariant says only the PO Issuer role (or an administrator) can confirm a BEAST PO, and why the confirm button re-runs the contract, budget and financial-dimension gates at the moment of commitment rather than trusting an earlier snapshot. The PO content itself comes from the frozen awarded package — never from re-scaled requester estimates. Acting in-system is what keeps the committed order identical to what was approved.

## C. Role definition

- **Mission:** convert an approved, contract-cleared award (or framework call-off) into an issued PO — and refuse to issue until every readiness control passes.
- **Authority / decision rights:**
  - **Issue POs.** The **"Issue PO"** button on the PO control is gated to your role (authority parameter `po.issue`, shipped default the PO Issuer group). **[Current]** / **[Configuration-dependent]**
  - **The confirmation invariant:** confirming any BEAST-originated `purchase.order` (the standard confirm action) requires the PO Issuer group or an administrator — this is a protected server-side check, not a menu setting. It applies no matter which screen or path attempts the confirm. **[Current]**
  - Server-side data rights: **write** on the PO control (not create — controls are born from the award/call-off flow), full rights on readiness checklist items, read on the contract index. Plus everything a buyer has, via implication. **[Current]**
- **Required inputs:** an approved award or confirmed framework call-off; a passing readiness checklist; a signed contract (or a recorded "not required" assessment / valid framework coverage); a cleared budget reservation; valid financial-dimension signatures.
- **Outputs / evidence:** the issued PO; `PO-ISSUED` audit; notification NTF-111 "PO issued — vendor transmission complete"; vendor acknowledgement records; readiness results stored per run.
- **Visibility:** menu **Purchase Orders (BEAST) → "PO Readiness & Issuance (ZPO01)"** and "PO Change Control" (visible to po_issuer, buyer, head_procurement, guardian, admin); plus the buyer surface (Sourcing, Award, Vendors, Delivery…). **[Current]**
- **Restricted info:** none special; sealed tender content follows the tender rules, not your role.
- **Never-do actions:** confirm a PO with a failing gate; ask an administrator to confirm "as an exception"; edit PO lines to match an invoice (change control exists for that); create commitments outside the system.
- **SoD boundaries:** no seeded SoD rule pairs PO issuance with another action. The structural separations are: award approval happened under DoA (SOD-05 kept the buyer from being sole award approver); completion confirmation belongs to the requester/business approver, not you; receipt certification enforces receiver ≠ certifier. Because your group implies buyer, you may be both the case buyer and the issuer — the system permits this; the award-side approval is the compensating control. **[Current]**
- **Upstream handoffs:** [Legal / Contract Manager](17_legal_contract_manager.md) (signed contract / assessment), [Budget Approver (FP&A)](03_budget_approver_fpa.md) (cleared reservation), [Award Approver](16_award_approver_committees.md) (approved award).
- **Downstream handoffs:** the vendor (acknowledgement via portal), then [Goods Receiver & Closeout](19_goods_receiver_closeout.md).
- **Delegation/backup:** no issuer-specific delegation mechanism; backup = another group member, granted via audited role assignment. **[Current]**

## D. My work and navigation

1. **PO worklist.** **BEAST PROC → Purchase Orders (BEAST) → "PO Readiness & Issuance (ZPO01)"** — PO controls by state (`draft, ready, po_created, issued, acknowledged, closed`). Filter for `po_created` (awaiting issue) and `issued` (awaiting acknowledgement).
2. **Buttons on the PO control:** **"Run Readiness Checklist"** (buyer, po_issuer, admin) · **"Create PO"** (buyer, admin) · **"Issue PO"** (**PO Issuer only**) · **"Confirm Completion"** (business approver) · **"Close"** / **"Cancel"** (buyer, po_issuer, admin). **[Current]**
3. **Tasks & notifications.** Stage tasks in **"My Role Workspace"**; **"My Notifications"** carries NTF-111/NTF-112 (issue / vendor acknowledgement); vendor exception responses open a 16-working-hour buyer task. The Command Center shows finance-gated KPIs "Open POs" / "Oldest PO (days)". **[Current]**
4. **Change control.** **"PO Change Control"** menu for amendment/change records.
5. **Finding a record:** from the PR form (PO control links to its PR/award), or by PO reference in ZPO01.

> **Control note:** menu visibility is presentational; the real control is the server-side confirm invariant plus the gates inside it. **[Current]**

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| `contracted` | Contract cleared; PO control awaiting readiness/creation | **"Run Readiness Checklist"**; buyer (often you, via implied role) clicks **"Create PO"** | All readiness rows pass (see F.1) | Control `ready` then `po_created`; cleared reservation consumed | You (issue) | Fix the failing row's owner (Legal/FP&A/Buyer/vendor) — never skip | No seeded SLA **[Not evidenced]** |
| `contracted`/`po_issued` boundary | PO awaiting issue | **"Issue PO"** — runs the protected confirm with all gates | Issuer role; contract gate re-check; budget valid; FD signature valid; control state | PO confirmed; `PO-ISSUED` audit; NTF-111; state `issued` | Vendor (acknowledge) | Confirm failure names the gate (CTR-001 / BUD-001 / FD-001 / APR-001) | — |
| `po_issued` | Vendor acknowledgement / exceptions | Monitor acknowledgement; handle accept/clarify/reject responses | Exception keeps state `issued` + 16h buyer task | State `acknowledged` on acceptance; NTF-112 | [Goods Receiver & Closeout](19_goods_receiver_closeout.md) | Clarify/negotiate; change control for real changes | 16h task on vendor exceptions **[Current]** |
| `po_issued` (changes) | Amendment beyond tolerance → change record | Assess/execute PO changes with the buyer | Classification (administrative/material/fundamental/cancellation) | Change record states; guardian flags beyond tolerance | Business Approver (material re-approval) / Legal | Material change returns the PR to `business_review` | — |
| `delivered`/`closed` | Completion + closure | **"Close"** after completion confirmation (requester/business approver confirm, not you) | Completion confirmed; balances | Control `closed` | Closeout Approver | — | — |

**Not applicable to this role:** `draft` through `awarded` — intake, approvals, budget, sourcing, tendering, evaluation and award reach you only through the buyer role you also hold, not as PO Issuer.

**Stage-advance caveat:** the PR's own stage movement `contracted -> po_issued -> delivered` has **no programmatic driver in code** — no automatic advance fires when a PO is issued or goods are delivered. Movement appears to rely on a manual workflow advance. **[Not evidenced]** — treat the PR stage strip as potentially lagging behind the PO control state, and treat the PO control (not the PR stage) as the operational truth for order status.

## F. Step-by-step operating guide

### F.1 Run readiness and create the PO

1. **Trigger:** award approved and PR in `contracted` — a draft PO control exists from the award flow (or from a confirmed framework call-off, which auto-creates it).
2. **Where:** open the control in **ZPO01**.
3. **Action:** click **"Run Readiness Checklist"**. Rows evaluated: **[Current]**

| Row | Passes when |
|---|---|
| AWARD | The award is approved |
| GATE | The signed-contract gate passes (see [Legal / Contract Manager](17_legal_contract_manager.md)) |
| BUDGET | A cleared/consumed budget reservation exists |
| VENDOR | The vendor passes qualification/restriction (invitable) |
| DIMENSIONS | Live financial-dimension re-resolution finds no missing/out-of-domain values |
| PRICE | PO price within tolerance of the awarded baseline — tolerance parameter ships **'0'** (strict identity) **[Configuration-dependent]** |
| DATES / TAX / CAPEX | Dates coherent; tax set; CAPEX lines carry what Finance needs |
| NO_BLOCKERS | No open blocking items |
| SUBCONTRACT | Declared subcontracting has its required approval (see [Award Approver & Committees](16_award_approver_committees.md)) |

4. All rows pass → state `ready`. Click **"Create PO"** (buyer-level action): the `purchase.order` is created from the **frozen awarded package** (detailed awarded items or consolidated spend-domain lines — both reconcile to the identical award amount; consolidation never crosses GL/dimension signatures; a blank price blocks, never becomes zero). State `po_created`; the cleared budget reservation is consumed into a commitment (audit BUD-COMMIT). **[Current]**
5. **Done when** the control shows `po_created` and the draft PO exists.

### F.2 Issue the PO (the invariant in action)

1. **Trigger:** control `po_created`.
2. **Action:** click **"Issue PO"**. This calls the protected confirm, which enforces, in order: **[Current]**
   - **(1) Issuer invariant** — acting user holds the PO Issuer group (or admin). Anyone else gets a role error (APR-001 family).
   - **(2) Signed-contract gate re-checked at confirm** — the contract state may have changed since readiness; failure raises **CTR-001** with the required action. For call-offs the framework coverage is the signed agreement.
   - **(3) Budget validity** (`BUD-001` on failure) and **(4) financial-dimension signature** (`FD-001` on failure) re-validated at the PO checkpoint.
   - **(5) Control-state check**, then the commitment is recorded.
   - A legacy approval shim may also run unless disabled by parameter `beast_po.disable_legacy_approval` (default off — the shim runs). **[Configuration-dependent]**
3. **Required reason/comment:** none for a clean issue — the gates are the evidence.
4. **System result + audit:** state `issued`; `PO-ISSUED` audit; NTF-111 fires; the PO becomes visible to the vendor on the portal (vendors see PO controls only in `issued`/`acknowledged`/`closed`). **[Current]**
5. **Next owner:** the vendor.
6. **Correction/refusal:** if any gate fails, stop and route to the owning role — Legal (CTR-001), FP&A (BUD-001), requester/buyer for dimensions (FD-001). Never ask an admin to confirm past a red gate: admin *can* technically confirm, which is precisely why doing so is an audit finding, not a workaround.
7. **Done when** the control shows `issued` and the vendor notification is out.

### F.3 Vendor acknowledgement

1. The vendor opens the portal — **`/vendor/beast/pos`**, acknowledging at **`/vendor/beast/po/<id>/acknowledge`**. Responses: acknowledge/accept, request clarification, or reject. **[Current]**
2. Acceptance → control `acknowledged`; NTF-112 "Vendor acknowledged the PO" fires.
3. Clarification/rejection → the control **stays `issued`** and a 16-working-hour task opens for the buyer pool. Resolve by clarification, or by real change through change control — never by editing the issued PO silently. **[Current]**
4. **Done when** the control is `acknowledged` (or the exception task is resolved with a documented outcome).

### F.4 Changes after issue

1. Amendments are snapshotted; drift beyond the amendment tolerance (parameter, ships 10%) triggers a guardian-flagged audit and drafts a **material** change record — it warns and records, it does not block. **[Current]** / **[Configuration-dependent]**
2. Change records (`draft -> assessed -> executed/rejected`): run **"Assess Impact"**, then **"Execute"**. Classification decides the consequence: administrative = recorded; **material = the PR returns to `business_review` for re-approval** (and opens a contract amendment when a formal contract exists); fundamental = a new PR is spawned; cancellation = coordinated teardown (budget released, Legal tasked, control cancelled). **[Current]**
3. **Done when** the change record is `executed` and its consequences (re-approval, amendment, new PR) are visibly under way.

### F.5 Confirm completion and close the control

1. **Trigger:** deliveries/receipts complete against the PO (the [Goods Receiver](19_goods_receiver_closeout.md) owns receipts and certification).
2. **Completion confirmation is not yours:** the **"Confirm Completion"** button belongs to the requester (business owner) or a Business Approver — the person who needed the goods confirms the need was met. **[Current]**
3. **Action:** once completion is confirmed, **"Close"** the control (buyer/po_issuer/admin). Closing without a completion confirmation is refused except through the closure flow itself. **[Current]**
4. **Beyond the control:** the procurement **file** closes separately — the Closeout Approver runs the closure record (deliveries complete, no open non-conformances, scorecard, invoice rule, contract obligations, no open tasks or PO changes), which also releases any remaining budget reservation. Your `closed` control is one of its inputs. **[Current]**
5. **Done when** the control shows `closed` and the closure record (owned by [Goods Receiver & Closeout](19_goods_receiver_closeout.md)) can proceed.

### F.6 What is NOT automated — read before relying on it

- **There is no 3-way-match engine.** The system does not automatically match PO ↔ receipt ↔ invoice. The nearest controls are: the strict PRICE readiness row (PO vs award), the amendment tolerance (PO drift), receipt open-balance tracking (which keys receipt lines to PO lines by a **free-text line reference, not a database link** — keep those references disciplined), and a **read-only invoice mirror** (invoices are visible, not reconciled by engine). Closure applies an invoice rule (default: fully invoiced or none) as a checklist item. **[Current]** Any match discipline beyond that is your manual practice.
- **PR stage advance after issue is manual.** No code advances the PR `contracted -> po_issued -> delivered`; whether this is intended is unresolved. **[Not evidenced]** Use the PO control state as the truth; expect the PR strip to be moved manually (and don't panic when it lags).
- **Completion and closure are not yours alone:** completion confirmation belongs to the requester or business approver (**"Confirm Completion"**); final file closure belongs to the [Closeout Approver](19_goods_receiver_closeout.md). **[Current]**

## G. Decision guide

### G.1 Issue / hold / escalate

| Situation | Decision | Why |
|---|---|---|
| All readiness rows pass; contract gate green | Issue | — |
| GATE row red | Hold → [Legal / Contract Manager](17_legal_contract_manager.md) | Contract signed-before-PO is the platform rule; the confirm will re-check it anyway |
| BUDGET row red / reservation missing | Hold → [Budget Approver (FP&A)](03_budget_approver_fpa.md) | Commitment must consume a cleared reservation |
| PRICE row red (any drift, tolerance ships 0) | Hold → buyer reconciles PO to the frozen award | The PO must equal what was approved **[Configuration-dependent]** |
| VENDOR row red (restriction/qualification) | Hold → vendor governance ([Head of Procurement](06_head_of_procurement.md) lifts restrictions) | Never issue to an ineligible vendor |
| SUBCONTRACT row red | Hold → required subcontract authority | See committee bands |
| Vendor requests clarification post-issue | Keep `issued`, work the 16h task | State machine handles exceptions without unwinding |
| Vendor demands changed terms | Change control (assess → execute) | Material changes re-enter approval; silent edits are prohibited |
| Business cancels after issue | Cancellation via change control | Coordinated teardown: budget release, Legal task, audited |

### G.2 Contract vs direct-to-PO (issuer's view)

| Signal on the file | Meaning for you |
|---|---|
| Assessment recorded: "formal contract required", index `signed`/`active` | GATE passes; issue normally |
| Assessment recorded: "not required" | GATE passes on the assessment; PO terms govern |
| Framework call-off under valid coverage | Coverage **is** the signed agreement; call-off confirm created your draft control **[Current]** |
| No assessment at all | GATE fails — send to Legal; do not improvise |

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** corporate (BU) AV-equipment purchase, RFQ route, award approved to "Vendor Alfa" at SAR 380,000; Legal recorded "no formal contract required". **Starting state:** PR `contracted`; PO control `draft`.

**Your actions:**
1. Open the control in **ZPO01**; click **"Run Readiness Checklist"** — AWARD, GATE (passes on the recorded assessment), BUDGET, VENDOR, DIMENSIONS, PRICE (0-drift), DATES/TAX/CAPEX, NO_BLOCKERS, SUBCONTRACT all green → `ready`.
2. Click **"Create PO"** — PO built from the frozen awarded package (detailed items); reservation consumed → `po_created`.
3. Click **"Issue PO"** — invariant check (you hold the role), contract gate re-check, budget and FD re-validation all pass → `issued`; NTF-111 fires.
4. Vendor Alfa acknowledges at `/vendor/beast/po/<id>/acknowledge` → `acknowledged`; NTF-112.

**BU/event context:** corporate; no event dimensions. **Route + why:** RFQ per published value bands. **[Configuration-dependent]**

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Legal | "Not required" assessment | **PO Issuer** | GATE row PASS |
| **PO Issuer** | Readiness → Create PO → Issue PO (`PO-ISSUED`) | Vendor | control `issued` |
| Vendor | Portal acknowledgement | Goods Receiver | control `acknowledged` |

**Exception loop:** first readiness run fails PRICE — the draft PO carried a rounded unit price. The buyer corrects the PO to the awarded figure; readiness re-run passes. You never widen the tolerance to pass one order.

> **Confidentiality & SoD:** you issued but did not confirm completion — that stays with the requester/business approver.

**Final result:** committed order identical to the approved award. **Common mistake + recovery:** editing PO lines after issue to satisfy the vendor's invoice — undo nothing silently; raise a change record and let classification drive re-approval.

### Example 2 — Event framework call-off

**Scenario facts:** SoundStorm (event context). Cleaning services called off under the active "CleanCo 966" MSA for SAR 600,000; the call-off confirm auto-created a draft PO control; the coverage record acts as the signed contract. CleanCo has an approved 35% subcontract with an HSE-induction condition.

**Your actions:**
1. Open the auto-created control. Note the anchor: this control hangs off the **call-off**, not an award — exactly one of the two anchors is ever set. **[Current]**
2. **"Run Readiness Checklist"**: GATE passes via framework coverage; SUBCONTRACT passes because the Procurement Committee approval exists; DIMENSIONS resolves the event dimensions (Event/Sub-Event) live.
3. **"Create PO"** then **"Issue PO"** — the confirm re-checks the coverage as the signed agreement and re-validates the event FD signature.
4. CleanCo acknowledges on the portal.

**BU/event context:** event dimensions are mandatory in the financial signature; a missing event value would have failed DIMENSIONS with FD-001.

**Route + why:** framework call-off — valid coverage takes precedence over all other route logic; competition is skipped, control gates are not. **[Current]**

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Call-off confirmed (ceiling headroom row-locked) | **PO Issuer** | draft control auto-created |
| **PO Issuer** | Readiness → Issue (coverage = signed agreement) | Vendor | control `issued` |
| Vendor | Acknowledge | Goods Receiver | `acknowledged` |

**Exception loop:** had the MSA ceiling been nearly exhausted, the call-off confirm itself would have refused (headroom check) — nothing for you to force at the PO layer; the need re-routes competitively or Legal amends the ceiling.

> **Confidentiality & SoD:** the unsatisfied HSE condition would have surfaced as a blocking item (NO_BLOCKERS/SUBCONTRACT) — conditions attached by committees are yours to respect, not to waive.

**Final result:** a fast, fully-gated call-off PO. **Common mistake + recovery:** treating "the MSA exists" as the gate — the gate reads **coverage validity** (window, ceiling, applicability), not the mere existence of a contract; if coverage is `expired`/`exhausted`, route to Legal.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** staging structures, escalated to a formal tender; award approved to "SteelStage Co" at SAR 6,200,000; formal contract signed (see [Legal / Contract Manager](17_legal_contract_manager.md) Example 3); Executive-Committee-approved subcontract exception on one line. Buyer chose **consolidated** PO presentation (spend-domain lines reconciling exactly to the award; detailed schedule attached immutable).

**Your actions:**
1. **"Run Readiness Checklist"** — first run fails GATE: the insurance review item on the contract was reopened after an amendment. Route to Legal; wait for `signed` + re-validated coverage; re-run → all green, `ready`.
2. **"Create PO"** — consolidated lines; consolidation could not cross GL/dimension signatures; blank prices would block (never zero). Reservation (adjusted to the award amount at approval) is consumed. → `po_created`.
3. **"Issue PO"** — invariant + contract gate re-check **at confirm** (this is where a between-times contract change would be caught) + budget + FD signature → `issued`; NTF-111.
4. SteelStage requests clarification on delivery windows via the portal → control stays `issued`; a 16-hour buyer task opens; buyer clarifies; vendor accepts → `acknowledged`.
5. Two months in, site changes add ~8% scope: amendment beyond the 10% tolerance? No — 8% is within tolerance, so it is snapshotted and recorded; a later cumulative drift beyond tolerance drafts a **material** change: **"Assess Impact"** → **"Execute"** → the PR returns to `business_review` and a contract amendment opens for Legal. You re-issue nothing until re-approval completes.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Legal | Contract `signed`, coverage valid | **PO Issuer** | GATE PASS |
| **PO Issuer** | Issue PO (gates re-checked at confirm) | Vendor | `issued` |
| Vendor | Clarification → buyer task → accept | Goods Receiver | `acknowledged` |
| Buyer + **PO Issuer** | Material change executed | Business Approver / Legal | PR → `business_review`; contract amendment opened |

**Exception loop:** the reopened-review GATE failure at step 1 is the designed loop — the re-check at confirm exists precisely because contracts change between readiness and issue.

> **Confidentiality & SoD:** the award was approved under DoA with SOD-05 keeping the buyer from being sole approver — your issuance rests on that chain; you add the commitment control, not another approval.

**Final result:** a 6.2m commitment that stayed equal to its approved award through issue and change. **Common mistake + recovery:** assuming the PR moved to `po_issued` automatically — it did not (no programmatic driver **[Not evidenced]**); report status from the PO control, and have the stage advanced through the normal workflow action rather than editing state.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| Confirm blocked: role error | Acting user lacks the PO Issuer group — the invariant working | A PO Issuer performs the issue; grant membership only via audited role assignment | [System Administrator](25_system_administrator.md) | Never confirm via admin "to save time" |
| Confirm blocked: **CTR-001** | Contract gate failed at confirm (state changed since readiness) | Route to Legal; re-issue after `signed` + valid coverage | [Legal / Contract Manager](17_legal_contract_manager.md) | Don't loosen the gate |
| Confirm blocked: **BUD-001** | Reservation missing/invalid at the PO checkpoint | FP&A re-clears; re-run readiness | [Budget Approver (FP&A)](03_budget_approver_fpa.md) | No commitment without cleared budget |
| Confirm blocked: **FD-001** | Missing/out-of-domain dimension value on a line | Correct dimensions through the governed paths; re-resolve | Buyer / FP&A | Never hand-edit financial coding downstream |
| PRICE row fails on trivial rounding | Tolerance parameter ships '0' — strict | Reconcile the PO to the award exactly; tolerance changes are an administrator/policy decision | Buyer / Admin | Don't change the parameter per order |
| Vendor never acknowledges | Portal access or dispute | Check the vendor's portal user link; work the buyer task; escalate to vendor governance | Buyer / [Vendor Performance Owner](20_vendor_performance_owner.md) | Don't mark acknowledged on the vendor's behalf |
| Vendor rejects the PO | Terms dispute | Keep `issued`; resolve via clarification or change control | Buyer + **PO Issuer** | No silent line edits |
| Invoice ≠ PO ≠ receipt | No 3-way-match engine exists | Manual reconciliation using the invoice mirror + receipt open balances; keep the free-text PO-line references disciplined | Buyer / Finance | Don't "fix" the PO to match the invoice |
| PR stage stuck at `contracted` though the PO is issued | No programmatic stage driver **[Not evidenced]** | Advance through the normal workflow action; treat the PO control as truth meanwhile | Buyer / Admin | Never write PR state directly |
| PO must be cancelled | — | Cancellation change record: budget released, Legal tasked, control cancelled — coordinated, audited | Buyer + **PO Issuer** | No out-of-system cancellation |

## J. Checklists and quick reference

### Start-of-task checklist
- [ ] Anchor identified: award or framework call-off (never both).
- [ ] Award approved / call-off confirmed; PR in `contracted`.
- [ ] Contract position known: signed index, "not required" assessment, or valid coverage.

### Before-issue checklist
- [ ] Readiness run is **fresh** (re-run after any upstream change).
- [ ] All rows pass — especially GATE, BUDGET, PRICE (strict), DIMENSIONS, SUBCONTRACT.
- [ ] PO content equals the frozen awarded package; no blank prices.
- [ ] I hold the issuing authority myself (no borrowed sessions).

### Handoff checklist
- [ ] Vendor notified (NTF-111) and portal access confirmed.
- [ ] Acknowledgement tracked; exception tasks worked within SLA.
- [ ] Goods Receiver aware of delivery plan/milestones.
- [ ] Completion confirmation left to the requester/business approver.

### Confidentiality / SoD checklist
- [ ] No confirm past a red gate, by anyone, ever.
- [ ] Changes go through change control; material changes re-enter approval.
- [ ] Admin assistance requested only to fix causes, never to force outcomes.

### Status glossary (role-relevant subset)
| Object | State | Meaning |
|---|---|---|
| PO control | `draft` | Born from the award/call-off flow; readiness not yet passed |
| PO control | `ready` | Every readiness row passed |
| PO control | `po_created` | The purchase order exists (from the frozen awarded package); reservation consumed |
| PO control | `issued` | Confirmed and transmitted — the organization is committed |
| PO control | `acknowledged` | Vendor accepted on the portal |
| PO control | `closed` / `cancelled` | Completed and closed / coordinated teardown |
| PO change | `draft, assessed, executed, rejected` | Classification decides the consequence (F.4) |
| Budget reservation | `draft, cleared, released, consumed` | `cleared` holds budget; `consumed` = PO commitment |
| Contract index | `assessment … signed, active, expired, terminated` | Gate needs `signed`/`active` (or a "not required" assessment) |
| Framework call-off | `draft, confirmed, po_created, cancelled` | Confirm is refused once `po_created` |
| PR (your span) | `contracted -> po_issued -> delivered -> closed` | Stage advance after `contracted` is manual **[Not evidenced]** |

### Escalation contacts (by role)
- Contract gate failures → [Legal / Contract Manager](17_legal_contract_manager.md)
- Budget/reservation issues → [Budget Approver (FP&A)](03_budget_approver_fpa.md)
- Vendor eligibility/restrictions → [Head of Procurement](06_head_of_procurement.md)
- Subcontract approvals → [Award Approver & Procurement Committees](16_award_approver_committees.md)
- Tolerance/parameter questions → [System Administrator](25_system_administrator.md)
- Anything that smells like gate-dodging → [Guardian](23_guardian_compliance.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
