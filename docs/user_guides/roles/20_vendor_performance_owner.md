# BEAST PROC Role Guide — Vendor Performance Owner

## A. Guide identity

- **Role name:** Vendor Performance Owner (VPO).
- **System group:** `beast_proc_core.group_role_vendor_performance_owner` (implies the baseline `beast_proc_core.group_beast_user`). **[Current]**
- **Audience:** the procurement staff member(s) accountable for measuring vendor performance, running improvement plans, maintaining vendor performance data, and feeding restriction recommendations to the Head of Procurement.
- **Purpose:** explain what the VPO measures, approves and proposes — and what the VPO explicitly may **not** decide (restrictions are decided and lifted only by the [Head of Procurement](06_head_of_procurement.md)).
- **Current-state as of 2026-08-02** (branch `additional-changes`). Planned features — notably the policy's 5-band vendor performance ratings and Tier 1–4 vendor classification — are tagged **[Planned]** and must not be treated as live.
- **Related roles/aliases:** sometimes called "supplier performance manager". Related: [Goods Receiver & Closeout](19_goods_receiver_closeout.md) (receipts and NCRs are your raw material), [Procurement Buyer](04_procurement_buyer.md) (qualification start/mark), [Category Manager](05_category_manager.md) (catalogue side of vendor data), [Head of Procurement](06_head_of_procurement.md) (restriction decisions).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It runs each business need as **one controlled record** — a Purchase Request (PR) — from intake to closure: request → business approval → budget clearance → sourcing → (tender → evaluation → award, when competitive) → contract → purchase order (PO) → delivery → closeout. Everything that matters is done in-system, because the system is what enforces the rules: a **workflow engine** owns the states; an **approval matrix** and **Delegation of Authority (DoA)** resolve who approves what value; **segregation of duties (SoD)** stops conflicting roles landing on one person; tasks, notifications, documents and an append-only audit trail keep every decision owned and reconstructable.

The one need takes different shapes along the way: the PR, the buyer's **sourcing case**, possibly a **tender** with sealed bids, an **evaluation** and **award**, a **contract**, a **PO**, then **receipts** and a **procurement closure**. Each PR belongs to either the corporate world of a Business Unit (BU) or to an **event** (a festival such as SoundStorm) with its own financial dimensions.

The canonical corporate lifecycle strip is:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

(with `returned`, `rejected` and `cancelled` loops; direct/framework routes pass through the middle stages without a tender **[Configuration-dependent]**).

**Your seat is the feedback loop around this spine.** While others move a single request forward, you look *across* requests at the vendors themselves: scorecards triggered by milestones, events, quarters, anniversaries, PO closures, serious non-conformances or manual review; rolling scores; improvement plans; and the vendor profile's qualification and classification data. Your outputs decide whether a vendor keeps flowing smoothly into future competitions — and your evidence is what allows the Head of Procurement to restrict or suspend a vendor with a defensible record. Acting in-system matters because performance history influences future sourcing: an opinion in a hallway changes nothing; an approved scorecard is part of the governed record.

## C. Role definition

**Mission:** measure vendor performance objectively against governed KPI templates, convert poor performance into structured improvement plans, keep vendor performance data current, and place well-evidenced restriction proposals in front of the Head of Procurement.

**Authority / decision rights:**
- Create and maintain **vendor scorecards** and their lines; **approve** submitted scorecards (with a no-self-score SoD: you cannot approve a scorecard you scored yourself). **[Current]**
- Create and maintain **KPI templates** and their lines (the measurement definitions). **[Current]**
- Write to the **vendor profile** (performance-related data; also the **Renew Qualification** action). **[Current]**
- Run **improvement plans** end-to-end. **[Current]**
- Own performance-related gates in delivery closeout: the closure checklist requires an **approved** `po_closure` scorecard (while the closure-scorecard switch is on, its shipped default) **[Current]** / **[Configuration-dependent]**, and certain non-conformance closure actions are gated to your role. **[Current]**
- **Propose** — never impose — restriction: improvement-plan outcomes include `escalate_restriction`, which only ever *proposes*; the restriction decision (**Restrict / Suspend**) and its reversal (**Lift Restriction**) are Head of Procurement actions via the Vendor Restriction Decision wizard. The system **never auto-restricts** a vendor, even on critical failure — this is a deliberate design decision (a guardian-flagged alert plus a mandatory human decision replaces auto-suspension). **[Current]**

**Required inputs:** certified receipts and delivery history, NCRs (you have read access), closed POs, tender/award context, KPI templates, vendor acknowledgements on improvement plans.

**Outputs / evidence:** approved scorecards (weights totalling 100, reasons required on scores), rolling scores, improvement plans with recorded outcomes, updated vendor classification data, restriction proposals with evidence.

**Visibility:** the **Vendors** menu and its children (Vendor Master & Qualification, Vendor Scorecards, Improvement Plans, KPI Templates, Vendor Catalogues, Catalogue Imports) are visible to VPO, Category Manager, Buyer, Head of Procurement, Guardian and admin; the Command Center tile **"Suppliers & Contracts"** includes your role. **[Current]** You read NCRs but do not own the receiving flow.

**Restricted info:** no role-specific access to sealed bid content, evaluation scoring internals, budget workspaces or configuration registries. KPI templates are performance configuration — requesters are deliberately blind to them; treat their content as internal. **[Current]**

**Never do:**
- Never approve a scorecard you scored (SoD, server-enforced). **[Current]**
- Never present a restriction as decided — you propose; the Head of Procurement decides and is the only role that lifts restrictions. **[Current]**
- Never score without reasons or with weights that don't total 100 — the system refuses. **[Current]**
- Never edit vendor master/qualification facts to "help" a vendor pass a gate; qualification actions are governed (Buyer starts/marks qualification; you renew).
- Never treat the low-score flag as an automatic sanction — it soft-flags an improvement plan, nothing else. **[Current]**

**SoD boundaries:** scorer ≠ approver on scorecards; restriction proposer ≠ restriction decider (VPO vs Head of Procurement).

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
| Receipt/NCR facts | No (read access) | Goods Receiver |

**Handoffs.** Upstream: [Goods Receiver & Closeout](19_goods_receiver_closeout.md) (certified receipts, NCRs — closing a major/critical NCR auto-spawns a serious-NCR scorecard into your queue) and Buyers (qualification, awards). Downstream: [Head of Procurement](06_head_of_procurement.md) (restriction decisions), the Closeout Approver (your approved closure scorecard unblocks file closure), and future sourcing (performance history informs invitations).

**Delegation/backup:** no VPO-specific delegation record; backup is a governed role assignment (`beast.role.assignment`, effective-dated, audited; delegated assignments require a reason). **[Current]**

## D. My work and navigation

How work reaches you:

1. **My Role Workspace** — role tasks with **Claim** / **Complete** (plus fallback Odoo to-do activities). **[Current]**
2. **My Notifications** — in-app notifications (the notification engine is in-app by default; e-mail is a configuration option **[Configuration-dependent]**). Exception notifications about critical non-conformance (NTF-133) route to the Head of Procurement; expect to be looped in operationally.
3. Menu **Vendors**:
   - **Vendor Master & Qualification** — vendor profiles (`beast.vendor.profile`): qualification status, restriction, classification.
   - **Vendor Scorecards** — your main worklist; scorecards arrive from triggers: milestone, event, quarterly, anniversary, PO closure, serious NCR, or manual. **[Current]**
   - **Improvement Plans** — plans you run.
   - **KPI Templates** — measurement definitions (draft → published → locked).
   - **Vendor Catalogues** / **Catalogue Imports** — vendor-maintained catalogue data (primarily Category Manager/Buyer territory; you have visibility).
4. Command Center (ZHOME): tile **"Suppliers & Contracts"** opens the vendor list. **[Current]** A dedicated Suppliers & Contracts *workspace* with performance dashboards is design intent only. **[Planned]**
5. **Delivery & Closure → Non-Conformance** is not in your menu set by default; you read NCR records from linked scorecards/vendor forms (your ACL grants read). **[Current]**

**Finding a record:** scorecards filter by vendor, trigger and state; profiles by name/qualification status/classification; plans by vendor and state.

**Scorecard triggers — what creates work for me:** **[Current]**

| Trigger | Fired by | Typical urgency |
|---|---|---|
| `po_closure` | Delivery closeout wanting its scorecard | High — a Closeout Approver is blocked until approved |
| `serious_ncr` | Closing a major/critical NCR | High — evidence is fresh; score promptly |
| `milestone` | Delivery-plan milestone completion | Normal |
| `event` | Event conclusion | Normal — batch with post-event reviews |
| `quarterly` / `anniversary` | Calendar cadence | Plan ahead |
| `manual` | Deliberate review (yours or requested) | As agreed |

## E. Role stage map

Your work is mostly *cross-transaction*; per-PR stages where you act or observe:

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| `sourcing`/`tendering` (observe) | Buyers check vendor standing before inviting | None mandatory; keep profiles current | Qualification current, restriction accurate, performance history complete | Up-to-date vendor profile | Buyer / Tender Admin | — | — |
| `awarded`/`contracted` (observe) | New engagement begins; performance baseline starts | Ensure KPI template exists for the category/engagement type | Published template, weights = 100 | Published KPI template | — | — | — |
| `delivered` | Receipts/NCRs generate performance facts; closing a major/critical NCR spawns a serious-NCR scorecard | Score or assign scoring; approve submitted scorecards (not your own) | Reasons on scores; weights 100; evidence for serious NCRs | Approved scorecard; rolling score updated | Goods Receiver (ongoing), me | Return an unsupported scorecard to the scorer for rework (keep in `submitted`/redo) **[Not evidenced]** (no dedicated reject button found) | No seeded SLA **[Configuration-dependent]** |
| `delivered → closed` (closure gate I own) | Closure checklist requires an approved `po_closure` scorecard | Complete and approve the closure scorecard promptly | Same scorecard controls | Approved `po_closure` scorecard | Closeout Approver | Closure stays `blocked` until approved | Closure timing pressure comes from the Closeout Approver |
| Post-closure / continuous | Quarterly / anniversary / event triggers; rolling score below the low-score threshold (shipped default 60) soft-flags an improvement plan | Run improvement plans; conclude with an outcome; propose restriction where warranted | Vendor acknowledgement recorded; review evidence | Plan outcome: resolved / extended / escalate_restriction (proposal only) | Head of Procurement (restriction decision) | Failed plan → escalate proposal | — |

**Not applicable:** `draft` through `budget_check` (intake/approval/funding), `bidding`/`evaluation` scoring (evaluators and committees — vendor *performance* history is not a tender evaluation input you control), PO issuance, receipt certification.

## F. Step-by-step operating guide

### F0. Know the vendor record you are working on

1. **Where:** **Vendors → Vendor Master & Qualification**, the vendor profile (`beast.vendor.profile`).
2. **Read the three status axes before any scoring or plan decision:** **[Current]**
   - **Qualification:** `unqualified / in_progress / qualified / expired` — drives tender eligibility (QUO-001 gate).
   - **Restriction:** `none / restricted / suspended` — HoP-decided; blocks sourcing eligibility.
   - **Classification:** `preferred / approved / improvement_plan / restricted / suspended / removal_recommended` — descriptive record that should follow real decisions and plans, never precede them.
3. **Check history:** approved scorecards, rolling score, open improvement plans, linked NCRs.
4. **Done when** you can state the vendor's current standing in one sentence, with the records that prove it.

> **Control note:** the profile is shared master data (Buyers, Category Managers and the Head of Procurement also work on it). Keep your writes to performance facts; qualification *initiation* and restriction *decisions* belong to others.

### F1. Maintain KPI templates

1. **Trigger:** a category/engagement type lacks a measurement definition, or policy KPIs change.
2. **Where:** **Vendors → KPI Templates**.
3. **Review:** existing templates; policy KPI sets are seeded as data — Post-event E1–E9 and Annual A1–A8 with fixed weights per the Procurement Policy. **[Configuration-dependent]** (seeded configuration; a site admin can change it — changing policy weights is a policy matter, not a tweak).
4. **Control checks:** template lifecycle is `draft → published → locked`; only published templates should be applied to live scorecards. **[Current]**
5. **Action:** create/edit lines (criteria + weights summing to 100), then publish.
6. **System result:** template available to **Apply KPI Template** on scorecards.
7. **Next owner:** scorers.
8. **Done when** the template is published with weights totalling 100.

> **Control note:** the policy KPI sets (Post-event E1–E9, Annual A1–A8) carry governed weights. You may add templates for new engagement types; changing the policy sets' weights is a policy decision to route through the Head of Procurement, not a quiet edit. **[Configuration-dependent]**

### F2. Run a scorecard (score, submit, approve)

1. **Trigger:** a scorecard exists from a trigger — milestone, event, quarterly, anniversary, `po_closure`, `serious_ncr` (auto-spawned when a major/critical NCR closes) or manual. **[Current]**
2. **Where:** **Vendors → Vendor Scorecards**; open the draft.
3. **Review:** delivery facts (certified receipts), NCR history, contract/PO context; the correct KPI template.
4. **Action:** press **Apply KPI Template** to load lines; score each line **with a reason** (reasons are required; weights must total 100 — the system enforces both). **[Current]**
5. **Submit:** the assigned evaluator or you press **Submit** (`draft → submitted`).
6. **Approve:** you press **Approve** (`submitted → approved`) — **only if you did not score it yourself** (no-self-score SoD, server-enforced). If you scored it, another Vendor Performance Owner approves. **[Current]**
7. **System result:** the vendor's **rolling score** updates. If the rolling score falls below the configured low-score threshold (shipped default 60), the system **soft-flags an improvement plan** — it never restricts or suspends anything automatically (design decision D10). **[Current]** / **[Configuration-dependent]** (threshold value).

> **SoD:** the no-self-score rule on **Approve** is server-enforced. Independence is the product here — an approved scorecard is only worth something because the approver did not write the scores.
8. **Next owner:** for `po_closure` scorecards — the Closeout Approver (your approval unblocks the closure checklist); for poor scores — you (F3).
9. **Correction/refusal:** an unsupported submitted scorecard should be corrected by the scorer before approval; there is no evidenced "reject" button on the scorecard — coordinate the rework directly. **[Not evidenced]**
10. **Done when** the scorecard is `approved` and the rolling score reflects it.

### F2a. The closure-gate scorecard (`po_closure`) — the one everyone waits for

1. **Trigger:** a procurement file heads to closure; the closure checklist requires an **approved** `po_closure` scorecard while the closure-scorecard switch is on (its shipped default). **[Current]** / **[Configuration-dependent]**
2. **Where:** the scorecard arrives in **Vendor Scorecards** with trigger `po_closure`; the blocked closure sits with the [Closeout Approver](19_goods_receiver_closeout.md).
3. **Action:** run F2 end-to-end promptly — apply the template, obtain independent scoring with reasons, **Submit**, **Approve** (not self-scored).
4. **System result:** on approval the Closeout Approver can re-evaluate the closure to `ready`.
5. **Escalation:** if scoring input is missing (no receiving-side evaluator available), agree a scorer with the Buyer rather than scoring-and-approving alone — the SoD will stop you anyway.
6. **Done when** the scorecard is `approved` and the closure is unblocked.

### F3. Run an improvement plan

1. **Trigger:** rolling score below threshold (soft flag), a failed engagement, or a serious-NCR pattern.
2. **Where:** **Vendors → Improvement Plans**; create or open the plan (states `draft → active → review → completed / failed`). **[Current]**
3. **Review:** the evidence (scorecards, NCRs); define measurable corrective actions and a review point.
4. **Actions in order:** **Activate** → **Record Vendor Acknowledgement** (the vendor's formal acceptance of the plan) → at the review point, **Start Review** → **Conclude Review**.
5. **Control checks:** conclude with an explicit outcome: `resolved`, `extended`, or `escalate_restriction`. **The escalate outcome only ever PROPOSES restriction** — nothing changes on the vendor until the Head of Procurement decides. **[Current]**

> **Control note:** a plan without a recorded vendor acknowledgement is an internal memo, not an improvement plan. Do not advance past **Record Vendor Acknowledgement** on a verbal yes — attach the vendor's written acceptance.
6. **System result:** plan state `completed` (resolved) or `failed`/escalated; profile classification data can reflect `improvement_plan`.
7. **Next owner:** Head of Procurement for any restriction proposal (F4).
8. **Done when** the plan carries a concluded outcome and, if escalating, the proposal package (evidence) is with the Head of Procurement.

### F4. Propose (and never decide) a restriction

1. **Trigger:** failed improvement plan, critical failure pattern, integrity issue.
2. **Where:** assemble the case from scorecards, NCRs and the plan; bring it to the [Head of Procurement](06_head_of_procurement.md).
3. **Control checks:** the profile actions **Restrict / Suspend** and **Lift Restriction** open the Vendor Restriction Decision wizard and are Head of Procurement actions — not yours. Restriction states on the profile are `none → restricted → suspended`. **[Current]**

> **SoD:** proposer ≠ decider is the design, not an accident. Your evidence pack must stand on its own so the Head of Procurement's decision is genuinely independent — write it for a reader who was not in the room.
4. **System result (when HoP decides):** profile restriction updated; restricted/suspended vendors fail invitation/award eligibility checks downstream.
5. **Lifting:** also exclusively the Head of Procurement. Your role after a lift: define the monitoring scorecards that verify recovered performance.
6. **Done when** the decision (either way) is recorded on the profile by the Head of Procurement.

### F5. Renew qualification (profile upkeep)

1. **Trigger:** a vendor's qualification approaches/reaches `expired` (statuses: `unqualified / in_progress / qualified / expired`). **[Current]**
2. **Where:** **Vendors → Vendor Master & Qualification**, the profile form.
3. **Action:** press **Renew Qualification** (VPO or admin). Initial qualification (**Start Qualification** / **Mark Qualified**) belongs to the Buyer. **[Current]**
4. **Why it matters:** unqualified/expired vendors are blocked from tender invitations (qualification gate) and awards require an invitable vendor — an expired profile silently stalls sourcing. **[Current]**
5. **Done when** the qualification status is current again.

## G. Decision guide

**Approve or hold a scorecard:**

| Situation | Decision |
|---|---|
| Scores evidenced, reasons present, weights 100 | **Approve** |
| You scored it yourself | Route to another VPO for approval — SoD blocks you |
| Scores contradict receipts/NCR record | Hold; return to scorer for rework with the evidence |
| `po_closure` scorecard blocking a closure | Prioritise — the Closeout Approver is waiting |

**Improvement plan outcome:**

| Situation | Outcome |
|---|---|
| Corrective actions met, performance recovered | `resolved` → plan completed |
| Partial progress, credible trajectory | `extended` (new review point) |
| No progress / repeated critical failures | `escalate_restriction` — a **proposal** to the Head of Procurement |

**Restriction posture:**

| Situation | Decision |
|---|---|
| Critical failure just happened | The system raises alerts; it never auto-restricts — prepare the evidence pack for a fast HoP decision **[Current]** |
| Vendor requests restriction lift | Not yours to grant; forward to Head of Procurement with your performance assessment |
| Marginal vendor, thin evidence | Improvement plan first; restriction proposals need a defensible record |

**KPI template lifecycle:**

| Situation | Decision |
|---|---|
| New engagement type, no fitting template | Draft a new template; publish when weights = 100 and criteria evidenced |
| Template needs a small wording fix | Edit while `draft`; once published, treat changes as governed versioning |
| Template must never change again (regulatory/policy) | Move it to `locked` |
| Scorecard applied the wrong template | Redo the scorecard with the right template; don't bend scores to fit |

**Classification language:** vendor profile classification values are `preferred / approved / improvement_plan / restricted / suspended / removal_recommended`. **[Current]** The policy's **5-band performance ratings** (Exceptional … Unsatisfactory) are **[Planned]** — do not report vendors in 5-band terms as if the system produced them. Likewise, **Tier 1–4 vendor classification** is **[Planned]**.

**Live vs planned at a glance:**

| Capability | Status |
|---|---|
| Scorecards, KPI templates, rolling score, low-score soft flag | **[Current]** |
| Improvement plans with acknowledgement + outcomes | **[Current]** |
| Serious-NCR scorecard auto-spawn; closure scorecard gate | **[Current]** |
| Restriction proposal (`escalate_restriction`) / HoP-only decide & lift | **[Current]** |
| 5-band performance ratings (Exceptional…Unsatisfactory) | **[Planned]** |
| Vendor Tier 1–4 classification + reclassification approvals | **[Planned]** |
| Auto-suspension on critical failure | Deliberately **not built** — alert + mandatory HoP decision instead **[Current]** |

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** Corporate context. The IT BU bought networking hardware from "NetParts Example" via RFQ; PO delivered in full, one minor NCR (wrong cable batch, replaced). Fictional refs: PO control P09910, scorecard VSC-9101.

**Starting state:** deliveries certified; procurement closure evaluated `blocked` — the checklist wants an approved `po_closure` scorecard.

**My actions (VPO):**
1. The PO-closure trigger created scorecard VSC-9101 in `draft`. I open **Vendors → Vendor Scorecards**.
2. **Apply KPI Template** (published post-engagement template). I ask the receiving-side evaluator to score delivery/quality lines; each line gets a score and a reason (the minor NCR costs points on quality, with the NCR reference as the reason).
3. Evaluator presses **Submit**. Since I did not score it, I press **Approve**.
4. Rolling score for NetParts Example updates (stays well above the low-score threshold; no flag).
5. The Closeout Approver re-evaluates the closure → `ready` → closes the file.

**BU/event context:** corporate; no event dimensions. **Route & why:** RFQ (value band) — irrelevant to scoring except as engagement context.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Closure checklist | `po_closure` trigger | Me | Scorecard `draft` |
| Evaluator | Scored lines + reasons, **Submit** | Me | Scorecard `submitted` |
| Me | **Approve** (not self-scored) | Closeout Approver | Scorecard `approved`; closure unblocked |
| Closeout Approver | Close Procurement File | — | File `closed` |

**Exception loop:** first submission had a line without a reason — the system refused; the evaluator completed reasons and resubmitted.
**Confidentiality & SoD:** scorer ≠ approver held; KPI template content not shared with the vendor beyond agreed criteria.
**Final result:** closure unblocked the same day; vendor record enriched.
**Common mistake + recovery:** the VPO scoring *and* approving to "unblock closure fast" — the SoD refuses; recovery is a second VPO or genuinely independent scoring.

### Example 2 — Event framework call-off

**Scenario facts:** Event context (SoundStorm-style). Framework vendor "CleanCo Example" delivered event cleaning under call-offs; a major NCR (under-crewing) was closed by the Goods Receiver during the event. Fictional refs: NCR/2026/9010, serious-NCR scorecard VSC-9102, post-event scorecard VSC-9103.

**Starting state:** closing the **major** NCR auto-spawned a `serious_ncr` scorecard into my queue. **[Current]**

**My actions (VPO):**
1. I complete VSC-9102 focused on the failure: service reliability scored low with the NCR evidence as reason; submitted by the event-ops evaluator; I **Approve**.
2. After event close, the event trigger creates post-event scorecard VSC-9103; I apply the post-event KPI template (policy Post-event set, seeded **[Configuration-dependent]**), collect scores, approve (not self-scored).
3. The combined rolling score dips below the low-score threshold (default 60) → the system soft-flags an **improvement plan**; nothing is restricted automatically. **[Current]**
4. I create the plan: crewing guarantees + weekly rosters next event; **Activate** → **Record Vendor Acknowledgement**.
5. At review (next call-off cycle): performance recovered → **Start Review** → **Conclude Review** with outcome `resolved`.

**BU/event context:** event — triggers (`event`, `serious_ncr`) and event delivery facts drive the scoring; the vendor stays on the framework throughout because no restriction was ever decided.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Goods Receiver | Major NCR closed with evidence | Me | Serious-NCR scorecard spawned |
| Me | Approved VSC-9102 + VSC-9103 | System | Rolling score < threshold, plan flagged |
| Me | Plan activated + vendor acknowledgement | Vendor | Plan `active` |
| Me | Review concluded `resolved` | Head of Procurement (informed) | Plan `completed`; no restriction proposal |

**Exception loop:** the vendor initially refused to acknowledge the plan; the engagement paused at **Record Vendor Acknowledgement** until their signed acceptance was attached.
**Confidentiality & SoD:** internal event rate cards and estimates never entered the scorecard; scorer ≠ approver held.
**Final result:** performance recovered under a documented plan; framework intact.
**Common mistake + recovery:** announcing to the vendor "you're suspended" after the NCR — the system never auto-restricts and the VPO cannot restrict; recovery is correcting the message: an improvement plan is in force, restriction would be an HoP decision.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** High-value staging package escalated from RFQ to a formal sealed tender; award split across "StageWorks Example" (staging) and a rigging specialist. During delivery, StageWorks caused a **critical** NCR (bent load-bearing members), escalated commercially, eventually corrected. Fictional refs: tender TND/2026/9021, NCR/2026/9031, scorecards VSC-9104/9105, improvement plan VIP-9001.

**Starting state:** the critical NCR was closed with evidence → serious-NCR scorecard VSC-9104 spawned; the closure of the staging PO also needs its `po_closure` scorecard VSC-9105.

**My actions (VPO):**
1. VSC-9104 (serious NCR): scored by an independent engineer-evaluator against the published template; low scores with inspection reports as reasons; **Submit** by the evaluator, **Approve** by me.
2. VSC-9105 (`po_closure`): completed after final receipts; approved; the Closeout Approver's checklist unblocks.
3. Rolling score falls below threshold → improvement plan VIP-9001: structural QA process, third-party certification on load-bearing items. **Activate**, vendor acknowledgement recorded.
4. Review fails — a repeat quality issue on the next engagement. **Conclude Review** with outcome `escalate_restriction` — a **proposal only**.
5. I hand the Head of Procurement the evidence pack (scorecards, NCRs, failed plan). HoP opens **Restrict / Suspend** on the profile (Vendor Restriction Decision wizard) and sets `restricted`. Downstream, the vendor now fails invitation/award eligibility. **[Current]**
6. Nine months later the vendor demonstrates certified QA; **only the Head of Procurement** presses **Lift Restriction**. I define a monitoring scorecard cadence for the first post-lift engagement.

**BU/event context:** corporate high-value; committees/sealed envelopes governed the award upstream — none of it is my data. **Route & why:** tender (escalated by value/complexity, approved upstream **[Configuration-dependent]**).

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Goods Receiver | Critical NCR closed | Me | VSC-9104 spawned |
| Me | Approved scorecards | Closeout Approver | Closure unblocked |
| Me | Failed plan + `escalate_restriction` | Head of Procurement | Restriction **proposed** |
| Head of Procurement | **Restrict / Suspend** decision | System | Profile `restricted`; sourcing eligibility blocked |
| Head of Procurement | **Lift Restriction** | Me | Monitoring scorecards scheduled |

**Exception loop:** the failed improvement-plan review converting into an escalation.
**Confidentiality & SoD:** scorer ≠ approver on both scorecards; restriction proposer (me) ≠ decider (HoP); tender commercial data never touched.
**Final result:** a defensible restriction record — imposed, evidenced, and eventually lifted, all by the right authorities.
**Common mistake + recovery:** writing "suspended" into the profile classification yourself to force the outcome — classification data must follow real decisions; recovery is reverting the data change (it is audited) and routing the proposal properly to HoP.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| **Approve** refused on a scorecard | You scored it yourself (no-self-score SoD) | Another VPO approves, or re-run scoring independently | VPO | Never approve your own scoring via any workaround |
| Scorecard won't submit | Weights ≠ 100 or missing reasons | Fix template/lines; add reasons | Scorer | Don't delete lines to force totals |
| Closure stuck `blocked` on scorecard | `po_closure` scorecard not yet approved | Complete and approve it (F2) | VPO | Don't ask admin to flip the closure; don't disable the scorecard switch ad hoc **[Configuration-dependent]** |
| Vendor "should be suspended" but isn't | The system never auto-restricts (design D10) — a critical failure raises alerts and requires a human decision | Assemble evidence; propose to Head of Procurement | VPO → HoP | No direct edits to the restriction field |
| Vendor can't be invited to a tender | Qualification `expired`/`unqualified`, or restriction active | Renew qualification (yours) / qualification by Buyer / restriction lift is HoP-only | VPO / Buyer / HoP | Never edit qualification status directly to unblock |
| Low-score flag seems wrong | Threshold is configuration (shipped default 60) or a scorecard misapplied a template | Verify the scorecards; raise threshold questions to governance | VPO / admin | Don't delete approved scorecards |
| Reporting asked for "5-band rating" | 5-band ratings are **[Planned]**, not produced by the system | Report rolling scores and classification values as implemented | VPO | Don't hand-invent band labels as system output |
| Requester asks to see KPI templates | Requesters are configuration-blind by design | Share agreed evaluation criteria through proper channels, not raw config | VPO | Don't screenshot config to uncontrolled channels |
| Expected serious-NCR scorecard never appeared | The NCR closed below major/critical severity, or isn't closed yet | Check the NCR severity and state with the Goods Receiver; create a `manual` scorecard if review is still warranted | VPO + Goods Receiver | Don't reclassify NCR severity after the fact to force a scorecard |
| Need to change a `locked` KPI template | Locked templates are final by design | Create a successor template version; publish it for future scorecards | VPO | Don't unlock/edit history |
| No access to the Reporting Center | The Reporting Center menu is not granted to the VPO group by default | Work from the Vendors lists/filters; request reporting via a role that has it (e.g. Buyer, HoP) or a governed access change | Admin / governance | Don't borrow logins for reports **[Current]** |

## J. Checklists and quick reference

**Start of task:**
- [ ] Scorecard queue reviewed (triggers: milestone / event / quarterly / anniversary / po_closure / serious_ncr / manual)
- [ ] Any closure waiting on my `po_closure` approval?
- [ ] Improvement plans due for review?

**Before approving a scorecard:**
- [ ] I did not score it (SoD)
- [ ] Every score has a reason; weights total 100
- [ ] Scores reconcile with receipts/NCR evidence

**Before concluding an improvement plan:**
- [ ] Vendor acknowledgement recorded
- [ ] Review evidence attached
- [ ] Outcome honest: resolved / extended / escalate_restriction (proposal only)

**Handoff checklist (restriction proposal):**
- [ ] Evidence pack: scorecards, NCRs, plan history
- [ ] Clear recommendation and scope
- [ ] Delivered to Head of Procurement — decision and any lift are theirs alone

**Confidentiality / SoD:**
- [ ] Scorer ≠ approver everywhere
- [ ] No sealed-bid, evaluation-scoring or internal-rate data used or disclosed
- [ ] Performance data shared with vendors only through governed channels

**Scores and thresholds at a glance:**
- Scorecard line scores need reasons; weights total 100 — enforced.
- Rolling score aggregates approved scorecards per vendor.
- Below the low-score threshold (shipped default 60 **[Configuration-dependent]**) → improvement-plan soft flag, nothing more.
- Serious NCR (major/critical closed) → automatic scorecard, regardless of rolling score.
- No score, flag or plan ever restricts a vendor by itself.

**Status glossary (role-relevant):**
- Scorecard: `draft → submitted → approved`
- KPI template: `draft → published → locked`
- Improvement plan: `draft → active → review → completed / failed` (outcomes: resolved / extended / escalate_restriction)
- Profile qualification: `unqualified / in_progress / qualified / expired`
- Profile restriction: `none / restricted / suspended`
- Profile classification: `preferred / approved / improvement_plan / restricted / suspended / removal_recommended`

**Restriction facts (memorise):**
- The system **never** auto-restricts — critical failures raise alerts and demand a human decision. **[Current]**
- You **propose**; the Head of Procurement **decides** — and is the **only** role that lifts. **[Current]**
- A restricted/suspended vendor fails sourcing eligibility downstream automatically.
- Your evidence pack = approved scorecards + NCR record + plan history.

**Escalation contacts (by role):** restriction decisions and lifts → Head of Procurement; delivery-fact disputes → Goods Receiver / Buyer; closure timing → Closeout Approver; qualification onboarding → Procurement Buyer; suspected data manipulation → Guardian / Auditor.

**Links:** [Goods Receiver & Closeout](19_goods_receiver_closeout.md) · [Head of Procurement](06_head_of_procurement.md) · [Procurement Buyer](04_procurement_buyer.md) · [Category Manager](05_category_manager.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
