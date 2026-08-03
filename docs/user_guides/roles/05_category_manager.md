# BEAST PROC Role Guide — Category Manager

## A. Guide identity

| | |
|---|---|
| **Role** | Category Manager |
| **Your access role** | The system calls it **Category Manager**. An administrator assigns it. It includes basic staff access. |
| **Audience** | Procurement staff who own spend categories: catalogue master data, item classification, vendor catalogue intake, keyword and synonym curation, spend-pool stewardship |
| **Purpose** | Explain how the Category Manager governs the catalogue and classification layer so that requesters are never blocked and master data stays clean |
| **Current-state as of** | 2026-08-02. This guide describes the newest build, not yet released to the live system. |
| **Related roles** | [Procurement Buyer](04_procurement_buyer.md) (sourcing execution), [Budget Approver / FP&A](03_budget_approver_fpa.md) (financial mapping of new items), [Head of Procurement](06_head_of_procurement.md) (classification governance), [Vendor / Supplier Portal User](21_vendor_portal_user.md) (catalogue proposals) |
| **Aliases** | "CM", "Catalogue owner", "Category owner" |

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement control platform. It carries every purchase from the first business need to final closure as **one controlled record**: a Purchase Request (PR) that is submitted, reviewed, funded, sourced, tendered, evaluated, awarded, contracted, ordered, delivered and closed. Every step is audited. Every authority comes from configuration, never from personal preference.

The platform is deliberately **configuration-driven**. Only the workflow engine moves a request between stages. The Approval Matrix decides who approves at each approval stage. Approval authority — who may approve at a given value — is worked out at the moment of approval. No-conflict rules — the system never lets one person hold both sides of a sensitive step — block conflicting actions. Tasks and deadlines route work to role pools. Documents, comments and a permanent audit trail travel with the record. What a menu shows you is presentation only — the system enforces the real permissions on every read and write.

Know the records and you know the system. A **request** (PR) is the requester's need. A **procurement case** is the buyer-side execution record. A **tender** is the RFQ/RFP/Tender exercise; a business **event** (a festival) is a different thing entirely and carries the Event financial dimension. Awards, contracts, purchase orders (POs), receipts and closeout complete the chain. Requests run in **corporate / Business Unit (BU)** context or **Event** context.

The standard corporate journey is:

Draft → Submitted → Business Review → Budget Check → Approved → Sourcing → Tendering → Bidding → Evaluation → Award → Contract → Purchase Order → Delivery → Closed

![Where the Category Manager acts across the BEAST PROC journey](published/assets/figures/lifecycle_05.svg)

*Figure — where you act across the journey (purple = you act, tinted = you watch or are consulted).*

Loop states: Returned, Rejected, Cancelled. Approved moves straight on to Sourcing, and direct or framework routes pass through the tender stages without stopping.

For the Category Manager, BEAST PROC is **catalogue-first without being catalogue-blocked**. Requesters shop a governed catalogue ("Buy Something"). When they cannot find what they need, they describe it in free text and — where an item is warranted — a governed **catalogue request** flows to you *in parallel*: the request proceeds immediately, and the item is catalogued after the fact. The same principle applies during tenders: a vendor's new line item creates a provisional item and a review task for you instead of stalling the bid. Your work is what makes classification, account derivation and spend analysis trustworthy. Every request line carries a mandatory spend pool, and the top-level spend domain you steward owns the default ledger account and fallback product that budgeting and PO identity build on. Working in the system keeps this master-data governance auditable — every classification decision carries who, why and when.

## C. Role definition

**Mission.** Own the catalogue and classification layer for your categories: publish clean, well-classified catalogue items; process new-item and vendor-proposed items quickly; curate search keywords and synonyms; steward the spend pools (and their default ledger accounts) that anchor routing, budgeting and analytics.

**Authority / decision rights:**
- Govern catalogue items: create and edit them, **Publish**, **Archive**, and classify provisional items (**Add as Standard / Reclassify**, **Mark One-Time**). An item is Draft, Published or Archived, and is one of three classes: **standard** (normal catalogue), **provisional** (created automatically when a requester cannot find a match — usable immediately), or **one-time** (a one-off, not reused).
- Drive catalogue requests: **Start Review**, **Validate → Create Draft Item**, **Merge Into Existing Item**, **Reject** (with the reject wizard, reason required). The financial-mapping step (**Complete Mapping → Publish Item**, **Request Budget Exception**) belongs to the [Budget Approver / FP&A](03_budget_approver_fpa.md), not to you.
- Curate the keyword and synonym registry that powers catalogue search.
- Govern the vendor catalogue mapping layer: vendor catalogue items, vendor item prices, and vendor import batches (you oversee the results of "Parse & Validate" and the all-or-nothing "Import").
- Support route assessment: the **Assess Route / Re-assess Route** buttons on procurement cases work for Category Managers as well as Buyers. Route *confirmation* remains the Buyer's act.
- Steward spend pools: each pool names its Category Manager owner. A top-level spend domain cannot be activated until it has a default ledger account, a hidden fallback product and a Category Manager. The classification tree itself is edited under Configuration ▸ Procurement Setup ▸ "Spend Classification", together with the Head of Procurement or an administrator. Casual editing of lower-level account settings is deliberately not allowed.

**Required inputs.** Requester free-text descriptions and catalogue requests; vendor workbook imports and tender-time provisional items; FP&A's financial-mapping decisions; policy on the classification structure.

**Outputs / evidence.** Published items with the correct pool, account and unit of measure; audited classification decisions; merged or rejected requests with reasons; curated synonyms; reviewed vendor catalogue mappings.

**Visibility.** You can see all requests (staff-wide visibility), the catalogue and vendor-catalogue screens, the sourcing menu, and events. You are not inside the evaluation blackout, but you have no scoring role — treat any bid content you encounter as confidential.

**Restricted information.** Vendor catalogue prices are the vendor's data — kept isolated, never published as your master data automatically, and never copied into product cost or inventory valuation. Never disclose one vendor's catalogue or prices to another.

**Never-do actions.**
- Never silently change a requester's spend pool on a line — procurement may return a line, or propose a reasoned, audited reclassification, but never a silent change.
- Never publish a vendor-proposed item as master data without review — vendor uploads land in governed requests and mappings first.
- Never edit sealed vendor wording or prices on tender lines — normalization is a separate mapping decision.
- Never bypass FP&A's financial-mapping step by hand-setting account data to force a publish.

**No-conflict boundaries.** No built-in no-conflict rule targets the Category Manager specifically. The structural boundary is the split between your classification authority and FP&A's financial-mapping authority in the catalogue-request flow — plus the general rules (you cannot approve your own request, and so on).

**Handoffs.** Upstream: requesters (new-item requests via free text or "Apply for New Item"), vendors (workbook imports, tender-time provisional items), buyers (mapping questions). Downstream: FP&A (financial mapping of validated items), buyers (clean catalogue data feeding coverage and sourcing), requesters (published items appearing in Buy Something).

**Delegation / backup.** There is no Category-Manager-specific delegation record. Membership is managed through dated access assignments; a delegated assignment needs a reason.

## D. My work and navigation

How work reaches you:
1. **Tasks** — "My Role Workspace": provisional-item classification tasks ("Classify provisional item: …") and category-routed tasks land here; **Claim** / **Complete**.
2. **Queues** — menu **Catalogue**: "Catalogue Workbench" (browse), "New Item Requests", "Catalogue Administration" and "Approval Queue" (the last two are for Category Managers and administrators only).
3. **Vendor intake** — menu **Vendors ▸ "Vendor Catalogues"** and **"Catalogue Imports"**.
4. **Command Center** — the tiles "Procurement Cases" and "Suppliers & Contracts" are visible to you; "My Work" KPIs show your open tasks.

Other menus you can see: "Sourcing" (Workbench, Framework Coverage, Call-offs list), "Events", "Award ▸ Award Center" (visibility), "Tendering" (monitor visibility), "Documents", "Reporting", "Configuration ▸ Procurement Setup" ("Spend Classification", "Procurement Playbooks", "Evaluation Templates", "Committees").

**Finding a record.** Items and requests via the Catalogue Workbench and Approval Queue. A provisional item records which request line or bid it came from. Vendor import batches live under Vendors ▸ Catalogue Imports.

Seeing a menu is not permission to act — the system checks your real access on every change.

## E. Role stage map

The Category Manager works mostly *alongside* the request's journey rather than owning a stage. The rows below show where the journey touches you.

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| Draft / Submitted (intake) | A requester's free-text line creates a provisional item and/or a catalogue request; the request proceeds regardless | Review the request: **Start Review** → validate, merge or reject; classify provisional items | Duplicate check (merge!), correct pool, unit of measure, description quality | Draft item / merge / rejection with reason; the decision is audited | FP&A (financial mapping) | **Reject** with reason via the wizard; the requester's request is NOT blocked | Task deadline as configured — check with your administrator |
| Sourcing | Route assessment support; classification questions on cases | Optionally **Assess Route / Re-assess Route**; answer classification queries | Pool correctness; coverage depends on clean item data | Re-assessed case | Buyer confirms the route | — | — |
| Bidding | A vendor adds a new line item in a bid or uploads a workbook → provisional item plus catalogue request | Review vendor-added items: approve / map to existing / accept for this tender only / clarify / reject | Sealed vendor wording and prices never change; mapping is a separate decision | Mapping or decision recorded | Tender Administrator / evaluation | Clarification goes back to the vendor through the tender channels | Bid close may wait on catalogue responses — your site's settings decide |
| Any time (off the journey) | Catalogue lifecycle upkeep | **Publish** / **Archive** items; curate synonyms; review vendor imports | Availability windows, context applicability (corporate, event or both), company scope | Published or archived items; synonym rows; imported batches | Requesters (Buy Something) | — | — |

**Not applicable to this role:** Business Review, Budget Check, Award, Contract, Purchase Order, Delivery, Closed — the Category Manager takes no controlled action at these stages (observation only).

## F. Step-by-step operating guide

The controls in this section, at a glance:

![The six sourcing routes and their evaluation floors](published/assets/figures/fig_routes.svg)

*Figure — The six sourcing routes and their evaluation floors.*


### F1. Process a catalogue request (catalogue-first intake)

1. **Trigger:** a requester used free text or "Apply for New Item" ("Can't find it? Apply for a new item — it's usable immediately"), or a vendor workbook import proposed items. A catalogue request appears in "New Item Requests" / the Approval Queue as New. The requester's request proceeds in parallel — **it is never blocked waiting for cataloguing**.
2. **Open:** Catalogue ▸ Approval Queue → the request (state New).
3. Press **Start Review** (state becomes In Review).
4. **Review:** is this genuinely new? Search the existing items (use synonyms and keywords). Check the proposed spend pool, description, unit of measure, context applicability (corporate, event or both), and company scope.
5. **Decide:**
   - Genuinely new → **Validate → Create Draft Item**: a draft item is created and the request moves to Financial Mapping.
   - Duplicate or variant → **Merge Into Existing Item**: map the request to the existing item; no new master data.
   - Not appropriate → **Reject** (via the wizard; a reason is mandatory).
6. **Handoff:** in Financial Mapping, FP&A completes the account and dimension mapping and presses **Complete Mapping → Publish Item** (or **Request Budget Exception**). That step is the Budget Approver's, not yours.
7. **System result:** state Approved with a published item; the request and item carry the full audit trail.
8. **Done when:** the request is Approved (item published), or merged or rejected with a recorded reason.

> **Control note:** the whole point of the flow is that governance happens *after the fact* without stalling the business. Never "help" a requester by telling them to wait for the item — the free-text line is first-class.

### F2. Classify provisional and one-time items

1. **Trigger:** a provisional item was created automatically (from a request line or a vendor bid line); a task "Classify provisional item: …" lands in your workspace. The item is already usable.
2. **Open:** the item (Catalogue Administration, or straight from the task). The item shows where it came from.
3. **Decide:**
   - Reusable specification → **Add as Standard / Reclassify** (the item becomes standard; fix pool, unit and description as needed — the change is audited).
   - Genuine one-off → **Mark One-Time** (it will not be reused).
   - Duplicate of an existing item → merge via the catalogue-request path or mapping, rather than leaving two live items.
4. **Publish** when the item should appear in Buy Something; leave it Draft while data is incomplete; **Archive** retired items.
5. **Done when:** no provisional items older than your team's agreed review horizon remain unclassified. The system does not set a deadline for this — agree one with your team.

### F3. Publish and maintain catalogue items

1. **Open:** Catalogue Administration → the item.
2. **Review before Publish:** a name and description a requester will actually find; the primary spend classification (subcategory node); unit of measure; the ledger account (this feeds the derived financial mapping — the requester never sees the accounting detail); context applicability; the visibility window (from/to dates); company scope. Set an evaluation-mode override only when justified — it wins by being more specific, but **only within the route's policy floor** (an RFP or full tender keeps full scoring regardless).
3. Press **Publish**. Press **Archive** to retire an item.
4. **System result:** published items appear in the Buy Something view and the "Browse Catalogue" wizard. Item data pre-fills the pool, classification path, unit, product, inherited account and framework-coverage hints on request lines.
5. **Done when:** the item is findable by a requester who does not know your taxonomy — test the search.

### F4. Curate keywords and synonyms

1. **Trigger:** requesters report "couldn't find it"; free-text lines describe items that exist under other names.
2. **Open:** the synonym registry, reached from the Catalogue Administration screens. We could not confirm the exact menu label in the current system — navigate from Catalogue Administration.
3. Add synonym rows that map the words people actually use to the catalogue's terms. Remove noisy synonyms that surface the wrong items.
4. **Done when:** the reported search finds the right item.

### F5. Review vendor catalogue proposals and imports

1. **Trigger:** a vendor maintains its catalogue through its portal page and uploads a filled workbook. An import batch appears under Vendors ▸ Catalogue Imports (Uploaded → Validated → Imported), or workbook proposals arrive as structured catalogue requests.
2. **Review the batch:** validation reports errors row by row, and the import is all-or-nothing — the vendor presses "Parse & Validate" and then "Import"; you oversee the results. Vendor items and prices stay the vendor's isolated data: versioned, with an unchangeable price history, never auto-published as your master data, and never feeding product cost or inventory valuation.
3. For each proposed mapping decide: approve the mapping to an existing item / create a governed request for a new item / accept it for a specific tender only / clarify with the vendor / reject.
4. During a live tender: a vendor-added item on a bid shows "Vendor-added item — Procurement review required" and generates a catalogue item request. Your decision (approve / map / accept-for-this-tender-only / clarify / reject) never alters the sealed vendor wording or price. Note: whether workbook proposals should enter catalogue governance at import, or only after the bid closes, is an open policy question — as shipped, they enter at import.
5. **Done when:** every proposal has a recorded decision and no vendor data has leaked into master data unreviewed.

### F6. Spend-pool stewardship and account defaults

1. **Trigger:** a new category to set up, a pool needing a new owner, or budget or PO derivation issues that trace back to pool configuration.
2. **Open:** Configuration ▸ Procurement Setup ▸ "Spend Classification".
3. **Review / maintain:** each pool's named Category Manager (you, for your categories); the top-level spend domain's **default ledger account** and hidden fallback product. A top-level domain cannot be activated without both. Descendants inherit the account, and the effective account on any transaction line resolves in this order: an explicit value on the line → the catalogue item → the top-level domain default. Pool-level evaluation-mode settings resolve from the item, then the node, then the nearest ancestor, then the top level — always bounded by the route floors.
4. **Control checks:** structural changes to the tree and to account defaults are governance acts — coordinate with the [Head of Procurement](06_head_of_procurement.md) and FP&A. Casual editing of lower-level account settings is deliberately not allowed.
5. **Done when:** every active pool in your categories has an owner, a resolvable account chain and sensible evaluation-mode settings.

## G. Decision guide

**Catalogue request triage**

| Situation | Decision |
|---|---|
| Genuinely new, reusable specification | **Validate → Create Draft Item** → FP&A mapping → publish |
| Exists under another name | **Merge Into Existing Item**, and add a synonym so it is found next time |
| One-off need, no reuse value | Let it live as one-time; do not pollute the standard catalogue |
| Poorly described / wrong category | Clarify with the requester (comment or task) before deciding; their request is not waiting on you |
| Out of policy / should not be purchasable | **Reject** with a clear reason |

**Provisional item classification**

| Signal | Decision |
|---|---|
| Recurs across requests / multiple requesters | **Add as Standard / Reclassify**, then publish |
| Single event-specific oddity | **Mark One-Time** |
| Duplicate of a published item | Merge or map; archive the duplicate |

**Vendor proposal handling:** approve the mapping (same thing, the vendor's name for it) · create a new item (genuinely new, worth standardizing) · accept for this tender only (needed for comparison, not for the catalogue) · clarify (ambiguous) · reject (non-compliant). Sealed bid wording and prices never change in any branch.

**Publish vs hold:** publish only when the item has a pool, a unit, a findable name and a derivable account. Use visibility windows for seasonal items. Archive rather than delete.

**Corporate vs event applicability:** set the context deliberately — "both" unless the item genuinely belongs to one context. Event-only items disappear from corporate searches.

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** A Marketing BU requester needs "roll-up banner stands, 2m, printed" — not in the catalogue. They add a free-text line (pool: Marketing Materials), and their request proceeds; a catalogue request lands in your Approval Queue as New. The purchase itself routes to an RFQ at SAR 150,000 for a broader print package.

**Starting state:** catalogue request New; provisional item created automatically and already usable; the requester's request unblocked in its approval flow.

**Category Manager actions:**
1. Claim the classification task in My Role Workspace.
2. **Start Review** on the request; search the catalogue — "banner stand" already exists as "display stand, roll-up" under Marketing Materials.
3. **Merge Into Existing Item**; add the synonym "banner stand" → "display stand, roll-up".
4. Confirm the provisional item created from the line is mapped and retired by the merge (no duplicate remains).
5. Check the published item's unit and account derivation, so the buyer's RFQ lines and the eventual PO inherit clean data.

**BU/event context:** corporate; no event dimension; item applies to both contexts.

**Route + why:** RFQ — the configured value band (the buyer's decision; you only made sure clean classification fed it).

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester | Free-text line + automatic catalogue request | Category Manager | Request New; purchase proceeding |
| Category Manager | **Merge Into Existing Item** + synonym | Requester (search now works) | Request closed as merged |
| Category Manager | Clean item data | Buyer | RFQ lines carry the correct pool and account |

**Exception loop:** the requester disputes the merge ("mine is double-sided"). Recovery: reopen the analysis — if it is genuinely distinct, process a new request via **Validate → Create Draft Item**; FP&A completes the mapping; the item publishes.

**Confidentiality & no-conflict rules:** nothing sensitive here; the Category Manager never touched the purchase's approvals.

**Final result:** the requester's need proceeds untouched; the catalogue gains a synonym instead of a duplicate.

**Common mistake + recovery:** creating a new item without searching first, producing duplicates that split the spend history. Recovery: merge the duplicates, keep one canonical item, add synonyms for the losing names, archive the duplicate.

### Example 2 — Event framework call-off

**Scenario facts:** Event "Nightfall 26" (fictional). The site team raises an event-context request for "waste skips — 10 yard, weekly service", covered by a framework agreement with BinPro (fictional). Coverage matching keys on the covered catalogue item. The item exists but is Draft, with no event applicability set — so Buy Something does not show it and coverage cannot pre-fill on the line.

**Starting state:** item Draft, applicability corporate-only; the requester used free text; a catalogue request sits at New; the buyer sees the case *without* an automatic coverage match on the line.

**Category Manager actions:**
1. **Start Review** → recognize that the free-text line matches the draft covered item.
2. Fix the item: set applicability to both (or event), check the pool (Site Services), the unit (skip-week), and the account derivation via the top-level default.
3. **Publish** the item; **Merge Into Existing Item** on the request.
4. Notify the buyer (comment on the case) that the covered item is now published — the buyer presses **Re-assess Route**, the coverage matches, and the route becomes a framework call-off.
5. Add synonyms ("skip hire", "waste container") so the next event's team finds it directly.

**BU/event context:** event — the item now resolves in event context; the Event dimension and the mandatory operational addendum live on the request and tender side, not on your item.

**Route + why:** framework call-off — live coverage, unlocked by correct catalogue data.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester | Free-text event line | Category Manager | Request New |
| Category Manager | Item published + merged; buyer notified | Buyer | Case re-assessed → framework call-off |
| Buyer | Call-off **Confirm** | PO Issuer | Call-off Confirmed → PO |

**Exception loop:** coverage still does not match because the coverage line uses a different unit. Recovery: do not bend the item to fit — raise it to the buyer and Legal to correct the coverage line. Unit integrity on the item wins.

**Confidentiality & no-conflict rules:** framework rates are internal; the Category Manager does not disclose contracted prices to other vendors.

**Final result:** the event team gets a same-week call-off because the master data was fixed at the source.

**Common mistake + recovery:** setting an item event-only when corporate teams also buy it, making it invisible to them. Recovery: set applicability to both; use pools, not context, to organize category ownership.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** An IT infrastructure refresh escalated to a two-package sealed tender (see the [Buyer guide](04_procurement_buyer.md) Example 3). During bidding, vendor NetCore (fictional) imports the pricing workbook and adds three vendor-defined sub-items ("rack PDU — vendor spec", "smart hands — 24×7", "spare kit"); another vendor uploads a full catalogue workbook with 40 proposed items.

**Starting state:** tender released; the sealed RFP parent lines are frozen; the vendor-added items are flagged "Vendor-added item — Procurement review required"; catalogue requests generated; an import batch sits at Validated.

**Category Manager actions:**
1. Work the Approval Queue: "smart hands — 24×7" → **Merge Into Existing Item** (it exists as "on-site IT support hours"); the mapping is recorded for comparison — the vendor's sealed wording and price stay untouched.
2. "Rack PDU — vendor spec" → genuinely new and reusable → **Validate → Create Draft Item**; FP&A completes the mapping later; meanwhile the evaluation compares using the mapped, provisional identity.
3. "Spare kit" → ambiguous scope → a clarification decision; the Tender Administrator routes the question through the tender's clarification channel (equal visibility for all bidders) — you never contact the vendor directly about a live bid.
4. Review the 40-item workbook batch. Proposals enter governance at import (as shipped — an open policy question may move this to after bid close). Triage: 12 map to existing items, 20 become accept-for-this-tender-only, 8 are rejected as out of scope.
5. After the award, reclassify the surviving provisional items: **Add as Standard / Reclassify** for the PDU; **Mark One-Time** for the spare kit.

**BU/event context:** corporate; committees, sealed envelopes and the award chain run around you — your outputs feed comparability, not scores.

**Route + why:** full tender (a deviation approved by the Head of Procurement on the buyer's side); full scoring floor — which is exactly why clean item identity matters for the commercial comparison.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Vendor (portal) | Workbook import + vendor-added bid items | Category Manager | Requests New; batch Validated |
| Category Manager | Map / new item / tender-only / reject decisions | Tender Administrator / evaluation | Comparable normalized lines |
| Category Manager | Clarification need | Tender Administrator | Published clarification (asker anonymous) |
| Category Manager | Post-award reclassification | Requesters / future sourcing | Standard items published |

**Exception loop:** an evaluator asks you to "tidy up" a vendor's line description to look like the others. Refuse: sealed content cannot be changed (the system blocks any edit to a sealed row); comparability comes from your *mapping*, never from editing the bid.

**Confidentiality & no-conflict rules:** you can see vendor identities and content while triaging. Technical evaluators must never learn prices from you before the commercial opening. Vendor A's catalogue is never shown to vendor B.

**Final result:** the committee compares like for like; the catalogue gains only what deserves to persist.

**Common mistake + recovery:** bulk-approving a vendor's 40-item workbook into the master catalogue. Recovery: vendor catalogues stay isolated by design — archive the wrongly created items, keep the vendor mapping layer, and re-triage.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| Request stuck in Financial Mapping | Waiting on FP&A's **Complete Mapping → Publish Item** | Chase FP&A via a task or comment; the **Request Budget Exception** path is also FP&A's | Budget Approver | FP&A mapping step |
| Requester cannot find a published item | Missing synonyms; wrong pool; the visibility window or context excludes them | Add synonyms; fix applicability or the window; check the company scope | Category Manager | — |
| Duplicate items splitting the spend history | A new item was created without searching | Merge; archive the duplicate; add synonyms | Category Manager | — |
| Provisional item backlog growing | Classification tasks unclaimed | Work the Approval Queue and workspace tasks; agree a review rhythm (the system does not set one) | Category Manager | — |
| Vendor import fails validation | Row-level data errors (the import is all-or-nothing) | The vendor fixes the rows and re-uploads; errors are listed row by row on the batch | Vendor (portal) | All-or-nothing import — never hand-insert rows |
| Tender release blocked by an evaluation-mode conflict | An item-level override weaker than the route's floor | Correct the item override (the floor can be raised, never lowered); the buyer or Tender Administrator re-releases | Category Manager + Buyer | Route policy floor |
| Top-level spend domain will not activate | Missing default account, fallback product or Category Manager | Complete the top-level fields with the Head of Procurement and FP&A | Category Manager + Head of Procurement | Top-level activation requirements |
| Budget mismatch traced to an item's account | The item's ledger account is wrong, so lines derive the wrong effective account | Correct the item's account; line-level corrections are governed on the finance side (reason plus audit) | Category Manager / FP&A | Governed account correction (never silent edits) |
| Asked to edit a sealed bid line's wording | A misunderstanding of normalization | Refuse; record a mapping decision instead | Category Manager | Sealed bids cannot be changed |

## J. Checklists and quick reference

**Start-of-task**
- [ ] Approval Queue and My Role Workspace tasks reviewed
- [ ] Vendor import batches checked (Vendors ▸ Catalogue Imports)
- [ ] Provisional-item classification tasks claimed

**Before Validate / Publish**
- [ ] Searched for existing items (including synonyms) — merging beats creating
- [ ] Spend pool (subcategory node), unit of measure, and a description a non-specialist can find
- [ ] Account derivable (item account or top-level default); context applicability set deliberately
- [ ] Evaluation-mode override only if justified, and within the route floors

**Handoff checklist**
- [ ] Validated requests moved to FP&A for financial mapping
- [ ] Buyer notified when a fix unlocks coverage or a route re-assessment
- [ ] Tender-time decisions recorded as mappings, never as edits to sealed content

**Confidentiality / no-conflict rules**
- [ ] Vendor A's catalogue and prices never shown to vendor B
- [ ] No price information to technical evaluators before the commercial opening
- [ ] No direct vendor contact about live bids — clarifications go through the tender channel
- [ ] FP&A's mapping step respected (no self-publishing around it)

**Status glossary (Category Manager subset):** catalogue item Draft → Published → Archived, with classes standard / provisional / one-time; catalogue request New → In Review → Financial Mapping → Approved (or Rejected via the wizard); vendor import batch Uploaded → Validated → Imported.

**Escalation contacts (by role):** classification-tree and governance changes → Head of Procurement; financial mapping and budget exceptions → Budget Approver (FP&A); live-tender vendor questions → Tender Administrator; sourcing and route questions → Procurement Buyer; suspicious data, or pressure to edit sealed content → Guardian.

**Links:** [Procurement Buyer](04_procurement_buyer.md) · [Budget Approver (FP&A)](03_budget_approver_fpa.md) · [Head of Procurement](06_head_of_procurement.md) · [Tender Administrator](07_tender_administrator.md) · [Vendor / Supplier Portal User](21_vendor_portal_user.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
