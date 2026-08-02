# BEAST PROC Role Guide — Procurement Buyer

## A. Guide identity

| | |
|---|---|
| **Role** | Procurement Buyer |
| **System group** | `beast_proc_core.group_role_buyer` (implies `beast_proc_core.group_beast_user`) |
| **Implied by** | `beast_proc_core.group_role_head_procurement` and `beast_proc_core.group_role_po_issuer` both imply the Buyer group — Heads of Procurement and PO Issuers can do everything in this guide |
| **Audience** | Procurement staff who execute sourcing: route assessment, sourcing strategy, framework call-offs, RFQ/RFP/Tender preparation hand-offs, award recommendation, PO readiness |
| **Purpose** | Explain exactly what the Buyer does at each lifecycle stage, which buttons to press, which controls apply, and where the Buyer's authority stops |
| **Current-state as of** | 2026-08-02, branch `additional-changes` (not yet merged to main/staging) **[Current]** |
| **Related roles** | [Head of Procurement](06_head_of_procurement.md) (implies Buyer), [PO Issuer](18_po_issuer.md) (implies Buyer), [Category Manager](05_category_manager.md), [Tender Administrator](07_tender_administrator.md), [Award Approver](16_award_approver_committees.md) |
| **Aliases** | "Buyer", "Procurement Officer", the assignee of a "Procurement case" |

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement control platform built on Odoo. It carries every purchase from the first business need to final closure as **one controlled record**: a Purchase Request (PR) that is submitted, reviewed, funded, sourced, tendered, evaluated, awarded, contracted, ordered, delivered and closed — with every step audited and every authority resolved from configuration, never from personal preference.

The platform is deliberately **config-driven**. The workflow engine is the only thing that moves a request between stages; the Approval Matrix decides *who* approves at each approval stage by value band, department and context; Delegation of Authority (DoA) is resolved at approval time (it is not a stage of its own); Segregation-of-Duties (SoD) rules block conflicting actions such as approving your own request; tasks and SLAs route work to role pools; documents, comments and an append-only audit trail travel with the record. If a screen lets you see something, that is presentation only — the real controls are server-side access rights, record rules and Python constraints.

Know the objects and you know the system. A **PR** is the requester's need (one per business need, one shared justification, many requirement lines). A **procurement case** (`beast.sourcing.case`) is the Buyer-side execution record spawned per compatible package of PR lines. A **Tender** (`beast.tender.event` — the RFQ/RFP/Tender exercise) is the sourcing event with sealed vendor envelopes; do not confuse it with a business **Event** (`beast.event`, e.g. SoundStorm — the festival itself, carrying the Event financial dimension). An **award** records the winner decision; a **contract** covers it where policy requires; a **PO** commits money; **receipts** prove delivery; **closeout** ends the file. Requests run in one of two contexts: **corporate / Business Unit (BU)** or **Event** — the context changes required documents, dimensions and addenda.

The canonical corporate PR journey is:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

with loop states `returned`, `rejected`, `cancelled`. The `approved` stage auto-advances into `sourcing` (it is a recorded milestone, not a waiting room), and direct/framework routes pass through the tendering/bidding/evaluation stages ungated **[Current]**. Event-context PRs may run a different configured workflow with fewer stages, so never promise an identical stage bar for every request **[Configuration-dependent]**.

For the Buyer specifically: BEAST PROC turns "how do we buy this?" into a governed decision. The route engine *recommends* one of six sourcing routes from published configuration; you confirm or deviate with documented reason and the configured deviation authority; your strategy approval either executes a framework call-off or spawns the tender that the Tender Administrator runs. Acting in-system — never by email or side-channel — is what makes your decision defensible: every route, deviation, recommendation and PO carries its reason, its approver and its audit trail.

## C. Role definition

**Mission.** Convert approved requirement lines into the right sourcing execution — framework call-off, direct purchase or competitive exercise — at the best defensible outcome, and carry the result through award recommendation to a ready purchase order.

**Authority / decision rights** **[Current]**:
- Own and work `beast.sourcing.case` records: **Assess Route**, **Confirm Route** (deviation requires reason + deviation authority), **Approve Strategy**.
- Execute framework call-offs under valid MSA coverage (**Confirm** on the call-off; ceiling headroom is row-locked at confirmation).
- Confirm the evaluation template proposed for a competitive exercise (**Confirm Template**).
- Drive the award record: **Propose Basis**, **Propose (Lowest Compliant)**, **Recommend**, **Open BAFO Round**, **Re-Award**, **Submit for DoA Approval**.
- Vendor lifecycle support: **Start Qualification** / **Mark Qualified** on vendor profiles; recommend/invite vendors.
- PO preparation: **Run Readiness Checklist**, **Create PO** (issuing the PO is the [PO Issuer](18_po_issuer.md)'s exclusive act).
- Delivery support: activate delivery plans; **Certify** receipts (shared with the Goods Receiver, subject to receiver ≠ certifier SoD).

**Required inputs.** An approved, budget-cleared PR with lines classified to spend pools; published `SOURCING.ROUTES` configuration; qualified-vendor data; MSA coverage records where applicable.

**Outputs / evidence.** Confirmed route with recorded basis (`SRC-ROUTE-CONFIRM` / `SRC-ROUTE-SET` audits), documented deviations (`SRC-ROUTE-DEVIATION`), completed sourcing strategy, spawned draft tender (competitive routes), executed call-offs, award recommendation with non-lowest justification where applicable, PO control records.

**Visibility.** Buyers see all PRs (staff-wide record rule), sourcing cases, tenders including both envelopes (full-envelope record rule — the sealed-scoring blackout applies to evaluators, not Buyers), awards, vendor profiles, PO controls, delivery records **[Current]**. Event Operational Pricelists are readable server-side for buyers but the "Event Pricelists (Confidential)" menu excludes the Buyer group — treat internal rates as confidential and never share them with vendors or technical evaluators **[Current]**.

**Restricted information.** Never expose internal operational cost rates, other vendors' bid content, or evaluation scores to any vendor. Clarification answers go to all bidders equally via the Tender Administrator.

**Never-do actions.**
- Never act as the **sole final award approver** — SoD rule SOD-05 blocks a Buyer being the only approver of the final award **[Current]**.
- Never open sealed bids — bid opening is the [Bid Opener](08_bid_opener.md)'s dual-controlled ceremony.
- Never edit a PR's state directly — the workflow engine is the sole state writer; any direct write raises error APR-001.
- Never split a requirement to dodge a value band — anti-splitting detection audits same-org-unit, shared-category purchases within a 30-day window (`SRC-ANTISPLIT`); shipped behavior warns, and a site parameter can make it block **[Configuration-dependent]**.
- Never instruct a vendor outside the tender record while a tender is live.

**SoD boundaries.** SOD-05 (buyer sole final award approver — block); receiver ≠ certifier when certifying receipts; the deviation flow's *intent* is independent approval — see the honesty note in F2.

**Handoffs.** Upstream: FP&A hands over a budget-cleared PR (the `approved` stage auto-advances to `sourcing` and notification NTF-106 "PR reached Sourcing — buyer worklist intake" fires to the Buyer role). Downstream: competitive routes hand a draft tender to the [Tender Administrator](07_tender_administrator.md); awards hand to the [Committee Chair](13_committee_chair.md) for endorsement, then to the award approval chain; ready POs hand to the [PO Issuer](18_po_issuer.md); contracts to [Legal](17_legal_contract_manager.md).

**Delegation / backup.** Case assignment is automatic: category affinity first, then fewest open cases **[Current]**. There is no buyer-specific delegation record; role membership itself is managed through effective-dated `beast.role.assignment` records (delegated assignments require a reason). Approval-side delegation (DoA delegates) is managed by the [Head of Procurement](06_head_of_procurement.md).

## D. My work and navigation

How work reaches you **[Current]**:
1. **Notification** — "My Notifications": NTF-106 fires when a PR reaches Sourcing.
2. **Tasks** — "My Role Workspace" (ZMYW01): the workflow engine creates a stage task for the owning role group with an SLA on a Sunday–Thursday calendar; claim with **Claim**, finish with **Complete**.
3. **Worklists** — menu **Sourcing ▸ Sourcing Workbench** is your case queue; **Sourcing ▸ Framework Coverage** and **Sourcing ▸ Framework Call-offs** for MSA work.
4. **Command Center** — the "Command Center (ZHOME)" page shows workspace tiles; the **"Procurement Cases"** tile opens the Sourcing Workbench. KPI buttons: "My Open Requests", "Waiting for My Approval", "My Open Tasks", "Open POs", "Oldest PO (days)".

Buyer-visible menus (effective gating per the navigation-gating layer) **[Current]**: "Purchase Requests" incl. **PR Monitoring (ZPR05)**; "Sourcing"; "Tendering" ("Tender Monitor", "Bid Management"); "Evaluation" is *not* in the buyer's gate list — buyers reach evaluation records from the tender's **Open Evaluation Workspace** button and via PR stat buttons; "Award ▸ Award Center (ZAWD01)"; "Purchase Orders (BEAST) ▸ PO Readiness & Issuance (ZPO01)"; "Delivery & Closure"; "Vendors"; "Estimation" (root visible; "Event Pricelists (Confidential)" excluded); "Contracts ▸ Contract Register" (read); "Reporting ▸ Reporting Center (ZREP01)", "Report Builder (ZRPTB01)"; "Configuration ▸ Procurement Setup" (Spend Classification, Procurement Playbooks — read-only at ACL level for playbooks unless also holding a governance role).

**Finding a record.** PRs by reference under "Purchase Requests (ZPR04)"; cases by PR reference in the Sourcing Workbench; tenders under "Tender Monitor" (sequence `TND/<year>/`); awards in the Award Center; POs in ZPO01. The Command Center search box (**Search**) performs a global lookup.

Menu visibility is not authorization — server-side ACLs and record rules decide what you can actually read or write.

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| `approved` (auto-advance) | Nominal owner; milestone only | None — engine passes straight to sourcing | — | Timeline + audit entry | Buyer (sourcing) | — | — |
| `sourcing` | NTF-106 + stage task; cases auto-created per compatible line package | Assess route, confirm route, approve strategy per case | Published SOURCING.ROUTES; deviation reason + authority; anti-splitting; vendor floor | Confirmed route, completed case, spawned tender or executed call-off | Tender Administrator (competitive) / PO flow (call-off) | Case **Cancel Case** is Head of Procurement; PR return via approvers | Stage SLA as configured **[Configuration-dependent]** |
| `tendering` / `bidding` | Observation + support (vendor invitations, cost structures) | Support Tender Admin; confirm evaluation template (**Confirm Template**) | Policy floor satisfied at release (checked automatically) | Template confirmation audit | Tender Administrator | Tender cancel/retender is Head of Procurement | — |
| `evaluation` | Observation; prepare award inputs | Wait for locked evaluation + closed committee | Ruling committee verdict not `rejected` | — | Committee Chair / Bid Opener | Evaluation-stage exit blocks on verdict `rejected` | — |
| `awarded` (approval stage) | I build the award before the stage; approval belongs to others | **Propose** → **Recommend** → (chair **Endorse**) → **Submit for DoA Approval** | Allocations 100%; lines ⊆ qualified vendors; budget + FD signatures valid; non-lowest justification; no open committee condition tasks | Award record `recommended`/`endorsed`; audits | Award approval chain (matrix) | Chair **Return to Buyer** (mandatory note) → award back to draft | NTF-132 (non-lowest) to Guardian |
| `contracted` | Observation | None (Legal owns) | — | — | Legal / Contract Manager | — | — |
| `po_issued` | PO preparation | **Run Readiness Checklist**, **Create PO** | Readiness checklist all-pass (award, contract gate, budget, vendor, dimensions, price drift, dates, tax, CAPEX, blockers, subcontract) | PO control `po_created` | PO Issuer (**Issue PO**) | Cancel via **Cancel** (buyer/po_issuer/admin) | Vendor exception keeps `issued` + 16h buyer task |
| `delivered` | Certification support | Optionally **Certify** receipts | Receiver ≠ certifier SoD; inspection evidence when flagged | Certified receipts, SCC | Goods Receiver / Closeout | NCR loop | — |
| `closed` | Observation | None | — | — | Closeout Approver | — | — |

**Not applicable to this role:** `draft`/`submitted` (Requester), `business_review` (Business Approver), `budget_check` (FP&A). The Buyer never approves those stages; SOD rules would block approving a request you raised yourself in any case.

## F. Step-by-step operating guide

### F1. Case intake and route assessment (stage: sourcing)

1. **Trigger:** PR enters `sourcing`; execution packages (cases) are created automatically per group of compatible lines (framework coverage + spend domain + evaluation mode + need date); you are assigned by category affinity, then fewest open cases **[Current]**. Package grouping is switchable by parameter **[Configuration-dependent]**.
2. **Open:** Sourcing ▸ Sourcing Workbench → the case (state `intake`).
3. **Review:** PR lines, spend pools, need date, context (corporate vs Event), any requester vendor recommendations, existing MSA coverage.
4. Press **Assess Route** (or **Re-assess Route**). The engine reads the published `SOURCING.ROUTES` configuration and recommends exactly one of six routes: `framework_calloff`, `direct_low`, `direct_urgent`, `rfq`, `rfp`, `tender` **[Current]**. Precedence: valid framework coverage → call-off; urgency (days-to-need below the configured lead time *and* at least one qualified vendor) → direct urgent; otherwise the configured value band; then any configured route conditions **[Configuration-dependent]**.
5. **Control checks:** no published route policy → the assessment itself raises APR-001 (escalate to configuration owners, do not improvise). Anti-splitting analysis runs here (warn-only as shipped) **[Configuration-dependent]**. If qualified vendors are below the configured floor for a competitive route, the case is flagged `needs_market_validation` and notification THR-BELOW-MIN-VENDORS fires.
6. **System result:** case moves to `route_assessment` with `recommended_route` recorded and the basis auditable.
7. **Done when:** the case shows a recommended route you can either accept or deviate from with reasons in hand.

> **Control note:** The value bands (per policy: below SAR 100k direct/low-value; 100k–500k RFQ; 500k–1M RFP; above 1M full tender) are governed configuration under `SOURCING.ROUTES`, not code — quote the configured bands, and note the shipped seed bands differ from the policy bands until the Policy Pack values are applied **[Configuration-dependent]**.

### F2. Route confirmation and deviation (stage: sourcing)

1. **Trigger:** case in `route_assessment`.
2. **Review:** recommended route vs business reality (urgency, market depth, MSA coverage, event constraints).
3. To accept the recommendation, press **Confirm Route**. The case moves to `strategy_approval`; the confirmed route is written to the PR (`sourcing_route`) and audited (`SRC-ROUTE-CONFIRM`/`SRC-ROUTE-SET`).
4. To deviate (choose a different route than recommended), first enter a **deviation reason** on the case — confirming without one raises THR-001. Then **Confirm Route**: the system requires the confirming user to be a matrix-resolved deviation approver (Approval Matrix rows with stage code `route_deviation`), or — if no such rows are configured — the configured deviation authority, defaulting to the [Head of Procurement](06_head_of_procurement.md) **[Configuration-dependent]**. Approval is recorded (`deviation_approved_by_id`), audited (`SRC-ROUTE-DEVIATION`) and notification NTF-130 goes to the Head of Procurement.
5. **Honesty note on self-approval:** the governed *intent* is that a deviation is independently approved. The current implementation checks that the confirming user holds the deviation authority, but it does **not** check that the person who documented the deviation is different from the person approving it — so a user who is both Buyer and deviation approver can document and approve their own deviation in one act **[Current — known control gap]**. Do not exploit this: route deviations you author should be confirmed by a different authorized person, and organizations should keep the deviation authority out of ordinary Buyer hands.
6. Market-validation cases (below vendor floor) follow the same reason + authority path even without a route change.
7. **Done when:** the case is in `strategy_approval` and the PR shows the confirmed route.

### F3. Strategy approval — spawning the execution (stage: sourcing)

1. **Trigger:** case in `strategy_approval`.
2. Press **Approve Strategy** (buyer authority, configurable) **[Configuration-dependent]**.
3. **System result by route** **[Current]**:
   - `framework_calloff`: call-offs are executed against the coverage line (see F4).
   - Competitive routes (`rfq`, `rfp`, `tender`): a **draft Tender** (`beast.tender.event`) is spawned with a task to the [Tender Administrator](07_tender_administrator.md), and a `beast.evaluation` record is auto-created with the template resolved from the PR suggestion → playbook → workflow-route allowed set (`SRC-EVAL-AUTOGEN` audit) **[Configuration-dependent]**.
   - `direct_low` / `direct_urgent`: no tender is generated; the PR passes through the tender/evaluation stages ungated.
4. The case becomes `completed`. The PR leaves `sourcing` only when **every** sibling case on the PR is completed or cancelled — an APR-001 gate enforces this **[Current]**.
5. **Done when:** the case is `completed` and the downstream artifact (tender or call-off) exists.

> **Control note — evaluation-mode policy floor:** each route carries a minimum evaluation strength: RFP and Tender → `full` scoring; RFQ → `passfail`; call-off/direct routes → no floor. A weaker configured evaluation mode on the item/pool cannot survive: release of an RFP/Tender line asserts the floor and blocks with APR-001 if the configured mode conflicts (remedies: split, route change, or authorized deviation) **[Current]**.

### F4. MSA coverage check and framework call-off

1. **Trigger:** route engine found valid framework coverage, or you check coverage proactively under Sourcing ▸ Framework Coverage.
2. **Review:** "Under MSA" is a **computed** status from a live coverage line — contracted supplier, covered item/pool, UoM/price, validity dates, company/event applicability, quantity rules, remaining ceiling. It is never a stale checkbox **[Current]**.
3. On strategy approval of a `framework_calloff` case, call-offs are created. Open the call-off (Sourcing ▸ Framework Call-offs) and press **Confirm** — buyer authority; the ceiling headroom is checked under a row lock so two simultaneous call-offs cannot double-spend the ceiling **[Current]**.
4. A confirmed call-off auto-creates the draft PO control; the coverage's signed framework contract satisfies the contract gate **[Current]**.
5. **Refusal path:** invalid/exhausted coverage produces an "MSA coverage exception — Procurement review required" outcome and the need routes through the normal competitive path.
6. **Done when:** call-off `confirmed` (then `po_created`), or the exception is documented and the case re-assessed.

> **Control note:** a call-off skips *competition only*. It never skips business approval, budget clearance, DoA, vendor eligibility, PO authority or audit. For event PRs, a call-off does **not** suppress a required Event operational addendum.

### F5. Supporting a live RFQ/RFP/Tender (stages: tendering, bidding, evaluation)

1. **Trigger:** draft tender spawned from your case; the Tender Administrator prepares and releases it.
2. Your acts: confirm the evaluation template (**Confirm Template** — buyer or tender admin) before evaluation starts; help source invitations (the **Recommend a Vendor** wizard, "Recommend & Invite to Onboard"); monitor under "Tender Monitor".
3. **Control checks you should watch:** release requires a published template, future deadline, minimum invitations vs the frozen snapshot, criteria weights totalling 100 per kind (technical AND commercial mandatory for RFP/Tender), and at least one controlled document — all enforced automatically on the Tender Administrator's release **[Current]**.
4. Stage gates: the PR cannot leave `tendering`/`bidding`/`evaluation` until the tender and evaluation reach the required states (released → submissions closed → evaluation completed/locked, committee closed, ruling verdict not `rejected`) **[Current]**.
5. **Never-do:** you can see both envelopes as a Buyer; evaluators cannot. Do not relay commercial content to technical evaluators before the commercial opening — the sealed-envelope separation is a frozen policy invariant.
6. **Done when:** evaluation is locked and the committee is closed — award work can begin.

### F6. Award: propose, recommend, BAFO (before/at stage: awarded)

1. **Trigger:** evaluation `locked`, committee `closed`, ruling verdict not `rejected`.
2. Open Award ▸ Award Center (ZAWD01) → the award record (one live award per tender, enforced by a uniqueness constraint).
3. Press **Propose Basis** or **Propose (Lowest Compliant)** — the system fills lines and basis, detects ties and can suggest a BAFO round. **Open BAFO Round** runs a best-and-final round when justified.
4. Press **Recommend**. Blockers checked automatically **[Current]**: evaluation locked + committee closed + verdict not rejected; allocations = 100%; awarded lines within the confirmed-qualified vendor set (QUO-001); vendor invitable; budget valid (BUD-001 on failure); financial-dimension signature valid (FD-001); documented justification for any non-lowest choice (THR-001 — and notification NTF-132 flags the exception to the Guardian); no open evidence-required committee condition tasks.
5. Hand to the [Committee Chair](13_committee_chair.md): **Endorse** or **Return to Buyer** (mandatory note; award returns to draft).
6. After endorsement, press **Submit for DoA Approval** — this advances the PR into the `awarded` approval stage where the matrix-resolved award chain decides. Award-stage matrix template rows ship inactive, so a deployment must configure them **[Configuration-dependent]**.
7. **SoD:** SOD-05 blocks a Buyer being the sole final award approver; the requester is barred from endorsing/submitting **[Current]**.
8. If no acceptable bid exists, the **No Award** decision belongs to the Head of Procurement; after `no_award`/`cancelled` you may **Re-Award** into a new draft.
9. **Done when:** the award is `approved` via the approval callback and the PR moves to `contracted`.

### F7. PO readiness and creation (stage: po_issued path)

1. **Trigger:** award approved; contract gate satisfied (or not required).
2. Open Purchase Orders (BEAST) ▸ PO Readiness & Issuance (ZPO01) → the PO control.
3. Press **Run Readiness Checklist** — all checks must pass: award approved, contract gate, budget reservation cleared, vendor invitable, live dimension resolution, price drift within tolerance (ships strict 0% **[Configuration-dependent]**), dates, tax, CAPEX, no blockers, subcontract control.
4. Press **Create PO** — creates the purchase order from the frozen awarded package (choose detailed awarded items vs consolidated spend-domain lines; both reconcile to the identical award amount; consolidation never crosses GL/dimension signatures; blank prices block — blank never means zero) **[Current]**.
5. **Issue PO** is not yours unless you also hold the PO Issuer role — issuing confirms the PO and consumes the budget reservation.
6. **Done when:** PO control is `po_created` and handed to the [PO Issuer](18_po_issuer.md).

### F8. Vendor qualification support

1. **Trigger:** a needed vendor is unqualified (QUO-001 blocks invitations), or a requester's "recommend a vendor" task lands in the buyer pool.
2. Open Vendors ▸ Vendor Master & Qualification → profile → **Start Qualification**, later **Mark Qualified** (buyer) **[Current]**.
3. **Restriction decisions are not yours:** **Restrict / Suspend** and **Lift Restriction** belong to the [Head of Procurement](06_head_of_procurement.md).
4. **Done when:** the vendor's qualification status permits invitation.

## G. Decision guide

**Call-off vs competitive**

| Situation | Decision |
|---|---|
| Live MSA coverage: item covered, supplier contracted, dates valid, ceiling headroom ≥ need | `framework_calloff` — route engine picks it first; confirm and execute call-off |
| Coverage exists but exhausted/expired/out-of-scope | MSA coverage exception → re-assess; competitive route per band |
| No coverage, need date inside configured lead time, ≥1 qualified vendor | `direct_urgent` with recorded urgency basis |
| No coverage, value within configured low band | `direct_low` |
| Otherwise | Competitive route per configured value band (RFQ / RFP / Tender) **[Configuration-dependent]** |

**Deviation or not**

| Situation | Decision |
|---|---|
| Recommendation fits | **Confirm Route**, no reason needed |
| Business case for a different route | Document deviation reason, obtain the matrix-resolved deviation approver (default Head of Procurement), then confirm |
| Below minimum qualified vendors on a competitive route | Market-validation reason + deviation authority; expect NTF-131 oversight |
| Tempted to split lines to fall under a band | Never — anti-splitting audit; treat as one need |

**Enough vendors vs exception:** the configured competition floor is 3 qualified invitees **[Configuration-dependent]**; fewer is a formalized exception with documented reason and oversight notification — never a silent proceed.

**Non-lowest award:** lowest compliant needs no extra text; any non-lowest recommendation requires a documented justification (THR-001) and is exception-flagged (NTF-132). Ties → consider **Open BAFO Round**.

**Contract vs direct-to-PO:** the contract requirement is assessed against configured triggers (default: amount > SAR 5,000,000 or duration > 12 months, plus boolean triggers) **[Configuration-dependent]**; the PO readiness GATE check enforces the outcome — you never decide this by judgement alone.

**Corporate vs event:** the requester sets context; for you it changes the workflow shape, required documents (event PRs require an operational addendum — content shaped by the profile × pool matrix), the Event dimension, and coverage applicability filters **[Current]**.

**Technical vs commercial boundary:** you may see both envelopes; evaluators may not. Anything you communicate into the evaluation must respect the blackout.

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** The Facilities BU (corporate context) needs 40 office chairs, estimated SAR 180,000. No MSA coverage. Three qualified furniture vendors exist.

**Starting state:** PR `PR/26/00901` is budget-cleared; stage `approved` auto-advances to `sourcing`; case `SRC-…-01` created and assigned to Buyer Bassem (fictional).

**Buyer actions:**
1. Bassem gets NTF-106 and the stage task in My Role Workspace; opens Sourcing Workbench → case.
2. **Assess Route** → recommended `rfq` (value inside the configured RFQ band; no coverage; not urgent).
3. **Confirm Route** (no deviation) → case to `strategy_approval`.
4. **Approve Strategy** → draft tender `TND/2026/00101` spawned + Tender Administrator task; evaluation auto-created (RFQ floor = pass/fail).
5. Bassem presses **Confirm Template** on the evaluation and monitors release/bidding under Tender Monitor.
6. After evaluation lock + committee close, Award Center: **Propose (Lowest Compliant)** → **Recommend** → chair endorses → **Submit for DoA Approval**.
7. After award approval and the contract gate (not required at this value), ZPO01: **Run Readiness Checklist** → **Create PO** (detailed lines).

**Route + why:** `rfq` — configured value band, no coverage, no urgency.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| FP&A | Budget cleared; PR auto-advances | Buyer | PR `sourcing`; case `intake` |
| Buyer | Confirmed route + approved strategy | Tender Administrator | Draft tender; case `completed` |
| Tender Administrator | Released tender, sealed bids | Committee / Bid Opener | PR `evaluation` |
| Buyer | **Recommend** with lowest compliant | Committee Chair | Award `recommended` |
| Chair | **Endorse** | Award approval chain | Award `endorsed` → PR `awarded` |
| Buyer | **Create PO** | PO Issuer | PO control `po_created` |

**Exception loop:** one vendor's bid arrives after the deadline — it is stored, flagged late, never sealed and excluded automatically; Bassem does nothing manual.

**Confidentiality & SoD:** Bassem never relays prices to the technical evaluators; SOD-05 means Bassem cannot be the sole award approver — the matrix chain decides.

**Final result:** PO created against the awarded package; PR proceeds to `po_issued` after issuance.

**Common mistake + recovery:** pressing **Approve Strategy** while a second case on the same PR is still open, then wondering why the PR stays in `sourcing`. Recovery: the PR-level gate requires *all* sibling cases completed/cancelled — finish or (via Head of Procurement) cancel the other case; never ask an admin to force the state.

### Example 2 — Event framework call-off

**Scenario facts:** Event "Nightfall 26" (fictional) needs site cleaning services for 10 days, SAR 320,000. An active MSA with CleanCo (fictional) covers "event site cleaning — crew-day" with SAR 900,000 remaining ceiling and event applicability. PR raised in Event context; Event dimension set; operational addendum required because it is an event PR (the spend pool shapes the addendum's content only) **[Current]**.

**Starting state:** PR `PR/26/00912` budget-cleared, at `sourcing`; one case created with framework coverage matched.

**Buyer actions:**
1. **Assess Route** → `framework_calloff` (coverage precedence beats everything else).
2. **Confirm Route** → **Approve Strategy** → call-off `CALL/2026/00031` created against the coverage line.
3. Open the call-off → verify item, UoM, contracted price, dates, ceiling headroom → **Confirm** (headroom re-checked under lock).
4. Draft PO control auto-created; readiness GATE passes using the framework's signed contract; **Run Readiness Checklist** → **Create PO**.
5. Confirm the Event dimension carries through to the PO lines (dimension check is part of readiness).

**Route + why:** `framework_calloff` — live coverage; competition already earned at framework award time.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| FP&A | Cleared per-line reservations | Buyer | PR `sourcing` |
| Buyer | Route confirmed; strategy approved; call-off **Confirm** | PO flow | Call-off `confirmed` → `po_created` |
| Buyer | **Run Readiness Checklist**, **Create PO** | PO Issuer | PO control `po_created` |
| PO Issuer | **Issue PO** | Vendor (portal) | PO `issued`; reservation consumed |

**Exception loop:** headroom check fails because a parallel call-off consumed the ceiling first. The confirm blocks; Bassem documents the shortfall — the need routes back through re-assessment to a competitive route (or the framework is renegotiated by Legal/HoP). No override exists at the buyer level.

**Confidentiality & SoD:** contracted MSA rates are internal; the vendor sees only its own PO. The call-off skipped competition, not budget/DoA/PO authority.

**Final result:** cleaning ordered under the MSA in days, fully audited, event addendum satisfied on the PR side.

**Common mistake + recovery:** treating "Under MSA" as a checkbox and promising the requester a call-off before validating coverage. Recovery: coverage is computed live — always open Framework Coverage and check validity/ceiling before committing; if invalid, record the coverage exception and run the normal route.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** Corporate IT infrastructure refresh, initially estimated SAR 450,000 (RFQ band). Scoping doubles the estimate to SAR 1.6M across two packages (hardware; installation services). High risk → committees, sealed envelopes, full award chain.

**Starting state:** PR `PR/26/00925` at `sourcing`; two cases created (different spend domains / need dates).

**Buyer actions:**
1. **Assess Route** on case 1 → recommendation lands in the RFP/Tender band per configured bands **[Configuration-dependent]**. Case 2 (services) recommends `rfp`.
2. Bassem believes hardware needs full tender rigor although the band says RFP: enters a deviation reason ("market concentration; sealed two-envelope competition required") and routes confirmation to the matrix-resolved deviation approver (Head of Procurement confirms) — audit `SRC-ROUTE-DEVIATION`, NTF-130 fires.
3. **Approve Strategy** per case → two draft tenders spawn with Tender Administrator tasks; evaluations auto-created with `full` policy floor (RFP/Tender).
4. During tender prep Bassem checks vendor depth: only 2 qualified vendors for installation → market-validation exception documented with deviation authority; NTF-131 notifies HoP; qualification of a third vendor started (**Start Qualification** → **Mark Qualified**).
5. Tenders release (Tender Admin), bids seal, technical evaluation runs to lock, Tender Admin records **Confirm Qualified**, Bid Openers run the dual-control commercial opening, ranking computes, committees vote and close.
6. Award Center per tender: hardware ties within 1% → **Open BAFO Round**; after BAFO close, **Propose Basis** documents the basis; the recommended installation vendor is not the lowest (stronger HSE record scored higher) → non-lowest justification recorded (THR-001 satisfied; NTF-132 to Guardian).
7. **Recommend** → chair **Endorse** → **Submit for DoA Approval**; matrix chain approves; contract triggered? Hardware engagement is below the SAR 5M default trigger and under 12 months → PO-only mode; readiness GATE passes accordingly **[Configuration-dependent]**.
8. **Run Readiness Checklist** → **Create PO** per package (consolidated lines for hardware; detailed for services — never crossing GL signatures).

**BU/event context:** corporate; no operational addendum; corporate dimensions.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Buyer | Deviation documented; HoP approved | Head of Procurement | Case route `tender` confirmed |
| Buyer | Strategy approved ×2 | Tender Administrator | 2 draft tenders |
| Tender Administrator | Release; **Confirm Qualified** after tech lock | Bid Opener | Ceremony authorized |
| Bid Opener ×2 | Dual-control **Open Commercial Envelopes** | Commercial evaluators / Chair | Ranking computed |
| Committee Chair | Voting closed, **Endorse & Close**; award **Endorse** | Buyer → award chain | Award `endorsed` |
| Award chain (matrix) | Approval decision | Legal / Buyer | Award `approved`; PR `contracted` |
| Buyer | **Create PO** ×2 | PO Issuer | PO controls `po_created` |

**Exception loop:** a committee vote is "approve with conditions" — the condition spawns an evidence-required task that **blocks Recommend** until closed with evidence. Bassem chases the owner rather than trying to bypass.

**Confidentiality & SoD:** SOD-02 keeps the tender preparer out of the opening; Bassem (full-envelope visibility) shares nothing with technical evaluators pre-opening; SOD-05 bars Bassem from being sole award approver; the deviation was approved by HoP, not self-approved.

**Final result:** two POs on frozen awarded packages, complete audit chain from deviation to award exception.

**Common mistake + recovery:** confirming a route deviation yourself because you happen to hold the authority. Recovery: the system may allow it (see F2 honesty note), but the governed intent is independent approval — re-route the confirmation to another authorized person and record it; if it already happened, disclose it to the Head of Procurement and the Guardian rather than leaving it silent.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| **Assess Route** raises APR-001 "no published route policy" | `SOURCING.ROUTES` config version missing/unpublished | Escalate to configuration owners (Governance) to publish; do not hand-pick a route | Head of Procurement / Admin | Route engine |
| **Confirm Route** raises THR-001 | Deviation or market validation without documented reason | Write the reason on the case, re-confirm with the authorized approver | Buyer + deviation approver | Reason + authority requirement |
| **Confirm Route** raises APR-001 naming approvers | You are not a matrix-resolved deviation approver | Route the confirmation to a listed approver / HoP | Deviation approver | Approval authority |
| PR stuck in `sourcing` (APR-001 on advance) | A sibling case still open (or zero cases exist) | Complete or (HoP) **Cancel Case** the remaining case | Buyer / HoP | All-cases-done gate |
| Tender release blocked (APR-001, evaluation-mode conflict) | Item/pool evaluation mode weaker than the route's policy floor | Split lines, change route (governed), or obtain an authorized deviation | Buyer + Tender Admin | Policy floor (can be raised, never lowered) |
| Vendor cannot be invited (QUO-001) | Vendor unqualified/restricted | **Start Qualification** → **Mark Qualified**; restrictions need HoP | Buyer / HoP | Qualification gate |
| **Recommend** blocked | Verdict rejected; allocations ≠ 100%; line outside qualified set; BUD-001/FD-001 signature failure; open committee condition task; missing non-lowest justification | Fix the named cause — the error names reason, required action and owner | As named by the error | Award recommend blockers |
| PO readiness row fails (e.g. PRICE drift, DIMENSIONS) | Price moved vs award baseline (default tolerance 0%); dimension signature invalid | Correct at source (award/PO change control, governed GL/dimension correction) then **Run Readiness Checklist** again | Buyer / FP&A | Readiness checklist |
| Call-off **Confirm** fails on ceiling | Headroom exhausted (possibly by a parallel call-off) | Document coverage exception; re-assess route; framework amendment via Legal | Buyer / Legal / HoP | Ceiling check |
| `SRC-ANTISPLIT` audit / warning | Band jump across related purchases in 30 days | Consolidate the need into one case/PR; explain to the Guardian if flagged | Buyer | Anti-splitting control |

Every block names its error code (APR-001, THR-001, QUO-001, BUD-001, FD-001, TND-001…), reason, required action and owner — read the message before escalating **[Current]**.

## J. Checklists and quick reference

**Start-of-task (new case)**
- [ ] NTF-106 / stage task claimed in My Role Workspace
- [ ] PR lines, spend pools, context (corporate/Event) and need date reviewed
- [ ] MSA coverage checked live (never assume)
- [ ] Qualified-vendor depth checked against the configured floor

**Before Confirm Route**
- [ ] Recommendation understood (band / urgency / coverage basis)
- [ ] Deviation? Reason written, authorized approver confirming (not the documenter)
- [ ] No splitting of a single need across cases/PRs to dodge a band

**Before Recommend (award)**
- [ ] Evaluation locked; committee closed; ruling verdict not rejected
- [ ] Allocations 100%; lines within confirmed-qualified set
- [ ] Budget + dimension signatures valid
- [ ] Non-lowest justification written (if applicable)
- [ ] No open evidence-required committee tasks

**Handoff checklist**
- [ ] Competitive route: draft tender + Tender Admin task exists
- [ ] Call-off: coverage validated, **Confirm** done, PO control created
- [ ] Award endorsed before **Submit for DoA Approval**
- [ ] PO control `po_created` handed to PO Issuer (never issue yourself without the role)

**Confidentiality / SoD**
- [ ] No commercial content to technical evaluators pre-opening
- [ ] No internal rates or other vendors' content to any vendor
- [ ] Not sole final award approver (SOD-05)
- [ ] Not certifying a receipt I received

**Status glossary (buyer subset):** case `intake → route_assessment → strategy_approval → completed/cancelled`; tender `draft → approved_release → released → (clarification) → submission_closed → evaluation → awarded` (+`superseded`/`cancelled`); award `draft → recommended → endorsed → approved` (+`no_award`/`cancelled`); call-off `draft → confirmed → po_created`; PO control `draft → ready → po_created → issued → acknowledged → closed`.

**Escalation contacts (by role):** route deviation / no-award / restriction / tender cancel → Head of Procurement; budget blocks → Budget Approver (FP&A); tender content → Tender Administrator; evaluation/committee → Committee Chair; contract gate → Legal / Contract Manager; exceptions & flags → Guardian.

**Links:** [Head of Procurement](06_head_of_procurement.md) · [Category Manager](05_category_manager.md) · [Tender Administrator](07_tender_administrator.md) · [Bid Opener](08_bid_opener.md) · [Award Approver & Committees](16_award_approver_committees.md) · [PO Issuer](18_po_issuer.md) · [Legal / Contract Manager](17_legal_contract_manager.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
