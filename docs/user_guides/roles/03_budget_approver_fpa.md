# BEAST PROC Role Guide — Budget Approver (FP&A)

## A. Guide identity

- **Role:** Budget Approver — FP&A Reviewer. The finance gate: owns budget versions and lines, per-line budget clearance and reservations, budget transfers, external budget confirmations, and the financial-dimension hygiene of every request.
- **System group mapping:** `beast_proc_core.group_role_budget_approver` (display name "FP&A Reviewer / Budget Approver"; implies `beast_proc_core.group_beast_user`). **[Current]**
- **Audience:** FP&A analysts and finance staff who clear funding, manage budgets and reconcile financial coding.
- **Purpose:** how funding work reaches you, how exact-signature clearance and the clearance workspace operate, how transfers (standard and cross-GL) work, and how the financial-dimension (FD) layer governs what you see and enforce.
- **Current-state:** as of **2026-08-02**, `additional-changes` branch build. Tags: **[Current]** / **[Configuration-dependent]** / **[Planned]** / **[Not evidenced]**.
- **Related roles / aliases:** "FP&A", "Finance reviewer", "budget controller". Business-side approval belongs to the [Business Approver](02_business_approver_department_head.md); financial-dimension *configuration* (MoF registries) is administered by the [System Administrator](25_system_administrator.md).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform, built on Odoo. One controlled record — the **Purchase Request (PR)** — carries every business need from intake to closure: business approval, **budget clearance**, sourcing, tendering (RFQ/RFP/Tender), evaluation, award, contract, purchase order (PO), delivery and closeout. Every step is validated server-side and written to an append-only audit trail; no funding decision lives in a spreadsheet or an email thread.

A PR holds one shared business justification and multiple requirement lines. **Each line is a financial object in its own right**: it carries a mandatory spend pool, an *effective GL* (explicit value → catalogue item → spend-domain default), and a set of financial dimensions. Together these form the line's **financial signature** — and your entire clearance discipline rests on one rule: *the signature must match exactly one budget line* (company + exact GL + every effective budget-keyed dimension + fiscal year). No wildcards, no candidates, no scoring, no near-matches. **[Current]**

Around the PR run the buyer's sourcing case, tenders with sealed bids, committee evaluations, the award, contract, PO, receipts and closure. Requests come in two contexts — **corporate / Business Unit (BU)** and **event** — and context drives which dimensions apply (the event dimension exists only in event context). Routing and authority are configuration: workflow definitions set stages, the **Approval Matrix** resolves approvers per stage/band/context (the Delegation of Authority, **DoA**, resolved at approval time — not a stage), **Segregation of Duties (SoD)** rules block conflicts, and discrete finance actions resolve their authorized groups from configuration keys. **[Current]**

For FP&A, the platform separates four money concepts you must never conflate: a **budget transfer** moves spending authority between budget lines; a **reservation** earmarks budget for a specific PR line; a **PO commitment** consumes a cleared reservation when the PO confirms; a **posted actual** is the booked invoice. Available budget = planned − actuals − open commitments − active reservations. **[Current]**

Your gate is the `budget_check` stage — a **protected** approval stage that even the governed emergency fast-track cannot skip. Beyond the stage, your signature discipline follows the transaction downstream: dimension and budget validity are re-checked at PO readiness, award and PO confirmation, and vendor bills book to the approved GL by default. **[Current]**

Typical corporate lifecycle strip **[Current]** (`returned`, `rejected`, `cancelled` are loop/exit states):

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

Route-dependent skips apply; event PRs can run a shorter configured chain. **[Configuration-dependent]**

## C. Role definition

- **Mission:** guarantee that every riyal of procurement is funded from exactly the right budget string before commitment — and keep the budget structure, dimensions and transfers clean enough that this is always decidable.
- **Authority / decision rights:**
  - Clear (reserve) budget per PR line; release and consume reservations. **[Current]**
  - Create and manage **budget versions and lines** ("Budget Periods & Versions (ZBUD01)"); activate/close versions. **[Current]**
  - Execute **standard (same-GL) budget transfers** (authority key `budget.transfer`, default this role); **cross-GL transfers** require the elevated authority key `budget.transfer.cross_gl` plus mandatory evidence — whether your role holds it is site configuration. **[Configuration-dependent]**
  - Approve/reject **external budget confirmations**. **[Current]**
  - Approve FP&A mapping on master-data requests and complete financial mapping on catalogue requests (**"FP&A: Approve Mapping"**, **"Complete Mapping → Publish Item"**, **"Request Budget Exception"**). **[Current]**
  - Read and maintain estimation data (operational estimates, resources, **"Event Pricelists (Confidential)"**). **[Current]**
  - Governance visibility: full read/write on approval-matrix, SoD, config and notification registries via companion allow-rules (Finance Setup + governance configuration). **[Current]**
- **Required inputs:** the PR's lines with effective GL and dimensions; active budget version and lines; the clearance workspace verdicts; transfer justifications and evidence; external funding references and attestations.
- **Outputs / evidence:** reservations (the funding evidence), executed transfers (frozen, with reasons), external confirmations, validation verdicts persisted on the PR, dimension corrections with audit.
- **Visibility:** staff-wide PR visibility; the whole Budget menu; Finance Setup; "Dimension Reconciliation (Finance)". You do **not** see sealed bid content or evaluation scores (different roles).
- **Restricted info / never-do:**
  - Never clear budget for **your own** PR — **SOD-08** blocks it at clearance time. **[Current]**
  - Never move money by editing budget lines to "make it fit" — shortfalls are funded by governed transfer, destinations are materialized properly, and clearance **never mutates budget versions**. **[Current]**
  - Never bypass a blocked verdict (rebudget/fail) by any manual route; the same signature will block again at PO confirm.
  - Never share Event Operational Pricelist rates — confidential from vendors and technical evaluators by design.
- **SoD boundaries:** SOD-08 (requester never clears own request); the standard SoD engine consults the audit trail before allowing paired actions; SOD-01 keeps requesters out of approval chains including budget-stage approvals. **[Current]**
- **Handoffs:** upstream — Business Approver (business review passed). Downstream — Buyer (funded PR enters sourcing); PO Issuer (commitment at PO confirm); Closeout (residual reservations released at closure). Returns go back to the Requester when the defect is theirs (coding), or resolve inside your workspace when it is budget-structural.
- **Delegation / backup:** no FP&A-specific delegation mechanism; budget-stage *approval* decisions can be delegated per decision like any approval; role membership is managed through effective-dated role assignments. **[Current]**

## D. My work and navigation

How work reaches you:

1. **`budget_check` arrival:** when a PR enters the stage without a reservation, the system fires **NTF-109** *"Budget clearance needed — FP&A action required"* and creates FP&A to-dos. **[Current]**
2. **Budget menu** (visible to Budget Approver, Head of Procurement, Guardian, Auditor, admin): **"Budget Lines & Availability"**, **"FP&A Funding Clearance (ZFUND01)"**, **"Clear Budget"**, **"Allocations (Ledger)"**, **"Budget Reservations"**, **"Budget Transfers"**, **"External Budget Confirmations"**, **"Budget Operating Mode (per entity / context)"** (admin-managed). **[Current]**
3. **On the PR form:** **"Clear Budget"** (Budget Approver, Head of Procurement, admin) opens the clearance workspace; **"Validate Budget"** runs the validation engine; approval buttons (**"Claim Approval"** / **"Approve"** / **"Refuse"**) appear for the stage approval resolved to you. **[Current]**
4. **Configuration → "Finance Setup"** (Budget Approver, admin): "Budget Periods & Versions (ZBUD01)", "Budget Validation Policy", "Financial Dimensions (MoF)" (the MoF sub-menus are admin-only). **[Current]**
5. **Reporting:** **"Dimension Reconciliation (Finance)"** — PO dimension levels vs posted vendor-bill journal lines; a clean run shows zero rows. **[Current]**
6. **Command Center:** finance-gated KPI tiles **"Pending Budget"**, **"Open POs"**, **"Oldest PO (days)"**. **[Current]**
7. **"My Notifications" / "My Role Workspace":** NTF-109, NTF-110 *"External budget confirmation pending approval"*, stage tasks (seeded `budget_check` SLA 16h **[Configuration-dependent]**).

Finding a record: ZFUND01 for the clearance queue; ZPR04 by PR reference; "Budget Reservations"/"Budget Transfers" by document number.

> **Control note:** menu visibility is presentation only — every budget action re-checks authorization server-side (ACLs, record rules, authority keys, SoD).

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| `business_review` | Observation (upcoming work) | — | — | — | Business Approver | — | — |
| `budget_check` | **My protected gate** — clearance + validation + stage approval | Clear every line (workspace), resolve verdicts, **Approve** | Exact signature per line; availability; validation engine passes; allocations balanced | Cleared reservations per line; persisted validation status | Buyer (via auto `approved`) | **Refuse** → targeted return to Requester; structural gaps fixed in-workspace | 16h seeded **[Configuration-dependent]** |
| `sourcing`–`evaluation` | Estimation support (event tenders); reservation upkeep | Maintain estimates/pricelists as assigned | Internal rates confidential | Operational estimates | Buyer/Tender Admin | — | — |
| `awarded` | Award validity re-check runs (`assert_valid('award')`); reservation resize after award | Resolve any budget block surfaced by the award | Signature still valid; amounts | Adjusted reservations | Award Approver | Award blocked until budget valid | — |
| `po_issued` | PO readiness BUDGET check; PO confirm consumes cleared reservations (commitment) | Resolve blocks; monitor commitments | Cleared reservation exists; dimensions in-domain | Consumed reservations (BUD-COMMIT) | PO Issuer | PO confirm refuses on invalid budget/FD | — |
| `delivered`/`closed` | Closure releases residual reservations | Verify releases; reconcile dimensions | Reconciliation zero-row | Released reservations | Closeout Approver | — | — |
| `returned`/`rejected`/`cancelled` | Reject/cancel releases reservations automatically | Spot-check releases | — | Released reservations | — | — | — |
| External confirmations (any time) | Provisional clearance awaiting external evidence | **Approve** / **Reject** the confirmation | Reference + attestation + evidence attached | Approved confirmation; reconciled reservation | Buyer | Reject → back to requester/finance loop | NTF-110 |
| Transfers (any time) | Shortfall funding, reorganizations | **Execute Transfer** | Same active version; free budget only; reason; cross-GL: elevated authority + evidence | Frozen transfer document | — | Reversal = opposite transfer | — |
| Master-data / catalogue requests | Financial mapping queue | **"FP&A: Approve Mapping"** / **"Complete Mapping → Publish Item"** | GL/dimension mapping correct | Published mapping | Category Manager / requester | **"Reject"** / **"Request Budget Exception"** | — |

Not applicable: sourcing/tender/evaluation operations, award decisions, contract, receipt, closure decisions — you gate money, not merit.

## F. Step-by-step operating guide

### F1. Clear a PR's budget (per-line clearance workspace)

1. **Trigger:** NTF-109 / "Pending Budget" KPI / PR sitting in `budget_check`.
2. **Where:** open the PR → **"Clear Budget"** (or Budget ▸ "Clear Budget"). The workspace title says it plainly: *"Per-line clearance workspace (rule 5 — every line reserves against ITS budget)"*. **[Current]**
3. **Read each row:** the workspace resolves each line's **exact signature** — company + effective GL + every effective budget-keyed dimension + fiscal year → exactly one budget line. Row states are `ready`, `blocked`, `cleared`, with verdicts such as: *"already reserved"*, *"no GL — signature incomplete…"*, *"no active budget version"*, *"no exact budget line — correct dimensions or same-GL transfer"*, *"covers"*, *"SHORT … — transfer into this line"*. **[Current]**
4. **Fix blocked rows with the governed remedy buttons** (never by editing budgets freehand): **Reserve** · **"Correct GL"** (governed line-GL correction — mandatory reason, audited) · **"Correct Dims"** (allowed values only, full re-resolution, audited) · **Create Line** (materialize the missing destination budget line at zero — hygiene enforced at birth) · **"Request Budget Transfer…"** (fund a shortfall). **[Current]**
5. **Clear:** **"Clear Full Amount"** — clearance is **all-or-nothing across the request** and idempotent per line; shared budget lines are checked with cumulative availability; one line's budget can never quietly fund another (every line reserves against *its* budget). **[Current]**
6. **Pre-clear controls the engine runs:** duplicate-reservation check, **SOD-08** (you are not this PR's requester), currency equality — each failure is a **BUD-001** with reason. **[Current]**
7. **Validate:** **"Validate Budget"** runs the Budget Validation Engine — 9 checks (context completeness, mapping legality, budget line, availability, period/fiscal, funding source, capex/opex, duplicate reservation, reservation status) yielding `pass / info / warning / rebudget / fail` with `BVE-*` reason codes; **only `rebudget` and `fail` block**. Severities/tolerances come from the seeded Budget Validation Policy. **[Configuration-dependent]**
8. **Decide the stage approval:** with all lines cleared and validation passing, **"Approve"** (the engine re-validates matrix authority and SoD at decision time). If the defect is the requester's coding, **"Refuse"** with flagged lines and instruction instead.
9. **System result:** reservations state `cleared` hold the budget (expiry per the reservation-validity parameter, 0 = none **[Configuration-dependent]**); leaving the stage additionally requires balanced allocations; a configured DoA band follow-on may open within the stage for senior authority. **[Configuration-dependent]**
10. **Next owner:** Buyer (PR passes the `approved` milestone automatically).
11. **Done when:** every line shows `cleared`, validation status persists on the PR, and the stage approval is decided.

> **Control note:** clearance **never mutates budget versions** — the version is displayed and selectable; there are no silent picks. **[Current]**

### F2. Fund a shortfall — standard vs cross-GL transfer

1. **Trigger:** a workspace row reads *"SHORT … — transfer into this line"* or *"no exact budget line — correct dimensions or same-GL transfer"*.
2. **Where:** **"Request Budget Transfer…"** from the workspace (source suggestions offered for same-GL), or Budget ▸ "Budget Transfers".
3. **Choose the class honestly:**
   - **Standard** — same GL both sides; authority `budget.transfer` (defaults to this role). **[Current]**
   - **Cross-GL** — a separately governed class: elevated authority key `budget.transfer.cross_gl`, **mandatory evidence reference**, guardian-flagged audit `BUD-TRANSFER-XGL`. A transfer **auto-classifies** cross-GL when the GLs factually differ; a transfer explicitly marked "standard" refuses cross-GL. **[Current]**
4. **Destination discipline:** if the destination budget line does not exist, **materialize it at zero first** (Create Line) — dimension hygiene is enforced where strings are *born* (materialization) or *changed* (reclassification). Execution itself is **string-to-string**: the final ruling (2026-07-27) is that transfer execution moves authority between two existing budget strings and does **not** police either side's dimensions. **[Current]**
5. **Execute:** **"Execute Transfer"** — same active version both sides, row-locked, **only free budget moves**, mandatory reason (THR-001). A completed transfer is **frozen**; the only correction is an opposite transfer. **[Current]** (a "Fix Destination Dimensions" helper button exists on the transfer form for draft-stage hygiene **[Current]**)
6. **System result:** post-transfer, clearance **re-checks automatically** for the waiting PR. **[Current]**
7. **Done when:** the transfer is `done`, and the workspace row flips to *"covers"* / `ready`.

### F3. External budget confirmation (external mode)

1. **When it applies:** the operating mode per entity/context resolves from **Budget Operating Mode rules**, falling back to the global mode parameter — which **ships seeded as `external`**. Out of the box, clearance therefore runs the external path until a site configures internal mode rules. **[Configuration-dependent]** — check your entity's mode before assuming internal clearance.
2. **External clearing:** requires an **external reference** and an **attestation** (ATT-001 if missing). With the evidence requirement enabled, an attachment is also required and the clearance produces a **pending external budget confirmation** routed to the configured approver group (default: this role) with NTF-110; without it, external clearance completes immediately. Reservations made this way are **provisional** (vs `official` internal ones). **[Configuration-dependent]**
3. **Decide:** open "External Budget Confirmations" → review reference, attestation, evidence → **"Approve"** or **"Reject"**. **[Current]**
4. **Reconcile:** when the internal budget later exists, provisional reservations reconcile — **full cover required; any shortfall blocks (BUD-001)**. **[Current]**
5. **Done when:** the confirmation is `approved` and the reservation stands (or reconciles to official).

### F4. Manage budget versions and lines

1. **Where:** Configuration → Finance Setup → **"Budget Periods & Versions (ZBUD01)"**; Budget ▸ "Budget Lines & Availability".
2. Versions move `draft → active → superseded/closed` via **"Activate"** / **"Close"**. Lines have no state — amount/reserved/available are computed. **[Current]**
3. Keep signatures unique: duplicate signatures resolve to the lowest id and audit `BUD-DUP-SIGNATURE` — treat that audit as a data-quality defect to fix. **[Current]**
4. **No wildcards in production budgets** — wildcard lines never match exact resolution. **[Current]**
5. **Done when:** the active version covers the fiscal year and resolution produces one line per legitimate signature.

### F5. Watch the money downstream (reservation → commitment → actual)

1. **PO readiness:** the BUDGET readiness check requires the cleared reservation; the DIMENSIONS check re-resolves the schema live. **[Current]**
2. **PO confirm:** re-asserts budget validity and the FD signature, then **consumes** the cleared reservation into a commitment (audit BUD-COMMIT). **[Current]**
3. **Award:** budget validity re-asserted; reservations resize to the awarded amounts (`adjust_after_award`). **[Current]**
4. **Reject/cancel/closure:** reservations release automatically (closure releases residuals). Spot-check via "Budget Reservations". **[Current]**
5. **Bills:** vendor bills book to the **approved GL** by default; the rollout dial (enforce/flag/off) is a configuration parameter, default enforce. **[Configuration-dependent]**
6. **Reconciliation:** run **"Dimension Reconciliation (Finance)"** — zero rows is clean; divergences name the level, documents and values and are guardian-flagged. **[Current]**
7. **Done when:** available = planned − actuals − open commitments − active reservations holds on every line you audit.

### F6. Dimension governance you rely on (FD L1 tree + L2 per-GL law)

1. **Resolution:** the single service `resolve_schema` answers, per line: which dimension levels apply, which are mandatory, what defaults hold — layering the **L1 dimension tree** (context-filtered registry of levels 1–10; the seed enables levels 1–3 plus the event dimension in event context **[Configuration-dependent]**), then **GL Account Defaults**, then the **curated L2 per-GL rows** — and the per-GL row is the GL's **LAW**: a curated set replaces tree enablement and ignores context scoping; uncovered dimensions become not-applicable. **[Current]**
2. **Deviations are logged, not blocked:** every genuine L2 deviation from the baseline writes an `FD-L2-DEVIATION` audit — log-only by design. **[Current]**
3. **Enforcement points:** missing mandatory dimensions raise **FD-001** naming the checkpoint — at PR submission, award, PO confirm; out-of-domain or non-applicable values **block** at PO readiness, award, PO confirm and cross-GL transfer. **[Current]**
4. **Maintenance boundary:** the MoF configuration menus (Dimension Registry, GL Account Defaults, Simulate) are **admin-only**, and the L2 per-GL rows are admin-write-only — FP&A consumes this law and requests changes through the administrator. **[Current]** When GL Account Defaults change, derived values re-apply via a governed refresh; **user-entered values are never silently changed** (`FD-DEFAULT-REFRESH` audited). **[Current]**

### F7. Estimation & pricelists (event side)

1. **Where:** "Estimation" menu — "Internal Estimates", "Operational Resources", **"Event Pricelists (Confidential)"**, "Quantity Drivers". Pricelists are visible to FP&A/Head of Procurement/admin and deliberately **not** to buyers on the pricelist menu, and never to vendors or technical evaluators. **[Current]**
2. Maintain per-event versioned confidential rates; the pricelist version is **frozen at tender release** for the evaluation. **[Current]**
3. Note: estimation resources/drivers are still script-seeded on dev, a named pre-go-live gate. **[Configuration-dependent]**
4. **Done when:** estimates finalize with no unresolved clarifications or missing rates.

### F8. Financial mapping queues (master data & catalogue)

1. **Master-data requests:** after the business owner endorses, the request reaches FP&A review — **"FP&A: Approve Mapping"** then **"Publish Value"** makes the value live (`draft → business_owner → fpa_review → master_data → published`). Check the value's GL/dimension mapping before publishing; **"Reject"** with a reason otherwise. **[Current]**
2. **Catalogue requests:** new-item requests pass a financial-mapping step you own — **"Complete Mapping → Publish Item"** (or **"Request Budget Exception"** where the item's coding needs one). A correctly mapped item is what makes catalogue-first intake resolve clean signatures later — sloppy mapping here becomes tomorrow's *"no exact budget line"* verdicts. **[Current]**
3. **Allocations:** the "Allocations (Ledger)" menu carries **"Reserve"** / **"Release"** actions on allocation entries; leaving `budget_check` requires the allocation ledger to balance. **[Current]**
4. **Done when:** the mapped value/item is published and downstream resolution produces exact matches.

## G. Decision guide

**Clearance verdict → correct remedy**

| Workspace verdict | Meaning | Remedy |
|---|---|---|
| *covers* | Exact line found, funds available | **Reserve / Clear Full Amount** |
| *already reserved* | Duplicate clearance attempt | Nothing — idempotent; investigate why it re-ran |
| *no GL — signature incomplete…* | Line has no effective GL (no explicit, no item, no pool default) | Fix classification (requester/Category Manager) or **"Correct GL"** governedly |
| *no active budget version* | Version gap for the company/FY | Activate the right version (F4) — never clear against nothing |
| *no exact budget line — correct dimensions or same-GL transfer* | Signature resolves to no line | **"Correct Dims"** if the coding is wrong; otherwise **Create Line** (zero) + **Transfer** |
| *SHORT … — transfer into this line* | Line exists, funds insufficient | **"Request Budget Transfer…"** (same-GL source suggestions offered) |

**Validation verdict → action**

| BVE verdict | Blocks? | Action |
|---|---|---|
| `pass` / `info` | No | Proceed |
| `warning` | No | Proceed with judgment; note the reason |
| `rebudget` | **Yes** | Restructure funding (transfer/materialize/correct) — never override |
| `fail` | **Yes** | Fix the named check; re-validate |

**Standard vs cross-GL transfer**

| Question | Standard | Cross-GL |
|---|---|---|
| GLs identical? | Yes | No (auto-classified when they differ) |
| Authority | `budget.transfer` (this role by default) | `budget.transfer.cross_gl` (elevated) **[Configuration-dependent]** |
| Evidence | Reason (mandatory) | Reason + **evidence reference** (mandatory) |
| Oversight | Audited | Guardian-flagged `BUD-TRANSFER-XGL` |
| Dimension policing at execution | None — string-to-string | None — string-to-string (hygiene at birth/reclassification) |

**Internal vs external mode:** resolve per entity/context via mode rules; the shipped global default is `external`. If a clearance unexpectedly demands an external reference/attestation, the mode for that entity is external — either supply the evidence or get the mode rule configured; do not fake a reference. **[Configuration-dependent]**

**Approve vs refuse the stage:** approve only when *all* lines cleared and validation passes; refuse (targeted return) when the defect belongs to the requester (wrong pool → wrong GL, missing dimension values, wrong context); fix in-workspace when the defect is budget-structural (missing line, shortfall, version gap).

**SOD-08 interplay:** if the PR is yours, the clearance pre-check blocks you — hand it to a colleague in the pool; do not attempt workarounds (the block writes an SoD audit).

## H. Worked examples

*(All examples are fictional.)*

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** corporate PR for 40 branded jackets, one line, Merchandising pool, fictional value SAR 180,000. **Starting state:** PR enters `budget_check`; NTF-109 fires.

1. Open the PR → **"Clear Budget"**. One row: effective GL derives from the catalogue item; dimensions complete; verdict *covers* against the Marketing cost-centre budget line, FY26 active version.
2. Pre-clear checks pass (not your PR, no duplicate, same currency). **"Clear Full Amount"** — reservation `cleared`.
3. **"Validate Budget"**: all nine checks `pass`.
4. **"Approve"** the stage decision; the PR passes `approved` and enters `sourcing` (RFQ route staff-side).
5. Weeks later the award comes in slightly lower; the reservation resizes after award; at PO confirm the reservation is consumed (commitment); the bill books to the approved GL.

**Exception loop:** validation initially returns `warning` on capex/opex (line flagged capex-like description on an opex string). You confirm with the requester it is genuinely opex, note the reason, and proceed — warnings inform, only rebudget/fail block. **[Current]**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Business Approver | Business review approved | FP&A (you) | `budget_check` |
| You | Per-line clearance + validation | Approval engine | reservation `cleared` |
| You | Stage Approve | Buyer | `approved` → `sourcing` |
| PO Issuer | PO confirm | Budget engine | reservation `consumed` (commitment) |
| Finance | Bill posted | — | actual booked, commitment reduced |

**Confidentiality & SoD:** you never see the RFQ quotes; had this been your own request, SOD-08 would have blocked the clearance. **Common mistake:** nudging the budget line amount up "temporarily" to cover a small shortfall — recovery: reverse the edit and fund by a proper transfer with reason; clearance must never be made true by mutating budgets.

### Example 2 — Event framework call-off

**Scenario facts:** event PR under the fictional "Desert Lights" festival for cleaning services under an active MSA; two lines (venue cleaning, waste removal), event context. **Starting state:** `budget_check`.

1. **"Clear Budget"**: both lines carry the event dimension (event context enables it); line 1 resolves *covers*; line 2 reads *"no exact budget line — correct dimensions or same-GL transfer"*.
2. Inspect line 2: the sub-event dimension value is out of the event budget's coding — **"Correct Dims"** with the correct value (allowed values only; the correction re-resolves fully and is audited).
3. Re-resolve: line 2 now finds its line but is *SHORT* — **"Request Budget Transfer…"**; a same-GL source suggestion from the festival contingency string appears; execute a **standard** transfer (reason: "fund waste removal per event ops plan"). Clearance re-checks automatically; both rows `ready`.
4. **"Clear Full Amount"** → both reservations cleared; **"Validate Budget"** passes; **"Approve"**.
5. The entity's operating mode is internal by mode rule for this company — no external confirmation needed. Had the mode resolved `external` (the shipped default), you would have required the external reference + attestation and approved the pending confirmation from "External Budget Confirmations". **[Configuration-dependent]**
6. The buyer executes the call-off; PO confirm consumes both reservations; the event closes; closure releases any residual.

**Exception loop:** the requester later amends quantities upward → the changed signature invalidates the stale clearance; clearance re-runs for the delta (transfer again if short). Stale clearances are re-checked when a signature changes — never assume an old reservation still fits. **[Current]**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Business Approver | Event PR approved | You | `budget_check` |
| You | Correct Dims (audited) + standard transfer | Budget engine | line 2 fundable |
| You | Clear + Validate + Approve | Buyer | funded, call-off executes |
| PO Issuer | PO confirm | Budget engine | commitments |
| Closeout Approver | Closure | Budget engine | residual reservations released |

**Confidentiality & SoD:** the Event Operational Pricelist rates you maintain for this festival are confidential — never shared with vendors or technical evaluators. The dimension correction is a *governed values-only* act — configuration-static dimensions cannot be edited; if the configuration is wrong, the administrator changes the configuration. **[Current]** **Common mistake:** "correcting" a dimension to whatever value makes resolution succeed — recovery: revert via a new governed correction with the true value and re-run clearance; the audit trail shows old/new/user/reason either way.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** multi-line AV production PR, fictional SAR 3.5m across three pools; the route escalates to RFP/Tender with multiple execution packages; one line's proper funding sits under a *different GL* than budgeted. **Starting state:** `budget_check`.

1. **"Clear Budget"**: lines 1–2 *cover*. Line 3 (immersive projection, free-text) resolves its effective GL from the spend pool's domain default — and there is **no budget line under that GL at all**: *"no exact budget line…"*, and the historical funding for this work sits under a legacy GL string.
2. Decision: the projection work genuinely belongs under the pool's GL — so you **materialize the destination**: **Create Line** builds the zero-amount budget line under the correct GL with the GL's mandated dimension coverage (hygiene enforced at birth). **[Current]**
3. Fund it from the legacy string: the GLs differ, so the transfer **auto-classifies cross-GL** — it demands the elevated authority (`budget.transfer.cross_gl`) and a **mandatory evidence reference**; you attach the FP&A reallocation memo reference and execute. The transfer is guardian-flagged `BUD-TRANSFER-XGL` and frozen; execution moved authority string-to-string without re-policing either side's dimensions. **[Current]** (whether your account holds the elevated key is site configuration **[Configuration-dependent]**)
4. Clearance re-checks; all rows `ready`; **"Clear Full Amount"**; validation passes; **"Approve"**. A configured high-band DoA follow-on opens within the stage for senior authority. **[Configuration-dependent]**
5. Downstream: the tender runs; at award, budget validity is re-asserted and reservations resize; at PO readiness the DIMENSIONS check re-resolves live; PO confirm consumes reservations per package. A late dimension drift on one package blocks at readiness (out-of-domain value) — corrected governedly, re-run, passes. **[Current]**
6. Months later you run **"Dimension Reconciliation (Finance)"** over the posted bills: zero rows — clean.

**Exception loop:** an over-eager colleague tries to execute the funding as a "standard" transfer to skip the evidence — the engine refuses: an explicit standard transfer refuses cross-GL. Recovery: reclassify the transfer honestly and attach evidence. **[Current]**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Business Approver | High-value PR approved | You | `budget_check` |
| You | Materialize zero destination (hygiene at birth) | Budget structure | destination exists |
| You (elevated) | Cross-GL transfer + evidence (`BUD-TRANSFER-XGL`) | Budget engine | destination funded |
| You | Clear + Validate + Approve | Senior DoA band → Buyer | funded, `sourcing` |
| Award/PO engines | Re-assert budget + FD at award/readiness/confirm | PO Issuer | commitments per package |
| You | Dimension reconciliation | — | zero-row clean |

**Confidentiality & SoD:** sealed bids and scores never pass through your hands; the guardian sees every cross-GL movement — that is by design, not distrust. **Common mistake:** funding the shortfall by *reclassifying* the PR line onto the legacy GL's string so a same-GL transfer "works" — reclassification changes values only and the picker lists only signatures carrying the GL's mandated coverage; adopting a broken identity is exactly what the design forbids. Recovery: materialize + cross-GL transfer as above. **[Current]**

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| **BUD-001** *no GL — signature incomplete* | Line has no effective GL (classification gap) | Fix pool/item classification; governed **"Correct GL"** if appropriate | FP&A / Requester / Category Manager | Never hand-pick a budget line — resolution is exact-match only |
| **BUD-001** *no active budget version* | FY/company version not activated | Activate the version (ZBUD01) | FP&A | Clearing against a draft version |
| **BUD-001** *SHORT* | Insufficient free budget | Transfer in (standard/cross-GL as classified) | FP&A | Editing budget line amounts to fit |
| **BUD-001** duplicate reservation | Re-clearing an already-reserved line | Nothing — idempotent; check why it re-ran | FP&A | Deleting reservations |
| **SOD-08** block on clearance | You are the PR's requester | A colleague clears it | FP&A pool | Any self-clearance workaround |
| **FD-001** at award/PO confirm | Mandatory dimension missing or out-of-domain downstream | Governed dimension correction; re-run the checkpoint | FP&A / Requester | Blank/fake values |
| `rebudget`/`fail` validation verdict | Structural funding defect (period, funding source, capex/opex, mapping) | Fix the named `BVE-*` check; re-validate | FP&A | Asking admin to force the stage |
| External clearance demanded unexpectedly | Operating mode resolves `external` (shipped global default) | Supply reference + attestation + evidence, or configure the mode rule | FP&A / Admin | Fabricated references |
| Provisional reservation won't reconcile | Internal budget short of the provisional amount | Fund fully first — reconciliation requires full cover | FP&A | Partial reconciliation |
| Cross-GL transfer refused | Missing elevated authority or evidence reference | Obtain the authority (config) and attach evidence | FP&A / Admin | Relabeling as standard |
| `BUD-DUP-SIGNATURE` audit | Two budget lines share a signature | Merge/fix the duplicate lines | FP&A | Leaving ambiguity (lowest-id wins silently) |
| Reconciliation shows drift rows | Bill dimensions diverge from PO | Investigate named level/documents; governed alignment | FP&A / Admin | Editing journal lines casually |
| PO blocked on BUDGET readiness | Reservation missing/released/expired | Re-clear via the workspace | FP&A | Confirming the PO regardless |

## J. Checklists and quick reference

**Start-of-task (clearance)**
- [ ] PR in `budget_check`; NTF-109 acknowledged
- [ ] Not my own request (SOD-08)
- [ ] Active budget version for company + FY exists

**Before Clear / Approve**
- [ ] Every row `ready` or `cleared`; no blocked verdicts
- [ ] Every fix used a governed button (Correct GL / Correct Dims / Create Line / Transfer) — nothing hand-edited
- [ ] Validation: no `rebudget`/`fail`
- [ ] External mode: reference + attestation + evidence where required
- [ ] Allocations balanced

**Before Execute Transfer**
- [ ] Same active version both sides; only free budget
- [ ] Class honest (cross-GL when GLs differ) + evidence reference for cross-GL
- [ ] Reason written; destination materialized properly if new

**Handoff**
- [ ] Reservations cleared per line; validation status persisted on the PR
- [ ] Stage approval decided; buyer notified by the engine

**Confidentiality / SoD**
- [ ] No self-clearance; no clearance-by-pressure
- [ ] Event pricelist rates not shared (vendors/technical evaluators never see them)
- [ ] All corrections carry reasons and audit

**Status glossary (FP&A subset):** reservation `draft / cleared / released / consumed` · reservation kind `official / provisional` · transfer `draft / done / cancelled` · external confirmation `pending / approved / rejected` · budget version `draft / active / superseded / closed` · verdicts `pass / info / warning / rebudget / fail` · PR gate `budget_check`.

**Escalation (by role):** dimension/MoF configuration → System Administrator. Mode rules, validation policy → System Administrator (Finance Setup change control). Elevated transfer authority → Head of Procurement / System Administrator. Suspicious funding patterns → Guardian. Stage/matrix gaps (APR-001) → Head of Procurement.

**Links:** [01_requester.md](01_requester.md) · [02_business_approver_department_head.md](02_business_approver_department_head.md) · [04_procurement_buyer.md](04_procurement_buyer.md) · [18_po_issuer.md](18_po_issuer.md) · [25_system_administrator.md](25_system_administrator.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
