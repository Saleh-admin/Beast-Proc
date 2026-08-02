# BEAST PROC Role Guide — Award Approver & Procurement Committees

## A. Guide identity

- **Role name:** Award Approver; and the two collective authority groups, the Procurement Committee and the Executive Procurement Committee.
- **System group mapping:**
  - `beast_proc_core.group_role_award_approver` — "Award Approver". Implies `group_beast_user` (baseline BEAST access). **[Current]**
  - `beast_proc_core.group_role_procurement_committee` — "Procurement Committee". Implies **no other group** — see Section C for what that means in practice. **[Current]**
  - `beast_proc_core.group_role_executive_procurement_committee` — "Executive Procurement Committee". Implies **no other group**. **[Current]**
- **Audience:** managers and executives who hold final award authority under the Delegation of Authority (DoA), and members of the two standing procurement committees who decide subcontracting requests above policy thresholds.
- **Purpose:** explain how an award reaches you, what you must check before approving, how the reasoned-override rules work, and how the two committee groups decide subcontracting percentages.
- **Current-state as of 2026-08-02.** This guide describes the system on the `additional-changes` branch; behavior marked **[Configuration-dependent]** is driven by seeded data an administrator can change.
- **Related roles/aliases:** "DoA approver", "award authority". Do not confuse the Procurement Committee (a standing authority group) with an **evaluation committee** (`beast.committee` — the tender scoring body covered in [Committee Member](12_committee_member.md), [Committee Chair](13_committee_chair.md) and [Committee Secretary](14_committee_secretary.md)). Neighbouring guides: [Procurement Buyer](04_procurement_buyer.md), [Head of Procurement](06_head_of_procurement.md), [Legal / Contract Manager](17_legal_contract_manager.md).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It carries every purchase from the first business need to final closure as **one controlled record** — a Purchase Request (PR) — so that nothing is approved by email, nothing is bought outside the system, and every decision leaves an audit trail. A requester states a need once; the system then routes the request through configured approvals, budget clearance, sourcing, tendering, evaluation, award, contract, purchase order (PO), delivery and closeout.

The routing is deliberately **configuration-driven, not hard-coded**: a workflow definition decides which stages a request passes through; an approval matrix decides *who* approves at each approval stage, by value band, department and context; Delegation of Authority (DoA) is resolved at approval time from that matrix (it is not a separate stage); Segregation of Duties (SoD) rules block dangerous combinations such as a requester approving their own request; and every stage owner receives a task with an SLA. Documents, comments, notifications and an append-only audit trail hang off the same record.

The chain of documents matters: the **PR** captures the need; a **sourcing case** decides the route (framework call-off, direct, RFQ, RFP or tender); a **tender** collects sealed bids; an **evaluation** scores them; an **award** records the winner; a **contract** (when policy requires one) is signed before the **PO** is issued; **receipts** evidence delivery; and a **closeout** ends the file. Requests carry a business context — corporate (Business Unit (BU)) or event (a festival such as SoundStorm) — and the context changes which controls apply.

The canonical corporate lifecycle is:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

(There is no separate DoA stage: `doa_approval` survives only as an approval **band code** — DoA authority is resolved at approval time inside `budget_check`. **[Current]**) Routes can skip stages — a framework call-off passes through tendering/bidding/evaluation ungated — and there are `returned`, `rejected` and `cancelled` loops. Event PRs may run a different configured workflow with fewer stages. **[Configuration-dependent]**

For you specifically: the `awarded` stage is a **protected approval stage** — the recommendation the buyer and committee chair built cannot become a binding award until the matrix-resolved approver (you) decides in-system. And when a winning vendor wants to subcontract a large share of the work, the decision escalates out of individual hands into the Procurement Committee (over 30% cumulative) or the Executive Procurement Committee (over 50%). Acting in-system is what makes your decision auditable, SoD-checked and immutable.

## C. Role definition

### C.1 Award Approver

- **Mission:** give (or refuse) the final Delegation-of-Authority approval that turns an endorsed award recommendation into an immutable, binding award.
- **Authority / decision rights:** decide the approval request opened when a PR enters the `awarded` stage. Approval locks the award (`endorsed -> approved`) and advances the PR to `contracted`; refusal returns the PR with a mandatory reason. **[Current]** *Who* is resolved per transaction by the approval matrix (stage/band, value, department, context) — the group alone does not put a specific award on your desk. **[Configuration-dependent]** Note: **all shipped approval-matrix template rows are inactive**; a deployment must activate matrix rows or entering the `awarded` stage raises error APR-001. **[Configuration-dependent]**
- **Required inputs:** the endorsed award (lines, amounts, basis of award), the locked evaluation and closed committee decision behind it, the non-lowest justification if the recommendation is not the lowest compliant bid, budget validity, and any subcontracting declarations.
- **Outputs / evidence:** an in-system Approve/Refuse decision; the `AWD-APPROVED` audit event names the approval request and approvers and states that the award record is now immutable; notification NTF-107 "Award approved — notify requester and buyer" fires. **[Current]**
- **Visibility:** the "Award Center (ZAWD01)" menu; the PR form's approval buttons; approval requests fronted by the standard approvals app. Server-side, the Award Approver group has **write access to award decision fields only** — award lines and BAFO rounds are read-only to you. **[Current]**
- **Restricted info:** nothing beyond baseline staff visibility is added; sealed commercial envelopes of non-qualified bidders remain sealed forever regardless of role. **[Current]**
- **Never-do:** approve outside the system; approve your own request (blocked — see SoD); edit award lines to "fix" a recommendation (change requests go back to the buyer); ask an administrator to force the state.
- **SoD boundaries:**
  - **SOD-05 — "Buyer is sole final award approver" (block, high severity):** the engine consults the audit trail; the user recorded as the assigned buyer (`SRC-BUYER-ASSIGN`) is blocked from being the final award approver (`AWD-APPROVE`). Exception authority: Head of Procurement. **[Current]**
  - **Requester cannot approve:** the generic requester-SoD guard (`SOD-REQ-APPROVE`) excludes the PR requester from every resolved approver set, including the award stage; if exclusion empties the set, the decision escalates to configured pools with a guardian-flagged audit. **[Current]** (an administrator can deactivate the rule — **[Configuration-dependent]**)
  - Approval decisions are re-validated server-side against the matrix and the SoD engine before any state moves — "the app is UX; the engine re-validates". **[Current]**
- **Upstream handoffs:** [Procurement Buyer](04_procurement_buyer.md) recommends; [Committee Chair](13_committee_chair.md) endorses; either submits for DoA approval.
- **Downstream handoffs:** [Legal / Contract Manager](17_legal_contract_manager.md) (contracted stage), then [PO Issuer](18_po_issuer.md).
- **Delegation/backup:** per-decision delegation via the **"Delegate this decision"** wizard on an approval you hold; standing delegation records (`beast.doa.delegate`) are managed by the Head of Procurement or an administrator and substitute a resolved approver within a date window. **[Current]**

### C.2 Procurement Committee & Executive Procurement Committee (collective groups)

- **Mission:** decide subcontracting requests whose **cumulative** share of the governing contract value exceeds policy thresholds: over 30% and up to 50% → Procurement Committee; over 50% → Executive Procurement Committee (a policy exception). At or below 30% the Head of Procurement decides. Thresholds are system parameters seeded at 30 and 50. **[Current]** / **[Configuration-dependent]** (values)
- **What the groups technically grant — read this honestly:**
  - Each group carries exactly **one access right**: read + write (no create, no delete) on the subcontracting request (`beast.subcontract.request`). **[Current]**
  - Each group appears in exactly **one menu gate** (the "Subcontracting" menu under Contracts) plus visibility of the Award menu. **[Current]**
  - **Neither group implies `group_beast_user`.** A user who holds *only* a committee group cannot use the BEAST backend at all — committee membership is designed as an **additional badge on an internal user** who already holds another BEAST role (for example Business Approver or Head of Procurement). If a committee member cannot see any BEAST menus, that is why. **[Current]**
- **Authority mechanism:** when a subcontracting request is submitted, the system freezes the requested and cumulative percentages and stamps `required_authority` (Head of Procurement / Procurement Committee / Executive Procurement Committee). The **Approve** action then verifies, server-side, that the acting user is in the resolved authority group (configuration-first: parameter `subcontract.<authority>` can redirect the authority; the shipped group is the default). Approval records who decided, when, and the reason. **[Current]** / **[Configuration-dependent]**
- **One person clicks:** the system records a single deciding user per request. Convening the committee, quorum and minutes are business process outside the system — the system evidences the decision, not the meeting. **[Not evidenced]** (no committee-meeting model exists for these groups)
- **Never-do:** approve a request routed to a higher authority (the server blocks with APR-001 naming the required authority); decide without a documented reason where conditions apply.
- **Policy items NOT live:** the policy mandate that the Procurement Committee **ratifies emergency procurements (M2)** is not implemented — no ratification step exists in the fast-track flow. Do not treat committee membership as covering emergency ratification in-system. **[Planned]**
- **Membership:** business-configured. Group membership is normally granted through effective-dated role assignments (`beast.role.assignment`) synced to groups, with grants audited. **[Current]**

## D. My work and navigation

How work reaches you:

1. **Approval requests (Award Approver).** When a PR enters `awarded`, the matrix opens an approval request. On the PR form you see **"Claim Approval"**, **"Approve"** and **"Refuse"** when the approval is claimable by you or pending on you. The Command Center (menu **"Command Center (ZHOME)"** under Reporting) shows the KPI tile **"Waiting for My Approval"**. **[Current]**
2. **Tasks.** Stage tasks land in **"My Role Workspace"** (top-level menu) with **"Claim"** / **"Complete"** buttons and an SLA clock; notifications appear under **"My Notifications"**. NTF-102 "Approval request opened — notify approvers" fires to approvers. **[Current]**
3. **Award records.** Menu **BEAST PROC → Award → "Award Center (ZAWD01)"** lists awards. Effective visibility of this menu: award approver, buyer, category manager, procurement committee, executive procurement committee, Head of Procurement, guardian, admin. **[Current]**
4. **Subcontracting requests (committees).** Menu **BEAST PROC → Contracts → "Subcontracting"**. Buttons on the request: **"Submit"**, **"Approve"**, **"Reject"**, **"Revoke"**; status bar `draft, pending_approval, approved`. **[Current]**

Finding a record: search the Award Center by award reference or PR reference; a PR's award is reachable from the PR form. Menu visibility is presentation only — authorization is enforced server-side by access rights, record rules and Python gates. **[Current]**

> **Control note:** there is no separate "award approval inbox" beyond the standard approval surfaces; if you expect an award and see nothing, check that a matrix row for the `awarded` stage is active — with none active the stage itself errors (APR-001). **[Configuration-dependent]**

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| `evaluation` | Observation only — the committee's verdict and ranking are forming the basis of the award | None (read) | — | — | Buyer / Chair | — | — |
| `awarded` (approval, protected) | Matrix resolved me as the DoA approver for this band/context | **Approve** or **Refuse** the approval request | Basis of award; non-lowest justification; committee closed & verdict not rejected; budget valid; subcontracting within policy | Decision + `AWD-APPROVED` audit; award immutable; NTF-107 | [Legal / Contract Manager](17_legal_contract_manager.md) (`contracted`) | **Refuse** returns the PR with mandatory reason (targeted return, NTF-104/105) | No SLA seeded on the `awarded` stage; generic SLA warning/escalation rules NTF-120/121 apply where SLAs exist **[Configuration-dependent]** |
| `awarded`/`contracted`/`po_issued` (subcontract decisions) | A subcontracting request's cumulative % resolved to my committee | **Approve** / **Reject** the subcontracting request | Cumulative % vs threshold; second-tier subcontracting prohibited; subcontractor eligibility; conditions documented | Decision fields + `SUB-APPROVE`/`SUB-REJECT` audit | Buyer / Legal continue the file | **Reject** with reason; **Revoke** later if misused | None seeded **[Not evidenced]** |
| `contracted` → `closed` | Observation only | None | — | — | Legal, PO Issuer, Receiver, Closeout | — | — |

**Not applicable to this role:** `draft`, `submitted`, `business_review`, `budget_check`, `approved`, `sourcing`, `tendering`, `bidding` — no action reaches the Award Approver or the committees in these stages (business and budget approvals belong to the [Business Approver](02_business_approver_department_head.md) and [Budget Approver (FP&A)](03_budget_approver_fpa.md)).

## F. Step-by-step operating guide

### F.1 Approve or refuse an award (stage `awarded`)

The chain **before** your decision, so you know what you are signing **[Current]**:

| Step | Actor | Action |
|---|---|---|
| 1 | System / Buyer | **"Propose Basis"** or **"Propose (Lowest Compliant)"** fills award lines (ties detected, BAFO suggested) |
| 2 | Buyer | **"Recommend"** (`draft -> recommended`) — blocked unless the evaluation is locked, the committee closed with a verdict other than rejected, allocations total 100%, every line is a qualified invitee, budget and financial-dimension signatures are valid, and any non-lowest choice carries a justification |
| 3 | Committee Chair | **"Endorse"** (`recommended -> endorsed`) or **"Return to Buyer"** with a mandatory note |
| 4 | Buyer or Chair | **"Submit for DoA Approval"** — advances the PR into the `awarded` approval stage |

Your steps:

1. **Trigger:** NTF-102 notification and/or the approval appears under "Waiting for My Approval"; a stage task may appear in "My Role Workspace".
2. **Where to open:** the PR form (approval buttons live there), and the award record via **Award → "Award Center (ZAWD01)"**.
3. **What to review:**
   - Award lines, vendors, amounts, and the **basis of award** text.
   - Whether the recommendation is the lowest compliant bid; if not, the documented **non-lowest justification** must exist (the system blocked Recommend without it), and a guardian-routed exception notification NTF-132 "EXCEPTION — non-lowest award recommended" was fired. **[Current]**
   - The evaluation result: technical pass floor 70/100 and combined weighting 60% technical / 40% commercial are the governed policy defaults. **[Current]** (values frozen policy; per-tender threshold is snapshotted at release — **[Configuration-dependent]**)
   - Subcontracting: an award cannot even be submitted for your approval while any line's declared subcontracting exceeds 50% without an approved Executive Procurement Committee exception (error THR-001). **[Current]**
4. **Control checks (automatic, on your decision):** matrix authority re-validated; SoD `PR-APPROVE`/`AWD-APPROVE` checks run — SOD-05 blocks the assigned buyer, and the requester is excluded from the approver set. **[Current]**
5. **Action:** click **"Approve"**, or **"Refuse"** (opens the refusal wizard — button **"Refuse and Return"**, reason mandatory).
6. **Required reason/comment:** refusal reason is mandatory; approval needs no free text (the decision itself is the record).
7. **System result + audit:** approval triggers the callback that locks the award (`endorsed -> approved`, immutable), adjusts the budget reservation to the award amount, writes `AWD-APPROVED`, fires NTF-107, and advances the PR to `contracted`. **[Current]**
8. **Next owner:** [Legal / Contract Manager](17_legal_contract_manager.md).
9. **Correction/return/refusal/escalation:** refusal returns the PR to a correction target with your reason (NTF-104, NTF-105 for targeted returns); the buyer may later **"Re-Award"** after a No Award. If you cannot decide, use **"Delegate this decision"** — never share your login.
10. **Done when** the PR shows `contracted` (or the refusal return is visible on the PR timeline) and the award status bar shows `approved`.

> **SoD:** if you were the assigned buyer on this case, do not attempt to approve — the engine blocks it (SOD-05) and logs a `SEC-SOD-HIT` audit. The exception path runs through the Head of Procurement, not around the rule.

### F.2 Delegate or escalate an award decision

1. **Per-decision delegation:** on an approval you hold, open the **"Delegate this decision"** wizard, pick the delegate, and confirm with **"Delegate"**. The delegation is recorded on the approval itself. **[Current]**
2. **Standing delegation (planned absence):** ask the [Head of Procurement](06_head_of_procurement.md) or an administrator to create a **Standing DoA Delegate** record (menu "Standing DoA Delegates" under Governance & Workflow config): delegator → delegate, optional department scope, a date-time window. The matrix substitutes the delegate automatically while the window is open, and the PR shows the delegation basis in plain language. Self-delegation is blocked. **[Current]**
3. **Deadlock:** if SoD exclusions empty the resolved approver set entirely (for example, the only matrix-resolved approver is the requester), the system escalates the decision to the configured escalation pools (default: administrators + Head of Procurement) with a guardian-flagged audit — you do not need to do anything to trigger this. **[Current]** / **[Configuration-dependent]** (pools)
4. **Done when** the substitute decision is recorded under the delegate's own login — decisions are never taken from someone else's session.

### F.3 What you may observe but never drive

- **BAFO (Best and Final Offer):** when the proposal step detects ties, the buyer may run **"Open BAFO Round"**. You see the BAFO history read-only on the award; you never run rounds. **[Current]**
- **No Award:** if the whole exercise should end without award, that is the Head of Procurement's **"No Award"** action (mandatory reason, guardian-flagged); the buyer may later **"Re-Award"** from a no-award or cancelled state. **[Current]** / **[Configuration-dependent]** (authority keys)
- **Cancel:** award cancellation is an administrator action with a mandatory reason (**"Cancel (Admin, reason mandatory)"**), guardian-flagged. **[Current]**
- **Requester/BU acceptance of the recommendation:** the shipped chain is buyer Recommend → chair Endorse → your DoA decision. A separate requester/Business-Unit "acceptance" step of the recommendation does not exist in the current system. **[Not evidenced]**

### F.4 Decide a subcontracting request (committees)

1. **Trigger:** a subcontracting request reaches `pending_approval` with `required_authority` = your committee. For an over-50% request, a high-severity exception-register entry was logged at submission. **[Current]**
2. **Where to open:** **Contracts → "Subcontracting"**; open the request.
3. **What to review:** primary vendor, subcontractor, scope description, **requested %** and **cumulative %** (both frozen at submission — the cumulative figure is the anti-evasion number across all approved subcontracts on the same governing contract); second-tier subcontracting is prohibited and was asserted at submission; the subcontractor passed the eligibility check. **[Current]**
4. **Control checks:** the **"Approve"** button verifies server-side that you are in the resolved authority group; a Procurement Committee member cannot approve an over-50% request (APR-001 names the required authority). **[Current]**
5. **Action:** **"Approve"** (optionally with conditions — unsatisfied conditions surface as blocking work items downstream) or **"Reject"** with a reason.
6. **System result + audit:** state `approved`/`rejected`; decided-by, decided-at and reason stamped; `SUB-APPROVE`/`SUB-REJECT` audit. Downstream, the PO readiness checklist carries a SUBCONTRACT row that fails until the required approval exists. **[Current]**
7. **Next owner:** the buyer (award/PO continues) or Legal (contract consequences).
8. **Correction path:** **"Revoke"** an approved request if the arrangement is misused; actual-use status (`used / not_used / discrepancy`) tracks reality after the fact.
9. **Done when** the request shows `approved` or `rejected` with your identity stamped.

## G. Decision guide

### G.1 Approve / refuse an award

| Situation | Decision | Why |
|---|---|---|
| Lowest compliant bid recommended, evaluation locked, committee approved, budget valid | Approve | All controls green |
| Non-lowest recommendation with a documented justification you find adequate | Approve | The reasoned-override path is legitimate; it is guardian-visible (NTF-132) by design |
| Non-lowest justification thin or missing context | Refuse with reason | Send it back — do not approve and annotate |
| Committee verdict was `rejected` | You will not see it | Recommend is blocked server-side on a rejected verdict **[Current]** |
| Subcontracting over 50% without an approved exception | You will not see it | Submit-for-approval is blocked (THR-001) **[Current]** |
| You were the buyer on the case | Do not decide | SOD-05 blocks; escalate to the Head of Procurement |
| No award should be made at all (market failure, cancelled need) | Route to the Head of Procurement | **"No Award"** is a Head-of-Procurement action (guardian-flagged), not yours **[Current]** / **[Configuration-dependent]** |

### G.2 Recommend vs override (what "override" means here)

There is **no dedicated award-override wizard**. Overriding the system-proposed lowest-compliant basis is done upstream by the buyer via **"Propose Basis"** plus the mandatory non-lowest justification, and it is surfaced to you and the Guardian as an exception. Your lever is Approve/Refuse. **[Current]**

### G.3 Subcontracting bands **[Current]** (threshold values **[Configuration-dependent]**, seeded 30/50)

| Cumulative subcontracting share | Deciding authority |
|---|---|
| ≤ 30% | Head of Procurement |
| > 30% and ≤ 50% | **Procurement Committee** |
| > 50% | **Executive Procurement Committee** (policy exception; exception-register entry logged) |
| Any second-tier subcontracting | Prohibited outright — blocked at submission |

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** the Marketing BU (corporate context) requests media-production services; the sourcing case resolved the **RFQ** route; three quotes came in; the buyer proposed the lowest compliant bidder, "Vendor Alfa", and the chair endorsed. **Starting state:** PR in `evaluation`, award `endorsed`.

**Your actions (Award Approver):**
1. The buyer clicks **"Submit for DoA Approval"**; the PR enters `awarded`; the matrix resolves you (corporate context, mid value band). You receive NTF-102 and see the item under "Waiting for My Approval".
2. Open the PR, then the award in the **Award Center (ZAWD01)**. Confirm: lowest compliant basis, evaluation locked, committee closed `approved`, budget check green.
3. Click **"Claim Approval"** then **"Approve"**.

**Route + why:** RFQ — value band within the RFQ band of the published sourcing configuration. **[Configuration-dependent]**

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Recommend (basis: lowest compliant) | Committee Chair | award `recommended` |
| Chair | Endorse | Buyer | award `endorsed` |
| Buyer | Submit for DoA Approval | **Award Approver** | PR `awarded` |
| **Award Approver** | Approve → `AWD-APPROVED` audit | Legal / Contract Manager | award `approved` (immutable), PR `contracted` |

**Exception loop:** on first review you notice the basis text is empty of delivery terms; you **"Refuse and Return"** with the reason "state delivery terms in the basis of award". The buyer amends and resubmits; you approve the second request.

> **Confidentiality & SoD:** you were not the buyer and not the requester, so no SoD rule fires; you never needed (or had) access to sealed envelope content — you judge the recommendation, not raw bids.

**Final result:** award approved; requester and buyer notified (NTF-107). **Common mistake + recovery:** approving "in principle" by replying to the notification email — nothing moves until the in-system **Approve** is clicked; if you did reply by email, go back and decide in-system; never ask an admin to write the state.

### Example 2 — Event framework call-off

**Scenario facts:** SoundStorm (event context). Site cleaning is covered by an active framework (MSA) with "CleanCo 966"; the PR is executed as a **framework call-off**. CleanCo declares it will subcontract night-shift crews to "NightWorks Ltd" for 35% of the governing contract value.

**Starting state:** call-off confirmed; subcontracting request submitted → `pending_approval`, `required_authority = Procurement Committee` (cumulative 35% sits in the 30–50% band).

**Why the Award Approver is quiet here:** a valid call-off **skips competition, evaluation and the award recommendation** — there is no `beast.award` record to approve. It never skips business approval, budget, DoA at the approval stages, contract coverage or PO authority. **[Current]** Your involvement in this example is as a **Procurement Committee member**.

**Your actions (Procurement Committee):**
1. Open **Contracts → "Subcontracting"**; open the request for CleanCo/NightWorks.
2. Review: requested 35%, cumulative 35% (no prior approved subcontracts on this contract), no second tier, NightWorks passes eligibility.
3. Click **"Approve"**, recording the condition "NightWorks crews badge through MDLBEAST HSE induction".
4. The condition surfaces as a blocking work item downstream; the PO readiness SUBCONTRACT row goes green once the approval exists.

**BU/event context:** the event context drove the operational addendum and event dimensions on the PR — none of which changes the subcontracting bands.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Vendor / Buyer | Subcontract declaration + request Submit (cumulative 35% frozen) | **Procurement Committee** | request `pending_approval` |
| **Procurement Committee** | Approve with condition, `SUB-APPROVE` audit | Buyer / PO Issuer | request `approved` |
| Buyer | PO readiness re-run — SUBCONTRACT row passes | PO Issuer | PO control `ready` |

**Exception loop:** had CleanCo later added a second subcontractor taking the cumulative share to 55%, the new request would freeze at 55% and route to the **Executive Procurement Committee** with a high-severity exception-register entry — the Procurement Committee could not approve it (APR-001).

> **Confidentiality & SoD:** committee members hold no special data access — remember the group grants only subcontract-request write; if you can see wider procurement data it is because of your *other* BEAST role.

**Final result:** call-off PO proceeds with an approved, conditioned 35% subcontract. **Common mistake + recovery:** a committee member with only the committee group reports "I can't see anything in BEAST" — correct: the group implies no baseline access; ask the administrator to grant the appropriate operational role via a role assignment, not to share another user's session.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** a corporate RFQ for staging structures is re-assessed at SAR-multi-million scale and escalates to a formal **tender** with sealed envelopes, a technical and a commercial evaluation committee, and three bidders. The technical floor eliminates one bidder (below 70). After the dual-control commercial opening and ranking, the buyer recommends **the second-lowest** bidder on delivery-risk grounds, with a documented non-lowest justification; the chair endorses. One awarded line carries a declared 52% subcontracting share.

**Starting state:** evaluation `locked`, committee `closed` (approved), award `endorsed` — but **"Submit for DoA Approval" is blocked** (THR-001): 52% exceeds the 50% limit and no Executive Procurement Committee exception exists.

**Actions:**
1. **Executive Procurement Committee:** the subcontracting request (cumulative 52%, `required_authority = Executive Procurement Committee`, exception-register entry logged) is opened from **Contracts → "Subcontracting"** and **approved** with a documented reason. `SUB-APPROVE` audit written.
2. **Buyer:** re-clicks **"Submit for DoA Approval"** — the gate now passes; the PR enters `awarded`.
3. **Award Approver:** reviews the award: non-lowest justification present (NTF-132 exception fired to the Guardian), evaluation math (70 floor, 60/40 weighting) satisfied, budget valid, subcontract exception approved. Clicks **"Approve"**.
4. Award locks `approved`; PR advances to `contracted`.

**Route + why:** tender — top value band of the published sourcing configuration; sealed-envelope and committee controls follow the route's policy floor. **[Configuration-dependent]** (bands) / **[Current]** (controls)

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Submit for DoA blocked (THR-001, 52% subcontract) | **Executive Procurement Committee** | subcontract request `pending_approval` |
| **Exec. Procurement Committee** | Approve exception, reason recorded | Buyer | request `approved` |
| Buyer | Submit for DoA Approval | **Award Approver** | PR `awarded` |
| **Award Approver** | Approve (non-lowest justification reviewed) | Legal / Contract Manager | award `approved`, PR `contracted` |

**Exception loop:** the Award Approver initially refuses — the delivery-risk justification cites no evidence. The buyer attaches the risk assessment document and resubmits; approval follows.

> **Confidentiality & SoD:** the eliminated bidder's commercial envelope stays sealed forever; the Award Approver judges outputs, never raw sealed content. SOD-05 was checked on the approval; the assigned buyer could not have been the approver.

**Final result:** a reasoned non-lowest award, doubly evidenced (justification + guardian exception + EPC subcontract exception). **Common mistake + recovery:** treating the EPC approval as also being the award approval — they are two separate decisions on two records; if the award was approved but the subcontract exception was skipped, the PO readiness SUBCONTRACT row will still block; obtain the exception, never override readiness.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| PR stuck entering `awarded` with **APR-001** | No active approval-matrix row for the award stage/band (all template rows ship inactive) | Administrator/HoP activates the correct matrix rows | [System Administrator](25_system_administrator.md) / [Head of Procurement](06_head_of_procurement.md) | Do not hand-write the PR state |
| **"Submit for DoA Approval"** blocked with **THR-001** naming subcontracting | Declared subcontracting > 50% without an approved EPC exception | Obtain the Executive Procurement Committee exception, then resubmit | Buyer → Exec. Procurement Committee | Do not reduce the declared % to dodge the gate — declarations are frozen and audited |
| Your **Approve** click errors with an SoD message (`SEC-SOD-HIT` audit) | You are the assigned buyer (SOD-05) or the requester (SOD-REQ-APPROVE) | Let another resolved approver decide, or escalate to the Head of Procurement (SOD-05 exception authority) | Award Approver / HoP | Never deactivate the SoD rule to pass one decision |
| Approval request never reached you though you hold the group | Matrix resolves specific rows/pools, not the group at large; or a standing delegate substituted you | Check with the HoP who the matrix resolved; review "Standing DoA Delegates" | HoP / Admin | Do not decide from another user's session |
| Committee member sees no BEAST menus at all | Committee groups imply no baseline access | Grant an operational role via role assignment (audited) | System Administrator | No shared logins |
| Award needs changing after approval | Approved awards are immutable | Head of Procurement **"No Award"** (guardian-flagged) then buyer **"Re-Award"**; or PO-stage change control | HoP / Buyer | Never edit an approved award |
| Cannot decide in time (leave, travel) | — | **"Delegate this decision"** wizard, or a standing DoA delegate arranged via HoP | You / HoP | No email approvals |

## J. Checklists and quick reference

### Start-of-task checklist
- [ ] Open the item from "Waiting for My Approval" / "My Role Workspace" — not from a forwarded email.
- [ ] Confirm which record you are deciding: an **award approval** (PR + award) or a **subcontracting request**.
- [ ] Check you are not the requester or the assigned buyer on this case.

### Before-approve checklist (award)
- [ ] Evaluation `locked`; committee `closed`; verdict not rejected.
- [ ] Basis of award reads coherently; non-lowest choice has a real justification (NTF-132 fired).
- [ ] Budget validation green; allocations 100%.
- [ ] Subcontracting within policy or exception approved.
- [ ] Refusals carry an actionable reason.

### Before-approve checklist (subcontracting)
- [ ] Cumulative % (not just this request's %) sits in my committee's band.
- [ ] No second-tier subcontracting; subcontractor eligible.
- [ ] Conditions, if any, written into the request.

### Handoff checklist
- [ ] After approval: PR shows `contracted`; Legal has the file.
- [ ] After refusal: return reason visible on the PR timeline; buyer notified.

### Confidentiality / SoD checklist
- [ ] I never requested sealed envelope content.
- [ ] I did not approve anything I prepared, bought for, or requested.
- [ ] My decision (and any delegation) is recorded in-system under my own login.

### Status glossary (role-relevant subset)
| Object | State | Meaning |
|---|---|---|
| Award | `draft` | Basis being proposed by the buyer; editable |
| Award | `recommended` | Buyer's recommendation stands; awaiting chair endorsement |
| Award | `endorsed` | Chair endorsed; ready to submit for DoA approval |
| Award | `approved` | Your approval locked it — **immutable** from here |
| Award | `no_award` | Head of Procurement ended the exercise without award (guardian-flagged) |
| Award | `cancelled` | Administrator cancellation with mandatory reason (guardian-flagged) |
| PR (your span) | `evaluation -> awarded -> contracted` | Plus `returned/rejected/cancelled` loops |
| Subcontract request | `draft, pending_approval, approved, rejected` | Plus revoke / breach review after approval |
| Evaluation | `not_started, in_progress, moderation, completed, locked` | Must be `locked` before a recommendation reaches you |

### Escalation contacts (by role)
- Matrix/authority configuration → [Head of Procurement](06_head_of_procurement.md) or [System Administrator](25_system_administrator.md)
- SoD conflicts on an award → [Head of Procurement](06_head_of_procurement.md) (SOD-05 exception authority)
- Suspicious pattern / exception review → [Guardian](23_guardian_compliance.md)
- Contract consequences of an award → [Legal / Contract Manager](17_legal_contract_manager.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
