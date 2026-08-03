# BEAST PROC Role Guide — Head of Procurement

## A. Guide identity

| | |
|---|---|
| **Role** | Head of Procurement (HoP) |
| **Your access role** | The system calls it **Head of Procurement**. An administrator assigns it. It automatically includes the full **Procurement Buyer** role (and basic staff access). |
| **Audience** | The head of the procurement function and formally appointed deputies who hold this access role |
| **Purpose** | Explain the HoP's exception, governance and oversight authorities on top of the full [Procurement Buyer](04_procurement_buyer.md) capability set |
| **Current-state as-of** | 2026-08-02. This guide describes the newest build, not yet released to the live system. |
| **Related roles** | [Procurement Buyer](04_procurement_buyer.md) (included — read that guide first), [Guardian](23_guardian_compliance.md), [Fast-Track User](09_fasttrack_user.md), [Award Approver & Committees](16_award_approver_committees.md), [System Administrator](25_system_administrator.md) |
| **Aliases** | "HoP", "Head Proc", the default holder of most exception authorities |

> **Control note:** almost every "only the Head of Procurement can X" statement below is a *default*. The platform resolves each gated action from configuration, so a deployment can re-point any of these authorities to another role. This guide states the shipped defaults — your site's settings decide the final answer.

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement control platform. It carries every purchase from the first business need to final closure as **one controlled record**: a Purchase Request (PR) that is submitted, reviewed, funded, sourced, tendered, evaluated, awarded, contracted, ordered, delivered and closed. Every step is audited. Every authority comes from configuration, never from personal preference.

The platform is deliberately **configuration-driven**. Only the workflow engine moves a request between stages. The Approval Matrix decides who approves at each approval stage, by value band, department and context. Approval authority — who may approve at a given value — is worked out at the moment of approval; it is not a stage of its own. No-conflict rules — the system never lets one person hold both sides of a sensitive step — block conflicting actions. Tasks and deadlines route work to role pools. Documents, comments and a permanent, unchangeable audit trail travel with the record. What a menu shows is presentation only — the system enforces the real controls itself. And a handful of protections have **no** configuration bypass at all: the sealed-envelope separation, "the preparer never opens", score immutability, and the permanent audit trail.

Know the records and you know the system: the **request** (the need), the **procurement case** (buyer-side execution), the **tender** (the sourcing exercise — distinct from a business **event** such as a festival), the **award**, the **contract**, the **purchase order (PO)**, **receipts** and **closeout**. Requests run in **corporate / Business Unit (BU)** or **Event** context.

The standard corporate journey is:

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Head of Procurement acts across the BEAST PROC journey](published/assets/figures/lifecycle_06.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

Loop states: Returned, Rejected, Cancelled. Approved moves straight on to Sourcing. Direct and framework routes pass the tender stages without stopping. Event requests may run a differently configured workflow — your site's settings decide.

For the Head of Procurement, BEAST PROC concentrates the *exceptions* on you and distributes the *routine* away from you. Buyers confirm routes, tender administrators run tenders, committees score, and the matrix approves. What reaches you is what the system refuses to let anyone else decide: route deviations, tender cancellations and retenders, emergency fast-track activations with a written 24-hour decision duty, vendor restriction decisions (the system never suspends a vendor by itself — that decision is deliberately yours), no-award calls, deadlocked approval chains, and the governance configuration itself — the approval matrix, the no-conflict rules, the workflows, and the standing approval delegates. Working in the system matters most at your level: every exception you grant is visible to the Guardian and permanently audited — which is precisely what makes it defensible.

## C. Role definition

**Mission.** Lead the procurement function: own sourcing policy in operation, decide the exceptions the platform escalates, keep the governance configuration honest, and protect the integrity controls that make outcomes defensible.

**Authority / decision rights** (shipped defaults — your site can re-point them — except where marked as having no bypass):
- **Everything a Buyer can do** — this role includes Buyer.
- **Route deviation approval** — you are the fallback approver when no Approval Matrix rows are configured for route deviations.
- **Tender gates** — **Cancel** a tender with a mandatory reason (flagged to the Guardian), **Retender** (the tender is superseded and a successor draft is created), and mark a tender **awarded**.
- **Award exception** — **No Award** with a mandatory reason (flagged to the Guardian). Award *cancel* defaults to the System Administrator, not to you.
- **Emergency fast track** — **Approve & Activate** or **Reject** emergency procurement authorities (EPAs). A no-conflict rule stops you approving an emergency you raised yourself. Policy requires a written decision within 24 hours; a late decision still proceeds, but it is flagged to the Guardian and entered in the breach register.
- **Vendor restriction decisions** — **Restrict / Suspend** and **Lift Restriction** on vendor profiles via the "Vendor Restriction Decision" wizard; only your role holds the wizard and buttons by default. The system never restricts automatically — by design, critical failures raise Guardian-flagged alerts and *propose* restriction. The decision is always yours.
- **Standing approval delegates** — create and maintain standing delegate records (delegator → delegate, optional department scope, time window; delegating to yourself is blocked). Only the HoP and administrators manage these.
- **Governance configuration** — the "Governance & Workflow" configuration tree (Approval Matrix, Workflows, Workflow Designer, Workflow Routes, no-conflict rules, Configuration Versions, Configuration Simulator, Policy & Thresholds, Role Assignments) is visible to you and administrators, and you have full write access to configuration versions and rules, no-conflict rules, the approval matrix, notification rules and playbooks.
- **Category packages** (required-document sets) and **estimation configuration** (operational resources, event pricelists, quantity drivers) — write authority.
- **Subcontracting** — you approve subcontracting up to 30% of contract value; 30–50% escalates to the Procurement Committee and above 50% to the Executive Procurement Committee (counted cumulatively across subcontractors); assignment escalates to you. These percentages are fixed policy values.
- **Cost-sheet correction** — correcting an otherwise unchangeable vendor cost sheet is your authority, and every correction is audited and flagged to the Guardian.
- **Escalation receiver** — when excluding the requester empties an approval chain, the deadlock escalates to the configured pool (default: administrators plus you), with a Guardian-visible audit entry. Automatic exception notifications — route deviation approved, below-minimum qualified vendors, critical non-conformance — are routed to you.

**Required inputs.** Documented reasons from requesters and buyers (deviations, emergencies, non-lowest awards), Guardian alerts and registers, committee outcomes, policy documents.

**Outputs / evidence.** Every exception decision is recorded with its reason and your identity: route deviations, tender cancels and retenders, fast-track approvals (including late ones), restriction wizard decisions, no-award reasons, configuration version publications.

**Visibility.** Effectively the widest operational surface: all buyer menus, plus Budget, Fast Track & Oversight, Governance configuration, and the exception registers. Seeing a button does not grant the authority behind it — for example, the closure form shows **Close Procurement File** to buyers, HoP and administrators, but the system only accepts final closure from the Closeout Approver authority.

**Restricted information.** Internal operational rates (the event pricelists are confidential — you hold them; vendors and technical evaluators must never see them). Sealed commercial content follows the same ceremony rules for you as for everyone: the opening is the Bid Opener's dual-controlled act.

**Never-do actions.**
- Never open sealed bids or stand in for the Bid Opener — dual control (authorizer, executor and preparer must all differ) has no bypass.
- Never overwrite or "moderate" an evaluator's score — chairs request moderation; only the original evaluator revises. A no-conflict rule enforces this.
- Never override the ruling committee's verdict by editing it — a Rejected verdict blocks the award recommendation and the request's exit from Evaluation. Your governed alternatives are **No Award**, **Retender**, or sending the committee back through its own process.
- Never approve your own request or your own emergency — the no-conflict rules apply to you too.
- Never publish a sensitive configuration change you authored yourself — a no-conflict rule blocks the author from publishing; have a second governance user publish.
- Never lift a vendor restriction informally — the wizard decision with a reason is the only path.

**No-conflict boundaries.** As a Buyer (by inclusion) you cannot be the sole final award approver. The author of a sensitive configuration change cannot publish it. You cannot approve a fast track you raised. The requester-exclusion rule applies everywhere.

**Handoffs.** Upstream: buyers (deviations, no-award requests), requesters (emergencies), Guardians (alerts, registers), committees (verdicts), the approval matrix (deadlocks). Downstream: buyers and tender administrators (your exception decisions unblock their flows), the Guardian (post-use reviews of emergencies), the committees (subcontract tiers above 30%).

**Delegation / backup.** Two distinct mechanisms: (1) *standing approval delegates* — you administer time-windowed delegate records for department-head approvers and matrix-resolved principals; (2) *role delegation* — dated access assignments (a delegated one needs a reason, and is audited). Your own per-decision delegation uses the "Delegate this decision" wizard on an approval, like any approver.

## D. My work and navigation

How work reaches you:
1. **Notifications** — "My Notifications": route deviation approved (oversight), below-minimum qualified vendors, critical non-conformance. Deadlock escalations arrive, Guardian-audited, in the configured escalation pool (which includes you by default).
2. **Tasks** — "My Role Workspace": emergency fast-track approval tasks (default deadline 8 hours — your site can change it) and stage or exception tasks; **Claim** / **Complete**.
3. **Queues** — "Fast Track & Oversight ▸ Emergency Fast Track" (pending approvals), "Exception Register", "Breach Register"; "Vendors ▸ Vendor Master & Qualification" (restriction decisions); "Sourcing ▸ Sourcing Workbench" (deviation confirmations routed to you).
4. **Command Center** — the tiles "Procurement Cases" and "Suppliers & Contracts"; KPI buttons "Waiting for My Approval" and "My Open Tasks". (A per-role landing focus, such as "high-value approvals first", is planned but not available yet.)

Menus you see beyond the buyer set: "Budget" (the full tree, including FP&A Funding Clearance and Budget Transfers); "Fast Track & Oversight" (Emergency Fast Track, Emergency Recovery Reviews, Exception and Breach Registers — the Guardian Center and Guardian Rules stay with Guardians and administrators); "Estimation" including the confidential "Event Pricelists" and "Quantity Drivers"; "Operational Addenda"; "Tendering ▸ Addendum Applicability" and "Event Profiles"; "Contracts ▸ Subcontracting"; "Category Packages (Required Docs)"; "Configuration ▸ Governance & Workflow" (Approval Matrix, Workflow Designer, Workflows, Workflow Routes, Segregation of Duties — the no-conflict rules screen, Configuration Versions, Configuration Simulator, Policy & Thresholds, Role Assignments, Standing DoA Delegates); "Configuration ▸ Procurement Setup".

**Finding a record.** Pending emergencies under Fast Track & Oversight; deviation cases via Sourcing Workbench filters; restriction candidates via vendor profiles and Guardian alerts; delegates under Configuration ▸ Governance & Workflow ▸ Standing DoA Delegates.

## E. Role stage map

Buyer-stage rows are in the [Buyer guide](04_procurement_buyer.md); this table covers the HoP-specific touchpoints.

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Any pre-award stage (emergency) | An emergency request is submitted; you get a task with a deadline | **Approve & Activate** or **Reject** (reason) | Justification, continuity declaration, evidence document, a future expiry; you cannot approve your own emergency | Audited decision; an exception-register entry on activation | The requester or buyer executes the governed skips; the Guardian reviews afterwards | **Reject** with reason | 24-hour written-decision policy; a late decision is Guardian-flagged and enters the breach register |
| Sourcing | A route deviation routed to me (no matrix rows), or oversight notifications | Confirm or refuse the deviation; review market-validation exceptions | A documented reason; the band logic; anti-splitting signals | Audited deviation decision | Buyer continues | Refuse → the buyer re-assesses | — |
| Tendering / Bidding | A tender must die or restart | **Cancel** (reason) / **Retender** | Not already Awarded or Cancelled; the reason is mandatory and Guardian-flagged | Cancelled or superseded tender, plus successor draft | Tender Administrator | — | — |
| Evaluation | The ruling committee's verdict is Rejected; integrity issues | Decide: back to the committee process, **Retender**, or (at award) **No Award** | Never edit scores or verdicts; the ceremony stays untouched | Decision and reason are audited | Chair / Buyer / Tender Administrator | — | — |
| Award | Marking the tender awarded; the **No Award** exception; the award chain may include you per the matrix | Mark awarded; decide no-award with a reason | Evaluation locked; committee closed; you cannot be the sole approver | Guardian-flagged no-award audit | Buyer (**Re-Award**) or closure of the exercise | — | — |
| Any stage (vendor) | A Guardian alert or scorecard proposes restriction | **Restrict / Suspend** or **Lift Restriction** via the wizard | The decision is yours, never automatic; the reason is recorded | Restriction state plus the wizard decision | Vendor Performance Owner monitors | Lift later via the same wizard | — |
| Any stage (approvals) | Deadlock escalation (excluding the requester emptied the approver set) | Resolve: fix the matrix or delegates, or decide within the escalation pool | The requester stays excluded | Guardian-visible escalation audit | Approval chain resumes | — | — |
| Off the journey (governance) | A configuration change is needed (matrix, no-conflict rules, workflows, delegates, playbooks, category packages, pricelists) | Author and maintain the configuration; publish through versioning | Author and publisher must differ for sensitive changes | Configuration versions; each request snapshots the configuration at submit | All roles (configuration governs behavior) | — | — |

**Not applicable / not yours:** Business Review (Business Approver), Budget Check clearance (FP&A), bid opening (Bid Opener), score moderation resolution (the original evaluator), contract lifecycle acts (Legal), PO issuance (PO Issuer), final closure (Closeout Approver), fast-track post-use review closure (the named Guardian).

## F. Step-by-step operating guide

The controls in this section, at a glance:

![The six sourcing routes and their evaluation floors](published/assets/figures/fig_routes.svg)

*Figure — The six sourcing routes and their evaluation floors.*

![How the system finds the right approver from configuration at decision time](published/assets/figures/fig_approval_resolution.svg)

*Figure — How the system finds the right approver from configuration at decision time.*

![Exceptions are fast but never dark: guardian alerts and an append-only audit trail](published/assets/figures/fig_oversight.svg)

*Figure — Exceptions are fast but never dark: guardian alerts and an append-only audit trail.*


### F1. Approve or reject an emergency fast track (EPA)

1. **Trigger:** a requester presses "Emergency request" on a request, or submits an emergency procurement authority (EPA). You receive a task (default deadline 8 hours) and the record sits at Pending Approval.
2. **Open:** Fast Track & Oversight ▸ Emergency Fast Track → the EPA.
3. **Review:** the justification; the business-continuity declaration; the evidence document; the eligibility window (the event window, or the configured lead days); which stages would be skipped. The engine can never skip protected stages — Business Review, Budget Check and award approval stay in place even under fast track. At least one identified vendor is required before vendor-selection stages can be skipped.
4. **Control checks:** you cannot approve an emergency you raised — a no-conflict rule blocks it. Policy: decide **in writing within 24 hours**. The system stamps the deadline. A late decision still proceeds, but it is flagged to the Guardian and entered in the breach register — the accepted design is to record the breach, not to block the decision.
5. **Action:** **Approve & Activate** (the EPA becomes Active; every activation writes a high-severity exception-register entry) or **Reject** (a reason is mandatory).
6. **System result:** governed stage-skips become possible for the holder; each skipped stage is recorded on the timeline and flagged to the Guardian.
7. **Next owner:** the requester or buyer executes; the **named Guardian** closes the post-use review; an Emergency Recovery Review opens automatically at event close wherever EPAs were used.
8. **Done when:** the decision is recorded inside the deadline, with reason and evidence.

### F2. Decide a route deviation

1. **Trigger:** a buyer routes a deviation confirmation to you (the refusal message named you), or the matrix rows for route deviations resolve to you.
2. **Open:** the procurement case (Sourcing Workbench).
3. **Review:** the recommended versus the selected route; the written deviation reason; vendor market depth (an automatic alert signals below-floor competition); anti-splitting flags. Policy note: single or sole sourcing above SAR 100,000 is valid only as a documented deviation approved by you — and above SAR 1,000,000 policy additionally requires CEO-level approval, which the system does **not** handle. Handle that band outside the system, per policy, and keep the evidence on the record.
4. **Action:** press **Confirm Route** as the authorized approver (or refuse, and tell the buyer to re-assess).
5. **Governance note (honest):** the platform records the deviation approver, but it does not force the writer and the approver to be different people. The intent is independent approval. As HoP, insist the buyer documents and *you* confirm, and keep the deviation authority out of ordinary buyer hands. This is a known control gap.
6. **Done when:** the audited deviation decision carries your identity and the reason, and the oversight notification has fired.

### F3. Cancel or retender a tender

1. **Trigger:** scope collapse, an integrity concern, or failed competition.
2. **Open:** Tendering ▸ Tender Monitor → the tender.
3. **Action:** **Cancel** (any state except Awarded or Cancelled; the reason is mandatory and flagged to the Guardian) or **Retender** (reason mandatory; the tender becomes Superseded, linked to a successor draft).
4. **Control checks:** there is deliberately no path back from Submission Closed or Evaluation to Released — reopening by stealth does not exist. The governed restart is a retender.
5. **Next owner:** the Tender Administrator prepares the successor; vendors are notified through the tender record.
6. **Done when:** the reason is on the record and the successor (if any) exists.

### F4. Vendor restriction and lift (HoP only)

1. **Trigger:** a serious non-conformance scorecard, an improvement plan concluding that restriction should be escalated, or a Guardian alert. The system only ever **proposes** — it never restricts a vendor by itself.
2. **Open:** Vendors ▸ Vendor Master & Qualification → the profile → **Restrict / Suspend** (opens the "Vendor Restriction Decision" wizard).
3. **Review:** the scorecard history, non-conformances, improvement-plan outcomes, and open engagements. Restricting a vendor mid-tender has consequences — restricted vendors fail the eligibility checks at award and PO.
4. **Action:** record the decision with its reason. To reverse it later: **Lift Restriction** — the same wizard, yours alone by default.
5. **System result:** the profile's restriction state changes (none / restricted / suspended); the downstream eligibility checks enforce it automatically.
6. **Done when:** the decision and reason are on the profile, and affected buyers are informed.

### F5. Manage standing approval delegates

1. **Trigger:** a department-head approver goes on leave, or a deadlock escalation reveals a hole in approver resolution.
2. **Open:** Configuration ▸ Governance & Workflow ▸ **Standing DoA Delegates**.
3. **Create** a delegate record: delegator → delegate, an optional department scope (department-scoped rows beat global ones), a date-time window, and an active flag. The system rejects delegating to yourself.
4. **System result:** approver resolution substitutes the delegate for the resolved department head during the window; the request shows the delegation basis in plain words; the requester-exclusion rule still applies to the delegate.
5. **Done when:** a test resolution (Configuration Simulator) shows the delegate resolving, and the window has an end date — never leave one open-ended without review.

### F6. No award / re-award

1. **Trigger:** no acceptable bid, a Rejected verdict, or business withdrawal after evaluation.
2. **Open:** Award ▸ Award Center → the award record.
3. **Action:** **No Award** — yours by default; the reason is mandatory and flagged to the Guardian.
4. **Next owner:** the Buyer may later press **Re-Award** to start a new draft, or the need is retendered or cancelled at request level.
5. **Done when:** the reason is recorded, and the requester and stakeholders are informed through the record.

### F7. Committee interplay: the ruling vote and the Procurement confirmation step

1. **Ruling vote:** each tender's verdict comes from the **highest-weight approving committee** ("weight-leader ruling vote") — always in force, not just for ties. Lower-weight committee decisions are advisory. Score-only committees never rule. A Rejected verdict blocks the award recommendation and the request's exit from Evaluation. Your governed levers are process-level (F3 and F6) — never editing the verdict.
2. **Procurement confirmation step (policy ruling):** before any commercial opening, Procurement records the confirmed set of technically qualified vendors — the **Confirm Qualified** step, done on the evaluation by the Tender Administrator after the technical lock. The opening ceremony uses only that recorded set, and any divergence blocks the opening with a Guardian-flagged audit. You own this ruling's observance: never allow an opening without the recorded confirmation, and treat divergence blocks as integrity events, not inconveniences.
3. **Committee mandate caveat:** policy requires a technical evaluation committee for every tender above SAR 100,000 unless you waive it. The system does not enforce this mandate or record the waiver as of this date — apply it operationally and keep your own evidence.

### F8. Governance configuration changes

1. **Trigger:** a policy change, a new department, a band adjustment, notification tuning.
2. **Open:** Configuration ▸ Governance & Workflow (Approval Matrix, Workflow Designer, Segregation of Duties — the no-conflict rules screen, Policy & Thresholds, Configuration Versions, Configuration Simulator).
3. **Author** the change; use the **Configuration Simulator** to test the resolution before publishing; publish through configuration versioning — requests snapshot the configuration when submitted.
4. **Control checks:** the author of a sensitive configuration change cannot publish it — pair with the System Administrator or a second governance user. The no-conflict engine itself always runs: rules can be tuned or switched off, never structurally removed.
5. **Remember what configuration cannot touch:** the sealed-envelope separation, "the preparer never opens", non-qualified envelopes stay sealed forever, quorum and conflict-of-interest checks before access, score immutability, and policy floors that can only be raised. These are built in, with no configuration bypass.
6. **Done when:** the version is published by a second person, the simulator confirms the intended resolution, and the change is communicated to the affected roles.

### F9. Category packages and event pricelists

1. **Category packages** ("Category Packages (Required Docs)"): maintain the configured required-document sets, resolved by context and department onto RFPs and addenda — write authority sits with you and administrators.
2. **Event pricelists** (Estimation ▸ "Event Pricelists (Confidential)"): per-event, versioned internal rates used for operational cost estimation. Hidden from vendors AND from technical evaluators; the version is frozen when the tender releases. Maintain the rates with FP&A, and guard confidentiality absolutely. Note: on the development system, estimation resources and drivers are still loaded by script — replacing this is a named pre-go-live task, planned but not done yet.

## G. Decision guide

**Emergency (EPA)**

| Situation | Decision |
|---|---|
| Genuine continuity risk, evidence attached, window valid, vendor identified | **Approve & Activate** within 24 hours; require the post-use review discipline |
| Poor planning dressed up as an emergency | **Reject** with reason; route through the normal bands — "Emergency is never a route" |
| Deadline about to lapse | Decide anyway — a late decision is a recorded breach; silence is worse |

**Route deviation:** approve only with a written reason that would survive an audit. Below-vendor-floor exceptions demand market-validation evidence. Single or sole sourcing above SAR 1M also needs CEO approval, which lives outside the system — keep the documented evidence on the record.

**Cancel vs retender vs no-award:** flawed content or competition before close → **Retender** (the link to the successor is preserved). The exercise must simply stop → **Cancel** (reason, Guardian-flagged). Evaluation finished but no acceptable outcome → **No Award** on the award record. Never "reopen" a closed submission window — no such path exists.

**Restrict vs improvement plan:** a first failure or a degrading trend → an improvement plan (the Vendor Performance Owner drives it). A serious or critical non-conformance → your restriction decision, promptly, via the wizard. Recovery evidenced → **Lift Restriction**. Automatic suspension does not exist and must never be promised.

**Subcontracting tiers:** up to 30% cumulative → you approve; above 30% to 50% → Procurement Committee; above 50% → Executive Procurement Committee exception. Second-tier subcontracting is prohibited. Assignment escalates to you. These are fixed policy values.

**Delegate vs escalate:** a predictable absence → a standing delegate (time-windowed, department-scoped). A structural resolution hole → fix the matrix, don't paper over it with delegates. A live deadlock → decide within the escalation pool, then fix the root cause.

**Ruling-vote conflicts:** the verdict is Rejected but the business insists → the answer is process (committee re-engagement, retender, or no-award), never editing the verdict.

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** Facilities BU, corporate context: workshop tooling, SAR 260,000 — RFQ band. Only two qualified vendors exist; the buyer requests a below-floor market-validation exception. Separately, the buyer proposes deviating to a direct urgent purchase "because the requester is impatient".

**Starting state:** case in Route Assessment; the below-minimum-vendors alert received; the deviation confirmation routed to you.

**HoP actions:**
1. Review the case: the need date is 6 weeks out — no genuine urgency. Refuse the direct-urgent deviation; instruct re-assessment on the recommended RFQ.
2. Review the market-validation exception: the tooling market genuinely has two credible suppliers, and the buyer documented the market scan. As the configured deviation authority, press **Confirm Route** on the market-validation basis — the deviation is audited and the oversight notification fires.
3. Direct the buyer to start qualification of a third vendor for next time (**Start Qualification** on the buyer's side).
4. Observe the rest (release, bids, award) — no further HoP action; the award chain resolves from the matrix, and the no-conflict rule keeps the final approval from being buyer-solo.

**Route + why:** RFQ kept — impatience is not urgency; the two-vendor exception is documented and authorized.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Deviation request + market scan | HoP | Direct-urgent refused; market-validation approved |
| HoP | **Confirm Route** with the recorded basis | Buyer | Case in Strategy Approval |
| Buyer | Strategy approved | Tender Administrator | Draft RFQ tender |
| Committee / matrix | Evaluation + award approval | Buyer → PO Issuer | PO issued |

**Exception loop:** the requester emails you asking to "just approve it directly". Decline in writing and point to the record — approvals by email are not decisions in BEAST PROC.

**Confidentiality & no-conflict rules:** your deviation decision is independent of the buyer's documentation (the intent of the control — see F2). You take no part in the final award approval where you were the deviation approver, unless the matrix resolves you there.

**Final result:** competition preserved, the exception documented, and a third-vendor pipeline started.

**Common mistake + recovery:** waving a deviation through without a written reason "to save time" — the confirm will refuse anyway. The recovery is always the same: write the real reason, then confirm.

### Example 2 — Event framework call-off

**Scenario facts:** Event "Nightfall 26" (fictional), load-in week. Generator fuel logistics vendor FuelServ (fictional) is under a framework agreement; a critical non-conformance from last month proposed suspension (a Guardian-flagged scorecard). At the same time, the site team files an emergency (EPA) to skip sourcing for emergency lighting after a storm destroyed rigging — needed in 48 hours, inside the event's emergency window.

**Starting state:** the FuelServ restriction proposal is open; the fuel call-off request sits at Sourcing and would be blocked on vendor eligibility if you suspend; the EPA is Pending Approval, with an 8-hour task and the 24-hour clock running.

**HoP actions:**
1. **EPA first (clock running):** open the EPA — justification (storm damage), evidence photos attached, the continuity declaration made, one identified vendor, expiry set inside the event window. **Approve & Activate** within the deadline; the exception-register entry writes automatically. The engine will still refuse to skip the protected stages (Budget Check, award approval).
2. **FuelServ decision:** review the non-conformance severity and the improvement-plan history. Suspending would halt event-critical fuel logistics mid-event. Conclude instead that the loop demands an improvement plan now and a restriction review after the event — and record that reasoning on the proposal. Either way, the decision is yours; the system never decided for you.
3. **The call-off continues:** with FuelServ unrestricted, the buyer's call-off **Confirm** passes the ceiling and eligibility checks. The event's mandatory operational addendum stays in force — a call-off never removes it.
4. **Delegate:** you fly out mid-event — create a **standing approval delegate** for your department-head approvals, scoped to the event's department, windowed to the event dates.

**BU/event context:** event context throughout — the Event dimension, an emergency window from the event calendar, and a mandatory operational addendum.

**Route + why:** framework call-off for fuel (live coverage); the lighting EPA is an exception instrument, not a route.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester (site) | EPA + evidence | HoP | EPA Active |
| HoP | Approval within 24 hours | Buyer / Guardian | Governed skips possible; the Guardian is alerted |
| Vendor Performance Owner | Non-conformance + restriction proposal | HoP | Improvement plan; restriction deferred with reason |
| HoP | Standing delegate (windowed) | Delegate approver | Approvals resolve to the delegate during the window |
| Guardian | Post-use review + recovery review at event close | HoP (informed) | EPA closed after review |

**Exception loop:** the EPA holder tries to skip the Budget Check stage — the engine refuses (it is protected). The correct path is an expedited budget clearance by FP&A, not a skip.

**Confidentiality & no-conflict rules:** you did not approve any EPA you raised. Internal fuel rates (the event pricelist) never reach vendors. Your restriction reasoning is recorded, not verbal.

**Final result:** event continuity preserved with every exception on the record; vendor discipline handled deliberately rather than automatically.

**Common mistake + recovery:** sitting on an EPA past 24 hours to "gather more facts". The system proceeds to flag the lateness as a breach. Recovery: decide with conditions instead — approve narrowly with a tight expiry, or reject. Document why the decision took the time it took, and let the Guardian review run its course.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** Corporate security-services outsourcing, first estimated at SAR 480,000 (RFQ), rescoped to SAR 3.2M over 18 months — a full tender with technical and commercial committees, sealed envelopes, and a contract requirement (duration over 12 months). Mid-evaluation, the technical committee's ruling vote lands Rejected — no bidder met the mandatory HSE criterion. The business demands "pick the best of them anyway". A bidder also alleges the tender document favored an incumbent.

**Starting state:** tender in Evaluation; the evaluation technically locked; the Rejected ruling verdict blocks both the award recommendation and the request's exit from Evaluation.

**HoP actions:**
1. Refuse the "pick the best anyway" demand — the verdict cannot be edited, and these protections are the point. Explain the three governed exits: committee re-engagement, retender, or no-award.
2. Investigate the favoritism allegation with the Guardian: review the release snapshot (content fingerprint, frozen criteria and weights), the clarification log (published to all, askers anonymous), and the addendum acknowledgements. The evidence shows a specification drafted around the incumbent's product.
3. Decide **Retender** (mandatory reason: "specification failed neutrality review; mandatory HSE criterion unmet by market — respecify"): the tender becomes Superseded, a successor draft is created and linked, and the decision is flagged to the Guardian.
4. Direct the Tender Administrator to rebuild the specification with the Category Manager (neutral item identities) and widen the invitations. The 70/100 technical pass mark and the 60/40 combined weighting are fixed policy values — they are never adjusted to make bidders pass.
5. On the successor tender: check that the **Confirm Qualified** step is recorded after the technical lock, before any opening is authorized (the ceremony will block on divergence regardless — treat it as policy, not just mechanism).
6. Contract path: duration over 12 months triggers a formal contract; Legal drives it; the PO gate enforces the signed contract before issuance.
7. Award on the successor: the recommended vendor is not the lowest (superior HSE) — the buyer documents the justification, and the system flags the exception to the Guardian. The matrix award chain (which can never be buyer-solo) approves.

**BU/event context:** corporate; committees per policy (the above-SAR-100k committee mandate applied operationally — the system does not enforce it).

**Route + why:** full tender — value, risk, and the need for sealed two-envelope competition.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Committee (ruling vote) | Verdict Rejected + reasons | HoP | Award and exit blocked |
| HoP | **Retender** with reason | Tender Administrator | Tender Superseded + successor draft |
| Category Manager | Neutral specifications | Tender Administrator | Successor released |
| Tender Administrator → Bid Openers | **Confirm Qualified** → dual-control opening | Commercial committee | Ranking computed |
| Committee Chair | Voting closed, **Endorse & Close**; award **Endorse** | Award chain | Award Approved |
| Legal | Signed contract | PO Issuer | PO issued after the gate |

**Exception loop:** during the successor tender, the incumbent tries to lobby you directly. Log the contact on the record, inform the Guardian, and answer only through the published clarification channel.

**Confidentiality & no-conflict rules:** you never saw or handled sealed commercial content outside the ceremony. The preparer of the tender was excluded from the opening by a no-conflict rule. The retender reason and the lobbying contact are both on the audit trail.

**Final result:** a defensible award on a clean specification instead of an indefensible one on a broken verdict.

**Common mistake + recovery:** treating a Rejected ruling verdict as an obstacle for an admin to "fix". No one — including admins — is supposed to hand-edit verdicts; the audit trail would expose it. Recovery if pressured: document the demand, decide via the governed exits (retender or no-award), and escalate the pressure itself to the Guardian.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| EPA decision flagged as late, with a breach entry | The decision came after the 24-hour window | Complete the decision; let the breach stand with your explanation; review intake staffing | HoP / Guardian | The deadline recording |
| Cannot approve an EPA (no-conflict rule) | You raised the emergency yourself | Another authorized approver decides; never self-approve | A second authority holder | The no-conflict rule on fast-track approval |
| Approval deadlock escalation received | Excluding the requester emptied the approver set; a matrix hole | Fix the matrix rows or add a standing delegate; decide the live case in the escalation pool | HoP + Admin | Requester exclusion |
| Configuration publish blocked | You authored the sensitive change yourself | A second governance user publishes; keep the author/publisher split | HoP + Admin | The maker/publisher no-conflict rule |
| Tender cannot be cancelled | Its state is already Awarded or Cancelled | Use award-level paths (**No Award**, or admin award cancel) or PO change control | HoP / Admin | The state flow |
| Opening blocked: the qualified set diverges (Guardian-flagged) | The ceremony's set differs from the recorded **Confirm Qualified** set | Investigate with the Tender Administrator; re-record the confirmation correctly; never force the opening | Tender Administrator / HoP | The confirmation step |
| Vendor blocked at award or PO after your restriction | The restriction is working as designed | If the restriction should stand, re-source; if not, **Lift Restriction** with a reason | HoP | The restriction wizard path |
| "Just make the committee outcome pass" pressure | A misunderstanding of the ruling vote | Governed exits only: re-engage the committee / retender / no-award; report the pressure to the Guardian | HoP | Verdict integrity |
| Budget or financial-coding blocks on an exception purchase | The controls apply to emergencies too | Expedite FP&A clearance or governed corrections; protected stages cannot be skipped | FP&A | Protected stages |
| Event pricelist rates seen by an evaluator | An access misconfiguration | Report to the administrator and the Guardian immediately; rates are blackout data for technical evaluators | Admin / Guardian | Rate confidentiality |

## J. Checklists and quick reference

**Start-of-day**
- [ ] Pending EPAs (the clock!) — Fast Track & Oversight
- [ ] "Waiting for My Approval" plus My Role Workspace tasks
- [ ] Exception notifications reviewed (deviations, low vendor counts, critical non-conformances)
- [ ] Exception and Breach registers scanned

**Before approving an exception (EPA / deviation / no-award / restriction lift)**
- [ ] Written reason on the record (not in email)
- [ ] Evidence attached where required
- [ ] I am not the originator (no-conflict rule)
- [ ] Downstream consequences checked (vendor eligibility, coverage, protected stages)

**Before publishing configuration**
- [ ] Simulated (Configuration Simulator)
- [ ] A second person publishing (author and publisher must differ)
- [ ] Affected roles informed; version noted

**Handoff checklist**
- [ ] Deviation decision back to the buyer with its basis
- [ ] Retender successor handed to the Tender Administrator
- [ ] Restriction decisions communicated to the Vendor Performance Owner and affected buyers
- [ ] EPA outcomes visible to the Guardian for post-use review

**Confidentiality / no-conflict rules**
- [ ] Never open or handle sealed envelopes outside the ceremony
- [ ] Never edit scores or verdicts
- [ ] Event pricelist rates never leave the confidential circle
- [ ] Author and publisher differ on sensitive configuration

**Status glossary (HoP subset):** EPA Draft → Pending Approval → Active → Expired / Post-Use Review → Closed (plus Rejected); tenders add Superseded; No Award is an HoP exception on the award; vendor restriction none / restricted / suspended; Emergency Recovery Review Open → Closed (the Guardian closes it).

**Escalation contacts (by role):** integrity events, override review, post-use reviews → Guardian; configuration mechanics and admin-only acts → System Administrator; committee process → Committee Chair; contract questions → Legal / Contract Manager; funding → Budget Approver (FP&A); subcontract tiers above 30% → Procurement Committee / Executive Procurement Committee.

**Links:** [Procurement Buyer](04_procurement_buyer.md) · [Fast-Track User](09_fasttrack_user.md) · [Guardian](23_guardian_compliance.md) · [Tender Administrator](07_tender_administrator.md) · [Award Approver & Committees](16_award_approver_committees.md) · [Vendor Performance Owner](20_vendor_performance_owner.md) · [System Administrator](25_system_administrator.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
