# BEAST PROC Master Claude Development Handoff

**Status:** proposed implementation authority for acceptance
**Date:** 23 July 2026
**Primary objective:** implement the real procurement flow, policy controls and
usable day-one experience without breaking existing tenders, addenda, budget
reservations or accounting history.

---

## 1. Authority and source material

Claude must use the following order of authority:

1. `Procurement Policy.docx`;
2. this master handoff;
3. the attached business source files;
4. the detailed supporting requirements and design prompts;
5. current code and demo behavior.

Where code or an older design contradicts policy, policy wins. Where this
handoff deliberately clarifies an ambiguous earlier design, this handoff wins.
Claude must stop and record a decision request if a proposed simplification
would weaken policy, segregation of duties, sealed-envelope confidentiality,
budget control or audit evidence.

### Mandatory attached business sources

- `Copy of 100126_RFP-Operational-Addendum.xlsx`
  - This is the canonical source for the first Operational Addendum's section
    sequence and business fields.
- `SS24_Cleaning_Category_Cheat Sheet_2024_v2 (3).xlsx`
  - `COMPLETE THIS FORM` defines the familiar comparison workflow.
  - `Arkaz Saudi - Approx Ops Costs` is Arkaz's worked vendor cost calculation,
    not an MDLBEAST rate card.
- `Procurement Policy.docx`
- `BEAST_PROC_Master_End_to_End_Odoo_Development_Ticket_V2608_Revised- Final.docx`

Do not replace these attachments with a prose approximation. Retain them as
traceable source evidence in the implementation and test fixtures.

### Supporting documents

- `docs/SPEND_INTAKE_OPERATIONAL_ADDENDUM_EVALUATION_REQUIREMENTS.md`
- `docs/CLAUDE_DESIGN_PROMPT_88_TO_5_COMMAND_CENTER.md`
- `docs/CLAUDE_SUBCONTRACTING_POLICY_ENGINE_PROMPT.md`
- `docs/CLAUDE_POLICY_ALIGNED_FULL_CYCLE_DUMMY_DATA_PROMPT.md`
- `docs/CPO_POLICY_AUTOMATION_ARCHITECTURE_REVIEW_2026-07-23.md`
- `docs/UI_EVERY_PAGE_ONE_WEEK_REPORT_2026-07-23.md`
- `docs/PR_HUB_BLAST_RADIUS.md`
- `docs/POLICY_FIT_REVIEW_2026-07.md`
- `docs/TENDER_EVAL_REDESIGN.md`

This document consolidates the development direction. The supporting documents
provide evidence and detail; they must not become separate competing workflows.

---

## 2. Definition of success

The implementation succeeds only when a normal user can complete a realistic
request-to-award cycle without understanding Odoo, T-codes, GL configuration,
sourcing rules or internal module boundaries.

The primary acceptance journey is:

1. requester selects one or more spend classifications;
2. requester optionally selects a catalogue item under each classification;
3. system derives the technical product, GL and budget dimensions;
4. the request obtains budget clearance and DoA approval;
5. Procurement packages and releases the tender;
6. the vendor completes Administrative, Technical/Operational and Commercial
   responses;
7. each vendor submits its own itemized operational cost sheet;
8. Administrative and Technical evaluation happen before Commercial opening;
9. policy scoring and committee controls determine the recommendation;
10. award authority approves and Procurement creates the contract/PO.

The system must guide this journey through five role-based workspaces:

- My Requests;
- My Approvals;
- Procurement Cases;
- Suppliers & Contracts;
- My Work.

Configuration remains available to authorized specialists, but configuration
screens are not the operating flow.

---

## 3. Non-negotiable development criteria

### 3.1 Policy before convenience

- Enforce policy at the model/service boundary, not only with invisible
  buttons.
- Maintain requester/approver segregation of duties.
- Maintain committee independence and conflict-of-interest declarations.
- Technical pass is 70/100.
- Technical criteria T1–T9 and commercial criteria C1–C5 must match policy.
- Final score is policy-fixed at 60% Technical and 40% Commercial.
- Non-qualified vendors' Commercial envelopes remain sealed.
- Commercial opening requires authorized dual control.
- Every override, correction, late action and exception requires authority,
  reason and immutable audit evidence.

### 3.2 One real workflow

- Extend the existing PR, approval, sourcing, tender, evaluation, award and PO
  records.
- Do not create a parallel workflow, task engine, survey evaluation engine or
  shadow approval system.
- `My Work` aggregates actions from authoritative records; it does not own
  duplicate workflow state.
- Status, owner, next action, due date and blocker must be visible on every
  operating case.

### 3.3 Day-one readiness

- Ship the first Cleaning Operational Addendum already configured.
- Ship the resource catalogue, UoMs, quantity drivers and formulas it needs.
- Ship a complete Arkaz vendor-response example reconciling to SAR 910,465.60.
- Do not make users build their first template, resource list or formula.
- Configuration must support later categories without making the first launch
  depend on a schema-building exercise.

### 3.4 Commercial calculation rule

The canonical vendor line formula is:

`billable quantity × vendor unit cost = vendor line total`

Operational inputs may derive billable quantity:

- 70 radios × 34 days = 2,380 radio-days;
- 500 m² × 24 days = 12,000 m²-days;
- 100 people × 31 service days = 3,100 meals.

Duration, distance, trips or headcount are quantity drivers. They do not create
an uncontrolled formula language. The UoM defines what the vendor prices.

### 3.5 Secure, auditable data

- Vendor responses and cost lines freeze with submission/close.
- A governed correction requires configured authority, mandatory reason and
  guardian/audit records.
- Price-bearing fields belong only in the Commercial envelope.
- Technical reviewers cannot see price, unit cost or commercial totals.
- Direct RPC/URL behavior must match UI access.
- Migrations preserve business evidence; do not drop live tables merely because
  a model is retired.

### 3.6 Upgrade safety

- Existing published addenda, invitations, submitted bids, evaluations and
  reservations must remain readable and auditable.
- Use versioned migrations and compatibility adapters.
- Never mutate the meaning of a frozen historic record in place.
- Test full module-cascade upgrades on a production-shaped clone.
- Clean-install constraints and baseline failures require documented
  disposition; “green-by-diff” alone is not a release certificate.

---

## 4. Target business and data model

### 4.1 Classification-first request lines

A PR contains one or more lines. Each line has:

- one required selectable spend classification;
- one optional catalogue item filtered to that classification;
- description, quantity, UoM and estimate;
- derived top-level spend domain;
- derived GL;
- resolved technical Odoo product;
- financial dimensions and budget allocations.

The UI uses one hierarchical classification selector showing the complete path.
It does not expose separate domain/category/subcategory fields.

Every catalogue item belongs to exactly one selectable spend classification.
Only the first/top-level spend domain owns the default GL and hidden fallback
product. Descendants inherit the GL. If a catalogue item is selected, its
product is used; otherwise the top-domain fallback product is used.

Reporting and sourcing use the spend classification, not the hidden fallback
product.

### 4.2 Operational resource catalogue

The operational resource catalogue defines:

- resource name and full classification;
- product and billable UoM;
- applicable operational section;
- quantity drivers and typed inputs;
- responsibility options;
- envelope classification;
- comparison mapping;
- required evidence and validation.

It does not hold a universal vendor price. Each vendor enters its own unit cost
for the event/tender unless the line is explicitly MDLBEAST-provided.

### 4.3 Vendor event cost sheet

Each invitation owns its own Commercial cost sheet:

- vendor;
- event/tender;
- resource or vendor-defined item;
- driver inputs;
- derived or entered billable quantity;
- vendor unit cost;
- line total;
- notes, exclusions and evidence;
- submission version/hash and opening evidence.

Arkaz is a worked vendor example. Its values must never seed another vendor's
costs or become an MDLBEAST rate card.

### 4.4 Vendor-defined items

Every operational section provides `Item not listed`. The vendor supplies:

- name and specification;
- billable quantity and proposed UoM;
- relevant area, dates, capacity, route or location;
- reason configured items are unsuitable;
- responsibility;
- unit cost if vendor sourced;
- evidence;
- whether another company supplies or performs it.

The line is `Procurement review required`. Procurement may accept it for this
bid, map it for comparison, request clarification, reject it, or start governed
catalogue creation. The original sealed submission never changes.

### 4.5 Event estimate versus vendor price

If MDLBEAST later maintains an internal Event Pricelist or estimate, it is a
separate internal record used for MDLBEAST-provided/excluded operational costs
or benchmarking. It is not populated from Arkaz's vendor cost sheet.

The system must label and permission these concepts separately:

- vendor event cost sheet;
- internal event estimate/rate;
- vendor quoted price;
- MDLBEAST-provided operational cost;
- Anticipated True Cost.

---

## 5. Exact Operational Addendum scope

The first release must reproduce the business order and coverage of
`Copy of 100126_RFP-Operational-Addendum.xlsx`.

### 5.1 Event Essentials

Display read-only values inherited from the PR/event:

- event name and venue;
- pre-production dates;
- event-live dates;
- load-out dates;
- festival contact;
- RFP title/reference;
- category package/code and description.

Vendors do not re-enter these.

### 5.2 Vendor bid context

Vendor legal identity, registration, VAT and master contacts come from Vendor
Onboarding. The bid asks only for:

- selected bid contact;
- quotation/reference number;
- scope acknowledgement;
- bid-specific exclusions or variations.

The bid must not silently update vendor master data.

### 5.3 Operational sections

Preserve the attachment's business sequence:

1. MDLBEAST shipping;
2. supplier shipping;
3. storage;
4. staffing and crew;
5. local transport;
6. catering;
7. onsite operations;
8. plant/heavy equipment;
9. insurance;
10. health, safety and environment;
11. additional requirements.

Render these as guided cards and repeatable resource rows, not as one long
spreadsheet or generic survey. Preserve an export/reconciliation format
familiar to the business.

### 5.4 Examples of configured quantity drivers

- Sea freight: container type/count, route and movements.
- Air freight: chargeable kg and route.
- Ground freight: truck/trip, distance or day basis.
- Storage: m²-days, pallet-days, container-days and handling movements.
- Staffing: person-days or shifts.
- Flights: return-flight units by region.
- Hotels: room-nights.
- Catering: meal units by meal/service type and date.
- Radios, cabins, buggies and plant: unit-days.
- Mobilization/handling: movement, trip or package.

Custom questions declare whether they are information, evidence, compliance,
risk or cost-revealing. A cost-revealing answer must map to a Commercial cost
line or create an explicit unmapped-cost blocker.

### 5.5 Catering

Breakfast, lunch, dinner and late-night service are separate resources under
one Catering classification. Minor variants use controlled modifiers rather
than creating uncontrolled products.

The UI reuses crew groups and event/service dates, asks who is responsible and
derives meal quantities. It prevents double counting.

### 5.6 Storage example

For 500 m² of outdoor storage for 24 days:

- driver calculation: 500 × 24 = 12,000 m²-days;
- vendor enters its price per m²-day;
- Commercial line total = 12,000 × vendor unit cost.

If MDLBEAST does not provide a required humidity-controlled store, the vendor
uses `Item not listed`, describes and prices it, and Procurement reviews it.

---

## 6. Protected envelope and evaluation flow

### Envelope A — Administrative

Contains qualification and mandatory compliance evidence, bid contact and
subcontractor identity/contact disclosure. It contains no committee score or
commercial price.

### Envelope B — Technical/Operational

Contains methodology, operational requirements, non-price responses, HSE,
delivery plans, personnel, experience and technical evidence. Operational
quantities may be visible, but unit costs and commercial totals are not.

### Envelope C — Commercial

Contains vendor cost sheets, unit costs, taxes, commercial terms,
subcontracting value/percentage and the C1–C5 evidence.

### Mandatory order

1. close submissions;
2. verify Administrative eligibility;
3. open eligible Technical envelopes;
4. complete COI and independent Technical scoring;
5. chair completes the Technical Evaluation Report;
6. Procurement confirms each vendor meeting 70/100;
7. dual authorized openers open only qualified vendors' Commercial envelopes;
8. verify commercial/cost-sheet hashes;
9. score C1–C5;
10. calculate the fixed 60/40 final result;
11. record recommendation, approvals and award.

Committee modes may be:

1. weighted score with system recommendation;
2. weighted score with manual committee recommendation;
3. advisory/manual review with no score contribution.

No mode can bypass the policy Technical scorecard, 70-point gate or envelope
order.

---

## 7. Subcontracting integration

During bidding, a vendor can disclose a proposed subcontractor with a light
initial form:

- company name;
- contact name;
- email;
- phone/mobile.

This creates a Procurement-team review item in the internal supplier workspace.
It does not route information to another vendor.

Before formal approval or work begins, policy section 5.3 evidence remains
mandatory, including scope/value/percentage, justification, registration,
UBO/COI, licences, sanctions/restriction checks, Saudization/local content and
applicable approvals.

A vendor-defined operational item supplied by another company triggers this
same path.

---

## 8. Blast-radius assessment

### 8.1 Existing Operational Addendum — **very high**

### Current implementation touched

- `beast_proc_tender/models/operational_addendum.py`
  - addendum, question, classification and expected-line models;
- `beast_proc_tender/models/event_ext.py`
  - event-level addendum selection;
- `beast_proc_tender/models/cost_line.py`
  - operational catalogue lines, invitation cost lines and totals;
- Tender portal controllers/templates;
- invitation submission, sealing, hashing and commercial opening;
- evaluation C1 and ranking;
- Soundstorm demo data, scenario seeding and full-cycle tests;
- views, access rules, migrations and reporting.

### Main risks

- changing question/answer storage can orphan published responses;
- changing line identity can break cost-sheet hashes;
- moving price-bearing fields can leak Commercial data to Technical reviewers;
- modifying published addenda can alter historic tenders;
- replacing the old schema can break event routing and upgrade-time views;
- demo data may appear green while production-shaped records fail migration.

### Required strategy

1. inventory all published addenda, event references, invitations and responses;
2. version the schema—never rewrite a published version;
3. add typed operational resource definitions alongside the existing question
   and classification structures;
4. create a compatibility renderer for historic invitations;
5. freeze a schema snapshot on tender release;
6. preserve legacy answer payloads and cost-sheet fingerprints;
7. migrate only draft/unsubmitted records where conversion is lossless;
8. retain read-only legacy rendering when it is not;
9. test field-level envelope exposure and RPC access;
10. upgrade a production-shaped clone before release.

The existing addendum configuration must be reused where its concepts remain
valid. Do not build a second addendum engine merely because the new UI is more
structured.

### 8.2 Multiple PR classifications and budget lines — **critical**

### Current implementation touched

- `beast.proc.request.spend_pool_id` currently exists at request/header level;
- PR lines hold catalogue item, GL, estimate and dimensions but require a
  first-class line classification;
- catalogue search, provisional-item routing and category-manager assignment;
- GL inheritance and dimension domains;
- DoA resolution and approval preview;
- sourcing route/value/package split;
- budget validation and Clear-Budget UI;
- `beast.budget.reservation`, which currently references one
  `budget_line_id` and one amount;
- PO/award mapping, reporting, amendments, cancellations and audit.

### Why a simple many-to-many field is unsafe

One PR line may require one or several funding allocations, and one PR may
contain several classifications, GLs, departments or events. A loose list of
budget lines cannot prove:

- how much was charged to each line;
- whether allocations equal the approved request total;
- which reservation was released or consumed;
- what changed after approval;
- whether two users over-reserved the same balance;
- how PO changes and cancellations return funds.

### Required allocation model

Introduce an auditable allocation ledger, conceptually:

`PR line → one or more budget allocations → one reservation per allocation`

Each allocation requires:

- PR and PR-line identity;
- budget version and budget line;
- company, currency and amount;
- GL and applicable dimensions;
- reservation/consumption/release state;
- source, creator, approver and timestamps;
- amendment lineage and external confirmation where applicable.

### Invariants

- allocation amounts equal the line subtotal before budget clearance;
- all line totals reconcile to the PR approved total;
- allocation GL/dimensions are compatible with the PR line;
- no negative, duplicate or orphan allocations;
- reservation is atomic, idempotent and concurrency-safe;
- insufficient balance cannot be bypassed through parallel requests;
- currency and FX date/rate are explicit;
- amendment after approval triggers material-change/DoA rules where applicable;
- cancellation and quantity reduction release the correct reservations;
- PO issue/receipt/invoice consume or reconcile the same allocation lineage;
- historic single-budget requests remain valid after migration.

### Required strategy

1. add line-level spend classification without removing the header field;
2. treat the header field as a compatibility/summary value for legacy records;
3. populate line classifications for existing records using deterministic
   evidence, otherwise flag them for review;
4. introduce allocations behind a feature/migration boundary;
5. migrate each historic single reservation to one allocation;
6. update budget validation, approval preview, sourcing split, PO mapping and
   reporting together;
7. prohibit release while allocation totals are unbalanced;
8. add concurrent reservation and partial-release tests;
9. deploy only after finance reconciliation on a production-shaped clone.

Do not release classification-first multi-line PRs before the allocation ledger
and downstream reconciliation are ready. Otherwise the friendlier intake UI
creates untraceable budget behavior.

### 8.3 Product/GL resolution — **high**

Affected areas include spend-pool master data, catalogue items, PR lines,
purchase products, GL derivation, budget matching, PO creation and reporting.

The migration must:

- assign GL/default fallback product only to top-level domains;
- validate every selectable descendant has exactly one top domain;
- link each catalogue item to one selectable classification;
- resolve product/GL server-side;
- preserve existing catalogue and PR records;
- distinguish reporting classification from technical fallback product.

### 8.4 Evaluation and envelope classification — **high**

Affected areas include addendum questions, portal payloads, access rules,
committee views, opening ceremonies, hashes, ranking and exports. Every field
must declare its envelope, and automated negative tests must prove price cannot
appear in Administrative or Technical views.

### 8.5 Supplier/subcontractor records — **medium/high**

Affected areas include portal, vendor onboarding, supplier workspace,
restricted-party checks, contracts and exception registers. Progressive
disclosure changes timing, not policy completeness.

---

## 9. Prioritized implementation order

### P0 — Release guards and executable current-state map

Do first:

- freeze the accepted policy constants and actor sequence;
- catalogue current models, endpoints, ACLs, record rules and snapshots;
- characterize existing production-shaped addenda and budget reservations;
- create regression fixtures for legacy tender/addendum and single-budget PR;
- define migration rollback/recovery and evidence retention;
- write the decision log for unresolved business choices.

**Exit gate:** old records render and current security/budget behavior is
reproducible in tests.

### P1 — Classification-first PR foundation plus budget allocation ledger

Implement as one controlled financial workstream:

- line-level hierarchical spend classification;
- optional filtered catalogue item;
- top-domain GL and fallback-product resolution;
- multiple lines/classifications per PR;
- allocation ledger, balancing and reservation lifecycle;
- DoA, routing, PO and reporting compatibility.

**Exit gate:** a mixed-classification PR can reserve, approve, amend, source,
issue and release funding without reconciliation differences.

This is the highest-impact architectural change and must not be split into a UI
release followed by a later finance fix.

### P2 — Operational Addendum compatibility layer and day-one Cleaning package

- preserve the existing addendum engine and published versions;
- add typed sections/resources/quantity drivers;
- reproduce the attached Operational Addendum exactly;
- inherit Event Essentials and Vendor Onboarding information;
- seed Cleaning resources and Arkaz worked vendor example;
- provide historic and new renderers;
- freeze schema/envelope metadata at release.

**Exit gate:** the attached form is reproducible, Arkaz reconciles to
SAR 910,465.60, and historic addenda remain readable.

### P3 — Vendor operational response and Commercial cost sheet

- guided Vendor Portal;
- per-vendor unit costs;
- derived billable quantities;
- vendor-defined items;
- missing-cost, explained-zero and responsibility states;
- autosave, validation, sealing, hashing and governed correction;
- apples-to-apples Procurement comparison.

**Exit gate:** three vendors can submit different complete cost sheets without
cross-vendor leakage or mutation after close.

### P4 — Administrative/Technical/Commercial sequence and policy evaluation

- field-level envelope classification;
- eligibility and per-vendor Technical opening;
- T1–T9, COI, committee modes and 70 threshold;
- dual-control Commercial opening;
- C1–C5 and fixed 60/40 result;
- evidence-complete reports and justified override controls.

**Exit gate:** automated negative tests prove every forbidden early-access and
bypass path.

### P5 — Award, PO and end-to-end financial reconciliation

- award authority and communication;
- contract/PO creation using line classifications and allocations;
- VAT, WHT and payment terms;
- reservation consumption/release through amendment and cancellation;
- closure pack and audit trace.

**Exit gate:** request totals, allocation totals, award, PO and Anticipated True
Cost reconcile.

### P6 — Subcontracting and vendor-defined-item review

- light bidding disclosure;
- Procurement work queue;
- formal policy pack and approval;
- linkage to cost lines, contract and supplier records.

**Exit gate:** no subcontractor starts work without the required policy evidence
and approval.

### P7 — Command-center UX, reporting and controlled configurability

- five role-based workspaces;
- clear owner/next action/blocker/due date;
- responsive and accessible operating screens;
- configuration for future templates/resources;
- dashboards based on authoritative state;
- exports and audit views.

**Exit gate:** first-time user tests complete the representative cycle without
back-office navigation.

---

## 10. Implementation discipline for Claude

For every batch Claude must provide:

1. business outcome and policy clauses;
2. current-state evidence;
3. exact models/views/controllers/security/migrations affected;
4. data migration and backward-compatibility plan;
5. positive, negative, concurrency and access tests;
6. before/after UI evidence where applicable;
7. focused test result and full-suite delta;
8. rollback/recovery notes;
9. explicit remaining risks.

Claude must not:

- claim policy compliance from UI visibility alone;
- delete evidence-bearing tables;
- store new vendor prices as global catalogue rates;
- treat blank cost as zero;
- create global master data from a vendor-defined bid line;
- allow one global opening flag to qualify all vendors;
- expose Commercial data to Technical reviewers;
- implement budget allocations as an unaudited many-to-many relation;
- change published addenda or frozen bid snapshots in place;
- call a known baseline “green” without a written disposition.

---

## 11. Minimum automated test matrix

### Intake and accounting

- one PR with several classifications and optional catalogue items;
- correct top-domain, GL and technical-product resolution;
- invalid cross-classification catalogue item rejected server-side;
- legacy header-only PR remains readable.

### Budget

- one line/one allocation;
- one line/multiple allocations;
- several lines/several budget lines;
- totals unbalanced;
- insufficient funds;
- parallel reservation race;
- amendment, cancellation, partial release and PO consumption;
- migration of historic single reservation.

### Operational Addendum

- legacy published addendum rendering;
- exact first-template sections and fields;
- inherited Event Essentials;
- onboarding information not duplicated;
- conditional resources and custom questions;
- envelope classification;
- new version leaves old tender unchanged.

### Vendor cost sheet

- Arkaz total equals SAR 910,465.60;
- billable quantity derivation and trace;
- each vendor has independent unit costs;
- blank versus explained zero;
- vendor-defined item and Procurement review;
- subcontractor trigger;
- model-level create/write/unlink freeze;
- hash/opening/tamper detection;
- atomic portal submission.

### Evaluation and award

- Administrative → Technical → Commercial order;
- per-vendor eligibility and 70-point pass;
- non-qualified Commercial envelope permanently sealed;
- dual opener separation;
- T1–T9, C1–C5 and 60/40 calculation;
- requester/approver and reviewer SoD;
- award/PO/budget reconciliation.

### UI

- requester, approver, buyer, vendor, technical reviewer, commercial reviewer
  and award authority journeys;
- direct-URL/RPC negative access;
- mobile vendor cost sheet;
- keyboard/accessibility validation summary;
- no blank schema on first use.

---

## 12. Release gates

No production release until:

- policy owner signs off the flow and scorecards;
- Finance signs off multi-allocation reconciliation;
- Procurement signs off the exact Operational Addendum and comparison output;
- Security/access testing proves envelope separation;
- a production-shaped full-cascade upgrade succeeds;
- historic addendum/bid and budget evidence reconciles;
- all new critical tests pass;
- the existing failure baseline has a per-test disposition;
- rollback and recovery are rehearsed;
- accepted screenshots and a complete audit trace are attached.

---

## 13. Claude's first response and first batch

Claude's first response must contain:

1. a concise restatement of the real flow;
2. confirmation that it inspected both attached spreadsheets and the policy;
3. a dependency map for P1 and P2;
4. current models/endpoints/security rules affected;
5. the proposed allocation-ledger schema;
6. the proposed addendum compatibility/versioning schema;
7. migration risks and tests;
8. unresolved decisions requiring business confirmation.

Claude must not begin broad production implementation until this mapping is
reviewed. The first code batch should contain only P0 fixtures, characterization
tests and non-destructive schema foundations required to prove the migration
path.
