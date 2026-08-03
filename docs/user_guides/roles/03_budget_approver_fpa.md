# BEAST PROC Role Guide — Budget Approver (FP&A)

## A. Guide identity

- **Role:** Budget Approver — FP&A Reviewer. The finance gate: owns budget versions and lines, per-line budget clearance and reservations, budget transfers, external budget confirmations, and the financial-coding hygiene of every request.
- **System group mapping:** your access role in the system is called **FP&A Reviewer / Budget Approver**. An administrator assigns it.
- **Audience:** FP&A analysts and finance staff who clear funding, manage budgets and reconcile financial coding.
- **Purpose:** how funding work reaches you, how exact-match clearance and the clearance workspace operate, how transfers (standard and cross-account) work, and how the financial-dimension rules govern what you see and enforce.
- **Current-state:** as of **2026-08-02**. Where behavior depends on your site's settings, or is only planned, the guide says so in plain words.
- **Related roles / aliases:** "FP&A", "Finance reviewer", "budget controller". Business-side approval belongs to the [Business Approver](02_business_approver_department_head.md); financial-dimension *configuration* is administered by the [System Administrator](25_system_administrator.md).

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement platform. One controlled record — the **Purchase Request (PR)** — carries every business need from intake to closure: business approval, **budget clearance**, sourcing, tendering (RFQ for quotes, RFP for proposals, or a formal tender), evaluation, award, contract, purchase order (PO), delivery and closure. Every step is checked by the system and written to a permanent audit trail; no funding decision lives in a spreadsheet or an email thread.

A request holds one shared business justification and multiple requirement lines. **Each line is a financial object in its own right**: it carries a mandatory spend pool, an *effective GL account* (general ledger account — taken from an explicit value, else the catalogue item, else the spend pool's default), and a set of financial dimensions. Together these form the line's **financial signature** — and your entire clearance discipline rests on one rule: *the signature must match exactly one budget line* (company + exact GL account + every budget-keyed dimension + fiscal year). No wildcards, no candidates, no scoring, no near-matches.

Around the request run the buyer's sourcing case, tenders with sealed bids, committee evaluations, the award, contract, PO, receipts and closure. Requests come in two contexts — **corporate / Business Unit (BU)** and **event** — and the context drives which dimensions apply (the event dimension exists only in event context). Routing and authority are settings, not code: workflows set the stages; the **Approval Matrix** finds the approvers per stage, value band and context (this approval authority — who may approve at this value — is worked out at approval time, not a stage of its own); **no-conflict rules** — the system never lets one person hold both sides of a sensitive step — block conflicts; and each discrete finance action looks up its authorized group from settings.

For FP&A, the platform separates four money concepts you must never mix up: a **budget transfer** moves spending authority between budget lines; a **reservation** earmarks budget for a specific request line; a **PO commitment** consumes a cleared reservation when the PO confirms; a **posted actual** is the booked invoice. Available budget = planned − actuals − open commitments − active reservations.

Your gate is the **Budget Check** stage — a protected approval stage that even the governed emergency fast-track cannot skip. Beyond the stage, your signature discipline follows the transaction downstream: coding and budget validity are re-checked at PO readiness, at award and at PO confirmation, and vendor bills book to the approved GL account by default.

Typical corporate lifecycle (Returned, Rejected and Cancelled are loop or exit states):

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Budget Approver (FP&A) acts across the BEAST PROC journey](published/assets/figures/lifecycle_03.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

Some routes skip steps; event requests can run a shorter chain if your site is set up that way.

## C. Role definition

- **Mission:** guarantee that every riyal of procurement is funded from exactly the right budget string before commitment — and keep the budget structure, dimensions and transfers clean enough that this is always decidable.
- **Authority / decision rights:**
  - Clear (reserve) budget per request line; release and consume reservations.
  - Create and manage **budget versions and lines** ("Budget Periods & Versions (ZBUD01)"); activate and close versions.
  - Execute **standard (same-account) budget transfers** — this role holds the permission by default. **Cross-account transfers** need a separate, higher permission plus mandatory evidence — whether your role holds it is a site setting; check with your administrator.
  - Approve or reject **external budget confirmations**.
  - Approve FP&A mapping on master-data requests and complete financial mapping on catalogue requests (**"FP&A: Approve Mapping"**, **"Complete Mapping → Publish Item"**, **"Request Budget Exception"**).
  - Read and maintain estimation data (operational estimates, resources, **"Event Pricelists (Confidential)"**).
  - Governance visibility: full read and write access to the approval-matrix, no-conflict, configuration and notification registries (Finance Setup plus governance configuration).
- **Required inputs:** the request's lines with their effective GL account and dimensions; the active budget version and lines; the clearance workspace verdicts; transfer justifications and evidence; external funding references and attestations.
- **Outputs / evidence:** reservations (the funding evidence), executed transfers (frozen, with reasons), external confirmations, validation verdicts saved on the request, dimension corrections with audit.
- **Visibility:** staff-wide request visibility; the whole Budget menu; Finance Setup; "Dimension Reconciliation (Finance)". You do **not** see sealed bid content or evaluation scores (different roles).
- **Restricted info / never-do:**
  - Never clear budget for **your own** request — a built-in no-conflict rule blocks it at clearance time.
  - Never move money by editing budget lines to "make it fit" — shortfalls are funded by governed transfer, destinations are created properly, and clearance **never changes budget versions**.
  - Never work around a blocked verdict — the same signature will block again at PO confirmation.
  - Never share Event Operational Pricelist rates — they are confidential from vendors and technical evaluators by design.
- **No-conflict boundaries:** a requester never clears their own request; the system consults the audit trail before allowing paired actions; requesters are also kept out of approval chains, including budget-stage approvals.
- **Handoffs:** upstream — Business Approver (business review passed). Downstream — Buyer (a funded request enters Sourcing); PO Issuer (commitment at PO confirmation); Closeout (leftover reservations released at closure). Returns go back to the Requester when the defect is theirs (coding), or are resolved inside your workspace when they are budget-structural.
- **Delegation / backup:** no FP&A-specific delegation mechanism; budget-stage *approval* decisions can be delegated per decision like any approval; role membership is managed through dated role assignments.

## D. My work and navigation

How work reaches you:

1. **Budget Check arrival:** when a request enters the stage without a reservation, the system sends a "Budget clearance needed — FP&A action required" notice and creates FP&A to-dos.
2. **Budget menu** (visible to the Budget Approver, Head of Procurement, Guardian, Auditor and admins): **"Budget Lines & Availability"**, **"FP&A Funding Clearance (ZFUND01)"**, **"Clear Budget"**, **"Allocations (Ledger)"**, **"Budget Reservations"**, **"Budget Transfers"**, **"External Budget Confirmations"**, **"Budget Operating Mode (per entity / context)"** (admin-managed).
3. **On the request form:** **"Clear Budget"** (Budget Approver, Head of Procurement, admin) opens the clearance workspace; **"Validate Budget"** runs the validation engine; the approval buttons (**"Claim Approval"** / **"Approve"** / **"Refuse"**) appear when the stage approval is on you.
4. **Configuration → "Finance Setup"** (Budget Approver, admin): "Budget Periods & Versions (ZBUD01)", "Budget Validation Policy", "Financial Dimensions (MoF)" (the deeper dimension menus are admin-only).
5. **Reporting:** **"Dimension Reconciliation (Finance)"** — compares PO coding against the posted vendor-bill lines; a clean run shows zero rows.
6. **Command Center:** finance-gated tiles **"Pending Budget"**, **"Open POs"**, **"Oldest PO (days)"**.
7. **"My Notifications" / "My Role Workspace":** clearance-needed and confirmation-pending notices, plus stage tasks (the seeded Budget Check deadline is 16 hours — a site setting).

Finding a record: "FP&A Funding Clearance (ZFUND01)" for the clearance queue; "Purchase Requests (ZPR04)" by request reference; "Budget Reservations" / "Budget Transfers" by document number.

> **Control note:** menu visibility is presentation only — the system re-checks every budget action itself (access rights, permissions, no-conflict rules).


### What it looks like

![A budget version with its lines — each line carries the account, the cost tags and the amounts planned, reserved and still available](published/assets/screens/budget_lines.png)

*Screenshot — A budget version with its lines — each line carries the account, the cost tags and the amounts planned, reserved and still available.*

*All screenshots come from a demonstration system — names, numbers and records are sample data; your screen will show your own.*

## E. Role stage map

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Business Review | Observation (upcoming work) | — | — | — | Business Approver | — | — |
| Budget Check | **My protected gate** — clearance + validation + the stage approval | Clear every line (workspace), resolve the verdicts, **Approve** | Exact signature per line; availability; the validation engine passes; allocations balanced | Cleared reservations per line; saved validation status | Buyer (via the automatic Approved milestone) | **Refuse** → targeted return to the Requester; structural gaps fixed in-workspace | 16 hours as seeded — a site setting |
| Sourcing–Evaluation | Estimation support (event tenders); reservation upkeep | Maintain estimates and pricelists as assigned | Internal rates stay confidential | Operational estimates | Buyer / Tender Admin | — | — |
| Award | Budget validity is re-checked at award; reservations resize afterwards | Resolve any budget block surfaced by the award | Signature still valid; amounts | Adjusted reservations | Award Approver | The award blocks until the budget is valid | — |
| Purchase Order | PO readiness checks the budget; PO confirmation consumes cleared reservations (commitment) | Resolve blocks; monitor commitments | A cleared reservation exists; coding values within their allowed sets | Consumed reservations | PO Issuer | PO confirmation refuses on invalid budget or coding | — |
| Delivery / Closed | Closure releases leftover reservations | Verify the releases; reconcile coding | Reconciliation shows zero rows | Released reservations | Closeout Approver | — | — |
| Returned / Rejected / Cancelled | Reject or cancel releases reservations automatically | Spot-check the releases | — | Released reservations | — | — | — |
| External confirmations (any time) | Provisional clearance awaiting external evidence | **Approve** / **Reject** the confirmation | Reference + attestation + evidence attached | Approved confirmation; reconciled reservation | Buyer | Reject → back to the requester/finance loop | Confirmation-pending notice |
| Transfers (any time) | Shortfall funding, reorganisations | **Execute Transfer** | Same active version; free budget only; reason; cross-account: higher permission + evidence | Frozen transfer document | — | Reversal = an opposite transfer | — |
| Master-data / catalogue requests | Financial mapping queue | **"FP&A: Approve Mapping"** / **"Complete Mapping → Publish Item"** | Account and dimension mapping correct | Published mapping | Category Manager / requester | **"Reject"** / **"Request Budget Exception"** | — |

Not applicable: sourcing, tender and evaluation operations, award decisions, contract, receipt, closure decisions — you gate money, not merit.

## F. Step-by-step operating guide

The controls in this section, at a glance:

![Budget clearance: the request line must match a budget line with the same financial signature](published/assets/figures/fig_budget_match.svg)

*Figure — Budget clearance: the request line must match a budget line with the same financial signature.*

![How the system finds the right approver from configuration at decision time](published/assets/figures/fig_approval_resolution.svg)

*Figure — How the system finds the right approver from configuration at decision time.*


### F1. Clear a request's budget (per-line clearance workspace)

1. **Trigger:** the clearance-needed notice, the "Pending Budget" tile, or a request sitting in Budget Check.
2. **Where:** open the request → **"Clear Budget"** (or Budget ▸ "Clear Budget"). The workspace title says it plainly: *"Per-line clearance workspace (rule 5 — every line reserves against ITS budget)"*.
3. **Read each row:** the workspace works out each line's **exact signature** — company + effective GL account + every budget-keyed dimension + fiscal year → exactly one budget line. Rows show ready, blocked or cleared, with verdicts such as: *"already reserved"*, *"no GL — signature incomplete…"*, *"no active budget version"*, *"no exact budget line — correct dimensions or same-GL transfer"*, *"covers"*, *"SHORT … — transfer into this line"*.
4. **Fix blocked rows with the governed remedy buttons** (never by editing budgets freehand): **Reserve** · **"Correct GL"** (governed account correction — mandatory reason, audited) · **"Correct Dims"** (allowed values only, full re-resolution, audited) · **Create Line** (create the missing destination budget line at zero — clean coding enforced at birth) · **"Request Budget Transfer…"** (fund a shortfall).
5. **Clear:** **"Clear Full Amount"** — clearance is **all-or-nothing across the request**, and clearing the same line twice changes nothing; shared budget lines are checked with cumulative availability; one line's budget can never quietly fund another (every line reserves against *its* budget).
6. **Pre-clear controls the system runs:** a duplicate-reservation check, the no-conflict check (you are not this request's requester), and a currency-match check — each failure shows a message mentioning BUD-001 with the reason.
7. **Validate:** **"Validate Budget"** runs the Budget Validation Engine — 9 checks (context completeness, mapping legality, budget line, availability, period and fiscal year, funding source, capex/opex, duplicate reservation, reservation status). Each check returns pass, info, warning, rebudget or fail, with a named reason; **only rebudget and fail block**. The severities and tolerances come from your site's Budget Validation Policy.
8. **Decide the stage approval:** with all lines cleared and validation passing, press **"Approve"** (the system re-checks your authority and the no-conflict rules at that moment). If the defect is the requester's coding, press **"Refuse"** with flagged lines and an instruction instead.
9. **System result:** reservations in the cleared state hold the budget (they can expire after a configured period; zero means no expiry — a site setting). Leaving the stage also requires the allocation ledger to balance. A follow-on approval for senior authority may open within the stage if your site's rules say so.
10. **Next owner:** the Buyer (the request passes the Approved milestone automatically).
11. **Done when:** every line shows cleared, the validation status is saved on the request, and the stage approval is decided.

> **Control note:** clearance **never changes budget versions** — the version is displayed and selectable; there are no silent picks.

### F2. Fund a shortfall — standard vs cross-account transfer

1. **Trigger:** a workspace row reads *"SHORT … — transfer into this line"* or *"no exact budget line — correct dimensions or same-GL transfer"*.
2. **Where:** **"Request Budget Transfer…"** from the workspace (source suggestions are offered for same-account transfers), or Budget ▸ "Budget Transfers".
3. **Choose the class honestly:**
   - **Standard** — the same GL account on both sides; your role holds this permission by default.
   - **Cross-GL** — a separately governed class: it needs the higher permission, a **mandatory evidence reference**, and it is flagged to the Guardian in the audit trail. A transfer **classifies itself** as cross-GL when the accounts actually differ; a transfer explicitly marked "standard" refuses to run cross-account.
4. **Destination discipline:** if the destination budget line does not exist, **create it at zero first** (Create Line) — coding hygiene is enforced where budget strings are *born* (creation) or *changed* (reclassification). The transfer itself is **string-to-string**: it moves authority between two existing budget strings and does **not** police either side's coding.
5. **Execute:** **"Execute Transfer"** — the same active version on both sides, **only free budget moves**, and a reason is mandatory. A completed transfer is **frozen**; the only correction is an opposite transfer. (A "Fix Destination Dimensions" helper button exists on the transfer form for draft-stage tidy-ups.)
6. **System result:** after the transfer, clearance **re-checks automatically** for the waiting request.
7. **Done when:** the transfer shows done, and the workspace row flips to *"covers"* / ready.

### F3. External budget confirmation (external mode)

1. **When it applies:** the operating mode per entity and context comes from the **Budget Operating Mode rules**, falling back to a global setting — which **ships set to external**. Out of the box, clearance therefore runs the external path until your site configures internal-mode rules. Check your entity's mode before assuming internal clearance.
2. **External clearing:** requires an **external reference** and an **attestation** (a missing attestation shows a message mentioning ATT-001). If the evidence requirement is switched on, an attachment is also required, and the clearance creates a **pending external budget confirmation** routed to the configured approver group (this role by default) with a notice; if it is off, external clearance completes immediately. Reservations made this way are **provisional** (internal ones are official).
3. **Decide:** open "External Budget Confirmations" → review the reference, attestation and evidence → **"Approve"** or **"Reject"**.
4. **Reconcile:** when the internal budget later exists, provisional reservations reconcile — **full cover is required; any shortfall blocks** (a BUD-001 message).
5. **Done when:** the confirmation is approved and the reservation stands (or reconciles to official).

### F4. Manage budget versions and lines

1. **Where:** Configuration → Finance Setup → **"Budget Periods & Versions (ZBUD01)"**; Budget ▸ "Budget Lines & Availability".
2. Versions move draft → active → superseded/closed via **"Activate"** / **"Close"**. Lines have no state of their own — amount, reserved and available are worked out by the system.
3. Keep signatures unique: if two budget lines share a signature, the system silently picks the older one and writes an audit entry — treat that audit entry as a data-quality defect to fix.
4. **No wildcards in production budgets** — wildcard lines never match, because resolution is exact-match only.
5. **Done when:** the active version covers the fiscal year and resolution finds one line per legitimate signature.

### F5. Watch the money downstream (reservation → commitment → actual)

1. **PO readiness:** the budget readiness check requires the cleared reservation; the coding check re-derives the applicable dimensions live.
2. **PO confirmation:** the system re-checks budget validity and the coding signature, then **consumes** the cleared reservation into a commitment (audited).
3. **Award:** budget validity is re-checked; reservations resize to the awarded amounts.
4. **Reject, cancel and closure:** reservations release automatically (closure releases the leftovers). Spot-check via "Budget Reservations".
5. **Bills:** vendor bills book to the **approved GL account** by default; the rollout dial (enforce / flag / off) is a site setting, and the default is enforce.
6. **Reconciliation:** run **"Dimension Reconciliation (Finance)"** — zero rows is clean; divergences name the level, the documents and the values, and are flagged to the Guardian.
7. **Done when:** available = planned − actuals − open commitments − active reservations holds on every line you audit.

### F6. Dimension governance you rely on

1. **Resolution:** one shared service answers, per line: which dimension levels apply, which are mandatory, and what defaults hold. It layers three things: the **general dimension tree** (filtered by context; the seed enables levels 1–3 plus the event dimension in event context — a site setting), then the **per-account defaults**, then the **curated per-account override rows**. Where a curated per-account row exists, it is that account's **rule of record**: it replaces the tree's enablement, ignores context scoping, and any dimension it does not cover becomes not-applicable.
2. **Deviations are logged, not blocked:** every genuine per-account deviation from the baseline writes an audit entry — log-only by design.
3. **Enforcement points:** a missing mandatory dimension shows a message mentioning FD-001, naming the checkpoint — at submission, award, and PO confirmation. A value outside its allowed set, or on a not-applicable dimension, **blocks** at PO readiness, award, PO confirmation and cross-account transfer.
4. **Maintenance boundary:** the dimension configuration menus (registry, per-account defaults, simulation) are **admin-only**, and the curated per-account rows can only be written by admins — FP&A consumes these rules and requests changes through the administrator. When the per-account defaults change, derived values re-apply through a governed refresh; **values a user entered are never silently changed** (the refresh is audited).

### F7. Estimation and pricelists (event side)

1. **Where:** the "Estimation" menu — "Internal Estimates", "Operational Resources", **"Event Pricelists (Confidential)"**, "Quantity Drivers". Pricelists are visible to FP&A, the Head of Procurement and admins, deliberately **not** to buyers on the pricelist menu, and never to vendors or technical evaluators.
2. Maintain per-event versioned confidential rates; the pricelist version is **frozen at tender release** for the evaluation.
3. Note: estimation resources and drivers are still script-seeded on the development environment — a named gate before go-live; check with your administrator.
4. **Done when:** estimates are final with no unresolved clarifications or missing rates.

### F8. Financial mapping queues (master data and catalogue)

1. **Master-data requests:** after the business owner endorses, the request reaches FP&A review — **"FP&A: Approve Mapping"** then **"Publish Value"** makes the value live. Check the value's account and dimension mapping before publishing; **"Reject"** with a reason otherwise.
2. **Catalogue requests:** new-item requests pass a financial-mapping step you own — **"Complete Mapping → Publish Item"** (or **"Request Budget Exception"** where the item's coding needs one). A correctly mapped item is what makes catalogue-first intake resolve clean signatures later — sloppy mapping here becomes tomorrow's *"no exact budget line"* verdicts.
3. **Allocations:** the "Allocations (Ledger)" menu carries **"Reserve"** / **"Release"** actions on allocation entries; leaving Budget Check requires the allocation ledger to balance.
4. **Done when:** the mapped value or item is published and downstream resolution produces exact matches.

## G. Decision guide

**Clearance verdict → correct remedy**

| Workspace verdict | Meaning | Remedy |
|---|---|---|
| *covers* | Exact line found, funds available | **Reserve / Clear Full Amount** |
| *already reserved* | Duplicate clearance attempt | Nothing — clearing twice changes nothing; investigate why it re-ran |
| *no GL — signature incomplete…* | The line has no effective GL account (no explicit value, no item, no pool default) | Fix the classification (requester / Category Manager) or use the governed **"Correct GL"** |
| *no active budget version* | Version gap for the company and fiscal year | Activate the right version (F4) — never clear against nothing |
| *no exact budget line — correct dimensions or same-GL transfer* | The signature matches no line | **"Correct Dims"** if the coding is wrong; otherwise **Create Line** (at zero) + **Transfer** |
| *SHORT … — transfer into this line* | The line exists, funds are insufficient | **"Request Budget Transfer…"** (same-account source suggestions are offered) |

**Validation verdict → action**

| Verdict | Blocks? | Action |
|---|---|---|
| pass / info | No | Proceed |
| warning | No | Proceed with judgment; note the reason |
| rebudget | **Yes** | Restructure the funding (transfer, create the line, or correct) — never override |
| fail | **Yes** | Fix the named check; re-validate |

**Standard vs cross-GL transfer**

| Question | Standard | Cross-GL |
|---|---|---|
| GL accounts identical? | Yes | No (classifies itself as cross-GL when they differ) |
| Authority | This role's default permission | A higher permission — whether your role holds it is a site setting |
| Evidence | Reason (mandatory) | Reason + **evidence reference** (mandatory) |
| Oversight | Audited | Audited and flagged to the Guardian |
| Coding policing at execution | None — string-to-string | None — string-to-string (hygiene is enforced at creation and reclassification) |

**Internal vs external mode:** the mode comes from per-entity rules; the shipped global default is external. If a clearance unexpectedly demands an external reference and attestation, the mode for that entity is external — either supply the evidence or have the mode rule configured; never fake a reference.

**Approve vs refuse the stage:** approve only when *all* lines are cleared and validation passes. Refuse (targeted return) when the defect belongs to the requester (wrong pool → wrong account, missing dimension values, wrong context). Fix in-workspace when the defect is budget-structural (missing line, shortfall, version gap).

**Own-request interplay:** if the request is yours, the pre-clear check blocks you — hand it to a colleague in the pool; do not attempt workarounds (the block is written to the audit trail).

## H. Worked examples

*(All examples are fictional.)*

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** a corporate request for 40 branded jackets, one line, Merchandising pool, fictional value SAR 180,000. **Starting state:** the request enters Budget Check; the clearance-needed notice fires.

1. Open the request → **"Clear Budget"**. One row: the effective GL account derives from the catalogue item; the dimensions are complete; the verdict is *covers* against the Marketing cost-centre budget line, FY26 active version.
2. The pre-clear checks pass (not your request, no duplicate, same currency). **"Clear Full Amount"** — the reservation shows cleared.
3. **"Validate Budget"**: all nine checks pass.
4. **"Approve"** the stage decision; the request passes Approved and enters Sourcing (an RFQ runs staff-side).
5. Weeks later the award comes in slightly lower; the reservation resizes after the award; at PO confirmation the reservation is consumed (commitment); the bill books to the approved account.

**Exception loop:** validation initially returns a warning on capex/opex (the line's description reads capex-like on an opex string). You confirm with the requester that it is genuinely opex, note the reason, and proceed — warnings inform; only rebudget and fail block.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Business Approver | Business review approved | FP&A (you) | Budget Check |
| You | Per-line clearance + validation | Approval engine | Reservation cleared |
| You | Stage Approve | Buyer | Approved → Sourcing |
| PO Issuer | PO confirmation | Budget engine | Reservation consumed (commitment) |
| Finance | Bill posted | — | Actual booked, commitment reduced |

**Confidentiality and no-conflict rules:** you never see the RFQ quotes; had this been your own request, the system would have blocked the clearance. **Common mistake:** nudging the budget line amount up "temporarily" to cover a small shortfall — recovery: reverse the edit and fund it by a proper transfer with a reason; clearance must never be made true by changing budgets.

### Example 2 — Event framework call-off

**Scenario facts:** an event request under the fictional "Desert Lights" festival for cleaning services under an active framework agreement (MSA); two lines (venue cleaning, waste removal), event context. **Starting state:** Budget Check.

1. **"Clear Budget"**: both lines carry the event dimension (event context enables it); line 1 shows *covers*; line 2 reads *"no exact budget line — correct dimensions or same-GL transfer"*.
2. Inspect line 2: the sub-event dimension value is outside the event budget's coding — use **"Correct Dims"** with the correct value (allowed values only; the correction fully re-resolves and is audited).
3. Re-resolve: line 2 now finds its line but is *SHORT* — **"Request Budget Transfer…"**; a same-account source suggestion from the festival contingency string appears; execute a **standard** transfer (reason: "fund waste removal per event ops plan"). Clearance re-checks automatically; both rows show ready.
4. **"Clear Full Amount"** → both reservations cleared; **"Validate Budget"** passes; **"Approve"**.
5. The entity's operating mode is internal by a mode rule for this company — no external confirmation is needed. Had the mode come out external (the shipped default), you would have needed the external reference and attestation, and approved the pending confirmation from "External Budget Confirmations".
6. The buyer executes the call-off; PO confirmation consumes both reservations; the event closes; closure releases any leftover.

**Exception loop:** the requester later amends quantities upward → the changed signature invalidates the old clearance; clearance re-runs for the difference (transfer again if short). Old clearances are re-checked whenever a signature changes — never assume an old reservation still fits.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Business Approver | Event request approved | You | Budget Check |
| You | Correct Dims (audited) + a standard transfer | Budget engine | Line 2 fundable |
| You | Clear + Validate + Approve | Buyer | Funded, call-off executes |
| PO Issuer | PO confirmation | Budget engine | Commitments |
| Closeout Approver | Closure | Budget engine | Leftover reservations released |

**Confidentiality and no-conflict rules:** the Event Operational Pricelist rates you maintain for this festival are confidential — never shared with vendors or technical evaluators. The dimension correction changes *values only* — the configuration itself cannot be edited this way; if the configuration is wrong, the administrator changes the configuration. **Common mistake:** "correcting" a dimension to whatever value makes resolution succeed — recovery: revert via a new governed correction with the true value and re-run clearance; the audit trail shows old, new, user and reason either way.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** a multi-line AV production request, fictional SAR 3.5m across three pools; the route escalates to RFP/Tender with multiple execution packages; one line's proper funding sits under a *different GL account* than budgeted. **Starting state:** Budget Check.

1. **"Clear Budget"**: lines 1–2 show *covers*. Line 3 (immersive projection, free-text) takes its effective GL account from the spend pool's default — and there is **no budget line under that account at all**: *"no exact budget line…"*; the historical funding for this work sits under a legacy account's string.
2. Decision: the projection work genuinely belongs under the pool's account — so you **create the destination**: **Create Line** builds the zero-amount budget line under the correct account, with the account's required dimension coverage (clean coding enforced at birth).
3. Fund it from the legacy string: the accounts differ, so the transfer **classifies itself as cross-GL** — it demands the higher permission and a **mandatory evidence reference**; you attach the FP&A reallocation memo reference and execute. The transfer is flagged to the Guardian and frozen; execution moved authority string-to-string without re-policing either side's coding. (Whether your account holds the higher permission is a site setting.)
4. Clearance re-checks; all rows show ready; **"Clear Full Amount"**; validation passes; **"Approve"**. A configured high-band follow-on approval opens within the stage for senior authority (a site setting).
5. Downstream: the tender runs; at award, budget validity is re-checked and reservations resize; at PO readiness the coding check re-derives live; PO confirmation consumes reservations per package. A late coding drift on one package blocks at readiness (a value outside its allowed set) — corrected through the governed step, re-run, passes.
6. Months later you run **"Dimension Reconciliation (Finance)"** over the posted bills: zero rows — clean.

**Exception loop:** an over-eager colleague tries to run the funding as a "standard" transfer to skip the evidence — the system refuses: a transfer explicitly marked standard refuses to run cross-account. Recovery: reclassify the transfer honestly and attach the evidence.

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Business Approver | High-value request approved | You | Budget Check |
| You | Create the zero destination (clean coding at birth) | Budget structure | Destination exists |
| You (with the higher permission) | Cross-GL transfer + evidence | Budget engine | Destination funded |
| You | Clear + Validate + Approve | Senior authority band → Buyer | Funded, Sourcing |
| Award/PO engines | Re-check budget + coding at award, readiness, confirmation | PO Issuer | Commitments per package |
| You | Dimension reconciliation | — | Zero-row clean |

**Confidentiality and no-conflict rules:** sealed bids and scores never pass through your hands; the Guardian sees every cross-account movement — that is by design, not distrust. **Common mistake:** funding the shortfall by *reclassifying* the request line onto the legacy account's string so a same-account transfer "works" — reclassification changes values only, and the picker lists only strings that carry the account's required coverage; adopting a broken identity is exactly what the design forbids. Recovery: create the destination and run the cross-GL transfer, as above.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| BUD-001 *no GL — signature incomplete* | The line has no effective GL account (classification gap) | Fix the pool or item classification; use the governed **"Correct GL"** if appropriate | FP&A / Requester / Category Manager | Never hand-pick a budget line — resolution is exact-match only |
| BUD-001 *no active budget version* | The version for the fiscal year and company is not activated | Activate the version (ZBUD01) | FP&A | Clearing against a draft version |
| BUD-001 *SHORT* | Not enough free budget | Transfer in (standard or cross-GL, as it classifies) | FP&A | Editing budget line amounts to fit |
| BUD-001 duplicate reservation | Re-clearing an already-reserved line | Nothing — a second clear changes nothing; check why it re-ran | FP&A | Deleting reservations |
| Clearance blocked because the request is yours | You are the request's requester (no-conflict rule) | A colleague clears it | FP&A pool | Any self-clearance workaround |
| FD-001 at award or PO confirmation | A mandatory dimension is missing, or a value fell outside its allowed set downstream | Governed dimension correction; re-run the checkpoint | FP&A / Requester | Blank or fake values |
| A rebudget or fail validation verdict | A structural funding defect (period, funding source, capex/opex, mapping) | Fix the named check; re-validate | FP&A | Asking an admin to force the stage |
| External clearance demanded unexpectedly | The operating mode resolves to external (the shipped global default) | Supply the reference, attestation and evidence, or have the mode rule configured | FP&A / Admin | Fabricated references |
| A provisional reservation won't reconcile | The internal budget is short of the provisional amount | Fund it fully first — reconciliation requires full cover | FP&A | Partial reconciliation |
| Cross-GL transfer refused | Missing the higher permission or the evidence reference | Obtain the permission (a site setting) and attach the evidence | FP&A / Admin | Relabelling it as standard |
| Duplicate-signature audit entry | Two budget lines share a signature | Merge or fix the duplicate lines | FP&A | Leaving the ambiguity (the older line wins silently) |
| Reconciliation shows drift rows | Bill coding diverges from the PO | Investigate the named level and documents; align through the governed step | FP&A / Admin | Editing journal lines casually |
| PO blocked on budget readiness | The reservation is missing, released or expired | Re-clear via the workspace | FP&A | Confirming the PO regardless |

## J. Checklists and quick reference

**Start-of-task (clearance)**
- [ ] Request in Budget Check; clearance notice acknowledged
- [ ] Not my own request
- [ ] An active budget version for the company and fiscal year exists

**Before Clear / Approve**
- [ ] Every row ready or cleared; no blocked verdicts
- [ ] Every fix used a governed button (Correct GL / Correct Dims / Create Line / Transfer) — nothing hand-edited
- [ ] Validation: no rebudget or fail verdicts
- [ ] External mode: reference + attestation + evidence where required
- [ ] Allocations balanced

**Before Execute Transfer**
- [ ] Same active version on both sides; only free budget
- [ ] Class honest (cross-GL when the accounts differ) + evidence reference for cross-GL
- [ ] Reason written; destination created properly if new

**Handoff**
- [ ] Reservations cleared per line; validation status saved on the request
- [ ] Stage approval decided; the buyer is notified by the system

**Confidentiality / no-conflict**
- [ ] No self-clearance; no clearance under pressure
- [ ] Event pricelist rates not shared (vendors and technical evaluators never see them)
- [ ] All corrections carry reasons and audit

**Status glossary (FP&A subset):** reservation — draft / cleared / released / consumed · reservation kind — official / provisional · transfer — draft / done / cancelled · external confirmation — pending / approved / rejected · budget version — draft / active / superseded / closed · validation verdicts — pass / info / warning / rebudget / fail · my gate — Budget Check.

**Escalation (by role):** dimension configuration → the System Administrator. Mode rules and validation policy → the System Administrator (Finance Setup change control). The higher transfer permission → the Head of Procurement / System Administrator. Suspicious funding patterns → the Guardian. Stage or approval-rule gaps (the APR-001 message) → the Head of Procurement.

**Links:** [Requester](01_requester.md) · [Business Approver & Department Head](02_business_approver_department_head.md) · [Procurement Buyer](04_procurement_buyer.md) · [PO Issuer](18_po_issuer.md) · [System Administrator](25_system_administrator.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
