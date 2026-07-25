# BEAST PROC — Total Agreed Changes

**Date:** 25 July 2026  
**Status:** Consolidated business requirement and development handoff  
**Priority rule:** Procurement Policy and financial control override convenience. Within those boundaries, the requester and vendor experiences must remain simple.

## 1. Purpose

This document consolidates the changes agreed after reviewing the current config-to-award implementation. It supersedes any conflicting interpretation in which:

- a PR is catalogue-item-first at the data-model level;
- one spend pool is selected for the whole PR;
- one PR line can be funded from multiple budgets;
- GL alone is sufficient to identify the exact budget;
- a vendor can directly publish catalogue master data;
- event operational estimates use whichever pricelist is currently latest; or
- line-level routes are implemented as unrelated requester-facing PRs.

### Explicit supersession confirmation

This document governs and explicitly supersedes the earlier implemented decisions on:

1. split-funding one PR line across multiple budget lines;
2. spend-pool matrix cells making an event addendum optional;
3. a protected permanent `doa_approval` workflow stage; and
4. proportional award-to-PO allocation across requester estimates.

Existing code, tests, demo data and documentation built to those earlier decisions must be migrated to the rules in this document. This supersession does not remove the underlying policy controls: exact budget authority, event addendum evidence, approval authority/segregation and award-to-PO reconciliation remain mandatory in their revised forms.

The target model is:

> One requester-facing PR for one business need, with one shared justification and multiple independently controlled requirement lines. Every line has a mandatory spend pool, an optional catalogue item, its own effective financial signature, one exact budget and one sourcing route.

## 2. Priority-ordered requirements

This section is the authoritative implementation order. If another section appears to imply a different sequence, this priority order controls.

### P0 — policy, financial integrity and immutable transaction basis

These requirements block release. They protect public-policy compliance, budget accuracy, segregation of duties and the integrity of the award/PO basis.

#### P0.1 Effective financial classification

1. Every PR line must have a spend pool.
2. The L1 spend domain must resolve a valid GL before it is requester-selectable.
3. Required dimensions resolve from the MoF tree, modified only by governed GL exceptions and analytic-default rules.
4. Every required value must be present and within its governed domain.
5. GL and required financial dimensions freeze at financial clearance and flow to sourcing, PO and accounting.

#### P0.2 Exact budget resolution

1. The PR line's resolved company + GL + effective budget-key dimensions + period identifies its budget line.
2. The requester does not search for, score or choose a destination budget.
3. One PR line uses that one budget line and one active reservation.
4. If the exact budget line does not exist, offer two controlled remedies:
   - correct the PR line's dimensions so they legitimately resolve to an existing same-GL budget line; or
   - preserve the dimensions, generate the missing destination line and fund it through a same-GL transfer.
5. Production budgets cannot rely on GL or required-dimension wildcards.
6. Multi-currency reservation must use a frozen dated FX conversion.

#### P0.3 Same-GL budget transfer

1. A shortfall launches a governed transfer from the affected PR line.
2. The affected PR line's budget is the fixed transfer destination.
3. Source and destination must use the same GL.
4. The transfer moves budget between dimension signatures.
5. Only potential transfer-source matches are ranked or suggested to the authorized user.
6. Source suggestions show available balance, dimension differences and authority; they do not change the destination budget.
7. Transfer, recheck and reservation must be atomic, row-locked and fully audited.
8. Different-GL movement requires a separate Finance process and is not permitted through this flow.

#### P0.4 Approval authority and delegation

1. DoA is resolved when an approval is created; it is not a permanent workflow stage.
2. The active authority matrix determines the principal approver.
3. A valid standing DoA delegate may receive the approval.
4. Delegation must show its principal, basis and effective period.
5. Requester/approver segregation remains mandatory.
6. Approve and reject actions require the same server-side authority controls.

#### P0.5 Tender and evaluation integrity

1. Evaluation mode resolves per line at item → leaf pool → ancestor → L1, subject to route policy floors.
2. RFQ, RFP and Tender floors must be enforced at the execution boundary.
3. Technical and Commercial envelopes remain separated and follow the mandated opening sequence.
4. Tender/addendum/evaluation/pricelist schemas freeze at release.
5. Vendor submissions and price bases freeze at close and are integrity-checked at opening/ranking.
6. All portal submissions must be atomic.
7. No award or PO may consume an unopened, mutable or unreconciled commercial basis.

#### P0.6 Award-to-PO integrity

1. Competitive PO content comes from the frozen awarded package, never proportionally scaled requester estimates.
2. The buyer may choose detailed awarded items or consolidated spend-domain lines.
3. Both presentations must reconcile to the identical award amount and financial signatures.
4. Consolidation cannot cross GL or required-dimension signatures.
5. Vendor item/product creation is not required to create the PO.
6. The detailed awarded schedule and lineage remain immutable and accessible.

#### P0.7 Accounting reconciliation and access

1. Keep transfer, PR reservation, PO commitment and posted actual distinct.
2. Prevent reservation/commitment/actual double counting.
3. Preserve PR line → budget → package → award → PO → bill lineage.
4. Enforce company isolation for budgets, event rates, estimates and vendor submissions.
5. Governed corrections require authority, reason and immutable audit.

### P1 — real requester-to-execution flow

These requirements are essential for operational adoption and must be delivered before broad rollout.

#### P1.1 Requester Command Center is the only front door

1. A requester should normally see only the Requester Command Center, not Procurement configuration, sourcing, tender, budget or back-office menus.
2. Everything the requester needs must be available inside the Command Center:
   - start a request;
   - browse/search the catalogue;
   - add catalogue items to the cart;
   - add a free-text requirement;
   - complete required line details;
   - see line-level budget status;
   - start and track a budget transfer;
   - submit or respond to returned actions;
   - see approvals and current owner;
   - see every execution package created from the PR;
   - upload requested evidence;
   - receive and answer clarifications;
   - acknowledge completion where required.
3. Actions open as focused pages, drawers or guided steps from the Command Center and return the user to the same context.
4. Technical model names and Odoo administration concepts must not appear in requester navigation.
5. Least-privilege access must prevent direct URL/RPC access to hidden back-office records, not merely hide their menus.

#### P1.2 One simple PR

1. One PR header holds the title, shared business justification, requester and event context.
2. Business justification is not repeated per line.
3. The requester may combine catalogue and free-text requirements in one cart.
4. Every line performs its own classification, financial check and routing.

#### P1.3 Catalogue-first with a free-text fallback

1. Start with searchable, filterable, multi-select catalogue browsing.
2. Show MSA coverage and key purchasing information.
3. Keep **Can’t find what you need? Add a requirement** permanently visible.
4. Free-text entry requires a spend pool, description, quantity and UoM.
5. A free-text line may open catalogue governance without blocking the PR.

#### P1.4 Line-level route splitting

1. Route every line independently.
2. Group only compatible lines into execution packages.
3. Preserve one requester-facing PR even where MSA, RFQ and Tender packages coexist.
4. Show package-level progress and source-line lineage in the requester command centre.

#### P1.5 MSA call-off

1. Derive coverage from an active framework item line, contracted supplier, UoM/price, validity and ceiling.
2. Valid coverage skips competition only.
3. Business approval, budget, DoA, vendor eligibility, PO authority and audit remain mandatory.
4. Call-off PO values use contracted prices, never requester estimates.

### P1.6 design gate — real UI review before P2

After the P1 transaction flow works, stop feature expansion and perform a dedicated design pass using the real running UI and realistic full-cycle data.

The design gate must review:

1. every Requester Command Center state;
2. first-time-user comprehension without training;
3. catalogue search, filtering, multi-select and cart behavior;
4. free-text fallback and spend-pool selection;
5. mixed-line budget results and transfer recovery;
6. one-PR/multiple-package status comprehension;
7. mobile and common laptop widths;
8. empty, loading, error, returned and completed states;
9. accessibility, keyboard navigation and readable language;
10. direct-user testing with people unfamiliar with procurement workflows.

Do not treat this as a final visual-polish exercise. Findings may change navigation, page composition, terminology and interaction structure before P2/P3 capabilities are added.

### P2 — mandatory event addendum and operational estimation

These requirements are mandatory for event procurement and follow the P0 financial/transaction foundation.

#### P2.1 Minimal addendum applicability

1. Every PR with an event requires an operational addendum.
2. Use the governed default event addendum when no specialized content is configured.
3. Spend pools may resolve specialized sections/resources, but redesigning the applicability matrix is not a priority workstream.
4. Catalogue and free-text requirements populate under their relevant spend-pool sections.

#### P2.2 Responsibility-aware estimation

1. Distinguish MDLBEAST-provided, supplier-provided, included, excluded, not applicable and unresolved.
2. Only MDLBEAST-responsible resources enter MDLBEAST operational cost.
3. Unresolved responsibility blocks completion.
4. Prevent supplier-commercial and MDLBEAST-operational double counting.
5. Use the event pricelist version frozen at release.

### P3 — vendor catalogue and response capability

These capabilities improve sourcing quality and future cost intelligence. The bid-close gate becomes release-critical whenever a tender enables it.

#### P3.1 Complete vendor catalogue

1. Vendors may maintain items unrelated to the current request.
2. Vendor catalogue data remains isolated and vendor-specific.
3. Vendor content does not directly publish internal catalogue master data or financial classification.
4. Vendor items may later be mapped through category governance.

#### P3.2 Structured Excel import

1. Provide a versioned workbook with protected headers, reference lists and Excel data validation.
2. Stage and validate all rows before import.
3. Show create/update/error preview.
4. Import atomically and issue an immutable receipt.
5. Reject unsafe files, cross-vendor updates and duplicate-key ambiguity.

#### P3.3 Vendor price history and future AVCO readiness

1. Store versioned vendor/UoM/currency/effective-date prices under vendor catalogue items.
2. Freeze price versions once submitted or used.
3. Never copy vendor price automatically into global product cost or inventory valuation.
4. Treat future AVCO enablement as a separate Accounting-governed workstream.

#### P3.4 Bid response toggle

1. Provide **Require vendor catalogue response before bid close**.
2. When enabled, catalogue response becomes a bid-finalization and tender-close gate.
3. A waiver requires authority, reason and audit.
4. The toggle does not require vendor items to become internal items or products.

### P4 — usability, reporting and optimization

These enhancements follow the controlled end-to-end flow:

1. buyer PO-presentation preview;
2. Procurement and Finance role-specific command centres;
3. operational dashboards and catalogue analytics;
4. performance optimization for bulk catalogue upload and large tenders;
5. additional visual refinement identified after the mandatory P1 design gate;
6. demo data, production-shaped migration and complete end-to-end evidence.

### Release gates

The release cannot proceed until:

- every P0 control is implemented and negatively tested;
- the P1 flow works end to end through the Requester Command Center;
- the P1 design gate has been completed with real users and its blocking findings resolved;
- P2 works for every event scenario included in go-live;
- any enabled P3 bid-close control is fully enforced;
- production-shaped upgrade and financial reconciliation succeed;
- security tests prove cross-vendor and cross-company isolation;
- baseline failures have formal disposition.

## 3. Non-negotiable business rules

1. Business justification is held once on the PR header.
2. Spend pool is mandatory on every PR line.
3. Catalogue item is optional on every PR line.
4. A requester can mix existing catalogue items and free-text requirements in one cart.
5. Budget is checked and reserved independently for every PR line.
6. One PR line resolves to one budget and one active reservation.
7. Financial matching follows the effective MoF/GL dimension rules, not GL alone.
8. A budget shortfall is resolved through a governed, fully logged budgetary transfer.
9. Sourcing route, evaluation mode and downstream execution resolve per line.
10. Compatible lines may be grouped into execution packages; incompatible lines split behind the scenes.
11. Every event-related request requires an operational addendum; spend pools determine its content/configuration, not whether it applies.
12. Vendors may maintain and upload their complete vendor catalogue, including items unrelated to a current request.
13. Vendor catalogue content remains vendor-owned proposal data until separately governed or mapped into the internal catalogue.
14. Framework/MSA coverage is derived from an active agreement, never a requester checkbox.
15. Published tender, addendum, evaluation, budget and price bases must be frozen and auditable.
16. DoA remains an approval-authority resolution control, not a permanent workflow stage.

## 4. Requester-facing flow

The Requester Command Center is the requester's only normal application surface. The flows below are embedded capabilities of that Command Center, not separate Odoo modules or menu destinations.

### 4.1 Entry

The primary action is **Buy something** or **Create request**.

The requester first sees the catalogue because known items provide the fastest route:

- search;
- spend-pool filters;
- recently ordered items;
- MSA-covered items;
- quantity and required-date entry;
- multi-select;
- add to cart.

A persistent action must remain visible:

> **Can’t find what you need? Add a requirement**

This does not start a separate process. It adds a free-text requirement to the same cart.

### 4.2 PR header

The requester enters once:

- request title;
- business justification;
- requester/business owner;
- department;
- event-related answer;
- event, when applicable;
- default required date;
- general attachments;
- general notes.

The business justification must not be repeated per line.

### 4.3 Event question

For ordinary BU intake:

> **Is this procurement related to an event?**

- If **Yes**, Event becomes mandatory.
- If **No**, Event remains empty.
- A PR initiated inside an event inherits the event and cannot remove it.
- Event-specific sourcing, addendum and estimation controls must not run for a corporate PR.

### 4.4 Cart and requirement lines

Each line contains:

- mandatory spend pool;
- optional catalogue item;
- requirement name;
- description/specification;
- quantity;
- UoM;
- estimated amount;
- required date;
- service/delivery location where applicable;
- attachments where line-specific;
- resolved GL;
- resolved financial dimensions;
- exact budget status;
- resolved route;
- resolved evaluation mode;
- MSA status;
- addendum applicability.

The cart groups lines visually by spend pool without losing line-level controls:

```text
Cleaning Services
├── Day-shift cleaners
│   Catalogue item · Budget passed · Tender
└── Vinyl-wall deep cleaning
    New requirement · Budget transfer pending · Tender

Event Communications
├── Two-way radios
│   Catalogue item · Budget passed · MSA call-off
└── Radio import support
    New requirement · Budget passed · RFQ
```

### 4.5 Existing catalogue item

Selecting an existing item automatically supplies:

- spend pool;
- governed name and specification;
- UoM;
- relevant defaults;
- financial classification inherited through the pool;
- current MSA coverage result.

The requester supplies quantity, date and any permitted contextual values.

### 4.6 Free-text requirement

When no suitable item exists, the requester supplies:

- spend pool;
- name;
- description/specification;
- quantity;
- UoM;
- date;
- relevant evidence.

The system may create a linked catalogue-item request. The PR normally continues without waiting for catalogue approval unless a policy-configured control explicitly blocks it.

## 5. Spend-pool and catalogue structure

### 5.1 Classification

The spend pool is the mandatory business classification and routing anchor. It is not a purchasable Odoo product.

An approved catalogue item is a reusable purchasable specification underneath exactly one spend pool.

```text
L1 spend domain
└── Child spend pools
    └── Optional approved catalogue items
```

### 5.2 GL ownership

The L1 spend domain must resolve to a valid GL before it becomes requester-selectable.

Child pools inherit the L1 GL unless an explicitly governed exception is permitted. The requester does not choose the GL manually.

### 5.3 Governance of requester-created requirements

A free-text line is immediately valid as a PR requirement but is not automatically catalogue master data.

Its linked catalogue request is reviewed by the category owner, who may:

- approve and publish;
- merge it into an existing item;
- map it to an existing item;
- normalize name/UoM/specification;
- reject catalogue publication while retaining the source transaction.

The original request and all governance decisions remain auditable.

## 6. One PR with line-level execution

The requester retains one PR. The system must not create unrelated PRs merely because routes differ.

After approval, the system creates one or more sourcing/execution packages by grouping only compatible lines.

Compatibility includes:

- company;
- event;
- sourcing route;
- spend-pool/category package compatibility;
- framework and vendor coverage;
- currency;
- required date;
- evaluation mode;
- addendum requirement;
- contracting constraints;
- financial readiness.

Example:

```text
PR-1042
├── Package A: framework call-off → PO
├── Package B: RFQ → comparison → award/PO
└── Package C: tender → envelopes → evaluation → award/PO
```

The requester sees one command-centre view with progress per package and source-line lineage.

### 6.1 DoA is not a permanent stage

Remove a standalone, permanent **DoA stage** from the normal workflow.

DoA is the authority-resolution service used when an approval is created:

1. determine the approval action and value/risk basis;
2. resolve the authorized approver from the active matrix;
3. check the standing DoA delegate model for an effective delegation;
4. assign the approval to the principal or valid delegate;
5. show the authority and delegation basis on the approval;
6. enforce requester/approver segregation and audit the decision.

If no delegate exists, no delegation field or extra delegation step is shown. A delegation does not create a parallel workflow stage and does not change the underlying approval authority.

## 7. Budget and accounting model

### 7.1 One budget per line

The controlling relationship is:

```text
One PR line
→ one spend pool
→ one GL
→ one effective dimension signature
→ one exact budget line
→ one reservation
```

There is no multiple-budget allocation UI and no combining unrelated budget balances to fund one line.

### 7.2 Effective financial-dimension schema

Required dimensions resolve in this order:

1. identify the GL inherited from the spend hierarchy;
2. apply a governed GL-level exception when one exists;
3. otherwise inherit the MoF dimension tree;
4. apply analytic-default rules to derive values;
5. require completion of any unresolved mandatory values;
6. validate every value against its governed domain.

All GLs inherit the MoF tree unless an approved GL exception changes:

- dimension applicability;
- required/optional state;
- permitted values;
- default rule;
- budget-key participation.

### 7.3 Exact budget match

The PR line's governed financial signature directly identifies its budget line:

```text
Company
+ exact GL
+ every required and budget-keyed effective dimension
+ applicable fiscal period
```

Results:

- **budget line exists and is sufficient:** reserve it;
- **budget line exists but is insufficient:** keep it as the fixed destination and suggest eligible same-GL transfer sources;
- **budget line does not exist:** offer dimension correction or same-GL transfer:
  - dimension correction re-runs the MoF/GL validation and may resolve to an existing line;
  - if the original dimensions remain correct, auto-generate their destination line with zero balance and open the transfer flow;
- **missing PR dimension:** block the line;
- **invalid required value:** block the line.

The requester does not choose among budget candidates. Global GL-first scoring and `beast_budget.aa_gating` must not substitute for schema-driven budget identity. Ranking is retained only for eligible same-GL transfer-source suggestions after a shortfall.

Dimension correction is not permission to select whichever budget has funds. Every changed value must:

- remain allowed by the effective MoF tree and GL exception;
- represent the requirement's genuine company, event, department, project or other accounting context;
- be authorized for the acting user;
- invalidate the previous budget check and route/approval snapshots where affected;
- record old value, new value, user, timestamp and reason;
- trigger a complete re-resolution and budget check.

### 7.4 Budgetary-position automation

Budgetary positions connect Odoo budget lines to accounting GLs.

When a budget is created/imported:

1. obtain the GL from the governed spend-domain mapping;
2. find the governed budgetary position for that GL;
3. reuse it when found;
4. create it automatically when absent;
5. link the native Odoo budget line;
6. apply the resolved financial dimensions;
7. audit the mapping.

Do not create a duplicate position for every budget version. Normally, one position is reused per GL.

A multi-GL pooled position is allowed only when Finance intentionally configures and labels a shared pool. All included GLs then consume the same balance.

### 7.5 Budget configuration UI

Finance supplies the minimum business inputs:

- spend domain/budget scope;
- analytic account;
- amount;
- period.

The system derives:

- GL;
- budgetary position;
- company;
- currency;
- effective MoF/GL dimension schema;
- values available through analytic defaults.

Any other required dimension that cannot be derived must be completed before activation. “Not manually entered initially” does not mean “not required.”

### 7.6 In-context budget transfer

If the exact budget is insufficient, the line shows:

- exact matched budget;
- requested amount;
- available amount;
- shortfall;
- **Request budget transfer**.

The transfer keeps the same GL and moves budget authority between dimension signatures. The destination financial signature is fixed from the PR line. The user selects an authorized same-GL source, enters the amount and reason, and attaches evidence where required.

The destination is always the budget line resolved from the PR line's current validated dimensions. If no line exists, the user may first correct those dimensions to the genuine accounting context. If no correction is appropriate, the system creates the missing destination automatically using the same GL, effective dimensions, company and period. The requester never manually configures or arbitrarily selects the destination.

Only eligible same-GL source lines are presented as transfer suggestions. The user selects a source, not a destination.

The transfer must enforce:

- source availability;
- identical source and destination GL;
- valid source and destination dimension signatures;
- company and period rules;
- transfer DoA;
- requester/approver segregation;
- atomic posting;
- row locking;
- currency and FX policy;
- immutable before/after balances;
- complete audit.

After approval/posting, the system automatically rechecks the same PR line and creates its single reservation.

### 7.7 Financial lifecycle

These events remain distinct:

```text
Budget transfer
= moves budget authority

PR reservation
= earmarks available budget

PO commitment
= committed procurement spend

Posted bill/accounting entry
= actual expenditure
```

Availability must reconcile:

```text
Planned budget
− posted accounting actuals
− open PO commitments
− active PR reservations
```

When an invoice posts, the related open commitment reduces so the same expenditure is not counted twice.

### 7.8 Currency

Where transaction and budget currencies differ:

- retain the original amount/currency;
- convert using an approved dated rate;
- freeze the FX rate and date at reservation;
- reserve and reconcile in the budget/company currency;
- retain both values for audit;
- require revalidation after governed currency changes.

## 8. MSA/framework call-off

“Under MSA” is derived from an active coverage line containing:

- catalogue item;
- contracted supplier;
- contracted UoM and price;
- validity window;
- company/context applicability;
- quantity conditions;
- remaining ceiling.

Valid coverage skips competitive sourcing only. It does not skip:

- business approval;
- exact budget clearance;
- DoA;
- vendor eligibility;
- PO authority;
- contract/ceiling controls;
- audit.

Invalid or insufficient coverage returns the line to the normal configured sourcing route.

## 9. Vendor catalogue and bid subitems

### 9.1 Complete vendor catalogue

A vendor may create and maintain its entire catalogue, not only items connected to a current PR or tender.

Vendor catalogue records may include:

- vendor item code/SKU;
- name;
- full description/specification;
- UoM;
- make/model;
- manufacturer;
- country of origin;
- lead time;
- minimum order quantity;
- pack size;
- currency;
- vendor unit price;
- price effective-from/effective-to dates;
- tax treatment;
- supporting documents;
- proposed spend pool/internal-catalogue mapping;
- active/discontinued status.

Vendor catalogue data is isolated per vendor. It is not automatically an approved internal catalogue and does not give the vendor authority to set the spend pool, GL, financial dimensions or sourcing policy.

### 9.2 Structured Excel upload

The vendor portal must support a governed structured Excel template for bulk catalogue upload.

The downloadable workbook must include:

- fixed machine-readable columns;
- human-readable instructions;
- required/optional field markings;
- Excel data validation for enumerations such as UoM, currency, country, tax and status;
- protected headers and reference sheets;
- examples that are clearly marked and excluded from import;
- template version and schema identifier;
- stable external keys for update versus create;
- maximum lengths and accepted formats;
- validation/error sheet in the returned result.

Upload follows:

```text
Download current template
→ complete offline
→ upload
→ parse into staging
→ validate every row
→ show create/update/error preview
→ vendor confirms
→ atomic import
→ immutable import receipt
```

Invalid rows must never silently create partial catalogue data. The importer must prevent formulas/macros, unsafe files, cross-vendor updates and duplicate-key ambiguity.

### 9.3 Vendor price history and AVCO readiness

Vendor price is stored against the vendor catalogue item as a versioned price record, not as a reusable global product cost.

Each price record carries:

- vendor catalogue item;
- vendor;
- currency;
- UoM;
- unit price;
- effective dates;
- minimum quantity/tier where applicable;
- source: portal entry, Excel import, tender response, framework or governed correction;
- source transaction/reference;
- created/confirmed user and timestamp;
- superseded/replaced relationship.

Once submitted or used in a bid, the price version is immutable. Corrections create a new version with a reason.

This history must be capable of supporting a later AVCO implementation, but enabling AVCO is a separate accounting decision. Vendor prices must not automatically overwrite Odoo product cost or inventory valuation. A future AVCO process may consume only governed, posted purchasing/receipt data according to Accounting policy.

### 9.4 Sealed parent requirement

Before tender release, Procurement reviews and seals each RFP parent requirement:

- source PR line;
- spend pool;
- GL/financial classification;
- event;
- scope;
- response requirements;
- envelope classification.

The vendor cannot change those values.

### 9.5 Vendor response capability

Within each sealed parent, the vendor may:

- find/select an existing catalogue item belonging to that spend pool; or
- add a proposed subitem when no suitable item exists.

Required proposed-subitem fields include, as applicable:

- name;
- description/specification;
- UoM;
- quantity;
- unit price or explicit pricing status;
- lead time;
- make/model;
- country of origin;
- required evidence.

Every parent must receive an explicit response:

- priced;
- included elsewhere, with reference/reason;
- excluded, with reason;
- not applicable, with reason.

Blank must never mean zero.

### 9.6 Catalogue-item request

A new vendor subitem creates a linked catalogue-item request, not approved master data.

The request retains:

- vendor;
- tender and invitation;
- RFP parent line;
- sealed spend pool;
- proposed details;
- commercial source and currency;
- evidence;
- review decision;
- resulting catalogue mapping where approved.

The category manager may approve, merge, map or reject it.

Vendor price remains invitation-specific and must never become:

- a standard catalogue price;
- an MDLBEAST rate;
- another vendor’s starting value.

### 9.7 Scope control

A vendor cannot:

- create or change a spend pool;
- reclassify a parent;
- change the GL or dimensions;
- introduce a Commercial value into a Technical envelope;
- see another vendor’s proposed lines or prices.

If another spend pool is genuinely required, the vendor raises a clarification. Procurement may reject it, amend/reissue the tender, add a sealed parent or create a separate package.

### 9.8 Evaluation comparison

Commercial comparison preserves:

- the sealed parent total for apples-to-apples comparison;
- vendor-specific subitem detail for analysis;
- explicit pricing status;
- complete lineage.

Different vendor breakdowns must not be merged merely for UI convenience.

### 9.9 Require response capability toggle

Each tender has a buyer-controlled toggle:

> **Require vendor catalogue response before bid close**

When enabled:

- every participating vendor must submit or explicitly confirm its catalogue response for the tender;
- the response may reference existing vendor-catalogue items and/or add new ones;
- validation must pass before the vendor can finalize the bid;
- the tender cannot close with an acknowledged participating vendor lacking the required response;
- any permitted waiver requires authority, reason and audit.

When disabled, vendors may still maintain or upload their catalogue, but it is not a bid-close gate.

The toggle controls response completeness only. It does not require vendor items to become internal catalogue items or Odoo products.

## 10. Operational addendum and estimation

### 10.1 Applicability

Every request with an event requires an operational addendum.

- If an event is set, addendum applicability is mandatory.
- Spend pool does not determine whether an addendum is required.
- Spend pools resolve applicable sections, resource templates and specialized addendum content.
- A spend pool may allow Procurement to create or select additional addendum content.
- Missing spend-pool-specific configuration falls back to the governed event/default addendum; it must not remove the requirement.
- Corporate/non-event requests do not require the event operational addendum.

### 10.2 Auto-population

Existing catalogue and free-text PR lines populate under their relevant spend-pool sections.

Catalogue lines contribute governed specifications and configured mappings. Free-text lines appear as provisional requirements with source lineage.

Vendor-created RFP subitems do not automatically become MDLBEAST operational costs.

### 10.3 Responsibility

Operational estimates must distinguish:

- MDLBEAST-provided;
- supplier-provided;
- included in supplier commercial price;
- excluded;
- not applicable;
- unresolved.

Only MDLBEAST-responsible resources contribute to MDLBEAST operational cost. Unresolved responsibility blocks completion. Supplier-provided/included costs must not be double-counted.

### 10.4 Event pricelist

Rates are MDLBEAST-provided event rates, not vendor-entered rates.

The approved event pricelist/version must be snapshotted at tender or call-off release. All later derivation uses the frozen snapshot. Adopting a later pricelist requires formal change control and audit.

## 11. Award-to-PO line presentation

### 11.1 Vendor subitems and products are optional

A vendor is not required to add detailed subitems unless the released response structure explicitly requires them. A vendor-proposed subitem is also not required to become an approved catalogue item or Odoo product before award or PO creation.

The transaction remains executable using the governed L1 spend-domain fallback product.

### 11.2 Buyer chooses the PO presentation

When awarded vendor subitems exist, the buyer chooses one of two modes per award/vendor package:

1. **Detailed awarded items**
2. **Consolidated spend-domain lines**

The selected mode is saved and audited on the PO control.

#### Detailed awarded items

Create one PO line for each payable awarded vendor subitem. Each line uses:

- an approved catalogue item's mapped product when available, otherwise the L1 fallback product;
- the frozen awarded description, quantity, UoM and unit price;
- the source PR line, sealed RFP parent and vendor subitem;
- spend pool/domain;
- inherited GL and effective financial dimensions;
- award, package and budget lineage.

A vendor-proposed item pending catalogue governance uses the fallback product and retains its catalogue-request reference. It does not delay PO creation.

#### Consolidated spend-domain lines

Create one PO line per compatible awarded spend pool/domain within the vendor package. Each line shows:

- the spend pool/domain as its commercial heading;
- a clear consolidated scope description;
- the L1 fallback product;
- an appropriate consolidated quantity/UoM, normally `1 Service` for heterogeneous subitems;
- the exact sum of included payable awarded subitems;
- the inherited GL and required dimensions;
- references to all source parents and subitems.

The detailed awarded breakdown remains attached as an immutable PO schedule. Consolidation changes presentation only; it does not remove commercial evidence or lineage.

### 11.3 When no vendor subitems exist

Generate the PO from the awarded sealed parent requirements, consolidated by compatible spend pool/domain. Use the actual awarded amount, not a proportional scaling of requester estimates.

### 11.4 Buyer preview

Before **Create PO**, show:

```text
PO line presentation

○ Detailed awarded items
  12 payable lines will appear on the PO.

● Consolidated by spend domain
  3 spend-domain lines will appear on the PO.
  The frozen 12-line awarded schedule remains attached.
```

The preview must show resulting lines, product/fallback product, value, taxes, GL/dimensions, source coverage, non-payable items and reconciliation status.

### 11.5 Pricing statuses

- **Priced:** included in the payable PO.
- **Included elsewhere:** retained in the schedule and linked to the priced line; not charged twice.
- **Excluded:** retained as evidence; not placed on the payable PO.
- **Not applicable:** retained as evidence; not placed on the payable PO.
- **Blank:** blocks award and PO creation.

Included items may appear as clearly labelled zero-value informational lines when required, but must never be treated as silently priced zero.

### 11.6 Reconciliation and controls

For either presentation:

```text
Sum of payable frozen awarded lines
= award-line amount
= generated PO untaxed commercial amount
```

Only governed tax, rounding, discount-allocation or approved change-control differences are permitted.

The system must:

- prevent presentation choice from changing awarded quantities or prices;
- prevent consolidation across different GL or required-dimension signatures;
- create separate PO controls per vendor/package;
- preserve vendor, parent, subitem, catalogue-request, budget and sourcing lineage;
- audit the mode and selecting user;
- require formal PO change control after creation.

The current proportional allocation of award value across all PR estimates must be retired.

### 11.7 MSA call-offs

MSA PO lines use confirmed call-off content and contracted price/UoM. Consolidation may be offered only where contractually valid and must not obscure framework ceiling consumption or contracted-item quantities.

## 12. Evaluation configuration

Evaluation mode resolves at the lowest applicable level:

1. catalogue item;
2. leaf spend pool;
3. nearest configured ancestor;
4. L1 default.

Route-specific policy floors still apply. A lower-level configuration cannot weaken a mandatory route floor.

Evaluation has two separate configuration axes.

**Policy-strength mode** retains the shipped four-mode vocabulary:

- `full` — Full policy scoring;
- `passfail` — Pass/fail technical plus commercial comparison;
- `commercial` — Commercial comparison only;
- `none` — No separate evaluation process where policy permits.

`inherit` remains a configuration instruction, not an effective execution mode.

**Decision method** applies within modes that require a committee/decision:

- `weighted_auto` — weighted questionnaire with calculated recommendation;
- `weighted_manual` — weighted questionnaire is evidence, but the authorized committee records the decision;
- `manual` — authorized committee records a manual evaluation and mandatory rationale without calculated recommendation.

The decision-method field must not weaken the policy-strength mode or route floor. For example, Tender may require `full`; selecting `manual` changes how the committee records its conclusion, not which Technical/Commercial controls, envelopes or mandatory criteria apply.

The actual release gate must evaluate each PR line with both its spend pool and optional catalogue item. RFQ, RFP and Tender floors must all be enforced.

Envelope sequence, access and opening ceremonies are mandatory:

- Technical content remains inaccessible to Commercial evaluators where policy requires;
- Commercial values remain sealed until the authorized opening;
- external reviewers receive least-privilege access;
- price bases are fingerprinted/frozen and reconciled before ranking.

## 13. Security and audit

The implementation must provide:

- company isolation for confidential rates, estimates, budgets and submissions;
- server-side enforcement, not button visibility alone;
- requester/approver segregation;
- authority checks on approve and reject;
- immutable published schemas and snapshots;
- atomic portal submissions;
- vendor isolation;
- governed correction paths with mandatory reasons;
- guardian/exception records for breaches;
- retention-preserving migrations;
- readable PR, transfer, sourcing and evaluation timelines.

## 14. Current implementation gaps

The following confirmed gaps must be addressed:

### P0 — release blockers

1. Item-level evaluation mode is ignored at tender release because the catalogue item is not passed to the resolver.
2. RFQ evaluation-floor consumption is not enforced end to end.
3. Event pricelist is resolved live rather than snapshotted at release.
4. RFP parent validation occurs after cost-line mutation without guaranteed full rollback.
5. Budget allocation stores FX fields but does not apply conversion in reservation.
6. Current budget matching permits scoring/wildcards rather than one exact schema-driven match.

### P1 — high impact

7. Operational estimation defaults derived responsibility to MDLBEAST and risks double counting.
8. Confidential event pricelists lack robust multi-company isolation.
9. L1 GL validity is enforced too late; incomplete domains can remain requester-selectable.
10. Native Odoo budget lookup can accept generic/unpositioned lines and uses a nondeterministic first match.
11. Budgetary-position creation/reuse is not yet the single governed automated path.
12. Budget transfer is not yet embedded as the normal failed-line resolution flow.
13. Requester intake remains insufficiently aligned to the catalogue/cart/free-text model.
14. PR-to-multiple-execution-package status requires a clear requester command-centre presentation.
15. Competitive-award PO generation currently scales all PR estimates instead of consuming frozen awarded vendor/package content.
16. Award scope is not structurally mapped to payable parents/subitems for detailed or consolidated PO generation.
17. Event requests need a simple mandatory default-addendum fallback; a broader applicability-matrix redesign is not a release priority.
18. DoA is represented too much as workflow staging instead of approval-time authority and standing-delegate resolution.
19. Complete vendor-catalogue upload, price history and bid-close response gating are not yet implemented.

## 15. Blast radius

The changes affect:

- spend-domain and spend-pool master data;
- catalogue models and catalogue request governance;
- PR header and PR lines;
- requester catalogue/cart UI;
- GL/dimension derivation;
- MoF dimension-tree and GL-exception resolution;
- internal and native Odoo budget matching;
- budgetary positions;
- reservations and transfers;
- sourcing route assessment;
- framework/MSA coverage and call-offs;
- tender generation and release;
- vendor portal;
- RFP parent/subitem models;
- category-package/addendum resolution;
- operational estimation and event pricelists;
- evaluation configuration and enforcement;
- command centre/status presentation;
- PO, invoice and budget reconciliation;
- award-to-PO presentation, detailed schedules and product/fallback resolution;
- vendor catalogue portal, structured Excel import and price-version history;
- approval workflow, authority resolution and standing delegation presentation;
- security rules, audit and migrations;
- demo data and end-to-end testing.

This is an architectural change, not a view-only adjustment.

## 16. Implementation order

### P0 — establish the transaction model

1. Finalize PR header versus line ownership.
2. Make spend pool mandatory per line and catalogue item optional.
3. Introduce line-to-execution-package lineage and route splitting.
4. Make GL and effective dimension resolution deterministic.
5. Replace budget scoring with exact schema-driven resolution.
6. Enforce one budget/reservation per line.
7. Implement in-context transfer and atomic recheck/reservation.

### P1 — requester Command Center and real transaction flow

8. Deliver the Requester Command Center as the requester's only normal front door.
9. Embed catalogue search, multi-select cart and free-text fallback.
10. Surface line-level budget checks and in-context transfer tracking.
11. Show approval ownership and standing-delegate resolution without a DoA stage.
12. Show one PR with every split execution package and next action.
13. Complete MSA call-off handling under the line/package model.
14. Run the mandatory real-UI design gate with unfamiliar users.
15. Resolve its blocking navigation, comprehension, accessibility and responsive-design findings before P2.

### P2 — controlled sourcing, award, addendum and estimation

16. Correct item-level evaluation-mode consumption and all route floors.
17. Make RFP cost-sheet submission atomic.
18. Freeze event pricelist/addendum/evaluation snapshots at release.
19. Replace proportional PR-estimate PO lines with awarded-content generation.
20. Add detailed-versus-consolidated PO presentation and reconciliation.
21. Implement responsibility-aware operational estimation.
22. Prevent vendor/MDLBEAST cost double counting.
23. Complete event pricelist confidentiality and change control.
24. Add the minimal mandatory default-addendum fallback for event requests.
25. Auto-populate configured spend-pool content without rebuilding the applicability engine as a priority.

### P3 — vendor catalogue and hardening

26. Complete vendor subitem and internal catalogue-request governance.
27. Implement the complete vendor catalogue and structured Excel import.
28. Implement immutable vendor price versioning and the response-capability toggle.
29. Complete production-shaped migration, security and full-cycle tests.

## 17. Minimum acceptance scenarios

1. One PR contains three catalogue items and two free-text requirements across three spend pools.
2. Every line resolves its own GL, effective dimensions and exactly one budget.
3. A shortfall starts a transfer in context; approval automatically rechecks and reserves the same line.
4. No line can consume another analytic/dimension budget merely because the GL matches.
5. One PR produces an MSA call-off, an RFQ and a Tender package without fragmenting requester visibility.
6. Every event PR receives the mandatory event addendum; spend pools resolve specialized content and the governed default fills any configuration gap.
7. A corporate PR never receives an event addendum.
8. Vendor A and Vendor B create different subitems under the same sealed parent without leakage or reclassification.
9. Vendor subitems create catalogue requests but never live catalogue items or reusable prices.
10. Invalid parent responses roll back the entire cost-sheet submission.
11. Item-level evaluation configuration is honored subject to route policy floors.
12. Tender release freezes addendum, evaluation and event-pricelist versions.
13. Supplier-provided operational resources do not become MDLBEAST costs.
14. Foreign-currency reservations use a frozen dated conversion and reconcile correctly.
15. PO commitment and posted-bill actual reconcile without double counting.
16. Cross-company users cannot read confidential rates, estimates, budgets or submissions.
17. A buyer creates a detailed PO from vendor subitems without requiring product/catalogue approval.
18. The same award can produce consolidated spend-domain PO lines with the immutable detailed schedule attached.
19. Detailed and consolidated previews reconcile to the same frozen award value and financial signatures.
20. An award with no vendor-created subitems produces valid domain-level PO lines from awarded sealed parents.
21. Every event PR receives an addendum even where no spend-pool-specific template exists.
22. A same-GL cross-dimension transfer creates its missing destination budget line atomically and then rechecks the PR line.
23. A different-GL transfer is rejected.
24. A vendor uploads a validated full-catalogue workbook containing items unrelated to the tender without cross-vendor leakage.
25. Submitted vendor prices are versioned and immutable without changing product cost or inventory valuation.
26. With **Require vendor catalogue response before bid close** enabled, an incomplete response blocks bid finalization and tender close.
27. An approval resolves a standing delegate without entering a separate DoA workflow stage.
28. A normal requester completes and tracks the full lifecycle using only the Requester Command Center and cannot access back-office menus or records directly.
29. First-time users can create a mixed request, resolve a budget issue and understand split-package status during the P1 design test without administrator guidance.
30. Where no budget line exists, an authorized correction to a genuinely incorrect dimension resolves an existing same-GL budget and records full before/after audit.
31. Where the original dimensions are correct, the system creates the missing same-GL destination line and funds it through the governed transfer instead of encouraging dimension changes.

## 18. Must-not rules

- Do not require a catalogue item on a PR line.
- Do not permit a PR line without a spend pool.
- Do not repeat business justification on every line.
- Do not split one line across multiple budgets.
- Do not use budget ranking to choose or change the PR line's destination budget; use ranking only to suggest eligible same-GL transfer sources after a shortfall.
- Do not allow GL or dimension wildcards in activated production budgets.
- Do not treat a transfer as expenditure.
- Do not create duplicate budgetary positions per version.
- Do not allow vendors to publish catalogue master data.
- Do not require vendor subitems to become products before PO creation.
- Do not require vendor subitems unless the released response structure mandates them.
- Do not let PO presentation change awarded value or financial classification.
- Do not proportionally spread an award across requester estimates.
- Do not restrict the vendor catalogue to items used in the current request.
- Do not overwrite product cost or enable AVCO merely because a vendor price was submitted.
- Do not move budget between different GLs through the in-context dimension-transfer flow.
- Do not change dimensions merely to reach a budget with available funds.
- Do not omit an event addendum because spend-pool-specific configuration is absent.
- Do not retain DoA as a permanent workflow stage.
- Do not expose separate Procurement, Budget, Tender or configuration menus to normal requesters.
- Do not postpone real requester UI validation until the end of development.
- Do not convert vendor prices into MDLBEAST rates.
- Do not let vendor subitems change sealed classification.
- Do not use live mutable rates after sourcing release.
- Do not silently treat blank commercial responses as zero.
- Do not weaken policy floors through lower-level configuration.
- Do not implement financial or access controls only through UI visibility.

## 19. Definition of done

The change is complete only when:

- the real requester flow works end to end in the UI;
- all policy gates are enforced at model/service boundaries;
- every PR line has traceable classification, financial and execution lineage;
- budget, reservation, commitment and actual totals reconcile;
- all published commercial and evaluation bases are frozen;
- least-privilege access is proven through negative tests;
- the acceptance scenarios above pass;
- the production-shaped upgrade succeeds;
- baseline failures have formal disposition;
- audit evidence is readable without reconstructing it from database tables.
