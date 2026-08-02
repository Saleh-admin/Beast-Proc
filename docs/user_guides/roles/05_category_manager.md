# BEAST PROC Role Guide — Category Manager

## A. Guide identity

| | |
|---|---|
| **Role** | Category Manager |
| **System group** | `beast_proc_core.group_role_category_manager` (implies `beast_proc_core.group_beast_user`) |
| **Audience** | Procurement staff who own spend categories: catalogue master data, item classification, vendor catalogue intake, keyword/synonym curation, spend-pool stewardship |
| **Purpose** | Explain how the Category Manager governs the catalogue and classification layer so that requesters are never blocked and master data stays clean |
| **Current-state as of** | 2026-08-02, branch `additional-changes` (not yet merged to main/staging) **[Current]** |
| **Related roles** | [Procurement Buyer](04_procurement_buyer.md) (sourcing execution), [Budget Approver / FP&A](03_budget_approver_fpa.md) (financial mapping of new items), [Head of Procurement](06_head_of_procurement.md) (classification governance), [Vendor / Supplier Portal User](21_vendor_portal_user.md) (catalogue proposals) |
| **Aliases** | "CM", "Catalogue owner", "Category owner" |

## B. What BEAST PROC is

BEAST PROC is MDLBEAST's procurement control platform built on Odoo. It carries every purchase from the first business need to final closure as **one controlled record**: a Purchase Request (PR) that is submitted, reviewed, funded, sourced, tendered, evaluated, awarded, contracted, ordered, delivered and closed — with every step audited and every authority resolved from configuration, never from personal preference.

The platform is deliberately **config-driven**. The workflow engine is the only thing that moves a request between stages; the Approval Matrix decides who approves at each approval stage; Delegation of Authority (DoA) is resolved at approval time; Segregation-of-Duties (SoD) rules block conflicting actions; tasks and SLAs route work to role pools; documents, comments and an append-only audit trail travel with the record. Menu visibility is presentation only — server-side access rights, record rules and Python constraints are the real controls.

Know the objects and you know the system. A **PR** is the requester's need. A **procurement case** is the buyer-side execution record. A **Tender** (`beast.tender.event`) is the RFQ/RFP/Tender exercise; a business **Event** (`beast.event`, e.g. a festival) is a different thing entirely and carries the Event financial dimension. Awards, contracts, POs, receipts and closeout complete the chain. Requests run in **corporate / Business Unit (BU)** context or **Event** context.

The canonical corporate PR journey is:

`draft -> submitted -> business_review -> budget_check -> approved -> sourcing -> tendering -> bidding -> evaluation -> awarded -> contracted -> po_issued -> delivered -> closed`

with loop states `returned`, `rejected`, `cancelled`; `approved` auto-advances, and direct/framework routes pass through the tender stages ungated **[Current]**.

For the Category Manager specifically, BEAST PROC is **catalogue-first without being catalogue-blocked**. Requesters shop a governed catalogue ("Buy Something"); when they can't find what they need, they describe it in free text and — where an item is warranted — a governed **catalogue request** flows to you *in parallel*: the request proceeds immediately while the item is catalogued after the fact. The same principle applies during tenders: a vendor's new line item creates a provisional item and a review task for you rather than stalling the bid. Your work is what makes classification, GL derivation and spend analysis trustworthy: every PR line carries a mandatory spend pool; the L1 spend domain you steward owns the default GL and fallback product that budget and PO identity derive from. Acting in-system keeps this master-data governance auditable — every classification decision carries who, why and when.

## C. Role definition

**Mission.** Own the catalogue and classification layer for assigned categories: publish clean, well-classified catalogue items; process new-item and vendor-proposed items quickly; curate search keywords/synonyms; steward the spend pools (and their GL defaults) that anchor routing, budgeting and analytics.

**Authority / decision rights** **[Current]**:
- Govern `beast.catalogue.item`: create/edit, **Publish**, **Archive**, and classify provisional items (**Add as Standard / Reclassify**, **Mark One-Time**). Item states: `draft`, `published`, `archived`; item classes: `standard`, `provisional` (auto-created inline when a requester can't find a match — usable immediately), `one_time` (one-off, not reused).
- Drive `beast.catalogue.request`: **Start Review**, **Validate → Create Draft Item**, **Merge Into Existing Item**, **Reject** (with the reject wizard). The financial-mapping step (**Complete Mapping → Publish Item**, **Request Budget Exception**) belongs to the [Budget Approver / FP&A](03_budget_approver_fpa.md), not to you.
- Curate `beast.catalogue.synonym` records (keyword/synonym search curation).
- Govern the vendor catalogue mapping layer: `beast.vendor.catalogue.item`, vendor item prices, and vendor import batches/rows (**Parse & Validate**, **Import (atomic)** oversight).
- Support route assessment: the **Assess Route / Re-assess Route** buttons on sourcing cases are available to Category Managers as well as Buyers (route *confirmation* remains the Buyer's act) **[Current]**.
- Spend-pool stewardship: each pool carries a `category_manager_id` owner; the L1 spend domain requires a Default GL, a hidden fallback product and a Category Manager before it can activate **[Current]**. Editing the classification tree itself is done under Configuration ▸ Procurement Setup ▸ "Spend Classification" together with the Head of Procurement/admin; casual lower-level GL editing is prohibited by design.

**Required inputs.** Requester free-text descriptions and catalogue requests; vendor workbook imports and tender-time provisional items; FP&A's financial-mapping decisions; policy on classification structure.

**Outputs / evidence.** Published items with correct pool/GL/UoM; classification audits (`CAT-CLASSIFY`); merged or rejected requests with reasons; curated synonyms; reviewed vendor catalogue mappings.

**Visibility.** Staff-wide PR visibility (staff record rule); catalogue and vendor-catalogue models; sourcing menu; Events. You are not in the evaluation blackout scope, but you have no scoring role — treat bid content you encounter as confidential.

**Restricted information.** Vendor catalogue prices are the vendor's data — isolated, never auto-published as master data and never copied into product cost/inventory valuation **[Current]**. Do not disclose one vendor's catalogue or prices to another.

**Never-do actions.**
- Never silently change a requester's spend pool on a line — procurement may return a line or propose a reasoned, audited reclassification, never a silent change **[Current]**.
- Never publish a vendor-proposed item as master data without review — vendor uploads stage into governed requests/mappings first.
- Never edit sealed vendor wording or prices on tender lines — normalization is a separate mapping decision.
- Never bypass FP&A's financial-mapping step by hand-setting GL data to force a publish.

**SoD boundaries.** No dedicated SOD-nn seed rule targets the Category Manager; the structural boundary is the split between your classification authority and FP&A's financial-mapping authority in the catalogue-request flow, plus the general rules (you cannot approve your own PR, etc.).

**Handoffs.** Upstream: requesters (new-item requests via free text / "Apply for New Item"), vendors (workbook imports, tender-time provisional items), buyers (mapping questions). Downstream: FP&A (financial mapping of validated items), buyers (clean catalogue data feeding coverage resolution and sourcing), requesters (published items appearing in Buy Something).

**Delegation / backup.** No CM-specific delegation record exists; membership is managed via effective-dated `beast.role.assignment` records (delegated assignments require a reason) **[Current]**.

## D. My work and navigation

How work reaches you **[Current]**:
1. **Tasks** — "My Role Workspace" (ZMYW01): provisional-item classification tasks ("Classify provisional item: …") and category-routed tasks land here; **Claim** / **Complete**.
2. **Queues** — menu **Catalogue**: "Catalogue Workbench (ZCAT01)" (browse), "New Item Requests", "Catalogue Administration (ZCAT02)" and "Approval Queue (ZCAT03)" (the latter two gated to Category Manager/admin).
3. **Vendor intake** — menu **Vendors ▸ "Vendor Catalogues"** and **"Catalogue Imports"** (gated to category_manager/buyer/(vendor performance owner)/admin).
4. **Command Center** — tiles **"Procurement Cases"** and **"Suppliers & Contracts"** are visible to Category Managers; "My Work" KPIs show open tasks.

Other CM-visible menus **[Current]**: "Sourcing" (Workbench, Framework Coverage; Call-offs list), "Events", "Award ▸ Award Center" (visibility), "Tendering" (monitor visibility), "Documents", "Reporting ▸ Reporting Center (ZREP01)", "Configuration ▸ Procurement Setup" ("Spend Classification", "Procurement Playbooks", "Evaluation Templates", "Committees").

**Finding a record.** Items and requests via ZCAT01/ZCAT03; a provisional item's origin PR line is recorded on the item (`provisional_origin`); vendor import batches under Vendors ▸ Catalogue Imports.

Menu visibility is not authorization — ACLs and record rules govern what you can actually change.

## E. Role stage map

The Category Manager works mostly *alongside* the PR spine rather than owning a stage. Rows below show where the spine touches you.

| Stage | Why it reaches me | Required action | Required checks | Evidence/output | Next owner | Return/reject path | SLA/escalation |
|---|---|---|---|---|---|---|---|
| `draft`/`submitted` (intake) | Requester free-text line spawns a provisional item and/or a catalogue request; the PR proceeds regardless | Review request: **Start Review** → validate/merge/reject; classify provisional items | Duplicate check (merge!), correct pool, UoM, description quality | Draft item / merge / rejection with reason; `CAT-CLASSIFY` audit | FP&A (financial mapping) | **Reject** with reason via wizard; requester's PR is NOT blocked | Task SLA as configured **[Configuration-dependent]** |
| `sourcing` | Route assessment support; classification questions on cases | Optionally **Assess Route / Re-assess Route**; answer classification queries | Pool correctness; coverage keyed off clean item data | Re-assessed case | Buyer confirms route | — | — |
| `bidding` | Vendor adds a new line item in a bid / uploads a workbook → provisional item + catalogue request | Review vendor-added items: approve / map to existing / accept-for-this-tender-only / clarify / reject | Sealed vendor wording and price never change; mapping is separate | Mapping/decision recorded | Tender Administrator / evaluation | Clarification back to vendor via tender channels | Bid-close gate may wait on catalogue responses **[Configuration-dependent]** |
| Any time (off-spine) | Catalogue lifecycle upkeep | **Publish** / **Archive** items; curate synonyms; review vendor imports | Availability windows, context applicability (corporate/event/both), company scope | Published/archived items; synonym rows; imported batches | Requesters (Buy Something) | — | — |

**Not applicable to this role:** `business_review`, `budget_check`, `awarded`, `contracted`, `po_issued`, `delivered`, `closed` — the Category Manager takes no controlled action at these stages (observation only via staff visibility).

## F. Step-by-step operating guide

### F1. Process a catalogue request (catalogue-first intake)

1. **Trigger:** a requester used free text or "Apply for New Item" ("Can't find it? Apply for a new item — it's usable immediately"), or a vendor workbook import proposed items. A `beast.catalogue.request` appears in "New Item Requests" / "Approval Queue (ZCAT03)". The requester's PR proceeds in parallel — **the request is never blocked waiting for cataloguing** **[Current]**.
2. **Open:** Catalogue ▸ Approval Queue (ZCAT03) → the request (state `new`).
3. Press **Start Review** (state `in_review`).
4. **Review:** is this genuinely new? Search existing items (use synonyms/keywords); check the proposed spend pool, description, UoM, context applicability (corporate/event/both), company scope.
5. **Decide:**
   - Genuinely new → **Validate → Create Draft Item**: a draft item is created and the request moves to `financial_mapping`.
   - Duplicate/variant → **Merge Into Existing Item**: map the request to the existing item; no new master data.
   - Not appropriate → **Reject** (reject wizard; reason mandatory).
6. **Handoff:** in `financial_mapping`, FP&A completes GL/dimension mapping and presses **Complete Mapping → Publish Item** (or **Request Budget Exception**) — that step is the Budget Approver's, not yours **[Current]**.
7. **System result:** state `approved` with a published item; audit trail on the request and item.
8. **Done when:** the request is `approved` (published item) or merged/rejected with a recorded reason.

> **Control note:** the flow's whole point is that governance happens *after the fact* without stalling the business. Never "help" a requester by telling them to wait for the item — the free-text line is first-class.

### F2. Classify provisional and one-time items

1. **Trigger:** a provisional item was auto-created inline (from a PR line or a vendor bid line); a task "Classify provisional item: …" lands in your workspace. The item is already usable **[Current]**.
2. **Open:** the item (Catalogue Administration ZCAT02 or from the task). Check `provisional_origin` for where it came from.
3. **Decide:**
   - Reusable specification → **Add as Standard / Reclassify** (item class becomes `standard`; fix pool/UoM/description as needed — audited `CAT-CLASSIFY`).
   - Genuine one-off → **Mark One-Time** (class `one_time`; it will not be reused).
   - Duplicate of an existing item → merge via the catalogue-request path / mapping rather than leaving two live items.
4. **Publish** when the item should appear in Buy Something; leave `draft` while data is incomplete; **Archive** retired items.
5. **Done when:** no provisional items older than your team's agreed review horizon remain unclassified (no system SLA is seeded for this **[Not evidenced]** — agree one operationally).

### F3. Publish and maintain catalogue items

1. **Open:** Catalogue Administration (ZCAT02) → item.
2. **Review before Publish:** name/description a requester will find; primary spend classification (subcategory node); UoM; GL account (feeds the derived financial mapping proposal — "the requester never sees raw FD jargon"); context applicability; visibility window (`visible_from`/`visible_to`); company scope; evaluation-mode override only when justified — it wins by specificity but **only within the route policy floor** (an RFP/Tender keeps full scoring regardless) **[Current]**.
3. Press **Publish** (state `published`). Press **Archive** to retire (state `archived`).
4. **System result:** published items appear in the Buy Something kanban and the "Browse Catalogue" wizard; item data pre-fills pool, classification path, UoM, product, inherited GL and MSA coverage hints on PR lines **[Current]**.
5. **Done when:** the item is findable by a requester who doesn't know your taxonomy — test the search.

### F4. Curate keywords and synonyms

1. **Trigger:** requesters report "couldn't find it"; free-text lines describe items that exist under other names.
2. **Open:** the synonym registry (`beast.catalogue.synonym` — reachable via Catalogue administration screens) **[Current]** (exact menu label for the synonym list is not separately evidenced — navigate from Catalogue Administration) **[Not evidenced]**.
3. Add synonym rows mapping the words people actually use to the catalogue terms; remove noisy synonyms that surface wrong items.
4. **Done when:** the reported search finds the right item.

### F5. Review vendor catalogue proposals and imports

1. **Trigger:** a vendor maintains its catalogue via the portal (`/vendor/beast/catalogue`) and uploads a filled workbook; an import batch appears under Vendors ▸ Catalogue Imports (states `uploaded → validated → imported`), or workbook proposals arrive as structured catalogue requests **[Current]**.
2. **Review the batch:** validation is row-addressed and all-or-nothing ("Parse & Validate" then "Import (atomic)" — the vendor-side buttons; you oversee results). Vendor items/prices remain the vendor's isolated data: versioned, immutable price history, never auto-published as your master data, never feeding product cost/AVCO **[Current]**.
3. For each proposed mapping decide: approve mapping to an existing item / create a governed request for a new item / accept for a specific tender only / clarify with the vendor / reject.
4. During a live tender: a vendor-added item on a bid shows "Vendor-added item — Procurement review required" and generates a Catalogue Item Request; your decision (approve / map / accept-for-this-tender-only / clarify / reject) never alters the sealed vendor wording or price **[Current]**. Note: whether workbook proposals should enter catalogue governance at import or only after bid close is an **open policy ruling** — as shipped they enter at import **[Current, ruling pending]**.
5. **Done when:** every proposal has a recorded decision and no vendor data leaked into master data unreviewed.

### F6. Spend-pool stewardship and GL defaults

1. **Trigger:** new category to set up, a pool needs a new owner, or budget/PO derivation issues trace back to pool configuration.
2. **Open:** Configuration ▸ Procurement Setup ▸ "Spend Classification" (visible to buyer/category_manager/head_procurement/admin) **[Current]**.
3. **Review / maintain:** each pool's `category_manager_id` (you, for your categories); the L1 spend domain's **Default GL** and hidden fallback product — an L1 cannot activate without both, descendants inherit the GL, and the effective GL on any transaction line resolves explicit value → catalogue item → L1 domain default **[Current]**. Pool-level evaluation-mode settings resolve item → node → nearest ancestor → L1, bounded by route floors.
4. **Control checks:** structural changes to the tree and GL defaults are governance acts — coordinate with the [Head of Procurement](06_head_of_procurement.md) and FP&A; casual lower-level GL editing is prohibited by design **[Current]**.
5. **Done when:** every active pool in your categories has an owner, a resolvable GL chain and sensible evaluation-mode settings.

## G. Decision guide

**Catalogue request triage**

| Situation | Decision |
|---|---|
| Genuinely new, reusable specification | **Validate → Create Draft Item** → FP&A mapping → publish |
| Exists under another name | **Merge Into Existing Item** + add a synonym so it's found next time |
| One-off need, no reuse value | Let it live as `one_time`; don't pollute the standard catalogue |
| Poorly described / wrong category | Clarify with the requester (comment/task) before deciding; the PR is not waiting on you |
| Out of policy / should not be purchasable | **Reject** with a clear reason |

**Provisional item classification**

| Signal | Decision |
|---|---|
| Recurs across PRs / multiple requesters | **Add as Standard / Reclassify** + publish |
| Single event-specific oddity | **Mark One-Time** |
| Duplicate of a published item | Merge/map; archive the duplicate |

**Vendor proposal handling:** approve mapping (same thing, vendor's name for it) · create new item (genuinely new, worth standardizing) · accept-for-this-tender-only (needed for comparison, not for the catalogue) · clarify (ambiguous) · reject (non-compliant). Sealed bid wording/price never changes in any branch.

**Publish vs hold:** publish only with pool + UoM + findable name + GL derivable; use visibility windows for seasonal items; archive rather than delete.

**Corporate vs event applicability:** set `context_applicability` deliberately — `both` unless the item genuinely belongs to one context; event-only items disappear from corporate searches **[Current]**.

## H. Worked examples

All examples are fictional.

### Example 1 — Simple BU purchase (RFQ)

**Scenario facts:** A Marketing BU requester needs "roll-up banner stands, 2m, printed" — not in the catalogue. They add a free-text line (pool: Marketing Materials), and the PR proceeds; a catalogue request `new` lands in ZCAT03. The PR itself routes to an RFQ at SAR 150,000 for a broader print package.

**Starting state:** catalogue request `new`; provisional item auto-created and usable; PR unblocked in its approval flow.

**Category Manager actions:**
1. Claim the classification task in My Role Workspace.
2. **Start Review** on the request; search the catalogue — "banner stand" exists as "display stand, roll-up" under Marketing Materials.
3. **Merge Into Existing Item**; add synonym "banner stand" → "display stand, roll-up".
4. Confirm the provisional item created from the line is mapped/retired via the merge (no duplicate remains).
5. Verify the published item's UoM and GL derivation are correct so the buyer's RFQ lines and the eventual PO inherit clean data.

**BU/event context:** corporate; no event dimension; item applicability `both`.

**Route + why:** RFQ — configured value band (buyer's decision; you only ensured clean classification feeding it).

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester | Free-text line + auto catalogue request | Category Manager | Request `new`; PR proceeding |
| Category Manager | **Merge Into Existing Item** + synonym | Requester (search now works) | Request closed as merged |
| Category Manager | Clean item data | Buyer | RFQ lines carry correct pool/GL |

**Exception loop:** the requester disputes the merge ("mine is double-sided"). Recovery: reopen the analysis — if genuinely distinct, process a new request via **Validate → Create Draft Item**; FP&A completes mapping; item published.

**Confidentiality & SoD:** none sensitive here; the CM never touched the PR's approvals.

**Final result:** requester's need proceeds untouched; catalogue gains a synonym instead of a duplicate.

**Common mistake + recovery:** creating a new item without searching first, producing duplicates that split spend history. Recovery: merge the duplicates, keep one canonical item, add synonyms for the losing names, archive the duplicate.

### Example 2 — Event framework call-off

**Scenario facts:** Event "Nightfall 26" (fictional). The site team raises an event-context PR for "waste skips — 10 yard, weekly service", covered by an MSA with BinPro (fictional). Coverage resolution keys on the covered catalogue item; the item exists but is `draft` with no event applicability set, so Buy Something doesn't show it and coverage cannot pre-fill on the line.

**Starting state:** item `draft`, `context_applicability` = corporate; requester used free text; catalogue request in `new`; buyer sees the case *without* automatic coverage match on the line.

**Category Manager actions:**
1. **Start Review** → recognize the free-text line matches the draft covered item.
2. Fix the item: set applicability to `both` (or `event`), verify pool (Site Services), UoM (skip-week), GL derivation via the L1 default.
3. **Publish** the item; **Merge Into Existing Item** on the request.
4. Notify the buyer (comment on the case) that the covered item is now published — the buyer re-assesses (**Re-assess Route**), coverage matches, route becomes `framework_calloff`.
5. Add synonyms ("skip hire", "waste container") so next event's team finds it directly.

**BU/event context:** event — the item now resolves in event context; the Event dimension and the mandatory operational addendum live on the PR/tender side, not on your item.

**Route + why:** `framework_calloff` — live MSA coverage, unlocked by correct catalogue data.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Requester | Free-text event line | Category Manager | Request `new` |
| Category Manager | Item published + merged; buyer notified | Buyer | Case re-assessed → `framework_calloff` |
| Buyer | Call-off **Confirm** | PO Issuer | Call-off `confirmed` → PO |

**Exception loop:** coverage still doesn't match because the coverage line specifies a different UoM. Recovery: don't bend the item to fit — raise it to the buyer/Legal to correct the coverage line; UoM integrity on the item wins.

**Confidentiality & SoD:** MSA rates are internal; the CM does not disclose contracted prices to other vendors.

**Final result:** the event team gets a same-week call-off because master data was fixed at the source.

**Common mistake + recovery:** setting an item event-only when corporate teams also buy it, making it invisible to them. Recovery: applicability `both`; use pools, not context, to organize category ownership.

### Example 3 — Complex: RFQ escalated to formal tender/RFP

**Scenario facts:** IT infrastructure refresh escalated to a two-package sealed tender (see the [Buyer guide](04_procurement_buyer.md) Example 3). During bidding, vendor NetCore (fictional) imports the pricing workbook and adds three vendor-defined sub-items ("rack PDU — vendor spec", "smart hands — 24×7", "spare kit"); another vendor uploads a full catalogue workbook with 40 proposed items.

**Starting state:** tender released; sealed RFP parent lines frozen; vendor-added items flagged "Vendor-added item — Procurement review required"; catalogue requests generated; an import batch sits `validated`.

**Category Manager actions:**
1. Work the Approval Queue: for "smart hands — 24×7" → **Merge Into Existing Item** (exists as "on-site IT support hours"); mapping recorded for comparison — the vendor's sealed wording and price stay untouched.
2. "Rack PDU — vendor spec" → genuinely new and reusable → **Validate → Create Draft Item**; FP&A completes mapping later; meanwhile evaluation compares via the mapped/provisional identity.
3. "Spare kit" → ambiguous scope → clarification decision; the Tender Administrator routes the question through the tender's clarification channel (equal visibility rules) — you never contact the vendor directly about a live bid.
4. Review the 40-item workbook batch: proposals enter governance at import (as shipped — an open ruling may move this after close **[Current, ruling pending]**); triage: 12 map to existing items, 20 become accept-for-this-tender-only, 8 rejected as out of scope.
5. After award, reclassify the surviving provisional items: **Add as Standard / Reclassify** for the PDU; **Mark One-Time** for the spare kit.

**BU/event context:** corporate; committees, sealed envelopes and the award chain run around you — your outputs feed comparability, not scores.

**Route + why:** `tender` (deviation-approved by HoP on the buyer's side); full evaluation floor — which is exactly why clean item identity matters for the commercial comparison.

**Handoffs:**

| From | Action / evidence | To | Resulting state |
|---|---|---|---|
| Vendor (portal) | Workbook import + vendor-added bid items | Category Manager | Requests `new`; batch `validated` |
| Category Manager | Map / new item / tender-only / reject decisions | Tender Administrator / evaluation | Comparable normalized lines |
| Category Manager | Clarification need | Tender Administrator | Published clarification (asker anonymous) |
| Category Manager | Post-award reclassification | Requesters / future sourcing | Standard items published |

**Exception loop:** an evaluator asks you to "tidy up" a vendor's line description to look like the others. Refuse: sealed content is immutable (any write to a sealed row is blocked); comparability comes from your *mapping*, never from editing the bid.

**Confidentiality & SoD:** you can see vendor identities and content while triaging; technical evaluators must never learn prices from you before the commercial opening; vendor A's catalogue is never shown to vendor B.

**Final result:** the committee compares like-for-like; the catalogue gains only what deserves to persist.

**Common mistake + recovery:** bulk-approving a vendor's 40-item workbook into the master catalogue. Recovery: vendor catalogues stay isolated by design; unwind by archiving wrongly created items, keep the vendor mapping layer, and re-triage.

## I. Common problems and recovery

| Symptom | Likely cause | Safe recovery | Owner | Never bypass |
|---|---|---|---|---|
| Request stuck in `financial_mapping` | Waiting on FP&A's **Complete Mapping → Publish Item** | Chase FP&A via task/comment; **Request Budget Exception** path is also FP&A's | Budget Approver | FP&A mapping step |
| Requester can't find a published item | Missing synonyms; wrong pool; visibility window/context excludes them | Add synonyms; fix applicability/window; verify company scope | Category Manager | — |
| Duplicate items splitting spend history | New item created without search | Merge; archive duplicate; add synonyms | Category Manager | — |
| Provisional item backlog growing | Classification tasks unclaimed | Work ZCAT03 + workspace tasks; agree a review cadence (no seeded SLA **[Not evidenced]**) | Category Manager | — |
| Vendor import fails validation | Row-level data errors (all-or-nothing import) | Vendor fixes rows and re-uploads; errors are row-addressed on the batch | Vendor (portal) | Atomic import — never hand-insert rows |
| Tender release blocked by evaluation-mode conflict (APR-001) | Item-level `evaluation_mode` weaker than the route floor | Correct the item override (floor can be raised, never lowered); buyer/Tender Admin re-release | Category Manager + Buyer | Route policy floor |
| L1 spend domain won't activate | Missing Default GL / fallback product / Category Manager | Complete the L1 fields with HoP/FP&A | Category Manager + HoP | L1 activation requirements |
| Budget mismatch traced to item GL | Item `gl_account_id` wrong → wrong effective GL on lines | Correct the item GL; line-level corrections are governed (reason + audit) on the finance side | Category Manager / FP&A | Governed GL correction (never silent edits) |
| Asked to edit a sealed bid line's wording | Misunderstanding of normalization | Refuse; record a mapping decision instead | Category Manager | Sealed-bid immutability |

## J. Checklists and quick reference

**Start-of-task**
- [ ] ZCAT03 Approval Queue and My Role Workspace tasks reviewed
- [ ] Vendor import batches checked (Vendors ▸ Catalogue Imports)
- [ ] Provisional-item classification tasks claimed

**Before Validate / Publish**
- [ ] Searched for existing items (including synonyms) — merge beats create
- [ ] Spend pool (subcategory node), UoM, description findable by a non-specialist
- [ ] GL derivable (item GL or L1 default); context applicability deliberate
- [ ] Evaluation-mode override only if justified and within route floors

**Handoff checklist**
- [ ] Validated requests moved to FP&A for financial mapping
- [ ] Buyer notified when a fix unlocks coverage/route re-assessment
- [ ] Tender-time decisions recorded as mappings, never as edits to sealed content

**Confidentiality / SoD**
- [ ] Vendor A's catalogue/prices never shown to vendor B
- [ ] No price information to technical evaluators before commercial opening
- [ ] No direct vendor contact about live bids — clarifications go through the tender channel
- [ ] FP&A's mapping step respected (no self-publishing around it)

**Status glossary (CM subset):** catalogue item `draft → published → archived`, class `standard / provisional / one_time`; catalogue request `new → in_review → financial_mapping → approved` (+ rejected via wizard); vendor import batch `uploaded → validated → imported`.

**Escalation contacts (by role):** classification-tree / governance changes → Head of Procurement; financial mapping / budget exceptions → Budget Approver (FP&A); live-tender vendor questions → Tender Administrator; sourcing/route questions → Procurement Buyer; suspicious data or pressure to edit sealed content → Guardian.

**Links:** [Procurement Buyer](04_procurement_buyer.md) · [Budget Approver (FP&A)](03_budget_approver_fpa.md) · [Head of Procurement](06_head_of_procurement.md) · [Tender Administrator](07_tender_administrator.md) · [Vendor / Supplier Portal User](21_vendor_portal_user.md)

---
**Guide pack:** [Index](README.md) · [Role & Stage Matrix](00_ROLE_AND_STAGE_MATRIX.md) · [Cross-Role Scenarios](90_CROSS_ROLE_SCENARIOS.md) · [Glossary & Status Reference](91_GLOSSARY_AND_STATUS_REFERENCE.md) · [Coverage & Evidence Report](99_COVERAGE_AND_EVIDENCE_REPORT.md)
*BEAST PROC — internal use. Current-state as of 2026-08-02. Examples are fictional.*
