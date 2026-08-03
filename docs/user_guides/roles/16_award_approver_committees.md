# BEAST PROC Role Guide — Award Approver & Procurement Committees

## A. Guide identity

- **Role name:** Award Approver; and the two collective authority groups, the Procurement Committee and the Executive Procurement Committee.
- **System group mapping:**
  - Your access role in the system is called **Award Approver**. An administrator assigns it. It includes the baseline access every internal BEAST user has.
  - The **Procurement Committee** and **Executive Procurement Committee** roles carry **no other access** with them — see Section C for what that means in practice.
- **Audience:** managers and executives who hold final award authority, and members of the two standing procurement committees who decide subcontracting requests above policy limits.
- **Purpose:** explain how an award reaches you, what to check before approving, how reasoned overrides work, and how the two committees decide subcontracting percentages.
- **Current-state as of 2026-08-02.** Some behavior depends on your site's settings, which an administrator can change. This guide says so wherever that matters.
- **Related roles/aliases:** "award authority", "final approver". Do not confuse the Procurement Committee (a standing authority group) with an **evaluation committee** — the tender scoring body covered in [Committee Member](12_committee_member.md), [Committee Chair](13_committee_chair.md) and [Committee Secretary](14_committee_secretary.md). Neighbouring guides: [Procurement Buyer](04_procurement_buyer.md), [Head of Procurement](06_head_of_procurement.md), [Legal / Contract Manager](17_legal_contract_manager.md).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It carries every purchase from first need to final closure as **one controlled record** — a Purchase Request (PR). Nothing is approved by email. Nothing is bought outside the system. Every decision leaves an audit trail. A requester states a need once. The system then routes the request through approvals, budget clearance, sourcing, tendering, evaluation, award, contract, purchase order (PO), delivery and closeout.

The routing comes from configuration, not fixed code. A workflow decides which stages a request passes through. An approval matrix decides who approves at each approval step, by value band, department and context. Approval authority — who is allowed to approve at this value — is worked out at the moment of each approval; there is no separate authority stage. No-conflict rules — the system never lets one person hold both sides of a sensitive step — block dangerous combinations, such as a requester approving their own request. Every stage owner gets a task with a deadline. Documents, comments, notifications and a tamper-proof audit trail all hang off the same record.

The chain of documents matters. The **PR** captures the need. A **sourcing case** decides the route: framework call-off, direct, RFQ (request for quotation), RFP (request for proposal) or tender. A **tender** collects sealed bids. An **evaluation** scores them. An **award** records the winner. A **contract** — when policy requires one — is signed before the **PO** goes out. **Receipts** prove delivery, and a **closeout** ends the file. Requests carry a business context — corporate (a Business Unit) or event (a festival such as SoundStorm) — and the context changes which controls apply.

The full corporate journey is:

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Award Approver acts across the BEAST PROC journey](published/assets/figures/lifecycle_16.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

Routes can skip stages — a valid framework call-off passes straight through Tendering, Bidding and Evaluation. Requests can also loop back through Returned, Rejected or Cancelled. Event requests may follow a different, shorter journey if your site configures one.

For you specifically: the Award stage is a **protected approval stage**. The recommendation the buyer and committee chair built cannot become a binding award until the approver the system resolves — you — decides in-system. And when a winning vendor wants to subcontract a large share of the work, the decision moves out of individual hands: over 30% cumulative goes to the Procurement Committee, over 50% to the Executive Procurement Committee. Deciding in-system is what makes your decision audited, conflict-checked and permanent.

## C. Role definition

### C.1 Award Approver

- **Mission:** give (or refuse) the final approval that turns an endorsed award recommendation into a binding, unchangeable award.
- **Authority / decision rights:** decide the approval request that opens when a request enters the Award stage. Approving locks the award and moves the request to Contract. Refusing returns the request, and you must give a reason. Who decides each award is worked out per transaction from the approval matrix (value, department, context) — holding the role alone does not put a specific award on your desk; your site's settings decide the details. One important warning: the approval rules ship switched off, as templates. Your site must switch the right ones on. Otherwise, entering the Award stage fails with a message (it mentions APR-001) that means no approver is configured yet.
- **Required inputs:** the endorsed award (lines, amounts, basis of award), the locked evaluation and closed committee decision behind it, the written justification if the recommendation is not the lowest compliant bid, budget validity, and any subcontracting declarations.
- **Outputs / evidence:** your in-system Approve or Refuse decision. The audit trail records who approved and that the award is now unchangeable. The requester and buyer are notified automatically.
- **Visibility:** the "Award Center (ZAWD01)" menu; the approval buttons on the request form; approval requests shown in the standard approvals app. Behind the scenes you can change **award decision fields only** — award lines and BAFO rounds are read-only to you.
- **Restricted info:** nothing beyond normal staff visibility is added. Sealed commercial envelopes of non-qualified bidders stay sealed forever, whatever your role.
- **Never-do:** approve outside the system; approve your own request (the system blocks this); edit award lines to "fix" a recommendation (send it back to the buyer instead); ask an administrator to force the state.
- **No-conflict boundaries:**
  - **The buyer cannot give the final award approval.** A built-in no-conflict rule checks the audit trail and blocks the person recorded as the assigned buyer from approving the award. The Head of Procurement can grant an exception.
  - **The requester cannot approve.** A built-in rule removes the requester from every approver list, including the award step. If that leaves nobody, the decision escalates to configured backup approvers and the Guardian is alerted. An administrator can switch this rule off — check with your administrator.
  - The system re-checks authority and the no-conflict rules itself before anything moves. The screen is only a view; the checks are real.
- **Upstream handoffs:** [Procurement Buyer](04_procurement_buyer.md) recommends; [Committee Chair](13_committee_chair.md) endorses; either submits the award for your approval.
- **Downstream handoffs:** [Legal / Contract Manager](17_legal_contract_manager.md) (Contract stage), then [PO Issuer](18_po_issuer.md).
- **Delegation/backup:** delegate a single decision with the **"Delegate this decision"** button on an approval you hold. For planned absence, the Head of Procurement or an administrator sets up a standing delegation that substitutes you within a date window.

### C.2 Procurement Committee & Executive Procurement Committee (collective groups)

- **Mission:** decide subcontracting requests whose **cumulative** share of the governing contract value goes over the policy limits: over 30% and up to 50% → Procurement Committee; over 50% → Executive Procurement Committee (a policy exception). At or below 30% the Head of Procurement decides. The limits ship as 30 and 50; your site can change them.
- **What the roles actually grant — read this honestly:**
  - Each committee role grants exactly **one right**: read and edit the subcontracting request (no creating, no deleting).
  - Each role unlocks exactly **one menu** — "Subcontracting" under Contracts — plus visibility of the Award menu.
  - **Neither role includes baseline BEAST access.** Someone who holds only a committee role cannot use BEAST at all. Committee membership is an extra badge on a user who already holds another BEAST role (for example Business Approver or Head of Procurement). If a committee member cannot see any BEAST menus, that is why.
- **Authority mechanism:** when a subcontracting request is submitted, the system freezes the requested and cumulative percentages and stamps which authority must decide (Head of Procurement / Procurement Committee / Executive Procurement Committee). The **Approve** button then checks for itself that you belong to the required group. Your site's settings can redirect which group holds each authority; the shipped groups are the default. The approval records who decided, when, and why.
- **One person clicks:** the system records a single deciding user per request. Convening the committee, quorum and minutes happen outside the system. We could not confirm any in-system meeting record — the system evidences the decision, not the meeting.
- **Never-do:** approve a request routed to a higher authority — the system blocks it with a message (it mentions APR-001) naming the required authority. Never decide without a documented reason where conditions apply.
- **Policy items NOT live:** the policy says the Procurement Committee ratifies emergency purchases after the fact. That step is planned but not available yet — do not treat committee membership as covering emergency ratification in-system.
- **Membership:** decided by the business. Membership is normally granted through dated role assignments, and every grant is audited.

## D. My work and navigation

How work reaches you:

1. **Approval requests (Award Approver).** When a request enters the Award stage, the system opens an approval request. On the request form you see **"Claim Approval"**, **"Approve"** and **"Refuse"** when the decision is yours to take. The Command Center (menu **"Command Center (ZHOME)"** under Reporting) shows the tile **"Waiting for My Approval"**. Approvers are notified automatically.
2. **Tasks.** Stage tasks land in **"My Role Workspace"** (top-level menu) with **"Claim"** / **"Complete"** buttons and a deadline clock. Notifications appear under **"My Notifications"**.
3. **Award records.** Menu **BEAST PROC → Award → "Award Center (ZAWD01)"** lists awards. This menu is visible to award approvers, buyers, category managers, both committees, the Head of Procurement, the Guardian and administrators.
4. **Subcontracting requests (committees).** Menu **BEAST PROC → Contracts → "Subcontracting"**. Buttons on the request: **"Submit"**, **"Approve"**, **"Reject"**, **"Revoke"**. The status bar shows Draft, Pending Approval, Approved.

Finding a record: search the Award Center by award reference or PR reference. A request's award is reachable from the request form. Menus only control what you see — the system enforces permissions regardless.

> **Control note:** there is no separate "award approval inbox" beyond the standard approval screens. If you expect an award and see nothing, ask whether an approval rule for the Award stage is switched on. With none active, the stage itself fails with the APR-001 message.


### What it looks like

![An award decision — the recommendation, its basis, and the approval chain](published/assets/screens/award_form.png)

*Screenshot — An award decision — the recommendation, its basis, and the approval chain.*

*All screenshots come from a demonstration system — names, numbers and records are sample data; your screen will show your own.*

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Evaluation | Watching only — the committee's verdict and ranking will become the basis of the award | None (read) | — | — | Buyer / Chair | — | — |
| Award (protected approval) | The system resolved me as the approver for this value and context | **Approve** or **Refuse** the approval request | Basis of award; non-lowest justification; committee closed and verdict not rejected; budget valid; subcontracting within policy | Decision recorded in the audit trail; award unchangeable; requester and buyer notified | [Legal / Contract Manager](17_legal_contract_manager.md) (Contract) | **Refuse** returns the request with a mandatory reason; the people affected are notified | No deadline is set on this step by default; where deadlines exist, the standard warning and escalation notices apply — your site's settings decide |
| Award / Contract / Purchase Order (subcontract decisions) | A subcontracting request's cumulative share landed in my committee's band | **Approve** / **Reject** the subcontracting request | Cumulative share against the limit; no second-tier subcontracting; subcontractor eligible; conditions written down | Decision fields stamped and audited | Buyer / Legal continue the file | **Reject** with a reason; **Revoke** later if the arrangement is misused | No deadline set by default |
| Contract → Closed | Watching only | None | — | — | Legal, PO Issuer, Receiver, Closeout | — | — |

**Not applicable to this role:** Draft, Submitted, Business Review, Budget Check, Approved, Sourcing, Tendering, Bidding — nothing reaches the Award Approver or the committees in these stages. Business and budget approvals belong to the [Business Approver](02_business_approver_department_head.md) and [Budget Approver (FP&A)](03_budget_approver_fpa.md).

## F. Step-by-step operating guide

The controls in this section, at a glance:

![How the system finds the right approver from configuration at decision time](published/assets/figures/fig_approval_resolution.svg)

*Figure — How the system finds the right approver from configuration at decision time.*


### F.1 Approve or refuse an award (Award stage)

The chain **before** your decision, so you know what you are signing:

| Step | Actor | Action |
|---|---|---|
| 1 | System / Buyer | **"Propose Basis"** or **"Propose (Lowest Compliant)"** fills the award lines (ties detected, a BAFO round suggested) |
| 2 | Buyer | **"Recommend"** — blocked unless the evaluation is locked, the committee closed with a verdict other than rejected, allocations total 100%, every line is a qualified invitee, budget and financial coding are valid, and any non-lowest choice carries a written justification |
| 3 | Committee Chair | **"Endorse"** or **"Return to Buyer"** with a mandatory note |
| 4 | Buyer or Chair | **"Submit for DoA Approval"** — moves the request into the Award approval stage |

Your steps:

1. **Trigger:** a notification arrives and the item appears under "Waiting for My Approval". A stage task may also appear in "My Role Workspace".
2. **Where to open:** the request form (the approval buttons live there), and the award record via **Award → "Award Center (ZAWD01)"**.
3. **What to review:**
   - Award lines, vendors, amounts, and the **basis of award** text.
   - Whether the recommendation is the lowest compliant bid. If not, a written **non-lowest justification** must exist (the system blocked the recommendation without one), and the Guardian was automatically alerted to the exception.
   - The evaluation result: the technical pass floor is 70/100 and the combined weighting is 60% technical / 40% commercial. These are frozen policy values; each tender snapshots its threshold when released, so check your site's settings if in doubt.
   - Subcontracting: an award cannot even be submitted for your approval while any line declares more than 50% subcontracting without an approved Executive Procurement Committee exception. The system blocks it with a message (it mentions THR-001).
4. **Control checks (automatic, on your decision):** the system re-checks your authority and runs the no-conflict rules — the assigned buyer is blocked, and the requester is excluded from the approver list.
5. **Action:** click **"Approve"**, or **"Refuse"** (this opens the refusal window — button **"Refuse and Return"**, reason required).
6. **Required reason/comment:** a refusal reason is mandatory. Approval needs no free text — the decision itself is the record.
7. **System result + audit:** approval locks the award (it becomes unchangeable), adjusts the budget reservation to the award amount, writes the audit entry, notifies the requester and buyer, and moves the request to Contract.
8. **Next owner:** [Legal / Contract Manager](17_legal_contract_manager.md).
9. **Correction/return/refusal/escalation:** refusal returns the request with your reason, and the people affected are notified. The buyer may later **"Re-Award"** after a No Award. If you cannot decide, use **"Delegate this decision"** — never share your login.
10. **Done when** the request shows Contract (or your refusal is visible on the timeline) and the award status bar shows Approved.

> **No-conflict rule:** if you were the assigned buyer on this case, do not try to approve. The system blocks it and logs the attempt. The exception path runs through the Head of Procurement — not around the rule.

### F.2 Delegate or escalate an award decision

1. **Per-decision delegation:** on an approval you hold, open the **"Delegate this decision"** window, pick the delegate, and confirm with **"Delegate"**. The delegation is recorded on the approval itself.
2. **Standing delegation (planned absence):** ask the [Head of Procurement](06_head_of_procurement.md) or an administrator to create a **Standing DoA Delegate** record (menu "Standing DoA Delegates" under Governance & Workflow config): who delegates to whom, an optional department scope, and a date window. The system substitutes the delegate automatically while the window is open, and the request shows the delegation in plain language. You cannot delegate to yourself.
3. **Deadlock:** if the no-conflict rules empty the approver list entirely — for example, the only resolved approver is the requester — the system escalates the decision to the configured backup approvers (by default administrators plus the Head of Procurement) and alerts the Guardian. You do nothing to trigger this.
4. **Done when** the substitute decision is recorded under the delegate's own login. Decisions are never taken from someone else's session.

### F.3 What you may observe but never drive

- **BAFO (Best and Final Offer):** when the proposal step detects ties, the buyer may run **"Open BAFO Round"**. You see the BAFO history read-only on the award. You never run rounds.
- **No Award:** if the whole exercise should end without an award, that is the Head of Procurement's **"No Award"** action (reason mandatory, Guardian alerted). The buyer may later **"Re-Award"** from a no-award or cancelled state. Your site's settings decide who holds this authority.
- **Cancel:** cancelling an award is an administrator action with a mandatory reason, and the Guardian is alerted.
- **Requester/BU acceptance of the recommendation:** the shipped chain is buyer Recommend → chair Endorse → your decision. We could not confirm any separate requester or Business-Unit "acceptance" step in the current system.

### F.4 Decide a subcontracting request (committees)

1. **Trigger:** a subcontracting request reaches Pending Approval with your committee stamped as the required authority. For an over-50% request, a high-severity entry went into the exception register at submission.
2. **Where to open:** **Contracts → "Subcontracting"**; open the request.
3. **What to review:** primary vendor, subcontractor, scope description, **requested %** and **cumulative %**. Both were frozen at submission — the cumulative figure counts all approved subcontracts on the same governing contract, so it cannot be dodged by splitting requests. Second-tier subcontracting (a subcontractor subcontracting onward) is prohibited and was declared absent at submission. The subcontractor passed the eligibility check.
4. **Control checks:** the **"Approve"** button checks for itself that you are in the required authority group. A Procurement Committee member cannot approve an over-50% request — the system shows a message (it mentions APR-001) naming the required authority.
5. **Action:** **"Approve"** (optionally with conditions — unmet conditions surface as blocking work items downstream) or **"Reject"** with a reason.
6. **System result + audit:** the request moves to Approved or Rejected. Who decided, when and why are stamped and audited. Downstream, the purchase-order readiness checklist has a subcontracting row that stays red until the required approval exists.
7. **Next owner:** the buyer (award and PO continue) or Legal (contract consequences).
8. **Correction path:** **"Revoke"** an approved request if the arrangement is misused. Actual use (used / not used / discrepancy) is tracked after the fact.
9. **Done when** the request shows Approved or Rejected with your identity stamped.

## G. Decision guide

### G.1 Approve / refuse an award

| Situation | Decision | Why |
|---|---|---|
| Lowest compliant bid recommended, evaluation locked, committee approved, budget valid | Approve | All controls green |
| Non-lowest recommendation with a documented justification you find adequate | Approve | The reasoned-override path is legitimate; the Guardian sees it by design |
| Non-lowest justification thin or missing context | Refuse with reason | Send it back — do not approve and annotate |
| Committee verdict was Rejected | You will not see it | The system blocks the recommendation on a rejected verdict |
| Subcontracting over 50% without an approved exception | You will not see it | Submission for approval is blocked (the THR-001 message) |
| You were the buyer on the case | Do not decide | The no-conflict rule blocks it; escalate to the Head of Procurement |
| No award should be made at all (market failure, cancelled need) | Route to the Head of Procurement | **"No Award"** is a Head-of-Procurement action (Guardian alerted), not yours |

### G.2 Recommend vs override (what "override" means here)

There is **no dedicated award-override tool**. Overriding the system-proposed lowest-compliant basis happens upstream: the buyer uses **"Propose Basis"** plus the mandatory non-lowest justification, and the exception is surfaced to you and the Guardian. Your lever is Approve or Refuse.

### G.3 Subcontracting bands

The limits ship as 30 and 50; your site can configure the values.

| Cumulative subcontracting share | Deciding authority |
|---|---|
| ≤ 30% | Head of Procurement |
| > 30% and ≤ 50% | **Procurement Committee** |
| > 50% | **Executive Procurement Committee** (policy exception; logged in the exception register) |
| Any second-tier subcontracting | Prohibited outright — blocked at submission |

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** the Marketing Business Unit (corporate context) requests media-production services. The sourcing case resolved the **RFQ** route. Three quotes came in. The buyer proposed the lowest compliant bidder, "Vendor Alfa", and the chair endorsed. **Starting state:** request in Evaluation, award Endorsed.

**Your actions (Award Approver):**
1. The buyer clicks **"Submit for DoA Approval"**. The request enters the Award stage and the system resolves you as approver (corporate context, mid value band). You get a notification and see the item under "Waiting for My Approval".
2. Open the request, then the award in the **Award Center (ZAWD01)**. Confirm: lowest compliant basis, evaluation locked, committee closed and approved, budget check green.
3. Click **"Claim Approval"** then **"Approve"**.

**Route + why:** RFQ — the value sits in the RFQ band of your site's published sourcing settings.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Recommend (basis: lowest compliant) | Committee Chair | award Recommended |
| Chair | Endorse | Buyer | award Endorsed |
| Buyer | Submit for DoA Approval | **Award Approver** | request in Award |
| **Award Approver** | Approve — decision audited | Legal / Contract Manager | award Approved (unchangeable), request in Contract |

**Exception loop:** on first review you notice the basis text says nothing about delivery terms. You click **"Refuse and Return"** with the reason "state delivery terms in the basis of award". The buyer amends and resubmits; you approve the second request.

> **Confidentiality & no-conflict:** you were not the buyer and not the requester, so no rule fires. You never needed (or had) access to sealed envelope content — you judge the recommendation, not raw bids.

**Final result:** award approved; requester and buyer notified automatically. **Common mistake + recovery:** approving "in principle" by replying to the notification email — nothing moves until the in-system **Approve** is clicked. If you replied by email, go back and decide in-system. Never ask an administrator to write the state.

### Example 2 — Event framework call-off

**Scenario facts:** SoundStorm (event context). Site cleaning is covered by an active framework agreement (MSA — a master services agreement) with "CleanCo 966". The request runs as a **framework call-off** — a purchase drawn down under that agreement. CleanCo declares it will subcontract night-shift crews to "NightWorks Ltd" for 35% of the governing contract value.

**Starting state:** call-off confirmed; subcontracting request submitted → Pending Approval, required authority: Procurement Committee (35% sits in the 30–50% band).

**Why the Award Approver is quiet here:** a valid call-off **skips competition, evaluation and the award recommendation** — there is no award to approve. It never skips business approval, budget, approval authority at the approval steps, contract coverage or PO authority. Your involvement in this example is as a **Procurement Committee member**.

**Your actions (Procurement Committee):**
1. Open **Contracts → "Subcontracting"**; open the request for CleanCo/NightWorks.
2. Review: requested 35%, cumulative 35% (no prior approved subcontracts on this contract), no second tier, NightWorks passes eligibility.
3. Click **"Approve"**, recording the condition "NightWorks crews badge through MDLBEAST HSE induction".
4. The condition becomes a blocking work item downstream. The PO readiness subcontracting row turns green once the approval exists.

**BU/event context:** the event context drove the operational addendum and event coding on the request — none of which changes the subcontracting bands.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Vendor / Buyer | Subcontract declaration + request submitted (35% frozen) | **Procurement Committee** | request Pending Approval |
| **Procurement Committee** | Approve with condition, decision audited | Buyer / PO Issuer | request Approved |
| Buyer | PO readiness re-run — subcontracting row passes | PO Issuer | PO control Ready |

**Exception loop:** had CleanCo later added a second subcontractor taking the cumulative share to 55%, the new request would freeze at 55% and route to the **Executive Procurement Committee**, with a high-severity exception-register entry. The Procurement Committee could not approve it — the system would refuse with the APR-001 message.

> **Confidentiality & no-conflict:** committee members get no special data access — remember, the role only grants editing of subcontract requests. If you can see wider procurement data, that comes from your *other* BEAST role.

**Final result:** the call-off PO proceeds with an approved, conditioned 35% subcontract. **Common mistake + recovery:** a member holding only the committee role reports "I can't see anything in BEAST". That is correct behavior — the role includes no baseline access. Ask the administrator to grant a proper operational role through a role assignment, never to share another user's session.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** a corporate RFQ for staging structures is re-assessed at multi-million-riyal scale and escalates to a formal **tender** with sealed envelopes, a technical and a commercial evaluation committee, and three bidders. The technical floor eliminates one bidder (below 70). After the dual-control commercial opening and ranking, the buyer recommends **the second-lowest** bidder on delivery-risk grounds, with a written non-lowest justification. The chair endorses. One awarded line declares a 52% subcontracting share.

**Starting state:** evaluation locked, committee closed (approved), award Endorsed — but **"Submit for DoA Approval" is blocked** with the THR-001 message: 52% exceeds the 50% limit and no Executive Procurement Committee exception exists.

**Actions:**
1. **Executive Procurement Committee:** the subcontracting request (cumulative 52%, exception-register entry logged) is opened from **Contracts → "Subcontracting"** and **approved** with a documented reason. The decision is audited.
2. **Buyer:** clicks **"Submit for DoA Approval"** again — the gate now passes; the request enters the Award stage.
3. **Award Approver:** reviews the award: non-lowest justification present (the Guardian was alerted), evaluation math satisfied (70 floor, 60/40 weighting), budget valid, subcontract exception approved. Clicks **"Approve"**.
4. The award locks as Approved; the request moves to Contract.

**Route + why:** tender — top value band of your site's published sourcing settings. Sealed-envelope and committee controls follow the route's policy floor.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Submit for DoA blocked (THR-001 message, 52% subcontract) | **Executive Procurement Committee** | subcontract request Pending Approval |
| **Exec. Procurement Committee** | Approve exception, reason recorded | Buyer | request Approved |
| Buyer | Submit for DoA Approval | **Award Approver** | request in Award |
| **Award Approver** | Approve (non-lowest justification reviewed) | Legal / Contract Manager | award Approved, request in Contract |

**Exception loop:** the Award Approver initially refuses — the delivery-risk justification cites no evidence. The buyer attaches the risk assessment document and resubmits; approval follows.

> **Confidentiality & no-conflict:** the eliminated bidder's commercial envelope stays sealed forever. The Award Approver judges outputs, never raw sealed content. The buyer no-conflict rule was checked on the approval — the assigned buyer could not have been the approver.

**Final result:** a reasoned non-lowest award, doubly evidenced (justification + Guardian alert + committee subcontract exception). **Common mistake + recovery:** treating the committee's approval as also being the award approval — they are two separate decisions on two records. If the award was approved but the subcontract exception was skipped, the PO readiness subcontracting row still blocks. Obtain the exception; never override readiness.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| Request stuck entering the Award stage with the APR-001 message | No approval rule for the award step is switched on (all shipped rules start switched off) | An administrator or the Head of Procurement activates the correct approval rules | [System Administrator](25_system_administrator.md) / [Head of Procurement](06_head_of_procurement.md) | Do not hand-write the request's state |
| **"Submit for DoA Approval"** blocked with the THR-001 message naming subcontracting | Declared subcontracting over 50% without an approved Executive Committee exception | Obtain the Executive Procurement Committee exception, then resubmit | Buyer → Exec. Procurement Committee | Do not reduce the declared % to dodge the gate — declarations are frozen and audited |
| Your **Approve** click fails with a no-conflict message | You are the assigned buyer or the requester on this case | Let another resolved approver decide, or escalate to the Head of Procurement (who holds the exception authority) | Award Approver / Head of Procurement | Never switch off a no-conflict rule to pass one decision |
| An approval never reached you though you hold the role | The rules resolve specific people or pools, not the role at large; or a standing delegate substituted you | Ask the Head of Procurement who was resolved; review "Standing DoA Delegates" | Head of Procurement / Admin | Do not decide from another user's session |
| Committee member sees no BEAST menus at all | Committee roles include no baseline access | Grant an operational role via a role assignment (audited) | System Administrator | No shared logins |
| Award needs changing after approval | Approved awards cannot be changed | Head of Procurement runs **"No Award"** (Guardian alerted), then the buyer runs **"Re-Award"**; or use PO-stage change control | Head of Procurement / Buyer | Never edit an approved award |
| Cannot decide in time (leave, travel) | — | **"Delegate this decision"**, or a standing delegate arranged via the Head of Procurement | You / Head of Procurement | No email approvals |

## J. Checklists and quick reference

### Start-of-task checklist
- [ ] Open the item from "Waiting for My Approval" / "My Role Workspace" — not from a forwarded email.
- [ ] Confirm which record you are deciding: an **award approval** or a **subcontracting request**.
- [ ] Check you are not the requester or the assigned buyer on this case.

### Before-approve checklist (award)
- [ ] Evaluation locked; committee closed; verdict not Rejected.
- [ ] Basis of award reads coherently; a non-lowest choice has a real justification (the Guardian was alerted).
- [ ] Budget check green; allocations total 100%.
- [ ] Subcontracting within policy, or the exception approved.
- [ ] Refusals carry a reason the buyer can act on.

### Before-approve checklist (subcontracting)
- [ ] The cumulative % (not just this request's %) sits in my committee's band.
- [ ] No second-tier subcontracting; subcontractor eligible.
- [ ] Conditions, if any, written into the request.

### Handoff checklist
- [ ] After approval: the request shows Contract; Legal has the file.
- [ ] After refusal: your reason is visible on the request timeline; the buyer is notified.

### Confidentiality / no-conflict checklist
- [ ] I never asked for sealed envelope content.
- [ ] I did not approve anything I prepared, bought for, or requested.
- [ ] My decision (and any delegation) is recorded in-system under my own login.

### Status glossary (role-relevant subset)
| Object | State | Meaning |
|---|---|---|
| Award | Draft | Basis being proposed by the buyer; still editable |
| Award | Recommended | Buyer's recommendation stands; awaiting chair endorsement |
| Award | Endorsed | Chair endorsed; ready to submit for final approval |
| Award | Approved | Your approval locked it — **unchangeable** from here |
| Award | No Award | Head of Procurement ended the exercise without an award (Guardian alerted) |
| Award | Cancelled | Administrator cancellation with a mandatory reason (Guardian alerted) |
| Request (your span) | Evaluation → Award → Contract | Plus the Returned / Rejected / Cancelled loops |
| Subcontract request | Draft, Pending Approval, Approved, Rejected | Plus revoke or breach review after approval |
| Evaluation | Not Started, In Progress, Moderation, Completed, Locked | Must be Locked before a recommendation reaches you |

### Escalation contacts (by role)
- Approval rules / authority configuration → [Head of Procurement](06_head_of_procurement.md) or [System Administrator](25_system_administrator.md)
- No-conflict clashes on an award → [Head of Procurement](06_head_of_procurement.md) (holds the exception authority)
- Suspicious pattern / exception review → [Guardian](23_guardian_compliance.md)
- Contract consequences of an award → [Legal / Contract Manager](17_legal_contract_manager.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
