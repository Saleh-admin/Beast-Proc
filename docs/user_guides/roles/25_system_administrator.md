# BEAST PROC Role Guide — System / Configuration Administrator

## A. Guide identity

- **Role name:** System / Configuration Administrator. System display name: **System Administrator**.
- **System group:** `beast_proc_core.group_beast_admin` (implies `beast_proc_core.group_beast_user`). The platform's bootstrap seeds the base Odoo admin user into this group on a fresh install; every other user enters through the role assignment register (ZROL01). **[Current]**
- **Audience:** the people who configure BEAST PROC — workflows, approval matrices, roles, SoD rules, notification rules, parameters — and keep the platform healthy.
- **Purpose of this guide:** the configuration lifecycle (versioned, maker-checker), role administration, the deployment obligations that ship unfinished by design, and the sharp line between *administering the platform* and *acting in the procurement flow* — a line the admin's technical powers make easy to cross and governance forbids crossing.
- **Current-state as-of 2026-08-02.** Examples are fictional.
- **Related roles/aliases:** "sysadmin", "config administrator", "BEAST admin" — all this role. The [Head of Procurement](06_head_of_procurement.md) co-owns governance configuration menus; the [Guardian](23_guardian_compliance.md) and [Auditor](24_auditor.md) watch what you change.

Two facts frame everything below. First, the group has **full create/read/write/delete on essentially every model** — with deliberate exceptions: the audit trail and document-access log are **create-only even for you** (no edit, no delete), the report execution log cannot be edited or deleted, and the Override Log refuses edits in code. **[Current]** Second, the admin is **exempt from most role gates** (`assert_group`-style checks and the configurable authority resolver always pass a BEAST admin) — an exemption that exists for recovery and administration, **not** as an operational shortcut, because several controls still bind you (maker-checker on configuration, append-only evidence, the SoD engine, envelope discipline) and every act you take is attributed and permanent. **[Current]**

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. It runs every purchase as **one controlled record from need to closure**: a Business Unit (BU) employee raises a Purchase Request (PR); the request is approved on business merit, funded against an exact budget line, sourced by the configured route, competed where policy demands competition, evaluated by committees under sealed-envelope discipline, awarded, contracted where value or duration requires it, turned into a Purchase Order (PO), delivered, receipted and closed. Every decision is in-system, attributed and audited.

The typical corporate PR journey is:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

with `returned`, `rejected` and `cancelled` as correction/exit loops. Which stages exist, which are approval stages, which are protected (unskippable even by emergency Fast Track) and which auto-advance is **workflow data you administer**, not code — the shipped seed defines the corporate journey above, and routes can point departments or the event context at other definitions. **[Configuration-dependent]**

The platform's standing directive is **config-first**: no approval, role gate or stage is hard-coded. WHO approves lives in the Approval Matrix (value bands, stages, departments, with Delegation of Authority resolved at approval time — DoA is not a stage); WHERE approvals happen lives in the workflow definition; discrete role-gated actions resolve their authorized groups from parameters, defaulting to the shipped role groups. Segregation of Duties (SoD) is an engine plus seeded rules: the engine always runs (protected invariant); the rules' enforcement is configuration. Tasks with SLAs on a Sunday–Thursday calendar route the work; a custom in-app notification rule catalogue informs; documents attach as controlled evidence; the audit trail is append-only for everyone.

Vocabulary: **PR** (requester hub) → **sourcing case** → **tender/RFQ/RFP** → **award** → **contract** → **PO** → **receipt** → **closeout**; requests are **corporate** or **event** context, exactly one each.

For you specifically: BEAST PROC treats configuration like a transaction. Policy lives in **versioned configuration sets** with a lifecycle (Draft → Validated → Simulated → Under Review → Approved → Published → Superseded), SHA-256 checksums at publication, immutability once published, and **maker-checker**: the person who makes a configuration version can never approve or publish it — that is seeded SoD rule **SOD-07**, and the block binds administrators too. Transactions snapshot the configuration versions in force at submission, so changing policy tomorrow never rewrites today's records. **[Current]**

## C. Role definition

- **Mission:** keep the governed machine configured, staffed (roles), observable and healthy — while never becoming an actor in the procurement decisions it governs.
- **Authority / decision rights:** author and (for others' changes) check/publish configuration versions; administer workflows, matrices, routes, SoD rules, notification rules and parameters; grant/revoke roles through the role assignment register; maintain guardian rules, error codes, T-codes, integrations; perform recovery actions where a gate's admin exemption exists — with reason and expectation of review.
- **Required inputs:** an approved change request or policy decision for any control-relevant change; the policy constants (technical floor 70, combined weights 60/40, contract triggers, subcontracting thresholds) which are **policy, not tuning knobs** — changing a frozen constant is a policy change, not a configuration tweak.
- **Outputs / evidence:** published configuration versions (checksummed, maker/checker stamped, `CFG-*` audit chain); role assignment audits (`SEC-ROLE-GRANT` / `SEC-ROLE-CHANGE`); parameter changes; guardian rule maintenance.
- **Visibility:** everything, subject to the append-only carve-outs. Sensitive-flagged configuration versions log a `CFG-ACCESS` audit when opened wide — reads of sensitive policy are themselves evidence. **[Current]**
- **Restricted info:** technically almost none — which is why *discipline* is the control: do not read sealed envelopes, scores in progress or confidential rate cards without an administration reason; access patterns are traceable.
- **Never-do actions:** never use admin exemption to move a stuck transaction as a favour (the stage owner advances, or a governed Fast Track skips); never approve/award/issue in place of the responsible role; never edit groups on a user directly instead of a role assignment; never "fix" data whose governed correction path exists (returns, moderation, transfers, reclassification, overrides); never publish your own configuration version.
- **SoD boundaries:** **SOD-07** (maker ≠ checker/publisher on configuration) blocks you like anyone else; the SoD engine's `check_action` consults the audit trail regardless of who acts; envelope record discipline, score immutability and append-only evidence have no admin bypass. The admin *is* exempt from role-membership gates (e.g. the PO-confirm issuer check names admin as an alternative) — treat those exemptions as break-glass, with a documented reason each time. **[Current]**
- **Upstream handoffs:** policy rulings (from procurement governance), change requests, defect reports from Guardians and Auditors, day-one deployment obligations (§F.6).
- **Downstream handoffs:** every operating role — your configuration *is* their working environment. Guardians review your flagged events; Auditors trace your `CFG-*` and `SEC-ROLE-*` chains.
- **Delegation/backup:** at least two administrators are structurally necessary — maker-checker on configuration cannot be satisfied by one person. Membership itself is granted via ZROL01 (audited).

> **Control note:** admin exemption from role gates exists so the platform can always be recovered — it is not an operating mode. The system's design assumption is that an administrator acting operationally is an *exception to be reviewed*, and the trail guarantees the review is possible.

## D. My work and navigation

1. **"Configuration"** (root menu, seq 99) — your home, sectioned by audience: **[Current]**
   - **"Procurement Setup"** (shared with buyer/category manager/HoP): "Spend Classification", "Procurement Playbooks", "Evaluation Templates", "Committees".
   - **"Finance Setup"** (shared with FP&A): "Budget Periods & Versions (ZBUD01)", "Budget Validation Policy", "Financial Dimensions (MoF)" ▸ "Dimension Registry" / "GL Account Defaults" / "Simulate" (admin-only).
   - **"Governance & Workflow"** (shared with HoP): "Configuration Versions", **"Workflow Designer (ZWFD01)"**, "Workflows", "Workflow Routes", "Segregation of Duties", "Configuration Simulator", "Policy & Thresholds", "Standing DoA Delegates", **"Role Assignments"** (opens **"Role Configuration (ZROL01)"**), "Approval Matrix", "Migrate Legacy DoA Seed" (admin), and **"Advanced"** (admin-only, seq 90 — per-record fallback for what the Workflow Designer now covers as the primary path).
   - **"Platform & Integrations"** (admin + auditor): "T-Code Registry", "SLA & Notifications", "Error Codes", "Override Log", "Report Execution Log", "Integration Monitor".
2. **Navigation gating** — what each role sees in the menu tree is itself an administered artifact (menu group overrides); remember it is presentational — server-side access rows, record rules and Python gates are the real controls. **[Current]**
3. **"Audit Center"**, **"Fast Track & Oversight"**, all operational trees — visible to you for support, not for operating.
4. **Finding work:** defect/change tasks in **"My Role Workspace"**; escalations arrive as activities (guardian acknowledgement escalations route to administrators automatically **[Current]**).

## E. Role stage map

You own no lifecycle stage; the table maps each stage to the configuration you own behind it and the failure signature that reaches you.

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| draft/submitted | Intake failures: mandatory dimension errors (FD-001), route resolution | Fix dimension registry / GL Account Defaults / workflow routes via governed change | Maker-checker where versioned; refresh derived defaults (`FD-DEFAULT-REFRESH` audited — user-entered values never silently changed) | New config version / corrected registry rows | Requester retries | — | Promptly — intake is blocked |
| business_review / budget_check / awarded (approval stages) | **APR-001 entering an approval stage: no active matrix rows** — all shipped matrix template rows are inactive by design | Activate/author the matrix rows for the stage/band; assign approver source (role pool, named+alternate, or department-head derivation) | Requester-SoD exclusion will apply; deadlock escalation pools configured | Active matrix rows; audit | Approvers | — | Blocking — highest priority **[Configuration-dependent]** |
| budget_check | Budget mode/policy questions (mode ships `external`), validation severities | Adjust budget mode rules / validation policy via Finance Setup | FP&A concurrence | Config change | FP&A | — | — |
| sourcing | Route policy: SOURCING.ROUTES version (bands, lead days, min vendors), route conditions, anti-splitting policy parameter | New published config version (maker-checker) | Policy bands vs frozen constants | Published version + checksum | Buyer | — | — |
| tendering / evaluation | `EVA-WEIGHTS-DEVIATION` noise: weights parameter ships 70,30 vs policy 60/40; template/threshold governance (70 floor can be raised, never lowered) | Correct the parameter; maintain evaluation/committee templates | Frozen policy constants respected | Parameter change; template versions | Tender Admin / Chair | — | Fix before release volume grows **[Configuration-dependent]** |
| contracted | Operating mode (`juro` default) and **`juro_simulation` ships ON — must be OFF in production**; formal-trigger JSON | Parameter changes with governance sign-off | Legal concurrence | Parameter audit trail | Legal | — | Pre-go-live gate **[Configuration-dependent]** |
| po_issued | Price tolerance (ships `0` — strict), amendment tolerance, legacy-approval shim switch | Parameter tuning per policy | Buyer/HoP concurrence | Parameter change | PO Issuer | — | — |
| any stage | Role/access requests; guardian rule membership; SoD rule tuning | ZROL01 assignments; guardian rules (1–3 named holders); SoD rule enforcement levels | Delegated assignments need a reason; guardian users must hold the group first | `SEC-ROLE-GRANT`/`-CHANGE` audits | Requesting role | Revoke = end-date the assignment | — |
| any stage | "Please unblock this record" | Diagnose; route to the stage owner or governed exception — **do not** admin-advance | Is there a governed path? Almost always yes | Comment + redirect | Stage owner | — | — |

**Not applicable stages:** none are yours to act in operationally; `delivered`/`closed` rarely produce admin work beyond closure-policy parameters.

## F. Step-by-step operating guide

### F.1 Change governed configuration (the versioned lifecycle)

1. **Trigger:** an approved change to policy-bearing configuration (routes, thresholds, matrices-as-config, notification catalogues, dimension rules…).
2. **Where:** **Configuration ▸ Governance & Workflow ▸ "Configuration Versions"**.
3. **Steps:** open the current published version of the code → **"New Version"** (published versions are immutable; changes happen in a new draft) → edit the rules → **Validate** → **Simulate** (use the **"Configuration Simulator"** to test against representative transactions) → **Submit for Review**.
4. **Control checks:** the checker steps are **not yours if you were the maker** — SOD-07: `action_approve` and `action_publish` refuse the maker with APR-001 "Maker-checker violation". A **different** administrator (or authorized checker) approves and publishes. **[Current]**
5. **System result + audit:** publication supersedes the previous version (with `CFG-SUPERSEDE`), stamps `published_at`, computes the SHA-256 **checksum**, and logs `CFG-PUBLISH`. Transactions submitted from now on snapshot this version; historical transactions keep theirs. Sensitive-flagged versions audit wide reads (`CFG-ACCESS`); **"Compare with Previous"** renders the rule diff; **"Export Package"** produces a checksummed transport file. **[Current]**
6. **Next owner:** the roles the configuration serves.
7. **Correction:** a published mistake is corrected by *another* new version — never by editing (blocked) or deleting (only drafts delete).
8. **Done when** the new version shows `published`, the checker is not the maker, and a spot transaction resolves the new behavior.

### F.2 Grant or change a role (ZROL01)

1. **Trigger:** onboarding, role change, backup coverage, revocation.
2. **Where:** **Configuration ▸ Governance & Workflow ▸ "Role Assignments"** → action **"Role Configuration (ZROL01)"**.
3. **Steps:** create a `beast.role.assignment` for the user + role, with effective dates and scope fields (entity/BU/category/amount band/method/stage) as applicable. Note honestly: the scope fields are recorded but membership sync applies the role globally — scoping is documentation-plus-roadmap, not enforcement, today. **[Current]** Delegated assignments require a reason and an end date.
4. **Control checks:** never edit `groups_id` on the user directly — the register is the governed path; sync applies memberships (immediately and via the daily cron) and every grant/revoke writes `SEC-ROLE-GRANT`/`SEC-ROLE-CHANGE`. **[Current]**
5. **Special cases:** Guardian rule membership additionally requires the user to hold the Guardian group *before* being named on a rule (1–3 users per rule); the two committee groups (Procurement Committee / Executive Procurement Committee) do **not** imply baseline access — holders need another BEAST role to use the backend **[Current]**; external reviewer logins are provisioned manually with only the External Reviewer group **[Not evidenced** as an automated flow — treat as a manual ZROL01 procedure**]**.
6. **Done when** the assignment is active, sync has applied it, and the audit event exists.

### F.3 Author workflows and routes (ZWFD01)

1. **Where:** **"Workflow Designer (ZWFD01)"** (primary path); the **"Advanced"** admin-only menus remain as per-record fallback. **[Current]**
2. **Steps:** maintain the workflow definition's stages — sequence, code (the stage code *is* the record state), owner role group (never a named person), `is_approval`, `protected` (unskippable even by Fast Track), `skippable`, `auto_advance`, SLA hours. Add **Workflow Routes** to send department/context combinations to specific definitions (e.g. an event-context definition) — no routes ship, so out of the box every PR runs the seeded corporate workflow. **[Configuration-dependent]**
3. **Control checks:** know the seed hazards: the shipped stage seed is `noupdate` — flag changes you expect from module upgrades will not re-assert; and stages whose code has no matching state selection value cannot sync. Test in the Simulator and on a staging record.
4. **Done when** a test PR walks the intended stage bar and the timeline shows the expected owners and SLAs.

### F.4 Activate approval matrices (they ship OFF)

1. **Trigger:** day-one deployment, or APR-001 "no active matrix rows" at an approval stage.
2. **Where:** **"Approval Matrix"** (Governance & Workflow).
3. **Steps:** the shipped matrix template rows are **all inactive by design** — assign users to roles first (ZROL01), then unarchive/author rows per stage code × value band × context × department, choosing the approver source: a **role pool**, a **named approver with a windowed alternate** (role-and-user on one row is refused), or **department-head derivation** (walks the requester's department managers upward). Configure the deadlock escalation pools. **[Configuration-dependent]**
4. **Control checks:** the engine excludes the requester from every resolved chain and re-validates authority at decision time; standing **"Standing DoA Delegates"** substitute for department heads within windows; self-delegation is refused. **[Current]**
5. **Done when** a test PR resolves a full chain at each approval stage with the requester excluded.

### F.5 Notification rules (NTF-101 … NTF-133)

1. **Where:** **Configuration ▸ Platform & Integrations ▸ "SLA & Notifications"**.
2. **What ships:** a 40-record in-app rule catalogue — requester/party rules (NTF-101 submitted receipt, NTF-102 approvers notified, NTF-103/104 approved/refused, NTF-105 targeted return, NTF-107 award approved, NTF-111/112 PO issued/acknowledged, NTF-113 receipt certified, NTF-114 vendors invited, NTF-120/121 SLA warning/escalation) and role-routed rules (NTF-106 buyer intake, NTF-108 guardian alerts, NTF-109/110 FP&A budget actions, NTF-130/131/133 head-of-procurement exceptions, NTF-132 non-lowest award → Guardian). All ship on the **in-app channel**; switching a rule to e-mail requires setting it to email/both and attaching a mail template — none ship. **[Current]** / **[Configuration-dependent]**
3. **Done when** the intended audience actually receives a test event under **"My Notifications"** (and by mail if configured).

### F.6 Day-one / production deployment obligations

The platform deliberately ships several settings that **must** be visited before production: **[Configuration-dependent]**

- [ ] Approval matrix rows activated per stage/band (§F.4) — without them, approval stages block with APR-001.
- [ ] `beast_evaluation.combined_weights` corrected to **60,40** (ships 70,30 — until fixed, every tender release fires a guardian `EVA-WEIGHTS-DEVIATION`).
- [ ] `beast_contract.juro_simulation` set **off** (ships on).
- [ ] Budget operating mode reviewed (`beast_budget.mode` ships `external`); external-evidence and approver-group parameters set.
- [ ] SOURCING.ROUTES bands reviewed against the policy value bands (the published seed's boundaries differ from the policy tiering — align deliberately and record the decision).
- [ ] Anti-splitting policy parameter decided (unset = warn-only).
- [ ] Guardian rules named (1–3 holders each) and ack SLAs set.
- [ ] Notification rules audience-verified; e-mail channels attached where wanted.
- [ ] Estimation resources/drivers and branding seeded (still script/hand-set — a named pre-go-live gate). **[Current]**
- [ ] Role assignments entered for every operating persona; dual-control pairs staffed (two Bid Openers; two administrators for maker-checker).

### F.7 When asked to use admin power operationally — the refusal procedure

1. Identify the governed alternative (stage owner's button, Fast Track, moderation, transfer, override by an Overrider, retender, delegation).
2. Refuse the direct intervention in writing on the record, naming that alternative and its owner.
3. If a genuine platform defect blocks every governed path, perform the minimal recovery under your exemption **with a documented reason**, notify the Guardian, and open the defect fix. The audit trail will show exactly what you did — that is the deal.

## G. Decision guide

### G.1 Which instrument for which change?

| Need | Instrument | Guarded by |
|---|---|---|
| Policy threshold, route band, rule catalogue | New **configuration version** → checker publishes | SOD-07 maker-checker; immutability; checksum |
| Who approves at a stage/band | **Approval Matrix** rows (+ Standing DoA Delegates) | Requester exclusion; decision-time re-validation |
| Which stages exist / SLAs / protection | **Workflow Designer (ZWFD01)** + Workflow Routes | Engine-only state writes; protected/skippable flags |
| Who holds a role | **ZROL01 role assignment** (never direct group edits) | `SEC-ROLE-GRANT` audits; reasoned delegation |
| A discrete action's authorized group | `beast_authority.*` parameter | Config-first resolution; admin always passes — document changes |
| One record's wrong derived value | Route to a governed **override** (Overrider role) — not an admin edit | Override log + guardian flag |
| One record's wrong state | Stage owner acts, or governed Fast Track | Engine + protected stages |
| A frozen policy constant (70 floor, 60/40, 5M contract trigger, 30/50 subcontracting) | **Policy change process first** — then configuration | Frozen constants are policy, not tuning |

### G.2 May I approve/publish this configuration version?

Only if you are **not** its maker. If both administrators touched the draft, the one who did *not* create the version record acts as checker; if that is ambiguous, restart with a clean maker. Never ask for the SoD rule to be relaxed to get a change through faster — SOD-07's block on configuration is enforced in the lifecycle methods themselves. **[Current]**

### G.3 Grant requests

| Request | Decision |
|---|---|
| "Give me admin so I can see everything" | Refuse — grant the specific role; visibility ≠ authorization anyway |
| "Add me to Bid Openers, I'm covering the ceremony" | Grant via ZROL01 if approved — and check SOD-02 exposure (releaser must differ) |
| Committee-group-only user says the backend is blank | Expected — those groups don't imply baseline access; grant the appropriate operating role too **[Current]** |
| "Make me a Guardian on that rule" | Group first (ZROL01), then name on the rule; max 3 per rule |
| "Temporarily approve for X while on leave" | Standing DoA Delegate or per-decision delegate wizard — never impersonation |

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** first week after go-live, a fictional Facilities PR reaches `business_review` and blocks: APR-001 — entering an approval stage found no active approval matrix rows. Root cause: the shipped matrix templates are inactive by design and this department/band was missed during cutover.

**Starting state:** PR stuck entering `business_review`; requester and approver waiting.

**Your actions:**
1. Reproduce and confirm the failure signature (APR-001 at an `is_approval` stage = missing matrix rows) — not a defect, a deployment gap. **[Configuration-dependent]**
2. Verify the people first: the intended business approvers hold their role via ZROL01 (grant any missing assignment — audited).
3. In **"Approval Matrix"**, author/unarchive the row set for `business_review` × the relevant value bands × the department: approver source = role pool for the low band, department-head derivation for the higher band.
4. Maker-checker where the change is version-governed: your colleague administrator reviews and publishes/confirms the governance change — you made it, you don't check it (SOD-07 discipline applied to matrix governance).
5. Test with the Configuration Simulator and one staging PR; then have the stage owner retry the live PR — the engine resolves the chain and opens the approval.

**BU/event context:** corporate; nothing event-specific.
**Route + why:** the PR's `rfq` route was never the problem — approval-stage configuration was.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Business Approver | Reports APR-001 at business review | Administrator | PR blocked |
| Administrator (maker) | Matrix rows authored + role assignments verified | Checker administrator | Rows pending check |
| Checker administrator | Reviews and activates/publishes | Approvers | Chain resolvable |
| Business Approver | **Approve** on the reopened request | FP&A (budget_check) | `business_review` → `budget_check` |

**Exception/correction loop:** your first row accidentally paired a role *and* a named user — the matrix refuses that combination; you split it into two correctly formed rows.
**Confidentiality & SoD:** you never approved the PR yourself, though the gate exemption technically allowed intervention; SOD-07 kept your change checked by a second person.
**Final result:** stage unblocked through configuration, not through admin action on the record.
**Common mistake + recovery:** "just approving it as admin to unblock the week". Recovery: if it already happened, the decision is attributed to you forever — notify the Guardian, document why, and fix the matrix immediately so it never recurs.

### Example 2 — Event framework call-off

**Scenario facts:** the events team asks for event-context PRs to run a leaner journey — event procurement executes at object level and should not sit in the corporate sourcing/tendering stage bar. You are asked to configure an event workflow and route, in time for a fictional festival's call-off wave.

**Starting state:** all PRs, corporate and event, run the seeded corporate workflow (no routes ship). **[Configuration-dependent]**

**Your actions:**
1. Design in **ZWFD01**: create an event workflow definition with the agreed stage set (keeping the approval stages `business_review`/`budget_check` **protected** and `is_approval` — event speed never removes business or funding approval; a live environment ran exactly such a variant as configuration **[Configuration-dependent]**).
2. Verify stage codes map to valid PR states — the stage code *is* the state; the engine cannot sync a stage whose code has no state.
3. Create a **Workflow Route**: context = event → the new definition; add required document types (the event sourcing-pack slots) as the route demands.
4. Matrix coverage: confirm approval matrix rows cover the event context (`context_applicability` event or both) for each approval stage — a context-filtered matrix with no event rows would recreate Example 1's block at first use.
5. Maker-checker: second administrator reviews the definition + route on staging with a test event PR (framework call-off shape: route `framework_calloff`, coverage computed, competition stages absent/pass-through), then activates.
6. Announce to the requester/buyer audience: event PRs now show a different stage bar — expected, governed, documented.

**BU/event context:** event — the whole point; the Event dimension and event controls (mandatory operational addendum on tendered event work) are untouched by the workflow change.
**Route + why:** `framework_calloff` under active MSA coverage — your workflow change affects the *stage bar*, never the call-off's own gates (coverage validity, ceiling, budget, PO authority).

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Events team | Approved change request | Administrator | Design begins |
| Administrator (maker) | ZWFD01 definition + event route + matrix coverage check | Checker administrator | Staged |
| Checker administrator | Staging walk-through with a test call-off PR | Administrator | Activated |
| Requester (events) | New event PR follows the event definition | Buyer | Call-off executes; approvals intact |

**Exception/correction loop:** on staging, the test PR stalls — the event definition's approval stage had no matching event-context matrix row; you add it *before* production sees the problem. That is what the Simulate/staging discipline is for.
**Confidentiality & SoD:** no live transaction touched during the build; the checker was not the maker.
**Final result:** event PRs run the governed lean journey; corporate PRs unchanged; both fully approvable.
**Common mistake + recovery:** promising "identical stage bars for every PR" in user comms. Recovery: stage sets are workflow data — document per-context journeys and keep the guide pack's stage maps labelled as the *typical corporate* journey.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** an escalated formal tender is in flight when the Guardian reports `EVA-WEIGHTS-DEVIATION` firing on **every** tender release platform-wide. Diagnosis: the combined-weights parameter still holds its shipped seed **70,30**, while frozen policy says **60/40**. Meanwhile the tender team asks you to "quickly raise" one template's technical floor from 70 to 75 for this tender, and someone requests the release deadline be edited directly "because the addendum path is slow".

**Starting state:** live tender in `released`; guardian noise on every release; two change requests and one bad request on your desk.

**Your actions:**
1. **Parameter fix (legitimate, governed):** correct `beast_evaluation.combined_weights` to `60,40` — a policy-restoring change, with the policy constant as authority. Record the change rationale; have your fellow administrator verify. Note for the record: already-released tenders keep their **frozen snapshots** — the fix applies to future releases; historical `EVA-WEIGHTS-DEVIATION` events stand as explained noise. **[Current]** / **[Configuration-dependent]**
2. **Template floor 70 → 75 (legitimate):** allowed — floors can be **raised**, never lowered; the template validation enforces ≥70. Route through template governance (maker-checker discipline on the evaluation template change) rather than an ad-hoc edit mid-tender; the current tender's threshold was snapshot at approval-for-release and is not retroactively rewritten.
3. **Deadline edit (refuse):** submission deadlines are frozen fields outside editable states — the only sanctioned change path is a formal **addendum** with a new deadline, issued by the Tender Administrator and acknowledged by all vendors. Refuse the direct edit in writing, name the addendum path and its owner. Even the admin exemption is irrelevant here: the freeze is a field-level write block with a single context bypass reserved for the addendum flow. **[Current]**
4. Close the loop with the Guardian: parameter fixed, template change checked, refusal documented — three signals dispositioned.

**BU/event context:** corporate multi-package tender; committees and sealed envelopes in force — none of your changes touched envelope discipline.
**Route + why:** escalated `tender`; its rigour is exactly why the change paths are formal.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Guardian | `EVA-WEIGHTS-DEVIATION` pattern report | Administrator | Diagnosis: seed parameter |
| Administrator (maker) | Parameter corrected to 60,40 + rationale | Second administrator | Verified; future releases clean |
| Administrator | Template floor raised 70→75 via governed template change | Checker | Applied to future evaluations |
| Administrator | Written refusal of the deadline edit; addendum path named | Tender Administrator | Addendum issued; vendors acknowledge |

**Exception/correction loop:** the refusal + redirect *is* the loop — the tender's deadline moved lawfully via the addendum, with every vendor notified equally.
**Confidentiality & SoD:** you read no envelope content; the parameter and template changes were second-person verified; the release snapshot integrity of in-flight tenders was left untouched.
**Final result:** platform noise eliminated at the cause; one control-strengthening change shipped; one bypass refused with its governed alternative delivered.
**Common mistake + recovery:** editing seeded data directly in the database or via the "Advanced" menus to silence a symptom. Recovery: treat "Advanced" as per-record fallback only; symptoms trace to configuration causes — fix those through the versioned path, and record what was touched if an emergency edit ever happened.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Must NOT be bypassed |
|---|---|---|---|---|
| APR-001 entering any approval stage | No active matrix rows (templates ship inactive) | Author/activate rows (§F.4); verify role assignments first | Administrator | Approval-stage requirement itself |
| APR-001 "Maker-checker violation" on approve/publish | You made the version you are trying to approve | A different administrator checks; restart with a clean maker if ambiguous | Second administrator | SOD-07 |
| "Published configuration versions are immutable" | Editing a published version | **"New Version"**, change, re-run the lifecycle | Administrator | Immutability + checksum |
| Guardian `EVA-WEIGHTS-DEVIATION` on every release | Weights parameter seed 70,30 vs policy 60/40 | Correct the parameter; released tenders keep frozen snapshots | Administrator | Frozen release snapshots **[Configuration-dependent]** |
| Contract signatures "working" suspiciously easily | `juro_simulation` still on | Turn it off for production; verify the status map | Administrator + Legal | Signature evidence requirements |
| User visible in a menu but action refused | Menu gating is presentational; server gate (role/authority/SoD) refused | Grant the proper role via ZROL01, or accept the refusal — never widen an ACL to silence a Python gate | Administrator | Server-side controls |
| Role granted but user still lacks access | Membership sync pending, or the group implies no baseline (committee groups) | Run/wait for sync; grant an operating role alongside committee badges | Administrator | Governed grant path (no direct group edits) |
| Cannot edit/delete an audit event, timeline row, override log row, report exec log | Append-only by design — for admin too | Corrections are new events by the acting role | — | Append-only evidence |
| Asked to skip a protected stage "just once" | Misunderstanding of Fast Track scope | Even an approved EPA cannot skip protected stages; the stage owner must act | Stage owner / HoP | Protected stages |
| Upgrade didn't re-apply a stage flag change | Seed data is `noupdate` | Apply the change explicitly via ZWFD01 and record it | Administrator | — |

## J. Checklists and quick reference

### Start-of-task checklist
- [ ] Is this change policy-bearing? → versioned configuration path, not a quick edit
- [ ] Is there an approved change request / policy ruling behind it?
- [ ] Who is my checker? (Never self-check)
- [ ] Does it touch a frozen policy constant? → policy process first

### Before-publish checklist
- [ ] Validated + Simulated (Configuration Simulator / staging record)
- [ ] Checker ≠ maker (SOD-07)
- [ ] Diff reviewed (**"Compare with Previous"**)
- [ ] Downstream roles informed of the behavior change
- [ ] In-flight transactions considered (snapshots protect them — confirm that's acceptable)

### Handoff checklist
- [ ] Change documented: what, why, authority, version/checksum reference
- [ ] Guardian notified where the change dispositions a flagged pattern
- [ ] Affected role guides / user comms updated
- [ ] Day-one obligations list (§F.6) re-checked after any environment rebuild

### Confidentiality / SoD checklist
- [ ] No operational decisions taken under admin exemption (or: reason documented + Guardian notified)
- [ ] No sealed/commercial content read without an administration reason
- [ ] Role grants via ZROL01 only; delegations reasoned and end-dated
- [ ] Own configuration versions never self-approved

### Status glossary (role-relevant)
| Term | Meaning |
|---|---|
| Configuration version lifecycle | Draft → Validated → Simulated → Under Review → Approved → Published → Superseded |
| SOD-07 | Maker of a configuration version cannot approve/publish it (blocking) |
| Checksum | SHA-256 over rule content at publication — transport and integrity anchor |
| Snapshot refs | Published version set stamped on each transaction at submit — policy changes never rewrite history |
| Protected stage | Workflow stage that cannot be skipped, even by an approved Fast Track |
| ZROL01 / ZWFD01 | Role Configuration screen / Workflow Designer screen |
| `beast_authority.*` | Per-action and per-role authority parameters (config-first gate resolution) |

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
