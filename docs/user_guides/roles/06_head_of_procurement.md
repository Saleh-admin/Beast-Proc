# BEAST PROC Role Guide — Head of Procurement

## A. Guide identity

| | |
|---|---|
| **Role** | Head of Procurement (HoP) |
| **System group** | `beast_proc_core.group_role_head_procurement` — **implies** `beast_proc_core.group_role_buyer` (and through it `beast_proc_core.group_beast_user`) |
| **Audience** | The head of the procurement function and formally appointed deputies holding the group |
| **Purpose** | Explain the HoP's exception, governance and oversight authorities on top of the full [Procurement Buyer](04_procurement_buyer.md) capability set |
| **Current-state as-of** | 2026-08-02, branch `additional-changes` (not yet merged to main/staging) **[Current]** |
| **Related roles** | [Procurement Buyer](04_procurement_buyer.md) (implied — read that guide first), [Guardian](23_guardian_compliance.md), [Fast-Track User](09_fasttrack_user.md), [Award Approver & Committees](16_award_approver_committees.md), [System Administrator](25_system_administrator.md) |
| **Aliases** | "HoP", "Head Proc", the default holder of most `beast_authority.*` exception keys |

> **Control note:** almost every "only the Head of Procurement can X" statement below is a *default*. The platform's config-first authority layer resolves each gated action from configuration (`beast_authority.<action>` → `beast_authority.role.<group>` → the shipped group), so a deployment can re-point any of these authorities. This guide states the shipped defaults **[Configuration-dependent]**.

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement control platform built on Odoo. It carries every purchase from the first business need to final closure as **one controlled record**: a Purchase Request (PR) that is submitted, reviewed, funded, sourced, tendered, evaluated, awarded, contracted, ordered, delivered and closed — with every step audited and every authority resolved from configuration, never from personal preference.

The platform is deliberately **config-driven**. The workflow engine is the only thing that moves a request between stages; the Approval Matrix decides who approves at each approval stage by value band, department and context; Delegation of Authority (DoA) is resolved at approval time — it is not a stage of its own; Segregation-of-Duties (SoD) rules block conflicting actions; tasks and SLAs route work to role pools; documents, comments and an append-only audit trail travel with the record. Menu visibility is presentation only — server-side access rights, record rules and Python constraints are the real controls, and a handful of invariants (sealed-envelope separation, preparer-never-opens, score immutability, append-only audit) have **no** configuration bypass at all.

Know the objects and you know the system: the **PR** (the need), the **procurement case** (buyer-side execution), the **Tender** (`beast.tender.event` — the sourcing exercise, distinct from a business **Event** such as a festival), the **award**, the **contract**, the **PO**, **receipts** and **closeout**. Requests run in **corporate / Business Unit (BU)** or **Event** context.

The canonical corporate PR journey is:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

with loop states `returned`, `rejected`, `cancelled`; `approved` auto-advances; direct/framework routes pass the tender stages ungated **[Current]**; event PRs may run a differently configured workflow **[Configuration-dependent]**.

For the Head of Procurement specifically, BEAST PROC concentrates the *exceptions* on you and distributes the *routine* away from you. Buyers confirm routes, tender administrators run tenders, committees score, matrices approve. What reaches you is what the system refuses to let anyone else decide: route deviations, tender cancellations and retenders, emergency fast-track activations with a written 24-hour decision duty, vendor restriction decisions (the system never auto-suspends a vendor — that decision is deliberately yours), no-award calls, deadlocked approval chains, and the governance configuration itself — approval matrix, SoD rules, workflows, standing DoA delegates. Acting in-system matters most at your level: every exception you grant is guardian-visible and audit-permanent, which is precisely what makes it defensible.

## C. Role definition

**Mission.** Lead the procurement function: own sourcing policy in operation, decide the exceptions the platform escalates, keep the governance configuration honest, and protect the integrity controls that make outcomes defensible.

**Authority / decision rights** (shipped defaults **[Configuration-dependent]** unless marked invariant):
- **Everything a Buyer can do** — the group implies Buyer **[Current]**.
- **Route deviation approval** — fallback approver when no Approval Matrix `route_deviation` rows are configured (authority key `sourcing.route_deviation`).
- **Tender gates** — **Cancel** a tender with mandatory reason (key `tender_cancel`, guardian-flagged), **Retender** (supersede + successor draft, key `tender_retender`), and mark a tender **awarded** (key `tender_award`).
- **Award exception** — **No Award** with mandatory reason (key `award_no_award`, guardian-flagged). Award *cancel* defaults to the System Administrator, not HoP.
- **Emergency fast track** — **Approve & Activate** / **Reject** emergency procurement authorities (EPA, `beast.fasttrack`; key `fasttrack.approve`), under SoD `FT-APPROVE`; policy M1 requires a written decision within 24 hours — a late decision proceeds but is guardian-flagged (`FT-APPROVE-LATE`) and enters the breach register **[Current]**.
- **Vendor restriction decisions** — **Restrict / Suspend** and **Lift Restriction** on vendor profiles via the "Vendor Restriction Decision" wizard; only the HoP group holds the wizard/buttons by default. The system never auto-restricts (design decision D10): critical failures raise guardian-flagged alerts and *propose* restriction — the decision is always yours **[Current]**.
- **Standing DoA delegates** — create/maintain `beast.doa.delegate` records (delegator → delegate, optional department scope, time window; self-delegation blocked); ACL: only HoP + admin manage them **[Current]**.
- **Governance configuration** — the "Governance & Workflow" configuration tree (Approval Matrix, Workflows, Workflow Designer ZWFD01, Workflow Routes, Segregation of Duties, Configuration Versions, Configuration Simulator, Policy & Thresholds, Role Assignments) is visible to HoP + admin, and the B2 companion allow rules grant HoP full write on config versions/rules, SoD rules, approval matrix, notification rules and playbooks **[Current]**.
- **Category packages** (required-document sets) and **estimation configuration** (operational resources, event pricelists, quantity drivers) — write authority **[Current]**.
- **Subcontracting** — approve subcontracting up to 30% of contract value; 30–50% escalates to the Procurement Committee and >50% to the Executive Procurement Committee (cumulative across subcontractors); assignment escalates to HoP **[Current]** (values are frozen policy constants).
- **Cost-sheet correction** — correcting an immutable vendor cost sheet is HoP authority with a guardian-flagged `COSTSHEET-OVERRIDE` audit **[Current]**.
- **Escalation receiver** — deadlocked approval chains (requester-exclusion emptied the approver set) escalate to the configured pools, defaulting to admin + HoP, with a guardian audit; exception notifications NTF-130 (route deviation approved), NTF-131 (below minimum qualified vendors) and NTF-133 (critical non-conformance) are role-routed to HoP **[Current]**.

**Required inputs.** Documented reasons from requesters/buyers (deviations, emergencies, non-lowest awards), guardian alerts and registers, committee outcomes, policy documents.

**Outputs / evidence.** Every exception decision is recorded with reason and identity: `SRC-ROUTE-DEVIATION`, tender cancel/retender audits, `FT-APPROVE`/`FT-APPROVE-LATE`, restriction wizard decisions, no-award reasons, config version publications.

**Visibility.** Effectively the widest operational surface: all buyer menus plus Budget, Fast Track & Oversight, Governance configuration, exception registers. Note that seeing a button does not confer authority — e.g. the closure form shows **Close Procurement File** to buyer/HoP/admin, but the server-side gate for final closure is the Closeout Approver authority **[Current]**.

**Restricted information.** Internal operational rates (Event Pricelists are confidential — you hold them; vendors and technical evaluators must never see them); sealed commercial content follows the same ceremony rules for you as for everyone: the opening is the Bid Opener's dual-controlled act.

**Never-do actions.**
- Never open sealed bids or substitute for the Bid Opener — dual control (authorizer ≠ executor ≠ preparer) is a frozen invariant.
- Never overwrite or "moderate" an evaluator's score — chairs request moderation; only the original evaluator revises (SOD-04).
- Never override the ruling committee's verdict by editing — a `rejected` engagement verdict blocks award recommendation and the PR's evaluation-stage exit; your governed alternatives are **No Award**, **Retender**, or sending the committee back through its own process **[Current]**.
- Never approve your own request or your own emergency (SoD FT-APPROVE / requester-SoD apply to you too).
- Never publish a sensitive configuration change you authored yourself — SOD-07 (config maker publishes own sensitive change) blocks it; have a second governance user publish **[Current]**.
- Never lift a vendor restriction informally — the wizard decision with reason is the only path.

**SoD boundaries.** SOD-05 (a Buyer — which you are, by implication — cannot be the sole final award approver); SOD-07 (config maker/publisher split); FT-APPROVE (you cannot approve a fast track you raised); requester-SoD everywhere.

**Handoffs.** Upstream: buyers (deviations, no-award requests), requesters (emergencies), guardians (alerts, registers), committees (verdicts), matrices (deadlocks). Downstream: buyers/tender admins (your exception decisions unblock their flows), Guardian (post-use reviews of emergencies), committees (subcontract tiers above 30%).

**Delegation / backup.** Two distinct mechanisms **[Current]**: (1) *standing DoA delegates* — you administer `beast.doa.delegate` windows for department-head approvers (and matrix-resolved principals); (2) *role delegation* — effective-dated `beast.role.assignment` rows (delegated ones require a reason, audited `SEC-ROLE-GRANT`). Your own per-decision delegation uses the "Delegate this decision" wizard on an approval, like any approver.

## D. My work and navigation

How work reaches you **[Current]**:
1. **Notifications** — "My Notifications": NTF-130 (route deviation approved — oversight), NTF-131 (below minimum qualified vendors), NTF-133 (critical non-conformance); deadlock escalations arrive guardian-audited into the configured escalation pool (default includes HoP).
2. **Tasks** — "My Role Workspace" (ZMYW01): emergency fast-track approval tasks (SLA default 8 hours **[Configuration-dependent]**), stage/exception tasks; **Claim** / **Complete**.
3. **Queues** — "Fast Track & Oversight ▸ Emergency Fast Track" (pending approvals), "Exception Register", "Breach Register"; "Vendors ▸ Vendor Master & Qualification" (restriction decisions); "Sourcing ▸ Sourcing Workbench" (deviation confirmations routed to you).
4. **Command Center (ZHOME)** — tiles "Procurement Cases" and "Suppliers & Contracts"; KPI buttons "Waiting for My Approval", "My Open Tasks". (Per-role landing focus such as "high-value approvals first" is target design, not shipped behavior **[Planned]**.)

HoP-visible menus beyond the buyer set **[Current]**: "Budget" (full tree incl. "FP&A Funding Clearance (ZFUND01)", "Budget Transfers"); "Fast Track & Oversight" (Emergency Fast Track, Emergency Recovery Reviews, Exception/Breach Registers — Guardian Center/Rules remain guardian+admin); "Estimation" incl. "Event Pricelists (Confidential)" and "Quantity Drivers"; "Operational Addenda (ZTND)"; "Tendering ▸ Addendum Applicability", "Event Profiles"; "Contracts ▸ Subcontracting"; "Category Packages (Required Docs)"; "Configuration ▸ Governance & Workflow" (Approval Matrix, Workflow Designer (ZWFD01), Workflows, Workflow Routes, Segregation of Duties, Configuration Versions, Configuration Simulator, Policy & Thresholds, Role Assignments, "Standing DoA Delegates"); "Configuration ▸ Procurement Setup".

**Finding a record.** Pending EPAs under Fast Track & Oversight; deviation cases via Sourcing Workbench filters; restriction candidates via vendor profiles / guardian alerts; delegates under Configuration ▸ Governance & Workflow ▸ Standing DoA Delegates.

## E. Role stage map

Buyer-stage rows are in the [Buyer guide](04_procurement_buyer.md); this table covers the HoP-specific touchpoints.

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Any pre-award stage (emergency) | EPA submitted (`pending_approval`); HoP task with SLA | **Approve & Activate** or **Reject** (reason) | Justification, D10 declaration, evidence document, guardian rule, future expiry; SoD FT-APPROVE | FT audit; exception-register entry on activation | Requester/Buyer executes governed skips; Guardian reviews after | **Reject** with reason | 24h written-decision policy (M1); late = guardian flag + breach register |
| `sourcing` | Route deviation routed to me (no matrix rows) or NTF-130/131 oversight | Confirm/refuse the deviation; review market-validation exceptions | Documented reason; band logic; anti-splitting signals | `SRC-ROUTE-DEVIATION` audit | Buyer continues | Refuse → buyer re-assesses | — |
| `tendering`/`bidding` | Tender must die or restart | **Cancel** (reason) / **Retender** | Not `awarded`/`cancelled`; reason mandatory; guardian-flagged | Cancelled/superseded tender + successor draft | Tender Administrator | — | — |
| `evaluation` | Ruling-committee verdict `rejected`; integrity issues | Decide: back to committee process, **Retender**, or (at award) **No Award** | Never edit scores/verdicts; ceremony untouched | Decision + reason audits | Chair / Buyer / Tender Admin | — | — |
| `awarded` | Tender **awarded** marking (key `tender_award`); **No Award** exception; award chain may include HoP per matrix | Mark awarded; decide no-award with reason | Evaluation locked; committee closed; SOD-05 (not sole approver) | Guardian-flagged no-award audit | Buyer (**Re-Award**) or closure of the exercise | — | — |
| Any stage (vendor) | Guardian alert / scorecard proposes restriction | **Restrict / Suspend** or **Lift Restriction** via wizard | D10: your decision, never automatic; reason recorded | Restriction state + wizard decision | Vendor Performance Owner monitors | Lift later via same wizard | — |
| Any stage (approvals) | Deadlock escalation (empty approver set after requester exclusion) | Resolve: fix matrix/delegates, or decide within the escalation pool | Requester stays excluded | `APR-DEADLOCK-ESCALATED` guardian audit | Approval chain resumes | — | — |
| Off-spine (governance) | Config change needed (matrix, SoD, workflows, delegates, playbooks, category packages, pricelists) | Author/maintain config; publish via versioning | SOD-07: author ≠ publisher for sensitive changes | Config versions; snapshot at PR submit | All roles (config governs behavior) | — | — |

**Not applicable / not yours:** `business_review` (Business Approver), `budget_check` clearance (FP&A), bid opening (Bid Opener), score moderation resolution (original evaluator), contract lifecycle acts (Legal), PO issuance (PO Issuer), final closure (Closeout Approver), fast-track post-use review closure (named Guardian).

## F. Step-by-step operating guide

### F1. Approve or reject an emergency fast track (EPA)

1. **Trigger:** a requester presses "Emergency request" on a PR or submits an EPA; you receive a task (SLA default 8h) and the record sits in `pending_approval`.
2. **Open:** Fast Track & Oversight ▸ Emergency Fast Track → the EPA.
3. **Review:** justification; business-continuity declaration; evidence document; the eligibility window (event window or configured lead days); which stages would be skipped — the engine can never skip `protected` stages (business review, budget check, award approval) even under fast track **[Current]**; at least one identified vendor is required before skipping vendor-selection stages.
4. **Control checks:** SoD FT-APPROVE — you cannot approve an emergency you raised. Policy M1: decide **in writing within 24 hours**; the system stamps the deadline, and a late decision still proceeds but is guardian-flagged (`FT-APPROVE-LATE`) and enters the breach register — accepted design is breach-not-block **[Current]**.
5. **Action:** **Approve & Activate** (EPA becomes `active`; every activation writes a high-severity exception-register entry) or **Reject** (mandatory reason).
6. **System result:** governed `skip_to` executions become possible for the holder; each skipped stage is timelined and guardian-flagged (`FT-SKIP`).
7. **Next owner:** the requester/buyer executes; the **named Guardian** closes the post-use review; an Emergency Recovery Review (ERR) opens automatically at event close where EPAs were used.
8. **Done when:** decision recorded inside the deadline with reason and evidence.

### F2. Decide a route deviation

1. **Trigger:** a buyer routes a deviation confirmation to you (APR-001 named you), or matrix `route_deviation` rows resolve to you.
2. **Open:** the sourcing case (Sourcing Workbench).
3. **Review:** recommended vs selected route; the written deviation reason; vendor market depth (NTF-131 signals below-floor competition); anti-splitting flags; policy note — single/sole sourcing above SAR 100,000 is policy-valid only as a documented HoP-approved deviation, and above SAR 1,000,000 policy additionally requires CEO-level approval which is **not modelled in the system** — handle that band off-system per policy and record the evidence **[Not evidenced in system — policy requirement]**.
4. **Action:** press **Confirm Route** as the authorized approver (or refuse and tell the buyer to re-assess).
5. **Governance note (honest):** the platform records the deviation approver but does not force the documenter and approver to be different people — the governed intent is independent approval; as HoP, insist the buyer documents and *you* confirm, and keep the deviation authority out of ordinary buyer hands **[Current — known control gap]**.
6. **Done when:** `SRC-ROUTE-DEVIATION` audit exists with your identity and the reason; NTF-130 fired.

### F3. Cancel or retender a tender

1. **Trigger:** scope collapse, integrity concern, failed competition.
2. **Open:** Tendering ▸ Tender Monitor → the tender.
3. **Action:** **Cancel** (any state except awarded/cancelled; reason mandatory; guardian-flagged) or **Retender** (reason mandatory; tender becomes `superseded` with lineage to a successor draft) **[Current]**.
4. **Control checks:** there is deliberately no path back from `submission_closed`/`evaluation` to `released` — reopen-by-stealth does not exist; the governed restart is retender.
5. **Next owner:** Tender Administrator prepares the successor; vendors are notified through the tender record.
6. **Done when:** the reason is on the record and the successor (if any) exists.

### F4. Vendor restriction and lift (only HoP)

1. **Trigger:** a serious NCR scorecard, an improvement plan concluding `escalate_restriction`, or a guardian alert — the system only ever **proposes**; it never auto-restricts (D10) **[Current]**.
2. **Open:** Vendors ▸ Vendor Master & Qualification → profile → **Restrict / Suspend** (opens the "Vendor Restriction Decision" wizard).
3. **Review:** scorecard history, NCRs, improvement-plan outcomes, open engagements (restricting a vendor mid-tender has consequences — restricted vendors fail the invitability checks at award/PO).
4. **Action:** record the decision with reason. To reverse later: **Lift Restriction** — the same wizard, HoP-only by default.
5. **System result:** profile `restriction` state changes (`none / restricted / suspended`); downstream QUO-001 gates enforce it automatically.
6. **Done when:** the decision and reason are on the profile; affected buyers informed.

### F5. Manage standing DoA delegates

1. **Trigger:** a department-head approver goes on leave; a deadlock escalation reveals a resolution hole.
2. **Open:** Configuration ▸ Governance & Workflow ▸ **Standing DoA Delegates**.
3. **Create** a `beast.doa.delegate`: delegator → delegate, optional department scope (department-scoped rows beat global), datetime window, active flag. Self-delegation is rejected by the model **[Current]**.
4. **System result:** matrix resolution substitutes the delegate for the resolved department head during the window; the PR shows the human-readable delegation basis; the requester-SoD still applies to the delegate.
5. **Done when:** a test resolution (Configuration Simulator) shows the delegate resolving; window end-date set — never open-ended without review.

### F6. No award / re-award

1. **Trigger:** no acceptable bid, verdict rejected, or business withdrawal after evaluation.
2. **Open:** Award ▸ Award Center → the award record.
3. **Action:** **No Award** — HoP default authority; mandatory reason; guardian-flagged **[Current]**.
4. **Next owner:** the Buyer may later **Re-Award** into a new draft, or the need is retendered/cancelled at PR level.
5. **Done when:** reason recorded; requester and stakeholders informed via the record.

### F7. Committee interplay: the ruling vote and the Procurement confirmation step

1. **Ruling vote:** each tender's engagement verdict is computed from the **highest-weight approving committee** ("weight-leader ruling vote") — always in force, not tie-triggered; lower-weight committee decisions are advisory; score-only committees never rule **[Current]**. A `rejected` verdict blocks award recommendation and the PR's evaluation-stage exit. Your governed levers are process-level (F3/F6) — never editing the verdict.
2. **Procurement confirmation step (policy ruling):** before any commercial opening, Procurement records the confirmed set of technically qualified vendors — the **Confirm Qualified** step, executed on the evaluation by the Tender Administrator after technical lock; the opening ceremony consumes only that recorded set and any divergence blocks with a guardian audit **[Current]**. As HoP you own this policy ruling's observance: never allow an opening to proceed without the recorded confirmation, and treat divergence blocks as integrity events, not inconveniences.
3. **Committee mandate caveat:** policy requires a technical evaluation committee for every tender above SAR 100,000 unless HoP waives — this mandate/waiver record is **not machine-enforced** as of this date; apply it operationally **[Not evidenced in system — policy requirement]**.

### F8. Governance configuration changes

1. **Trigger:** policy change, new department, band adjustment, notification tuning.
2. **Open:** Configuration ▸ Governance & Workflow (Approval Matrix, Workflow Designer (ZWFD01), Segregation of Duties, Policy & Thresholds, Configuration Versions, Configuration Simulator).
3. **Author** the change; use the **Configuration Simulator** to test resolution before publishing; publish through configuration versioning — PRs snapshot config at submit.
4. **Control checks:** SOD-07 blocks the maker of a sensitive config change from publishing it — pair with the System Administrator or a second governance user **[Current]**. The SoD engine itself always runs (protected invariant): rules can be tuned or deactivated, never structurally removed.
5. **Remember what governance cannot touch:** sealed-envelope separation, preparer-never-opens, non-qualified envelopes sealed forever, quorum + COI before access, score immutability, policy floors raise-only — hard-coded invariants with no config bypass **[Current]**.
6. **Done when:** the version is published by a second person, the simulator confirms intended resolution, and the change is communicated to affected roles.

### F9. Category packages and event pricelists

1. **Category packages** ("Category Packages (Required Docs)"): maintain the configured required-document sets resolved by context/department onto RFPs/addenda — write authority HoP + admin **[Current]**.
2. **Event pricelists** (Estimation ▸ "Event Pricelists (Confidential)"): per-event versioned internal rates used for operational cost estimation; hidden from vendors AND technical evaluators; the version is frozen at tender release. Maintain rates with FP&A; guard confidentiality absolutely **[Current]**. Note: estimation resources/drivers are still script-seeded on dev — a named pre-go-live hardening gate **[Planned]**.

## G. Decision guide

**Emergency (EPA)**

| Situation | Decision |
|---|---|
| Genuine continuity risk, evidence attached, window valid, vendor identified | **Approve & Activate** within 24h; require the post-use review discipline |
| Poor planning dressed as emergency | **Reject** with reason; route through normal bands — "Emergency is never a route" |
| Deadline about to lapse | Decide anyway — a late decision is a recorded breach; silence is worse |

**Route deviation:** approve only with a written reason that survives audit; below-vendor-floor exceptions demand market-validation evidence; >1M single/sole → CEO policy band handled off-system with documented evidence **[Not evidenced in system]**.

**Cancel vs retender vs no-award:** flawed content/competition before close → **Retender** (lineage preserved); exercise must simply stop → **Cancel** (reason, guardian-flagged); evaluation finished but no acceptable outcome → **No Award** at the award record. Never "reopen" a closed submission window — no such path exists.

**Restrict vs improvement plan (D10):** first failure/degrading trend → improvement plan (Vendor Performance Owner drives); serious NCR/critical failure → your restriction decision, promptly, via the wizard; recovery evidenced → **Lift Restriction**. Auto-suspension does not exist and must not be promised **[Current]**.

**Subcontracting tiers:** ≤30% cumulative → you approve; >30–50% → Procurement Committee; >50% → Executive Procurement Committee exception; second-tier subcontracting prohibited; assignment escalates to you **[Current]** (frozen policy values).

**Delegate vs escalate:** predictable absence → standing DoA delegate (windowed, department-scoped); structural resolution hole → fix the matrix, don't paper over with delegates; live deadlock → decide within the escalation pool, then fix the root cause.

**Ruling-vote conflicts:** verdict `rejected` but business insists → the answer is process (committee re-engagement, retender, no-award), never verdict editing.

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** Facilities BU, corporate context: workshop tooling, SAR 260,000 — RFQ band. Only two qualified vendors exist; the buyer requests a below-floor market-validation exception. Separately, the buyer proposes deviating to `direct_urgent` "because the requester is impatient".

**Starting state:** case in `route_assessment`; NTF-131 (below minimum qualified vendors) received; deviation confirmation routed to HoP.

**HoP actions:**
1. Review the case: need date is 6 weeks out — no genuine urgency. Refuse the `direct_urgent` deviation; instruct re-assessment on the recommended `rfq`.
2. Review the market-validation exception: the tooling market genuinely has two credible suppliers; the buyer documented the market scan. As the configured deviation authority, press **Confirm Route** on the market-validation basis — `SRC-ROUTE-DEVIATION` audit, NTF-130 fires.
3. Direct the buyer to start qualification of a third vendor for next time (**Start Qualification** on the buyer side).
4. Observe the rest (release, bids, award) — no further HoP action; the award chain resolves from the matrix; SOD-05 protects the final approval from being buyer-solo.

**Route + why:** `rfq` kept — impatience is not urgency; the two-vendor exception is documented and authorized.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Deviation request + market scan | HoP | `direct_urgent` refused; market-validation approved |
| HoP | **Confirm Route** with recorded basis | Buyer | Case `strategy_approval` |
| Buyer | Strategy approved | Tender Administrator | Draft RFQ tender |
| Committee/matrix | Evaluation + award approval | Buyer → PO Issuer | PO issued |

**Exception loop:** the requester emails you asking to "just approve it directly". Decline in writing and point to the record — approvals by email are not decisions in BEAST PROC.

**Confidentiality & SoD:** your deviation decision is independent of the buyer's documentation (the intent of the control — see F2); you take no part in the final award approval where you were the deviation approver unless the matrix resolves you there.

**Final result:** competition preserved, exception documented, third vendor pipeline started.

**Common mistake + recovery:** waving through a deviation without a written reason "to save time" — the confirm will THR-001 anyway; the recovery is always the same: write the real reason, then confirm.

### Example 2 — Event framework call-off

**Scenario facts:** Event "Nightfall 26" (fictional), load-in week. Generator fuel logistics vendor FuelServ (fictional) is under an MSA; a critical NCR from last month proposed suspension (guardian-flagged scorecard). Simultaneously, the site team files an EPA to skip sourcing for emergency lighting after a storm destroyed rigging — need in 48 hours, inside the event's emergency window.

**Starting state:** FuelServ restriction proposal open; call-off PR for fuel services at `sourcing` blocked on invitability if you suspend; EPA `pending_approval` with an 8h task and a 24h M1 clock.

**HoP actions:**
1. **EPA first (clock running):** open the EPA — justification (storm damage), evidence photos attached, D10 declaration made, one identified vendor, expiry set inside the event window. **Approve & Activate** within the deadline; exception-register entry writes automatically. The engine will still refuse to skip protected stages (budget check, award approval).
2. **FuelServ decision:** review NCR severity and improvement-plan history. Decide **Restrict / Suspend** would halt event-critical fuel logistics mid-event; instead conclude the NCR loop demands an improvement plan now and a restriction review after the event — record that reasoning on the proposal. (D10: the decision is yours either way; the system never decided for you.)
3. **Call-off continues:** with FuelServ unrestricted, the buyer's call-off **Confirm** passes the ceiling/eligibility checks; the event's mandatory operational addendum stays in force — the call-off never suppresses it.
4. **Delegate:** you fly out mid-event — create a **Standing DoA Delegate** for your department-head approvals, scoped to the event's department, windowed to the event dates.

**BU/event context:** event context throughout — event dimension, emergency window from the event calendar, operational addendum mandatory.

**Route + why:** `framework_calloff` for fuel (live coverage); the lighting EPA is an exception instrument, not a route.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester (site) | EPA + evidence | HoP | EPA `active` |
| HoP | Approval within 24h | Buyer / Guardian | Governed skips possible; guardian alerted |
| Vendor Performance Owner | NCR + restriction proposal | HoP | Improvement plan; restriction deferred with reason |
| HoP | Standing delegate (windowed) | Delegate approver | DoA resolution substitutes during window |
| Guardian | Post-use review + ERR at event close | HoP (informed) | EPA closed after review |

**Exception loop:** the EPA holder tries to skip the budget-check stage — the engine refuses (`protected`); the correct path is an expedited budget clearance by FP&A, not a skip.

**Confidentiality & SoD:** you did not approve any EPA you raised; internal fuel rates (event pricelist) never reach vendors; your restriction reasoning is recorded, not verbal.

**Final result:** event continuity preserved with every exception on the record; vendor discipline handled deliberately rather than automatically.

**Common mistake + recovery:** sitting on an EPA past 24 hours to "gather more facts". The system proceeds to flag the lateness as a breach. Recovery: decide with conditions instead — approve narrowly with a tight expiry, or reject; document why the decision took the time it took, and let the Guardian review run its course.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** Corporate security-services outsourcing, first estimated SAR 480,000 (RFQ), rescoped to SAR 3.2M over 18 months — full tender with technical and commercial committees, sealed envelopes, and a contract requirement (duration > 12 months). Mid-evaluation, the technical committee's ruling vote lands `rejected` — no bidder met the mandatory HSE criterion. The business demands "pick the best of them anyway". A bidder also alleges the tender document favored an incumbent.

**Starting state:** tender in `evaluation`; evaluation technically locked; ruling verdict `rejected` blocks both award recommendation and the PR's evaluation-stage exit.

**HoP actions:**
1. Refuse the "pick the best anyway" demand — the verdict is not editable, and the invariants are the point. Explain the three governed exits: committee re-engagement, retender, or no-award.
2. Investigate the favoritism allegation with the Guardian: review the release snapshot (content hash, frozen criteria/weights), clarification log (published to all, askers anonymous), addendum acknowledgements. Evidence shows a specification drafted around the incumbent's product.
3. Decide **Retender** (mandatory reason: "specification failed neutrality review; HSE mandatory criterion unmet by market — respecify"): tender becomes `superseded`, successor draft created with lineage; guardian-flagged.
4. Direct the Tender Administrator to rebuild the specification with the Category Manager (neutral item identities) and widen invitations; the 70/100 technical floor and 60/40 combined weighting are frozen policy constants — they are not adjusted to make bidders pass **[Current]**.
5. Successor tender: verify the **Confirm Qualified** step is recorded after technical lock before any opening authorization (the ceremony will block on divergence regardless — treat it as policy, not just mechanism).
6. Contract path: duration >12 months triggers a formal contract; Legal drives it; PO gate enforces the signed contract before issuance.
7. Award on the successor: recommended vendor is non-lowest (superior HSE) — buyer documents justification; NTF-132 flags to Guardian; the matrix award chain (which SOD-05 keeps from being buyer-solo) approves.

**BU/event context:** corporate; committees per policy (the >100k committee mandate applied operationally — not machine-enforced **[Not evidenced in system]**).

**Route + why:** `tender` — value, risk, and the need for sealed two-envelope competition.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Committee (ruling vote) | Verdict `rejected` + reasons | HoP | Award/exit blocked |
| HoP | **Retender** with reason | Tender Administrator | Tender `superseded` + successor draft |
| Category Manager | Neutral specifications | Tender Administrator | Successor released |
| Tender Admin → Bid Openers | **Confirm Qualified** → dual-control opening | Commercial committee | Ranking computed |
| Committee Chair | Endorsement; award **Endorse** | Award chain | Award `approved` |
| Legal | Signed contract | PO Issuer | PO issued after gate |

**Exception loop:** during the successor tender the incumbent tries to lobby you directly. Log the contact on the record, inform the Guardian, and answer only through the published clarification channel.

**Confidentiality & SoD:** you never saw or handled sealed commercial content outside the ceremony; the preparer of the tender was excluded from opening (SOD-02); the retender reason and the lobbying contact are both auditable.

**Final result:** a defensible award on a clean specification instead of an indefensible one on a broken verdict.

**Common mistake + recovery:** treating a `rejected` ruling verdict as an obstacle for admin to "fix". No one — including admin — is supposed to hand-edit verdicts; the audit trail would expose it. Recovery if pressured: document the demand, decide via the governed exits (retender / no-award), and escalate the pressure itself to the Guardian.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| EPA decision flagged `FT-APPROVE-LATE` + breach entry | Decision after the 24h/SLA window | Complete the decision; let the breach stand with your explanation; review intake staffing | HoP / Guardian | M1 deadline recording |
| Cannot approve an EPA (SoD) | You raised the emergency yourself | Another authorized approver decides; never self-approve | Second HoP-authority holder | FT-APPROVE SoD |
| Approval deadlock escalation received | Requester exclusion emptied the approver set; matrix hole | Fix matrix rows / add standing delegate; decide the live case in the escalation pool | HoP + Admin | Requester exclusion |
| Config publish blocked (SOD-07) | You authored the sensitive change | Second governance user publishes; keep author/publisher split | HoP + Admin | Maker/publisher SoD |
| Tender cannot be cancelled | State already `awarded`/`cancelled` | Use award-level paths (**No Award** / admin award cancel) or PO change control | HoP / Admin | State machine |
| Opening blocked: qualified-set divergence (guardian `EVA-QUAL-DIVERGENCE`) | Ceremony set differs from the recorded **Confirm Qualified** set | Investigate with Tender Admin; re-record the confirmation correctly; never force the opening | Tender Admin / HoP | Confirmation step |
| Vendor blocked at award/PO (QUO-001) after your restriction | Restriction working as designed | If the restriction should stand, re-source; if not, **Lift Restriction** with reason | HoP | Restriction wizard path |
| "Just make the committee outcome pass" pressure | Misunderstanding of ruling vote | Governed exits only: re-engage committee / retender / no-award; report pressure to Guardian | HoP | Verdict integrity |
| Budget/dimension blocks (BUD-001 / FD-001) on an exception purchase | Controls apply to emergencies too | Expedite FP&A clearance / governed corrections; protected stages cannot be skipped | FP&A | Protected stages |
| Event pricelist rates seen by an evaluator | Access misconfiguration | Report to admin + Guardian immediately; rates are blackout data for technical evaluators | Admin / Guardian | Rate confidentiality |

## J. Checklists and quick reference

**Start-of-day**
- [ ] Pending EPAs (clock!) — Fast Track & Oversight
- [ ] "Waiting for My Approval" + My Role Workspace tasks
- [ ] NTF-130/131/133 notifications reviewed
- [ ] Exception & Breach registers scanned

**Before approving an exception (EPA / deviation / no-award / restriction lift)**
- [ ] Written reason on the record (not in email)
- [ ] Evidence attached where required
- [ ] I am not the originator (SoD)
- [ ] Downstream consequences checked (invitability, coverage, protected stages)

**Before publishing configuration**
- [ ] Simulated (Configuration Simulator)
- [ ] Second person publishing (SOD-07)
- [ ] Affected roles informed; version noted

**Handoff checklist**
- [ ] Deviation decision back to the buyer with basis
- [ ] Retender successor handed to Tender Administrator
- [ ] Restriction decisions communicated to Vendor Performance Owner and affected buyers
- [ ] EPA outcomes visible to the Guardian for post-use review

**Confidentiality / SoD**
- [ ] Never open/handle sealed envelopes outside the ceremony
- [ ] Never edit scores or verdicts
- [ ] Event pricelist rates never leave the confidential circle
- [ ] Author ≠ publisher on sensitive config

**Status glossary (HoP subset):** EPA `draft → pending_approval → active → expired/post_use_review → closed` (+`rejected`); tender adds `superseded`; award `no_award` is an HoP exception; vendor restriction `none / restricted / suspended`; ERR `open → closed` (Guardian closes).

**Escalation contacts (by role):** integrity events, override review, post-use reviews → Guardian; configuration mechanics, admin-only acts → System Administrator; committee process → Committee Chair; contract questions → Legal / Contract Manager; funding → Budget Approver (FP&A); subcontract tiers >30% → Procurement Committee / Executive Procurement Committee.

**Links:** [Procurement Buyer](04_procurement_buyer.md) · [Fast-Track User](09_fasttrack_user.md) · [Guardian](23_guardian_compliance.md) · [Tender Administrator](07_tender_administrator.md) · [Award Approver & Committees](16_award_approver_committees.md) · [Vendor Performance Owner](20_vendor_performance_owner.md) · [System Administrator](25_system_administrator.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
