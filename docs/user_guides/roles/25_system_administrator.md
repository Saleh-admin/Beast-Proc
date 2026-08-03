# BEAST PROC Role Guide — System / Configuration Administrator

## A. Guide identity

- **Role name:** System / Configuration Administrator. The system displays it as **System Administrator**.
- **Your access role:** your access role in the system is called **BEAST Administrator**. On a fresh install, the platform seeds the base admin account into it; every other user gets it through the role assignment screen, Role Configuration (ZROL01).
- **Audience:** the people who configure BEAST PROC — workflows, approval matrices, roles, no-conflict rules, notification rules, settings — and keep the platform healthy.
- **Purpose of this guide:** the configuration lifecycle (versioned, maker-checker), role administration, the deployment obligations that ship unfinished by design, and the sharp line between *administering the platform* and *acting in the procurement flow* — a line the admin's technical powers make easy to cross and governance forbids crossing.
- **Current-state as-of 2026-08-02.** Examples are fictional.
- **Related roles/aliases:** "sysadmin", "config administrator", "BEAST admin" — all this role. The [Head of Procurement](06_head_of_procurement.md) co-owns the governance configuration menus; the [Guardian](23_guardian_compliance.md) and [Auditor](24_auditor.md) watch what you change.

Two facts frame everything below. First, the role can **create, read, change and delete essentially everything** — with deliberate exceptions: the audit trail and the document-access log only accept new entries, even from you (no edit, no delete); the report execution log cannot be edited or deleted; and the Override Log refuses edits outright. Second, the admin is **exempt from most role gates** — the server checks that stop other roles let an administrator pass. That exemption exists for recovery and administration, **not** as an operational shortcut: several controls still bind you (maker-checker on configuration, the grow-only evidence, the no-conflict engine, envelope discipline), and every act you take is attributed and permanent.

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It runs every purchase as **one controlled record from need to closure**. A Business Unit (BU) employee raises a Purchase Request (PR — a request to buy). The request is approved on business merit and funded against an exact budget line. It is sourced by the configured route, competed where policy demands competition, evaluated by committees under sealed-envelope discipline, awarded, contracted where value or duration requires it, turned into a Purchase Order (PO), delivered, receipted and closed. Every decision is in-system, attributed and audited.

The typical corporate request journey is:

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the System Administrator acts across the BEAST PROC journey](published/assets/figures/lifecycle_25.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

Returned, Rejected and Cancelled are the correction and exit loops. Which stages exist, which are approval stages, which are protected (unskippable even by an emergency fast track) and which auto-advance is **workflow data you administer**, not code. The shipped seed defines the corporate journey above, and routes can point departments or the event context at other workflow definitions — your site's settings decide this.

The platform's standing directive is **config-first**: no approval, role gate or stage is hard-coded. WHO approves lives in the approval matrix (value bands, stages, departments, with approval authority resolved at approval time — it is not a stage). WHERE approvals happen lives in the workflow definition. Discrete role-gated actions resolve their authorised groups from settings, defaulting to the shipped role groups. No-conflict rules — the system never lets one person hold both sides of a sensitive step — are an engine plus seeded rules: the engine always runs (a protected invariant); how strictly each rule is enforced is configuration. Tasks with deadlines on a Sunday–Thursday calendar route the work; an in-app notification rule catalogue informs; documents attach as controlled evidence; the audit trail can only grow, for everyone.

Vocabulary: **PR** (requester hub) → **sourcing case** → **tender/RFQ/RFP** → **award** → **contract** → **PO** → **receipt** → **closeout**; requests are **corporate** or **event** context, exactly one each.

For you specifically: BEAST PROC treats configuration like a transaction. Policy lives in **versioned configuration sets** with a lifecycle (Draft → Validated → Simulated → Under Review → Approved → Published → Superseded), an integrity checksum computed at publication, immutability once published, and **maker-checker**: the person who makes a configuration version can never approve or publish it. That is a seeded, blocking no-conflict rule, and it binds administrators too. Transactions snapshot the configuration versions in force at submission, so changing policy tomorrow never rewrites today's records.

## C. Role definition

- **Mission:** keep the governed machine configured, staffed (roles), observable and healthy — while never becoming an actor in the procurement decisions it governs.
- **Authority / decision rights:** author and (for others' changes) check and publish configuration versions; administer workflows, matrices, routes, no-conflict rules, notification rules and settings; grant and revoke roles through the role assignment screen; maintain guardian rules, error codes, screen codes and integrations; perform recovery actions where an admin exemption exists — with a reason, and expecting review.
- **Required inputs:** an approved change request or policy decision for any control-relevant change; the policy constants (technical floor 70, combined weights 60/40, contract triggers, subcontracting thresholds) — these are **policy, not tuning knobs**; changing a frozen constant is a policy change, not a configuration tweak.
- **Outputs / evidence:** published configuration versions (checksummed, maker/checker stamped, with a full audit chain); audited role grants and changes; setting changes; guardian rule maintenance.
- **Visibility:** everything, subject to the grow-only carve-outs. Opening a sensitive-flagged configuration version is itself recorded — reads of sensitive policy are evidence too.
- **Restricted info:** technically almost none — which is why *discipline* is the control: do not read sealed envelopes, scores in progress or confidential rate cards without an administration reason; your access patterns are traceable.
- **Never-do actions:** never use the admin exemption to move a stuck transaction as a favour (the stage owner advances, or a governed fast track skips); never approve, award or issue in place of the responsible role; never edit a user's permissions directly instead of recording a role assignment; never "fix" data whose governed correction path exists (returns, moderation, transfers, reclassification, overrides); never publish your own configuration version.
- **No-conflict boundaries:** the maker-checker rule on configuration blocks you like anyone else; the no-conflict engine consults the audit trail regardless of who acts; envelope discipline, score immutability and the grow-only evidence have no admin bypass. The admin *is* exempt from role-membership gates (for example, the PO-confirm check accepts an administrator as an alternative) — treat those exemptions as break-glass, with a documented reason each time.
- **Upstream handoffs:** policy rulings (from procurement governance), change requests, defect reports from Guardians and Auditors, and the day-one deployment obligations (§F.6).
- **Downstream handoffs:** every operating role — your configuration *is* their working environment. Guardians review your flagged actions; Auditors trace your configuration and role-change chains.
- **Delegation/backup:** at least two administrators are structurally necessary — maker-checker on configuration cannot be satisfied by one person. Membership itself is granted via ZROL01 (audited).

> **Control note:** the admin exemption from role gates exists so the platform can always be recovered — it is not an operating mode. The design assumption is that an administrator acting operationally is an *exception to be reviewed*, and the trail guarantees the review is possible.

## D. My work and navigation

1. **"Configuration"** (root menu) — your home, sectioned by audience:
   - **"Procurement Setup"** (shared with buyer/category manager/Head of Procurement): "Spend Classification", "Procurement Playbooks", "Evaluation Templates", "Committees".
   - **"Finance Setup"** (shared with FP&A): "Budget Periods & Versions", "Budget Validation Policy", "Financial Dimensions (MoF)" ▸ "Dimension Registry" / "GL Account Defaults" / "Simulate" (admin-only).
   - **"Governance & Workflow"** (shared with the Head of Procurement): "Configuration Versions", **"Workflow Designer (ZWFD01)"**, "Workflows", "Workflow Routes", "Segregation of Duties" (the no-conflict rules), "Configuration Simulator", "Policy & Thresholds", "Standing DoA Delegates" (standing approval-authority delegates), **"Role Assignments"** (opens **"Role Configuration (ZROL01)"**), "Approval Matrix", "Migrate Legacy DoA Seed" (admin), and **"Advanced"** (admin-only — the per-record fallback for what the Workflow Designer now covers as the primary path).
   - **"Platform & Integrations"** (admin + auditor): "T-Code Registry", "SLA & Notifications", "Error Codes", "Override Log", "Report Execution Log", "Integration Monitor".
2. **Navigation gating** — what each role sees in the menu tree is itself an administered artifact. Remember it is presentation only — the server-side access rules, data-level rules and code checks are the real controls.
3. **"Audit Center"**, **"Fast Track & Oversight"**, all operational trees — visible to you for support, not for operating.
4. **Finding work:** defect and change tasks in **"My Role Workspace"**; escalations arrive as activities (unacknowledged guardian alerts escalate to administrators automatically).


### What it looks like

![The approval table — the configuration rows that decide who approves at which value, per stage and department](published/assets/screens/approvals_queue.png)

*Screenshot — The approval table — the configuration rows that decide who approves at which value, per stage and department.*

*All screenshots come from a demonstration system — names, numbers and records are sample data; your screen will show your own.*

## E. Role stage map

You own no lifecycle stage; the table maps each stage to the configuration you own behind it, and the failure signature that reaches you.

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Draft/Submitted | Intake failures: mandatory-dimension errors (the message mentions FD-001), route resolution | Fix the dimension registry / GL Account Defaults / workflow routes via a governed change | Maker-checker where versioned; refresh derived defaults (the refresh is audited — user-entered values are never silently changed) | New configuration version / corrected registry rows | Requester retries | — | Promptly — intake is blocked |
| Business Review / Budget Check / Award (approval stages) | **The "no active matrix rows" error (APR-001) on entering an approval stage** — all shipped matrix template rows are inactive by design | Activate or author the matrix rows for the stage and band; assign the approver source (role pool, named + alternate, or department-head derivation) | The requester-exclusion rule will apply; deadlock escalation pools configured | Active matrix rows; audit entries | Approvers | — | Blocking — highest priority |
| Budget Check | Budget mode and policy questions (the mode ships as "external"), validation severities | Adjust the budget mode rules / validation policy via Finance Setup | FP&A concurrence | Configuration change | FP&A | — | — |
| Sourcing | Route policy: the sourcing-routes version (bands, lead days, minimum vendors), route conditions, the anti-splitting setting | New published configuration version (maker-checker) | Policy bands vs the frozen constants | Published version + checksum | Buyer | — | — |
| Tendering / Evaluation | Weights-deviation noise: the combined-weights setting ships as 70/30 vs the 60/40 policy; template and threshold governance (the 70 floor can be raised, never lowered) | Correct the setting; maintain evaluation and committee templates | Frozen policy constants respected | Setting change; template versions | Tender Admin / Chair | — | Fix before release volume grows |
| Contract | The contract operating mode (Juro e-signature by default) and **signature simulation, which ships ON — it must be OFF in production**; the formal-trigger rules | Setting changes with governance sign-off | Legal concurrence | Setting audit trail | Legal | — | Pre-go-live gate |
| Purchase Order | Price tolerance (ships at 0 — strict), amendment tolerance, the legacy-approval compatibility switch | Setting tuning per policy | Buyer / Head of Procurement concurrence | Setting change | PO Issuer | — | — |
| Any stage | Role and access requests; guardian rule membership; no-conflict rule tuning | ZROL01 assignments; guardian rules (1–3 named holders); rule enforcement levels | Delegated assignments need a reason; guardian users must hold the Guardian role first | Audited grant/change entries | Requesting role | Revoke = end-date the assignment | — |
| Any stage | "Please unblock this record" | Diagnose; route to the stage owner or a governed exception — **do not** admin-advance | Is there a governed path? Almost always yes | Comment + redirect | Stage owner | — | — |

**Not applicable stages:** none are yours to act in operationally; Delivery and Closed rarely produce admin work beyond closure-policy settings.

## F. Step-by-step operating guide

The controls in this section, at a glance:

![How the system finds the right approver from configuration at decision time](published/assets/figures/fig_approval_resolution.svg)

*Figure — How the system finds the right approver from configuration at decision time.*


### F.1 Change governed configuration (the versioned lifecycle)

1. **Trigger:** an approved change to policy-bearing configuration (routes, thresholds, matrices-as-config, notification catalogues, dimension rules…).
2. **Where:** **Configuration ▸ Governance & Workflow ▸ "Configuration Versions"**.
3. **Steps:** open the current published version of the code → **"New Version"** (published versions are immutable; changes happen in a new draft) → edit the rules → **Validate** → **Simulate** (use the **"Configuration Simulator"** to test against representative transactions) → **Submit for Review**.
4. **Control checks:** the checker steps are **not yours if you were the maker**. The approve and publish actions refuse the maker with a "maker-checker violation" message (it mentions APR-001). A **different** administrator (or authorised checker) approves and publishes.
5. **System result + audit:** publication supersedes the previous version, stamps the publication time, computes the integrity **checksum**, and records the publication. Transactions submitted from now on snapshot this version; historical transactions keep theirs. Sensitive-flagged versions record wide reads; **"Compare with Previous"** renders the rule differences; **"Export Package"** produces a checksummed transport file.
6. **Next owner:** the roles the configuration serves.
7. **Correction:** a published mistake is corrected by *another* new version — never by editing (blocked) or deleting (only drafts delete).
8. **Done when** the new version shows Published, the checker is not the maker, and a spot transaction resolves the new behaviour.

### F.2 Grant or change a role (ZROL01)

1. **Trigger:** onboarding, role change, backup coverage, revocation.
2. **Where:** **Configuration ▸ Governance & Workflow ▸ "Role Assignments"** → the **"Role Configuration (ZROL01)"** action.
3. **Steps:** create a role assignment for the user and role, with effective dates and scope fields (entity/BU/category/amount band/method/stage) as applicable. Note honestly: the scope fields are recorded, but membership currently applies the role globally — scoping is documentation plus roadmap, not enforcement, today. Delegated assignments require a reason and an end date.
4. **Control checks:** never edit the user's permission groups directly — the register is the governed path. Membership is applied automatically (immediately, and re-checked daily), and every grant and revoke writes an audit entry.
5. **Special cases:** Guardian rule membership additionally requires the user to hold the Guardian role *before* being named on a rule (1–3 users per rule). The two committee groups (Procurement Committee / Executive Procurement Committee) do **not** carry baseline access — holders need another BEAST role to use the system. External reviewer logins are set up by hand with only the External Reviewer role; we could not confirm an automated flow for this in the current system — treat it as a manual ZROL01 procedure.
6. **Done when** the assignment is active, membership has applied, and the audit entry exists.

### F.3 Author workflows and routes (ZWFD01)

1. **Where:** the **"Workflow Designer (ZWFD01)"** (primary path); the **"Advanced"** admin-only menus remain as the per-record fallback.
2. **Steps:** maintain the workflow definition's stages — sequence, stage code (the stage code *is* the record's state), owner role group (never a named person), approval flag, protected flag (unskippable even by a fast track), skippable flag, auto-advance, deadline hours. Add **Workflow Routes** to send department/context combinations to specific definitions (for example, an event-context definition). No routes ship, so out of the box every request runs the seeded corporate workflow.
3. **Control checks:** know the seed hazards. The shipped stage seed is not re-applied by module upgrades — flag changes you expect from an upgrade will not re-assert. And a stage whose code has no matching state in the system cannot sync. Test in the Simulator and on a staging record.
4. **Done when** a test request walks the intended stage bar and the timeline shows the expected owners and deadlines.

### F.4 Activate approval matrices (they ship OFF)

1. **Trigger:** day-one deployment, or the "no active matrix rows" error (APR-001) at an approval stage.
2. **Where:** the **"Approval Matrix"** (Governance & Workflow).
3. **Steps:** the shipped matrix template rows are **all inactive by design**. Assign users to roles first (ZROL01), then unarchive or author rows per stage × value band × context × department, choosing the approver source: a **role pool**, a **named approver with a windowed alternate** (a role and a named user on one row is refused), or **department-head derivation** (walks the requester's department managers upward). Configure the deadlock escalation pools.
4. **Control checks:** the engine excludes the requester from every resolved chain and re-validates authority at decision time; **"Standing DoA Delegates"** substitute for department heads within their windows; self-delegation is refused.
5. **Done when** a test request resolves a full chain at each approval stage with the requester excluded.

### F.5 Notification rules

1. **Where:** **Configuration ▸ Platform & Integrations ▸ "SLA & Notifications"**.
2. **What ships:** a catalogue of about 40 in-app rules. They cover the requester and parties (submission receipt, approvers notified, approved/refused, targeted returns, award approved, PO issued and acknowledged, receipt certified, vendors invited, deadline warnings and escalations) and role-routed events (buyer intake, guardian alerts, FP&A budget actions, Head of Procurement exceptions, and the non-lowest-award notice to Guardians). All ship on the **in-app channel**; switching a rule to e-mail requires setting it to e-mail (or both) and attaching a mail template — none ship.
3. **Done when** the intended audience actually receives a test event under **"My Notifications"** (and by mail if configured).

### F.6 Day-one / production deployment obligations

The platform deliberately ships several settings that **must** be visited before production:

- [ ] Approval matrix rows activated per stage and band (§F.4) — without them, approval stages block with the "no active matrix rows" error (APR-001).
- [ ] The combined-weights evaluation setting corrected to **60/40** (ships as 70/30 — until fixed, every tender release raises a guardian weights-deviation flag).
- [ ] Contract signature simulation switched **off** (ships on).
- [ ] The budget operating mode reviewed (ships as "external"); the external-evidence and approver-group settings set.
- [ ] The sourcing route bands reviewed against the policy value bands (the shipped boundaries differ from the policy tiering — align deliberately and record the decision).
- [ ] The anti-splitting policy setting decided (unset = warn-only).
- [ ] Guardian rules named (1–3 holders each) and acknowledgement deadlines set.
- [ ] Notification rules audience-verified; e-mail channels attached where wanted.
- [ ] Estimation resources/drivers and branding seeded (still hand-set — a named pre-go-live gate).
- [ ] Role assignments entered for every operating persona; dual-control pairs staffed (two Bid Openers; two administrators for maker-checker).

### F.7 When asked to use admin power operationally — the refusal procedure

1. Identify the governed alternative (the stage owner's button, a fast track, moderation, a transfer, an override by an Overrider, a retender, delegation).
2. Refuse the direct intervention in writing on the record, naming that alternative and its owner.
3. If a genuine platform defect blocks every governed path, perform the minimal recovery under your exemption **with a documented reason**, notify the Guardian, and open the defect fix. The audit trail will show exactly what you did — that is the deal.

## G. Decision guide

### G.1 Which instrument for which change?

| Need | Instrument | Guarded by |
|---|---|---|
| Policy threshold, route band, rule catalogue | New **configuration version** → a checker publishes | Maker-checker; immutability; checksum |
| Who approves at a stage/band | **Approval Matrix** rows (+ Standing DoA Delegates) | Requester exclusion; decision-time re-validation |
| Which stages exist / deadlines / protection | **Workflow Designer (ZWFD01)** + Workflow Routes | Engine-only stage moves; protected/skippable flags |
| Who holds a role | **ZROL01 role assignment** (never direct permission edits) | Audited grants; reasoned delegation |
| A discrete action's authorised group | The per-action authority setting | Config-first resolution; the admin always passes — document changes |
| One record's wrong derived value | Route to a governed **override** (Overrider role) — not an admin edit | Override Log + guardian flag |
| One record's wrong stage | The stage owner acts, or a governed fast track | Engine + protected stages |
| A frozen policy constant (the 70 floor, 60/40, the 5M contract trigger, the 30/50 subcontracting limits) | **Policy change process first** — then configuration | Frozen constants are policy, not tuning |

### G.2 May I approve/publish this configuration version?

Only if you are **not** its maker. If both administrators touched the draft, the one who did *not* create the version record acts as checker; if that is ambiguous, restart with a clean maker. Never ask for the maker-checker rule to be relaxed to get a change through faster — the block is enforced inside the lifecycle itself.

### G.3 Grant requests

| Request | Decision |
|---|---|
| "Give me admin so I can see everything" | Refuse — grant the specific role; visibility ≠ authorisation anyway |
| "Add me to Bid Openers, I'm covering the ceremony" | Grant via ZROL01 if approved — and check the no-conflict exposure (the releaser must be a different person) |
| A committee-group-only user says the system looks blank | Expected — those groups carry no baseline access; grant the appropriate operating role too |
| "Make me a Guardian on that rule" | Role first (ZROL01), then name on the rule; max 3 per rule |
| "Temporarily approve for X while on leave" | A standing delegate or the per-decision delegate window — never impersonation |

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** first week after go-live, a fictional Facilities request reaches Business Review and blocks: the system shows the "no active matrix rows" error (APR-001) on entering an approval stage. Root cause: the shipped matrix templates are inactive by design, and this department and band were missed during cutover.

**Starting state:** request stuck entering Business Review; requester and approver waiting.

**Your actions:**
1. Reproduce and confirm the failure signature (that error at an approval stage = missing matrix rows) — not a defect, a deployment gap.
2. Verify the people first: the intended business approvers hold their role via ZROL01 (grant any missing assignment — audited).
3. In the **"Approval Matrix"**, author or unarchive the row set for Business Review × the relevant value bands × the department: approver source = role pool for the low band, department-head derivation for the higher band.
4. Maker-checker where the change is version-governed: your colleague administrator reviews and publishes or confirms the governance change — you made it, so you don't check it.
5. Test with the Configuration Simulator and one staging request; then have the stage owner retry the live request — the engine resolves the chain and opens the approval.

**BU/event context:** corporate; nothing event-specific.
**Route + why:** the request's RFQ route was never the problem — the approval-stage configuration was.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Business Approver | Reports the matrix error at Business Review | Administrator | Request blocked |
| Administrator (maker) | Matrix rows authored + role assignments verified | Checker administrator | Rows pending check |
| Checker administrator | Reviews and activates/publishes | Approvers | Chain resolvable |
| Business Approver | **Approve** on the reopened request | FP&A (Budget Check) | Business Review → Budget Check |

**Exception/correction loop:** your first row accidentally paired a role *and* a named user — the matrix refuses that combination; you split it into two correctly formed rows.
**Confidentiality & no-conflict:** you never approved the request yourself, though your exemption technically allowed intervention; maker-checker kept your change verified by a second person.
**Final result:** the stage unblocked through configuration, not through admin action on the record.
**Common mistake + recovery:** "just approving it as admin to unblock the week". Recovery: if it already happened, the decision is attributed to you forever — notify the Guardian, document why, and fix the matrix immediately so it never recurs.

### Example 2 — Event framework call-off

**Scenario facts:** the events team asks for event-context requests to run a leaner journey — event procurement executes at object level and should not sit in the corporate sourcing/tendering stage bar. You are asked to configure an event workflow and route, in time for a fictional festival's call-off wave.

**Starting state:** all requests, corporate and event, run the seeded corporate workflow (no routes ship).

**Your actions:**
1. Design in **ZWFD01**: create an event workflow definition with the agreed stage set, keeping Business Review and Budget Check as **protected approval stages** — event speed never removes business or funding approval. (A live environment ran exactly such a variant, purely as configuration.)
2. Verify each stage code maps to a valid request state — the stage code *is* the state; the engine cannot sync a stage whose code has no state.
3. Create a **Workflow Route**: context = event → the new definition; add the required document types (the event sourcing-pack slots) as the route demands.
4. Matrix coverage: confirm approval matrix rows cover the event context for each approval stage — a context-filtered matrix with no event rows would recreate Example 1's block at first use.
5. Maker-checker: a second administrator reviews the definition and route on staging with a test event request (framework call-off shape: coverage computed, competition stages absent or passed through), then activates.
6. Announce to the requester and buyer audience: event requests now show a different stage bar — expected, governed, documented.

**BU/event context:** event — the whole point; the Event dimension and event controls (the mandatory operational addendum on tendered event work) are untouched by the workflow change.
**Route + why:** framework call-off under active framework coverage — your workflow change affects the *stage bar*, never the call-off's own gates (coverage validity, ceiling, budget, PO authority).

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Events team | Approved change request | Administrator | Design begins |
| Administrator (maker) | ZWFD01 definition + event route + matrix coverage check | Checker administrator | Staged |
| Checker administrator | Staging walk-through with a test call-off request | Administrator | Activated |
| Requester (events) | New event request follows the event definition | Buyer | Call-off executes; approvals intact |

**Exception/correction loop:** on staging, the test request stalls — the event definition's approval stage had no matching event-context matrix row; you add it *before* production sees the problem. That is what the simulate-and-stage discipline is for.
**Confidentiality & no-conflict:** no live transaction touched during the build; the checker was not the maker.
**Final result:** event requests run the governed lean journey; corporate requests unchanged; both fully approvable.
**Common mistake + recovery:** promising "identical stage bars for every request" in user communications. Recovery: stage sets are workflow data — document the per-context journeys and keep the guide pack's stage maps labelled as the *typical corporate* journey.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** an escalated formal tender is in flight when the Guardian reports the weights-deviation flag firing on **every** tender release, platform-wide. Diagnosis: the combined-weights setting still holds its shipped value of **70/30**, while frozen policy says **60/40**. Meanwhile the tender team asks you to "quickly raise" one template's technical floor from 70 to 75 for this tender, and someone requests the release deadline be edited directly "because the addendum path is slow".

**Starting state:** live tender released; guardian noise on every release; two change requests and one bad request on your desk.

**Your actions:**
1. **Setting fix (legitimate, governed):** correct the combined-weights setting to 60/40 — a policy-restoring change, with the policy constant as authority. Record the rationale; have your fellow administrator verify. Note for the record: already-released tenders keep their **frozen snapshots** — the fix applies to future releases, and the historical deviation flags stand as explained noise.
2. **Template floor 70 → 75 (legitimate):** allowed — floors can be **raised**, never lowered; the template validation enforces the 70 minimum. Route it through template governance (maker-checker on the evaluation template change) rather than an ad-hoc edit mid-tender; the current tender's threshold was snapshot at release approval and is not retroactively rewritten.
3. **Deadline edit (refuse):** submission deadlines are frozen once the tender leaves its editable states. The only sanctioned change path is a formal **addendum** with a new deadline, issued by the Tender Administrator and acknowledged by all vendors. Refuse the direct edit in writing; name the addendum path and its owner. Even the admin exemption is irrelevant here: the freeze is a server-enforced block whose single bypass is reserved for the addendum flow itself.
4. Close the loop with the Guardian: setting fixed, template change checked, refusal documented — three signals settled.

**BU/event context:** corporate multi-package tender; committees and sealed envelopes in force — none of your changes touched envelope discipline.
**Route + why:** escalated to a formal tender; its rigour is exactly why the change paths are formal.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Guardian | Weights-deviation pattern report | Administrator | Diagnosis: shipped setting |
| Administrator (maker) | Setting corrected to 60/40 + rationale | Second administrator | Verified; future releases clean |
| Administrator | Template floor raised 70→75 via governed template change | Checker | Applied to future evaluations |
| Administrator | Written refusal of the deadline edit; addendum path named | Tender Administrator | Addendum issued; vendors acknowledge |

**Exception/correction loop:** the refusal + redirect *is* the loop — the tender's deadline moved lawfully via the addendum, with every vendor notified equally.
**Confidentiality & no-conflict:** you read no envelope content; the setting and template changes were verified by a second person; the release snapshots of in-flight tenders were left untouched.
**Final result:** platform noise eliminated at the cause; one control-strengthening change shipped; one bypass refused with its governed alternative delivered.
**Common mistake + recovery:** editing seeded data directly in the database, or via the "Advanced" menus, to silence a symptom. Recovery: treat "Advanced" as a per-record fallback only. Symptoms trace to configuration causes — fix those through the versioned path, and record what was touched if an emergency edit ever happened.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Must NOT be bypassed |
|---|---|---|---|---|
| "No active matrix rows" error (APR-001) entering any approval stage | No active matrix rows (the templates ship inactive) | Author/activate rows (§F.4); verify the role assignments first | Administrator | The approval-stage requirement itself |
| "Maker-checker violation" message (APR-001) on approve/publish | You made the version you are trying to approve | A different administrator checks; restart with a clean maker if ambiguous | Second administrator | Maker-checker |
| "Published configuration versions are immutable" | Editing a published version | **"New Version"**, change, re-run the lifecycle | Administrator | Immutability + checksum |
| Guardian weights-deviation flag on every release | The shipped weights setting (70/30) vs the 60/40 policy | Correct the setting; released tenders keep their frozen snapshots | Administrator | Frozen release snapshots |
| Contract signatures "working" suspiciously easily | Signature simulation still on | Turn it off for production; verify the status mapping | Administrator + Legal | Signature evidence requirements |
| User visible in a menu but the action refused | Menu gating is presentation; the server check (role/authority/no-conflict) refused | Grant the proper role via ZROL01, or accept the refusal — never widen access rules to silence a server check | Administrator | Server-side controls |
| Role granted but the user still lacks access | Membership sync pending, or the group carries no baseline (committee groups) | Run or wait for the sync; grant an operating role alongside committee badges | Administrator | The governed grant path (no direct permission edits) |
| Cannot edit or delete an audit entry, timeline row, Override Log row or report execution row | Grow-only by design — for the admin too | Corrections are new entries by the acting role | — | Grow-only evidence |
| Asked to skip a protected stage "just once" | Misunderstanding of fast-track scope | Even an approved fast track cannot skip protected stages; the stage owner must act | Stage owner / Head of Procurement | Protected stages |
| An upgrade didn't re-apply a stage flag change | Seeded stage data is not re-applied by upgrades | Apply the change explicitly via ZWFD01 and record it | Administrator | — |

## J. Checklists and quick reference

### Start-of-task checklist
- [ ] Is this change policy-bearing? → the versioned configuration path, not a quick edit
- [ ] Is there an approved change request / policy ruling behind it?
- [ ] Who is my checker? (Never self-check)
- [ ] Does it touch a frozen policy constant? → policy process first

### Before-publish checklist
- [ ] Validated + Simulated (Configuration Simulator / staging record)
- [ ] Checker ≠ maker
- [ ] Differences reviewed (**"Compare with Previous"**)
- [ ] Downstream roles informed of the behaviour change
- [ ] In-flight transactions considered (snapshots protect them — confirm that is acceptable)

### Handoff checklist
- [ ] Change documented: what, why, authority, version/checksum reference
- [ ] Guardian notified where the change settles a flagged pattern
- [ ] Affected role guides / user communications updated
- [ ] The day-one obligations list (§F.6) re-checked after any environment rebuild

### Confidentiality / no-conflict checklist
- [ ] No operational decisions taken under the admin exemption (or: reason documented + Guardian notified)
- [ ] No sealed or commercial content read without an administration reason
- [ ] Role grants via ZROL01 only; delegations reasoned and end-dated
- [ ] Own configuration versions never self-approved

### Status glossary (role-relevant)
| Term | Meaning |
|---|---|
| Configuration version lifecycle | Draft → Validated → Simulated → Under Review → Approved → Published → Superseded |
| Maker-checker | The maker of a configuration version can never approve or publish it (blocking) |
| Checksum | An integrity fingerprint computed over the rule content at publication — the transport and integrity anchor |
| Snapshot references | The published version set stamped on each transaction at submit — policy changes never rewrite history |
| Protected stage | A workflow stage that cannot be skipped, even by an approved fast track |
| ZROL01 / ZWFD01 | The Role Configuration screen / the Workflow Designer screen |
| Authority settings | The per-action and per-role settings that resolve which group may perform each gated action |

### Escalation contacts (by role)
- Governance decisions on procurement policy → **Head of Procurement**
- Frozen policy constants → procurement governance (policy change process), then configuration
- Exception oversight and flagged-pattern review → **Guardian**
- Independent assurance of your change trail → **Auditor**
- Budget policy and mode decisions → **Budget Approver (FP&A)**

### Links
[Head of Procurement](06_head_of_procurement.md) · [Guardian (Compliance Oversight)](23_guardian_compliance.md) · [Auditor](24_auditor.md) · [Overrider](22_exception_authority_overrider.md) · [Budget Approver (FP&A)](03_budget_approver_fpa.md) · [Tender Administrator](07_tender_administrator.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
