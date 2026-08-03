# BEAST PROC Role Guide — Vendor Performance Owner

## A. Guide identity

- **Role name:** Vendor Performance Owner (VPO).
- **System group mapping:** your access role in the system is called **Vendor Performance Owner**. An administrator assigns it, together with the baseline user access everyone has.
- **Audience:** the procurement staff member(s) accountable for measuring vendor performance, running improvement plans, maintaining vendor performance data, and feeding restriction recommendations to the Head of Procurement.
- **Purpose:** explain what the VPO measures, approves and proposes — and what the VPO explicitly may **not** decide (restrictions are decided and lifted only by the [Head of Procurement](06_head_of_procurement.md)).
- **Current-state as of 2026-08-02.** This guide describes the system as it works today. Some policy features — notably the 5-band vendor performance ratings and the Tier 1–4 vendor classification — are planned but not available yet, and must not be treated as live.
- **Related roles/aliases:** sometimes called "supplier performance manager". Related: [Goods Receiver & Closeout](19_goods_receiver_closeout.md) (receipts and non-conformances are your raw material), [Procurement Buyer](04_procurement_buyer.md) (starts and confirms vendor qualification), [Category Manager](05_category_manager.md) (the catalogue side of vendor data), [Head of Procurement](06_head_of_procurement.md) (restriction decisions).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It runs each business need as **one controlled record** — a Purchase Request (PR, "the request") — from intake to closure: request → business approval → budget clearance → sourcing → (tender → evaluation → award, when competitive) → contract → purchase order (PO) → delivery → closeout. Everything that matters is done in-system, because the system is what enforces the rules. It owns the stages; an approval setup and approval authority rules decide who approves at each value; no-conflict rules — the system never lets one person hold both sides of a sensitive step — stop conflicting duties landing on one person; and tasks, notifications, documents and a permanent, uneditable history keep every decision owned and provable.

The one need takes different shapes along the way: the request, the buyer's **sourcing case**, possibly a **tender** with sealed bids, an **evaluation** and **award**, a **contract**, a **PO**, then **receipts** and a **procurement closure**. Each request belongs to either the corporate world of a Business Unit (BU) or to an **event** (a festival such as SoundStorm) with its own financial details.

The standard corporate journey is:

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Vendor Performance Owner acts across the BEAST PROC journey](published/assets/figures/lifecycle_20.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

(Requests can also loop through Returned, Rejected or Cancelled. Direct and framework routes pass through the middle stages without a tender.)

**Your seat is the feedback loop around this spine.** While others move a single request forward, you look *across* requests at the vendors themselves: scorecards triggered by milestones, events, quarters, anniversaries, PO closures, serious non-conformances or a deliberate review; rolling scores; improvement plans; and the vendor profile's qualification and classification data. Your outputs decide whether a vendor keeps flowing smoothly into future competitions — and your evidence is what allows the Head of Procurement to restrict or suspend a vendor with a defensible record. Acting in-system matters because performance history influences future sourcing: an opinion in a hallway changes nothing; an approved scorecard is part of the governed record.

## C. Role definition

**Mission:** measure vendor performance objectively against governed KPI templates, convert poor performance into structured improvement plans, keep vendor performance data current, and place well-evidenced restriction proposals in front of the Head of Procurement.

**Authority / decision rights:**
- Create and maintain **vendor scorecards** and their lines; **approve** submitted scorecards. A no-conflict rule applies: you can never approve a scorecard you scored yourself.
- Create and maintain **KPI templates** and their lines (the measurement definitions).
- Update the **vendor profile** (performance-related data; also the **Renew Qualification** action).
- Run **improvement plans** end-to-end.
- Own the performance gates in delivery closeout: the closure checklist requires an **approved** closure scorecard while that requirement is switched on (it is on in the standard setup; your site can change it), and certain non-conformance closing actions are reserved to your role.
- **Propose** — never impose — restriction. An improvement plan can end with "escalate for restriction", which only ever *proposes*. The restriction decision (**Restrict / Suspend**) and its reversal (**Lift Restriction**) belong to the Head of Procurement, through a dedicated decision screen. The system **never restricts a vendor automatically**, even on a critical failure — that is deliberate: an alert plus a mandatory human decision replaces auto-suspension.

**Required inputs:** certified receipts and delivery history, non-conformance records (you can read them), closed POs, tender and award context, KPI templates, vendor acknowledgements on improvement plans.

**Outputs / evidence:** approved scorecards (weights totalling 100, reasons required on scores), rolling scores, improvement plans with recorded outcomes, updated vendor classification data, restriction proposals with evidence.

**Visibility:** the **Vendors** menu and its children (Vendor Master & Qualification, Vendor Scorecards, Improvement Plans, KPI Templates, Vendor Catalogues, Catalogue Imports) are visible to the VPO, Category Manager, Buyer, Head of Procurement, Guardian and administrators. The Command Center tile **"Suppliers & Contracts"** includes your role. You can read non-conformances but you do not own the receiving flow.

**Restricted info:** no access to sealed bid content, evaluation scoring internals, budget workspaces or system settings. KPI templates are performance configuration — requesters deliberately cannot see them; treat their content as internal.

**Never do:**
- Never approve a scorecard you scored — the system refuses (no-conflict rule).
- Never present a restriction as decided — you propose; the Head of Procurement decides, and is the only role that lifts restrictions.
- Never score without reasons, or with weights that don't total 100 — the system refuses.
- Never edit vendor master or qualification facts to "help" a vendor pass a gate. Qualification actions are governed: the Buyer starts and confirms qualification; you renew it.
- Never treat the low-score flag as an automatic sanction — it gently flags that an improvement plan is due, nothing else.

**No-conflict boundaries:** the scorer and the approver of a scorecard must be different people; the person who proposes a restriction (you) is never the person who decides it (the Head of Procurement).

**What I decide vs what others decide:**

| Decision | Mine? | Whose |
|---|---|---|
| Scorecard approval | Yes (if I didn't score it) | — |
| KPI template content/publication | Yes | (policy weights are governed values) |
| Improvement plan lifecycle and outcome | Yes | — |
| Qualification renewal | Yes (**Renew Qualification**) | Initial qualification: Buyer |
| Restrict / suspend a vendor | **No — propose only** | Head of Procurement |
| Lift a restriction | **No** | Head of Procurement only |
| Close the procurement file | No (my scorecard is a prerequisite) | Closeout Approver |
| Receipt / non-conformance facts | No (read only) | Goods Receiver |

**Handoffs.** Upstream: [Goods Receiver & Closeout](19_goods_receiver_closeout.md) (certified receipts and non-conformances — closing a major or critical one automatically creates a serious-failure scorecard in your queue) and Buyers (qualification, awards). Downstream: [Head of Procurement](06_head_of_procurement.md) (restriction decisions), the Closeout Approver (your approved closure scorecard unblocks file closure), and future sourcing (performance history informs invitations).

**Delegation/backup:** there is no VPO-specific stand-in arrangement. Backup is a governed role assignment — dated, recorded, and requiring a reason when delegated.

## D. My work and navigation

How work reaches you:

1. **My Role Workspace** — role tasks with **Claim** / **Complete** (plus fallback to-do activities).
2. **My Notifications** — in-app notifications by default; e-mail is a setting your site can turn on. Alerts about critical non-conformances go to the Head of Procurement; expect to be looped in operationally.
3. Menu **Vendors**:
   - **Vendor Master & Qualification** — vendor profiles: qualification status, restriction, classification.
   - **Vendor Scorecards** — your main worklist; scorecards arrive from triggers: milestone, event, quarterly, anniversary, PO closure, serious non-conformance, or a deliberate review.
   - **Improvement Plans** — the plans you run.
   - **KPI Templates** — measurement definitions (Draft → Published → Locked).
   - **Vendor Catalogues** / **Catalogue Imports** — vendor-maintained catalogue data (mainly Category Manager and Buyer territory; you have visibility).
4. Command Center: the tile **"Suppliers & Contracts"** opens the vendor list. A dedicated Suppliers & Contracts *workspace* with performance dashboards is planned but not available yet.
5. **Delivery & Closure → Non-Conformance** is not in your menu set by default; you read non-conformance records from linked scorecards and vendor forms (your access allows reading).

**Finding a record:** scorecards filter by vendor, trigger and status; profiles by name, qualification status or classification; plans by vendor and status.

**Scorecard triggers — what creates work for me:**

| Trigger | Fired by | Typical urgency |
|---|---|---|
| PO closure | Delivery closeout wanting its scorecard | High — a Closeout Approver is blocked until it is approved |
| Serious non-conformance | Closing a major or critical non-conformance | High — evidence is fresh; score promptly |
| Milestone | A delivery-plan milestone completing | Normal |
| Event | An event concluding | Normal — batch with post-event reviews |
| Quarterly / anniversary | Calendar cadence | Plan ahead |
| Manual | A deliberate review (yours or requested) | As agreed |

## E. Role stage map

Your work is mostly *across* transactions; per-request stages where you act or observe:

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Sourcing / Tendering (observe) | Buyers check vendor standing before inviting | None mandatory; keep profiles current | Qualification current, restriction accurate, performance history complete | Up-to-date vendor profile | Buyer / Tender Admin | — | — |
| Award / Contract (observe) | A new engagement begins; the performance baseline starts | Make sure a KPI template exists for the category or engagement type | Published template, weights = 100 | Published KPI template | — | — | — |
| Delivery | Receipts and non-conformances generate performance facts; closing a major or critical non-conformance creates a serious-failure scorecard | Score or assign the scoring; approve submitted scorecards (never your own) | Reasons on scores; weights 100; evidence for serious failures | Approved scorecard; rolling score updated | Goods Receiver (ongoing), me | Return an unsupported scorecard to the scorer for rework — there is no dedicated reject button that we could confirm in the current system | No standard deadline — your site's settings decide |
| Delivery → Closed (the closure gate I own) | The closure checklist requires an approved closure scorecard | Complete and approve the closure scorecard promptly | The same scorecard controls | Approved closure scorecard | Closeout Approver | The closure stays Blocked until it is approved | Timing pressure comes from the Closeout Approver |
| Post-closure / continuous | Quarterly, anniversary and event triggers; a rolling score below the low-score threshold (the standard value is 60) gently flags an improvement plan | Run improvement plans; conclude each with an outcome; propose restriction where warranted | Vendor acknowledgement recorded; review evidence | Plan outcome: resolved / extended / escalate for restriction (a proposal only) | Head of Procurement (restriction decision) | A failed plan → an escalation proposal | — |

**Not applicable:** Draft through Budget Check (intake, approval, funding), Bidding and Evaluation scoring (evaluators and committees — vendor *performance* history is not a tender evaluation input you control), PO issuance, receipt certification.

## F. Step-by-step operating guide

The controls in this section, at a glance:

![From issued PO to a closed, frozen procurement file](published/assets/figures/fig_delivery_close.svg)

*Figure — From issued PO to a closed, frozen procurement file.*


### F0. Know the vendor record you are working on

1. **Where:** **Vendors → Vendor Master & Qualification**, the vendor profile.
2. **Read the three status lines before any scoring or plan decision:**
   - **Qualification:** Unqualified / In Progress / Qualified / Expired — this decides tender eligibility; an expired vendor cannot be invited.
   - **Restriction:** None / Restricted / Suspended — decided by the Head of Procurement; blocks sourcing eligibility.
   - **Classification:** Preferred / Approved / Improvement Plan / Restricted / Suspended / Removal Recommended — a descriptive record that should follow real decisions and plans, never precede them.
3. **Check history:** approved scorecards, rolling score, open improvement plans, linked non-conformances.
4. **Done when** you can state the vendor's current standing in one sentence, with the records that prove it.

> **Control note:** the profile is shared master data (Buyers, Category Managers and the Head of Procurement also work on it). Keep your updates to performance facts; *starting* qualification and *deciding* restriction belong to others.

### F1. Maintain KPI templates

1. **Trigger:** a category or engagement type lacks a measurement definition, or policy KPIs change.
2. **Where:** **Vendors → KPI Templates**.
3. **Review:** the existing templates. The policy KPI sets come pre-loaded — Post-event E1–E9 and Annual A1–A8 with fixed weights per the Procurement Policy. Your site's administrator can change them, but changing policy weights is a policy matter, not a tweak.
4. **Checks:** a template moves Draft → Published → Locked; only published templates should be applied to live scorecards.
5. **Action:** create or edit the lines (criteria plus weights summing to 100), then publish.
6. **System result:** the template becomes available to **Apply KPI Template** on scorecards.
7. **Next owner:** scorers.
8. **Done when** the template is published with weights totalling 100.

> **Control note:** the policy KPI sets (Post-event E1–E9, Annual A1–A8) carry governed weights. You may add templates for new engagement types; changing the policy sets' weights is a policy decision to route through the Head of Procurement, not a quiet edit.

### F2. Run a scorecard (score, submit, approve)

1. **Trigger:** a scorecard exists from a trigger — milestone, event, quarterly, anniversary, PO closure, serious non-conformance (created automatically when a major or critical one closes) or a deliberate review.
2. **Where:** **Vendors → Vendor Scorecards**; open the draft.
3. **Review:** the delivery facts (certified receipts), the non-conformance history, the contract and PO context, and the correct KPI template.
4. **Action:** press **Apply KPI Template** to load the lines; score each line **with a reason**. Reasons are required and weights must total 100 — the system enforces both.
5. **Submit:** the assigned evaluator (or you) presses **Submit**.
6. **Approve:** you press **Approve** — **only if you did not score it yourself**. The no-conflict rule is enforced by the system; if you scored it, another Vendor Performance Owner approves.
7. **System result:** the vendor's **rolling score** updates. If it falls below the low-score threshold (the standard value is 60; your site can change it), the system **gently flags an improvement plan** — it never restricts or suspends anything automatically. That is a deliberate design decision.

> **No-conflict rule:** the block on approving your own scores is applied by the system itself. Independence is the product here — an approved scorecard is only worth something because the approver did not write the scores.
8. **Next owner:** for closure scorecards — the Closeout Approver (your approval unblocks the closure checklist); for poor scores — you (F3).
9. **Correction/refusal:** an unsupported submitted scorecard should be corrected by the scorer before approval. We could not confirm a "reject" button in the current system — coordinate the rework directly.
10. **Done when** the scorecard is Approved and the rolling score reflects it.

### F2a. The closure-gate scorecard — the one everyone waits for

1. **Trigger:** a procurement file heads to closure. The closure checklist requires an **approved** closure scorecard while that requirement is switched on (it is on in the standard setup; your site can change it).
2. **Where:** the scorecard arrives in **Vendor Scorecards** with the PO-closure trigger; the blocked closure sits with the [Closeout Approver](19_goods_receiver_closeout.md).
3. **Action:** run F2 end-to-end promptly — apply the template, obtain independent scoring with reasons, **Submit**, **Approve** (not self-scored).
4. **System result:** on approval the Closeout Approver can re-evaluate the closure to Ready.
5. **Escalation:** if scoring input is missing (no receiving-side evaluator available), agree a scorer with the Buyer rather than scoring and approving alone — the no-conflict rule will stop you anyway.
6. **Done when** the scorecard is Approved and the closure is unblocked.

### F3. Run an improvement plan

1. **Trigger:** a rolling score below the threshold (the gentle flag), a failed engagement, or a pattern of serious non-conformances.
2. **Where:** **Vendors → Improvement Plans**; create or open the plan (it moves Draft → Active → Review → Completed / Failed).
3. **Review:** the evidence (scorecards, non-conformances); define measurable corrective actions and a review point.
4. **Actions in order:** **Activate** → **Record Vendor Acknowledgement** (the vendor's formal acceptance of the plan) → at the review point, **Start Review** → **Conclude Review**.
5. **Checks:** conclude with an explicit outcome: resolved, extended, or escalate for restriction. **The escalate outcome only ever PROPOSES restriction** — nothing changes on the vendor until the Head of Procurement decides.

> **Control note:** a plan without a recorded vendor acknowledgement is an internal memo, not an improvement plan. Do not advance past **Record Vendor Acknowledgement** on a verbal yes — attach the vendor's written acceptance.
6. **System result:** the plan ends Completed (resolved) or Failed/escalated; the profile's classification data can reflect Improvement Plan.
7. **Next owner:** the Head of Procurement, for any restriction proposal (F4).
8. **Done when** the plan carries a concluded outcome and, if escalating, the evidence package is with the Head of Procurement.

### F4. Propose (and never decide) a restriction

1. **Trigger:** a failed improvement plan, a pattern of critical failures, or an integrity issue.
2. **Where:** assemble the case from scorecards, non-conformances and the plan; bring it to the [Head of Procurement](06_head_of_procurement.md).
3. **Checks:** the profile actions **Restrict / Suspend** and **Lift Restriction** open the vendor restriction decision screen and belong to the Head of Procurement — not to you. A profile's restriction moves None → Restricted → Suspended.

> **No-conflict rule:** proposer and decider must be different people — that is the design, not an accident. Your evidence pack must stand on its own so the Head of Procurement's decision is genuinely independent. Write it for a reader who was not in the room.
4. **System result (when the Head of Procurement decides):** the profile's restriction is updated; restricted or suspended vendors automatically fail invitation and award eligibility checks downstream.
5. **Lifting:** also exclusively the Head of Procurement. Your role after a lift: define the monitoring scorecards that verify recovered performance.
6. **Done when** the decision (either way) is recorded on the profile by the Head of Procurement.

### F5. Renew qualification (profile upkeep)

1. **Trigger:** a vendor's qualification approaches or reaches Expired (the statuses are Unqualified / In Progress / Qualified / Expired).
2. **Where:** **Vendors → Vendor Master & Qualification**, the profile form.
3. **Action:** press **Renew Qualification** (VPO or administrator). Initial qualification (**Start Qualification** / **Mark Qualified**) belongs to the Buyer.
4. **Why it matters:** unqualified or expired vendors are blocked from tender invitations, and awards need an invitable vendor — an expired profile silently stalls sourcing.
5. **Done when** the qualification status is current again.

## G. Decision guide

**Approve or hold a scorecard:**

| Situation | Decision |
|---|---|
| Scores evidenced, reasons present, weights 100 | **Approve** |
| You scored it yourself | Route it to another VPO for approval — the no-conflict rule blocks you |
| Scores contradict the receipt / non-conformance record | Hold; return to the scorer for rework, with the evidence |
| A closure scorecard blocking a closure | Prioritise — the Closeout Approver is waiting |

**Improvement plan outcome:**

| Situation | Outcome |
|---|---|
| Corrective actions met, performance recovered | Resolved → plan completed |
| Partial progress, credible trajectory | Extended (new review point) |
| No progress / repeated critical failures | Escalate for restriction — a **proposal** to the Head of Procurement |

**Restriction posture:**

| Situation | Decision |
|---|---|
| A critical failure just happened | The system raises alerts; it never restricts automatically — prepare the evidence pack for a fast Head of Procurement decision |
| The vendor requests a restriction lift | Not yours to grant; forward it to the Head of Procurement with your performance assessment |
| Marginal vendor, thin evidence | Improvement plan first; restriction proposals need a defensible record |

**KPI template lifecycle:**

| Situation | Decision |
|---|---|
| New engagement type, no fitting template | Draft a new template; publish when weights = 100 and the criteria are evidenced |
| Template needs a small wording fix | Edit while it is still Draft; once published, treat changes as governed versioning |
| Template must never change again (regulatory/policy) | Move it to Locked |
| A scorecard applied the wrong template | Redo the scorecard with the right template; don't bend scores to fit |

**Classification language:** the vendor profile's classification values are Preferred / Approved / Improvement Plan / Restricted / Suspended / Removal Recommended. The policy's **5-band performance ratings** (Exceptional … Unsatisfactory) are planned but not available yet — do not report vendors in 5-band terms as if the system produced them. Likewise, the **Tier 1–4 vendor classification** is planned but not available yet.

**Live vs planned at a glance:**

| Capability | Status |
|---|---|
| Scorecards, KPI templates, rolling score, low-score gentle flag | Live |
| Improvement plans with acknowledgement + outcomes | Live |
| Automatic scorecards on serious non-conformance; closure scorecard gate | Live |
| Restriction proposal / Head-of-Procurement-only decide & lift | Live |
| 5-band performance ratings (Exceptional…Unsatisfactory) | Planned, not available yet |
| Vendor Tier 1–4 classification + reclassification approvals | Planned, not available yet |
| Auto-suspension on critical failure | Deliberately **not built** — an alert plus a mandatory Head of Procurement decision instead |

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** Corporate context. The IT BU bought networking hardware from "NetParts Example" via an RFQ (request for quotation); the PO was delivered in full, with one minor non-conformance (wrong cable batch, replaced). Fictional refs: purchase order P09910, scorecard VSC-9101.

**Starting state:** deliveries certified; the procurement closure evaluated Blocked — the checklist wants an approved closure scorecard.

**My actions (VPO):**
1. The PO-closure trigger created scorecard VSC-9101 as a draft. I open **Vendors → Vendor Scorecards**.
2. **Apply KPI Template** (the published post-engagement template). I ask the receiving-side evaluator to score the delivery and quality lines; each line gets a score and a reason (the minor non-conformance costs points on quality, with its reference as the reason).
3. The evaluator presses **Submit**. Since I did not score it, I press **Approve**.
4. The rolling score for NetParts Example updates (it stays well above the low-score threshold; no flag).
5. The Closeout Approver re-evaluates the closure → Ready → closes the file.

**BU/event context:** corporate; no event details. **Route & why:** RFQ (value range) — irrelevant to scoring except as engagement context.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Closure checklist | PO-closure trigger | Me | Scorecard Draft |
| Evaluator | Scored lines + reasons, **Submit** | Me | Scorecard Submitted |
| Me | **Approve** (not self-scored) | Closeout Approver | Scorecard Approved; closure unblocked |
| Closeout Approver | Close Procurement File | — | File Closed |

**Exception loop:** the first submission had a line without a reason — the system refused; the evaluator completed the reasons and resubmitted.
**Confidentiality & no-conflict:** scorer and approver were different people; the KPI template content was not shared with the vendor beyond the agreed criteria.
**Final result:** closure unblocked the same day; the vendor record enriched.
**Common mistake + recovery:** the VPO scoring *and* approving to "unblock closure fast" — the no-conflict rule refuses; the recovery is a second VPO or genuinely independent scoring.

### Example 2 — Event framework call-off

**Scenario facts:** Event context (SoundStorm-style). Framework vendor "CleanCo Example" delivered event cleaning under call-offs; a major non-conformance (under-crewing) was closed by the Goods Receiver during the event. Fictional refs: NCR/2026/9010, serious-failure scorecard VSC-9102, post-event scorecard VSC-9103.

**Starting state:** closing the **major** non-conformance automatically created a serious-failure scorecard in my queue.

**My actions (VPO):**
1. I complete VSC-9102 focused on the failure: service reliability scored low, with the non-conformance evidence as the reason; submitted by the event-ops evaluator; I **Approve**.
2. After the event closes, the event trigger creates post-event scorecard VSC-9103. I apply the post-event KPI template (the pre-loaded policy set), collect the scores, and approve (not self-scored).
3. The combined rolling score dips below the low-score threshold (the standard value is 60) → the system gently flags an **improvement plan**; nothing is restricted automatically.
4. I create the plan: crewing guarantees plus weekly rosters at the next event. **Activate** → **Record Vendor Acknowledgement**.
5. At review (the next call-off cycle): performance recovered → **Start Review** → **Conclude Review** with outcome resolved.

**BU/event context:** event — the event and serious-non-conformance triggers and the event delivery facts drive the scoring; the vendor stays on the framework throughout, because no restriction was ever decided.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Goods Receiver | Major non-conformance closed with evidence | Me | Serious-failure scorecard created |
| Me | Approved VSC-9102 + VSC-9103 | System | Rolling score below threshold, plan flagged |
| Me | Plan activated + vendor acknowledgement | Vendor | Plan Active |
| Me | Review concluded resolved | Head of Procurement (informed) | Plan Completed; no restriction proposal |

**Exception loop:** the vendor initially refused to acknowledge the plan; the engagement paused at **Record Vendor Acknowledgement** until their signed acceptance was attached.
**Confidentiality & no-conflict:** internal event rate cards and estimates never entered the scorecard; scorer and approver stayed different people.
**Final result:** performance recovered under a documented plan; the framework stayed intact.
**Common mistake + recovery:** announcing to the vendor "you're suspended" after the non-conformance — the system never restricts automatically and the VPO cannot restrict; the recovery is correcting the message: an improvement plan is in force, and restriction would be a Head of Procurement decision.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** A high-value staging package escalated from RFQ to a formal sealed tender; the award split across "StageWorks Example" (staging) and a rigging specialist. During delivery, StageWorks caused a **critical** non-conformance (bent load-bearing members), escalated commercially, eventually corrected. Fictional refs: tender TND/2026/9021, NCR/2026/9031, scorecards VSC-9104/9105, improvement plan VIP-9001.

**Starting state:** the critical non-conformance was closed with evidence → serious-failure scorecard VSC-9104 created; the closure of the staging PO also needs its closure scorecard, VSC-9105.

**My actions (VPO):**
1. VSC-9104 (serious failure): scored by an independent engineer-evaluator against the published template; low scores, with the inspection reports as reasons; **Submit** by the evaluator, **Approve** by me.
2. VSC-9105 (closure scorecard): completed after the final receipts; approved; the Closeout Approver's checklist unblocks.
3. The rolling score falls below the threshold → improvement plan VIP-9001: a structural QA process and third-party certification on load-bearing items. **Activate**; the vendor's acknowledgement recorded.
4. The review fails — a repeat quality issue on the next engagement. **Conclude Review** with outcome escalate for restriction — a **proposal only**.
5. I hand the Head of Procurement the evidence pack (scorecards, non-conformances, the failed plan). The Head of Procurement opens **Restrict / Suspend** on the profile and sets Restricted. Downstream, the vendor now fails invitation and award eligibility.
6. Nine months later the vendor demonstrates certified QA; **only the Head of Procurement** presses **Lift Restriction**. I define a monitoring scorecard cadence for the first post-lift engagement.

**BU/event context:** corporate high-value; committees and sealed envelopes governed the award upstream — none of it is my data. **Route & why:** tender (escalated by value and complexity, approved upstream under your site's rules).

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Goods Receiver | Critical non-conformance closed | Me | VSC-9104 created |
| Me | Approved scorecards | Closeout Approver | Closure unblocked |
| Me | Failed plan + escalation proposal | Head of Procurement | Restriction **proposed** |
| Head of Procurement | **Restrict / Suspend** decision | System | Profile Restricted; sourcing eligibility blocked |
| Head of Procurement | **Lift Restriction** | Me | Monitoring scorecards scheduled |

**Exception loop:** the failed improvement-plan review converting into an escalation.
**Confidentiality & no-conflict:** scorer and approver were different on both scorecards; the restriction proposer (me) was not the decider (Head of Procurement); tender commercial data was never touched.
**Final result:** a defensible restriction record — imposed, evidenced, and eventually lifted, all by the right authorities.
**Common mistake + recovery:** writing "suspended" into the profile classification yourself to force the outcome — classification data must follow real decisions; the recovery is reverting the change (it is in the history) and routing the proposal properly to the Head of Procurement.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| **Approve** refused on a scorecard | You scored it yourself (no-conflict rule) | Another VPO approves, or re-run the scoring independently | VPO | Never approve your own scoring via any workaround |
| Scorecard won't submit | Weights don't total 100, or reasons are missing | Fix the template or lines; add reasons | Scorer | Don't delete lines to force totals |
| Closure stuck Blocked on the scorecard | The closure scorecard is not yet approved | Complete and approve it (F2) | VPO | Don't ask an administrator to flip the closure; don't turn off the scorecard requirement ad hoc |
| Vendor "should be suspended" but isn't | The system never restricts automatically — a critical failure raises alerts and requires a human decision | Assemble the evidence; propose to the Head of Procurement | VPO → Head of Procurement | No direct edits to the restriction status |
| Vendor can't be invited to a tender | Qualification Expired or Unqualified, or a restriction is active | Renew qualification (yours) / initial qualification by the Buyer / a restriction lift is Head-of-Procurement-only | VPO / Buyer / HoP | Never edit the qualification status directly to unblock |
| The low-score flag seems wrong | The threshold is a site setting (standard value 60), or a scorecard applied the wrong template | Verify the scorecards; raise threshold questions with governance | VPO / administrator | Don't delete approved scorecards |
| Reporting asked for a "5-band rating" | 5-band ratings are planned, not yet produced by the system | Report rolling scores and classification values as they exist | VPO | Don't hand-invent band labels as system output |
| A requester asks to see KPI templates | Requesters deliberately cannot see performance configuration | Share the agreed evaluation criteria through proper channels, not the raw setup | VPO | Don't screenshot settings to uncontrolled channels |
| An expected serious-failure scorecard never appeared | The non-conformance closed below major/critical severity, or isn't closed yet | Check its severity and status with the Goods Receiver; create a manual scorecard if a review is still warranted | VPO + Goods Receiver | Don't reclassify severity after the fact to force a scorecard |
| Need to change a Locked KPI template | Locked templates are final by design | Create a successor template; publish it for future scorecards | VPO | Don't unlock or edit history |
| No access to the Reporting Center | That menu is not part of the VPO role by default | Work from the Vendors lists and filters; request reporting via a role that has it (e.g. Buyer, Head of Procurement) or a governed access change | Administrator / governance | Don't borrow logins for reports |

## J. Checklists and quick reference

**Start of task:**
- [ ] Scorecard queue reviewed (triggers: milestone / event / quarterly / anniversary / PO closure / serious non-conformance / manual)
- [ ] Any closure waiting on my closure-scorecard approval?
- [ ] Improvement plans due for review?

**Before approving a scorecard:**
- [ ] I did not score it (no-conflict rule)
- [ ] Every score has a reason; weights total 100
- [ ] Scores reconcile with the receipt and non-conformance evidence

**Before concluding an improvement plan:**
- [ ] Vendor acknowledgement recorded
- [ ] Review evidence attached
- [ ] Outcome honest: resolved / extended / escalate for restriction (a proposal only)

**Handoff checklist (restriction proposal):**
- [ ] Evidence pack: scorecards, non-conformances, plan history
- [ ] Clear recommendation and scope
- [ ] Delivered to the Head of Procurement — the decision and any lift are theirs alone

**Confidentiality / no-conflict:**
- [ ] Scorer and approver are different people, everywhere
- [ ] No sealed-bid, evaluation-scoring or internal-rate data used or disclosed
- [ ] Performance data shared with vendors only through governed channels

**Scores and thresholds at a glance:**
- Scorecard line scores need reasons; weights total 100 — enforced.
- The rolling score aggregates approved scorecards per vendor.
- Below the low-score threshold (standard value 60; your site can change it) → a gentle improvement-plan flag, nothing more.
- A serious failure (major or critical non-conformance closed) → an automatic scorecard, regardless of the rolling score.
- No score, flag or plan ever restricts a vendor by itself.

**Status glossary (role-relevant):**
- Scorecard: Draft → Submitted → Approved
- KPI template: Draft → Published → Locked
- Improvement plan: Draft → Active → Review → Completed / Failed (outcomes: resolved / extended / escalate for restriction)
- Profile qualification: Unqualified / In Progress / Qualified / Expired
- Profile restriction: None / Restricted / Suspended
- Profile classification: Preferred / Approved / Improvement Plan / Restricted / Suspended / Removal Recommended

**Restriction facts (memorise):**
- The system **never** restricts automatically — critical failures raise alerts and demand a human decision.
- You **propose**; the Head of Procurement **decides** — and is the **only** role that lifts.
- A restricted or suspended vendor automatically fails sourcing eligibility downstream.
- Your evidence pack = approved scorecards + the non-conformance record + plan history.

**Escalation contacts (by role):** restriction decisions and lifts → Head of Procurement; delivery-fact disputes → Goods Receiver / Buyer; closure timing → Closeout Approver; qualification onboarding → Procurement Buyer; suspected data manipulation → Guardian / Auditor.

**Links:** [Goods Receiver & Closeout](19_goods_receiver_closeout.md) · [Head of Procurement](06_head_of_procurement.md) · [Procurement Buyer](04_procurement_buyer.md) · [Category Manager](05_category_manager.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
