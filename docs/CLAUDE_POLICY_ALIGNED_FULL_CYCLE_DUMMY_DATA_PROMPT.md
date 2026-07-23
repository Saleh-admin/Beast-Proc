# Claude Design Prompt — Policy-Aligned Full-Cycle Demonstration Data

Copy the prompt below into Claude from the root of the BEAST PROC repository.

---

## Prompt

You are working in the BEAST PROC repository, an Odoo 14 Enterprise
procurement platform for MDLBEAST.

Create a comprehensive, realistic and repeatable **full-cycle demonstration
dataset** that exercises the implemented procurement platform from request
creation through closure.

The dataset must be based on the approved Procurement Policy and the actual
implemented models, workflows, gates, security rules and integrations. It must
not bypass controls merely to make the demo reach a later stage.

The goal is a database in which every important screen has meaningful,
connected data and every major role has realistic work to perform.

## 1. Read before designing or writing data

Read:

- `HANDOFF.md`
- `Procurement Policy.docx`
- `docs/CPO_POLICY_AUTOMATION_ARCHITECTURE_REVIEW_2026-07-23.md`
- `docs/UI_EVERY_PAGE_ONE_WEEK_REPORT_2026-07-23.md`
- `docs/CLAUDE_DESIGN_PROMPT_88_TO_5_COMMAND_CENTER.md`
- `docs/CLAUDE_SUBCONTRACTING_POLICY_ENGINE_PROMPT.md`
- `docs/CONFIG_AUTHORITY.md`
- `docs/FINANCIAL_DIMENSIONS.md`
- `docs/E2E_SCENARIOS.md`
- `docs/PR_HUB_BLAST_RADIUS.md`
- `docs/handoff/TICKET_DIGEST.md`
- `docs/handoff/BEAST_PROC_Business_Explanation_v3_FINAL.md`
- all `beast_proc_*` manifests, data files, models, views and tests;
- existing seed/demo utilities under `tools/`;
- existing SoundStorm/full-cycle demonstration data;
- existing portal and reviewer test users;
- the active workflow, route, playbook, scorecard, committee, approval and
  budget configuration in `beast_dev`.

Before adding records, produce a current-state map identifying:

- reusable existing demo records;
- missing records;
- stale or contradictory records;
- required models and mandatory fields;
- workflow gates that must be satisfied;
- external integrations that need deterministic demo substitutes;
- records that must not be duplicated.

Do not invent a model or field when an existing one already serves the
requirement.

## 2. Core principles

1. **Policy alignment is mandatory.**
2. **All records must be relationally connected.** Do not create isolated
   records merely to populate lists.
3. **Every visible business field should have a realistic value** unless the
   field is intentionally inapplicable, computed by the system, confidential,
   or must remain empty at that lifecycle state.
4. For intentionally empty fields, record the reason in the completeness
   report.
5. Use valid dates, amounts, currencies, departments, categories, dimensions,
   users, vendors and documents.
6. Use deterministic references and external IDs so the seed is idempotent.
7. Running the seed twice must update/reconcile the same demo records rather
   than create duplicates.
8. Use the application’s real actions and state transitions wherever possible.
9. Never write PR state directly.
10. Never fabricate approvals by editing final status fields.
11. Never auto-award or auto-approve.
12. Do not use `sudo` to conceal a broken access design. It may be used only
    for controlled seed bootstrap where documented.
13. Keep demo credentials non-production and clearly labelled.
14. Never embed real personal, banking, commercial or confidential data.
15. Clearly label all people, vendors and documents as synthetic.

## 3. Required output

Deliver:

1. a demonstration-data design document;
2. a model/record inventory;
3. synthetic personas and role assignments;
4. synthetic vendor portfolio;
5. policy/configuration prerequisites;
6. full-cycle scenario matrix;
7. implementation as idempotent seed tooling;
8. generated dummy attachments/documents;
9. a field-completeness validator;
10. a relationship-integrity validator;
11. a state/gate validator;
12. a role-access validation script;
13. a full-cycle Playwright walkthrough;
14. screenshots and a narration/index;
15. cleanup/reset instructions;
16. test results and known limitations.

Prefer:

- XML/CSV for stable master/configuration seeds;
- Python demo builders for transactional records requiring business actions;
- dedicated deterministic tools under `tools/` for scenario orchestration;
- generated files under an appropriate demo/evidence directory;
- no direct database SQL unless a documented migration requirement makes it
  unavoidable.

## 4. Synthetic organization

Create a coherent synthetic organization. Reuse existing company and
department records where safe, but make names and relationships clear.

At minimum include:

- one company/entity;
- one Event business line;
- one Corporate/day-to-day business line;
- Technology department;
- Marketing department;
- Event Operations department;
- Finance/FP&A;
- Procurement;
- Legal;
- Shared Services;
- relevant cost centers;
- one current event/project;
- one future event/project;
- realistic delivery locations;
- active SAR currency;
- at least one foreign currency and governed exchange-rate example.

Every department used in a scenario must have:

- Department Head;
- valid standing delegate where the scenario tests delegation;
- requester;
- business representative;
- budget owner/Finance relationship;
- category/buyer assignment where applicable.

## 5. Internal personas and roles

Create clearly labelled synthetic users with realistic scoped role
assignments.

At minimum:

- Requester — Technology
- Requester — Marketing
- Requester — Event Operations
- Department Head — Technology
- Department Head — Marketing
- Department Head — Event Operations
- Standing DoA Delegate
- Procurement Buyer — Technology/IT
- Procurement Buyer — Event Production
- Category Manager
- Head of Procurement
- Finance Reviewer/Budget Approver
- Head of Finance
- Tender Administrator
- Bid Opener 1
- Bid Opener 2
- Technical Evaluator 1
- Technical Evaluator 2
- Technical Evaluator 3
- Commercial Evaluator 1
- Commercial Evaluator 2
- Committee Chair
- Committee Secretary
- Award Approver
- Legal/Contract Manager
- Business Contract Owner
- PO Issuer
- Goods Receiver
- Service Entry/BU Representative
- Vendor Performance Owner
- Guardian
- Closeout Approver
- Auditor
- System Administrator
- Procurement Committee members
- Executive Procurement Committee members
- CEO, COO and CFO if those authorities are implemented.

For each user populate:

- name;
- synthetic email;
- company;
- department;
- title;
- timezone;
- language;
- role assignments;
- assignment scope;
- valid-from/to dates;
- manager/department-head relationship where supported;
- portal/internal classification.

Create at least:

- one active delegation;
- one expired delegation;
- one user with a legitimate multi-role combination;
- one SoD-conflicting assignment that is rejected or visibly flagged;
- one task available to claim;
- one claimed task;
- one delegated task;
- one overdue task.

## 6. Vendor portfolio

Create at least eight synthetic vendors with meaningfully different profiles.

### Vendor A — Strategic, fully qualified

- Saudi registered;
- strong performance;
- complete current documentation;
- relevant categories;
- high local content;
- active framework agreement;
- no restrictions;
- valid portal user/contact.

### Vendor B — Preferred, fully qualified

- competitive pricing;
- good technical history;
- valid qualification;
- no framework;
- valid portal user/contact.

### Vendor C — Standard, fully qualified

- eligible for transactional use;
- limited engagement history;
- valid portal user/contact.

### Vendor D — Qualification expiring soon

- otherwise eligible;
- at least two documents near expiry;
- visible warning but not falsely expired.

### Vendor E — Restricted/quarantined

- documented synthetic restriction;
- not invitable;
- prior performance or compliance issue;
- evidence and authority record where the current implementation supports it.

### Vendor F — International vendor

- applicable foreign registration;
- MISA/non-applicability logic represented;
- foreign currency;
- non-Saudi subcontractor/local-outreach scenario where supported.

### Vendor G — Sole-source capability

- unique technical/IP capability;
- complete qualification;
- used only in a governed sole-source scenario;
- documented justification and required approvals.

### Vendor H — Underperforming

- prior NCRs;
- completed low performance evaluation;
- active improvement plan;
- future-award risk visible.

For every vendor populate, where models support it:

- legal/trading name;
- synthetic registration number;
- partner/vendor/portal linkage;
- category coverage;
- qualification status;
- policy tier;
- performance rating/classification;
- contacts;
- addresses;
- tax/VAT/Zakat status;
- CR/MISA;
- Nitaqat/Saudization;
- UBO/COI;
- anti-bribery and Vendor Code acknowledgement;
- certifications;
- insurance;
- bank-related placeholders only if required and safely synthetic;
- document issue/expiry dates;
- restriction history;
- scorecards;
- improvement plans;
- framework/contract history;
- portal credentials;
- communication preferences.

Never use a real company registration, bank account, person or email domain.

## 7. Committees and reviewers

Create complete committee templates and instantiated committees.

At minimum:

- Technical Evaluation Committee;
- Commercial Evaluation Committee;
- Procurement Committee;
- Executive Procurement Committee if implemented;
- reusable reviewer pool/list;
- external technical reviewers.

For each evaluation committee populate:

- name/type;
- chair;
- secretary;
- members;
- member role;
- weights;
- quorum;
- voting rights;
- reviewer assignments;
- COI declaration status;
- recusal/replacement example;
- due dates;
- completion state;
- vote/decision reason;
- conditions;
- supporting evidence.

Create at least one external reviewer portal persona with:

- synthetic email;
- token/assignment;
- assigned criteria only;
- no commercial-price access;
- completed technical review;
- one incomplete review in another scenario.

## 8. Policy and configuration prerequisites

Ensure the dataset uses an active and internally consistent configuration:

- one active policy/config version per scope;
- workflow definition/stages;
- workflow routes;
- procurement playbooks;
- spend classification;
- category packages;
- approval matrices;
- standing delegates;
- SoD rules;
- sourcing thresholds;
- minimum-vendor requirement;
- evaluation templates;
- T1-T9 technical criteria;
- C1-C5 commercial criteria;
- technical pass mark of 70;
- combined 60/40 weighting;
- committee templates;
- budget policy/mode;
- financial dimensions;
- notification/SLA rules;
- contract requirement matrix;
- vendor KPI templates;
- exception categories;
- emergency/Guardian rules.

Do not silently activate incomplete or legacy configuration. Validate:

- no approval-band gaps or overlaps;
- weights total 100%;
- exact threshold boundaries;
- referenced roles/groups exist;
- routes resolve;
- required documents resolve;
- applicable scorecard is pinned;
- configuration effective dates cover the transactions.

Where a policy-required capability is not implemented, do not fabricate it.
Create a clearly labelled blocked or expected-failure scenario and document
the gap.

## 9. Budget and financial data

Create:

- active budget period/version;
- budget lines for all scenario coordinates;
- planned values;
- existing commitments/reservations;
- available balances;
- GL mappings;
- enabled financial dimensions;
- static/dynamic dimension rules;
- cost strings;
- budget validation policy;
- external-budget confirmation example;
- pending and approved budget evidence;
- budget transfer example if supported.

Use realistic SAR amounts and ensure balances reconcile.

At minimum demonstrate:

- sufficient budget;
- insufficient budget/block;
- external confirmation;
- budget reservation;
- reservation consumption at PO;
- reservation release at cancellation/closure;
- one budget exception requiring the implemented authority.

## 10. Mandatory full-cycle scenarios

Create the following connected scenarios. Each must have a written narrative,
record-reference index, expected policy route and validation result.

### Scenario 1 — Low-value framework/call-off

Purpose:

- simplest compliant happy path;
- existing qualified strategic vendor;
- existing valid framework;
- value below SAR 100,000 excluding VAT.

Include:

- complete PR;
- catalogue line;
- dimensions;
- scope;
- budget;
- business approval;
- framework assessment;
- award/call-off basis;
- contract coverage;
- PO;
- vendor acknowledgement;
- delivery/receipt;
- invoice-status visibility;
- performance/closure where applicable.

### Scenario 2 — SAR 100,000 boundary

Purpose:

- prove exact threshold behavior;
- competitive RFQ/RFP route as configured;
- no accidental “less than 100k” treatment.

Include at least three qualified vendors and complete approval evidence.

### Scenario 3 — Mid-value competitive RFP

Use a realistic amount such as SAR 750,000 excluding VAT.

Include:

- detailed event/service scope;
- at least four considered vendors;
- three or more eligible invited vendors;
- BU shortlist endorsement;
- Procurement approval;
- released tender;
- portal invitations;
- vendor accept/decline responses;
- clarifications;
- addendum;
- three complete bid submissions;
- sealed technical/commercial envelopes;
- formal opening evidence;
- M1-M5 status where implemented;
- technical committee;
- commercial committee;
- external reviewer;
- moderation case;
- technical threshold result;
- C1-C5 commercial scoring;
- calculated 60/40 combined ranking;
- recommendation;
- award approval;
- outcome notifications where implemented;
- contract assessment;
- PO;
- delivery/SCC;
- vendor performance;
- closure.

### Scenario 4 — Over SAR 1,000,000 competitive RFP

Use an amount such as SAR 4,650,000 excluding VAT.

Include:

- detailed scope;
- higher-value authority route;
- budget confirmation/reservation;
- Procurement Committee or relevant DoA;
- complete tender/evaluation/award;
- formal contract if other triggers require it;
- milestones;
- partial receipts;
- PO amendment/change impact;
- final closure.

### Scenario 5 — Formal-contract trigger

Use an amount exceeding SAR 5,000,000 or a duration exceeding 12 months.

Include:

- award;
- contract-required assessment;
- business, Legal and Finance reviews;
- Juro status mapping/simulated signed confirmation;
- signature gate;
- PO readiness;
- framework/multi-event/recurring attributes as relevant.

### Scenario 6 — Governed single/sole-source deviation

Use a value above SAR 100,000.

Include:

- unique-capability vendor;
- requester explanation;
- Procurement assessment;
- market validation;
- single versus sole distinction;
- Head of Procurement approval;
- CEO escalation if the amount exceeds SAR 1,000,000 and that authority is
  implemented;
- complete evidence;
- no fake competition.

### Scenario 7 — Fewer than three vendors

Include:

- market with only two viable qualified vendors;
- documented reason;
- benchmark/prevailing-market evidence;
- Head of Procurement approval;
- tender release only after the exception is approved.

### Scenario 8 — Emergency procurement

Include:

- unplanned operational/safety/reputation trigger;
- timestamp;
- emergency justification;
- fast-track request;
- HoP approval within 24 hours;
- Guardian alert;
- Procurement Committee ratification;
- post-use review;
- breach/overdue version as a separate expected-failure record.

### Scenario 9 — Policy exception category

Use a valid policy exception such as an approved subscription, government fee
or utility scenario.

Demonstrate that the exception changes competition requirements but does not
remove:

- budget;
- approvals;
- documentation;
- contract/PO requirement where applicable;
- audit trail.

### Scenario 10 — Vendor qualification failure

Include a vendor failing or missing a mandatory criterion:

- expired CR/MISA;
- missing Nitaqat;
- missing VAT/Zakat;
- COI issue;
- anti-bribery/Vendor Code failure.

The vendor must be blocked at the appropriate gate rather than manually marked
successful.

### Scenario 11 — Restricted vendor

Attempt to invite or award Vendor E.

Expected result:

- blocked;
- clear policy reason;
- appropriate audit/Guardian evidence;
- no downstream award/PO.

### Scenario 12 — Technical evaluation moderation

Create evaluator scores with variance sufficient to trigger moderation.

Preserve:

- original scores;
- moderator action;
- reason;
- final result;
- audit history.

### Scenario 13 — Recommendation override

Where implemented:

- system ranks Vendor A first;
- requesting department proposes Vendor B;
- override reason;
- higher approval;
- accepted and rejected variants.

If not implemented, build an expected-failure/readiness scenario and document
the missing capability rather than editing award fields.

### Scenario 14 — PO change/amendment

Include:

- price increase;
- scope change;
- delivery-date impact;
- budget impact;
- contract impact;
- reapproval threshold;
- fundamental-change/new-PR case;
- cancellation/teardown example.

### Scenario 15 — Goods receipt and NCR

Include:

- partial delivery;
- accepted quantity;
- rejected quantity;
- inspection evidence;
- NCR;
- vendor response;
- corrective action;
- reinspection;
- final acceptance.

### Scenario 16 — Service completion

Include:

- milestones;
- BU confirmation;
- Procurement-issued SCC where the current implementation permits;
- rejected/rectification example;
- final-payment readiness.

### Scenario 17 — Vendor performance

Include:

- two evaluators;
- COI declarations;
- post-event scorecard;
- HoP review;
- five-band rating where implemented;
- vendor notification;
- vendor response/dispute;
- improvement plan for Vendor H;
- annual scorecard;
- renewal/award impact.

### Scenario 18 — Critical failure

Use a synthetic safety incident, data breach, fraud or complete-delivery
failure.

Include:

- incident evidence;
- immediate quarantine/alert as implemented;
- HoP decision;
- investigation;
- corrective action;
- reinstatement or continued restriction;
- future-invitation impact.

### Scenario 19 — Subcontracting

Only implement this transactionally if the subcontracting engine exists.

When it exists, include:

- tender declaration;
- 25% HoP approval;
- cumulative 38% Procurement Committee approval;
- 55% blocked/Executive Committee exception;
- non-Saudi/local-outreach evidence;
- actual-use confirmation;
- undeclared/substituted subcontractor breach;
- performance impact.

If the engine is not yet implemented:

- create source documents and a clearly labelled blocked demonstration record;
- do not pretend free text or an attachment is a policy-compliant approval;
- reference `docs/CLAUDE_SUBCONTRACTING_POLICY_ENGINE_PROMPT.md`.

### Scenario 20 — Complete closure

Include:

- business need;
- sourcing decision;
- vendors/invitations/bids;
- evaluations;
- approvals;
- award;
- contract/PO;
- receipt/SCC;
- invoice status;
- performance evaluation;
- exceptions/corrective actions;
- final reconciliation;
- released reservation;
- immutable closure pack.

Also include one incomplete closure that is correctly blocked with a useful
missing-record list.

## 11. Tender and bid detail

For the main competitive scenario, create at least three complete vendor
responses with meaningfully different strengths:

### Bidder A

- strongest technical score;
- mid-range price;
- high local content;
- complete evidence.

### Bidder B

- lowest price;
- lower but passing technical score;
- acceptable commercial terms;
- complete evidence.

### Bidder C

- innovative approach;
- highest price;
- one clarification;
- one technical score variance requiring moderation;
- complete mandatory qualification.

Populate:

- response answers;
- technical narrative;
- cost lines;
- quantities;
- durations;
- unit prices;
- direct/indirect costs;
- taxes;
- true-cost rollups;
- commercial terms;
- local content;
- pricing clarity;
- value-added proposal;
- attachments;
- submission timestamps;
- hashes/seals;
- acknowledgement.

Do not use identical or obviously placeholder bid values.

## 12. Evaluation detail

Use the policy scorecard:

### Technical

- T1 Relevant Experience — 20
- T2 Technical Approach — 20
- T3 Staff Expertise — 15
- T4 HSE — 15
- T5 Certification — 5
- T6 Quality — 10
- T7 Customer Service — 5
- T8 Sustainability/ESG — 5
- T9 Scalability — 5

Technical pass: 70/100.

### Commercial

- C1 Price Competitiveness — 60
- C2 Commercial Terms — 10
- C3 Saudization/Local Content — 10
- C4 Pricing Clarity — 10
- C5 Strategic Value — 10

Final weighting:

- Technical 60%
- Commercial 40%

Create mathematically verifiable scores and a validator that independently
recomputes:

- criterion totals;
- committee totals;
- pass/fail;
- commercial score;
- combined score;
- rank;
- recommendation.

If the current engine does not calculate C2-C5 correctly, the validator must
fail and report the known implementation gap. Do not force the expected final
state through data manipulation.

## 13. Documents and attachments

Generate clearly synthetic but realistic dummy documents:

- business justification;
- BAU and Event SOW;
- specifications/BoQ;
- delivery schedule;
- cost estimate;
- budget evidence;
- market assessment;
- shortlist endorsement;
- RFQ/RFP;
- tender release approval;
- vendor bids;
- clarification/addendum;
- COI declarations;
- technical report;
- commercial report;
- final recommendation;
- award approval;
- LOI/notifications where implemented;
- contract and review evidence;
- insurance/guarantees;
- PO;
- delivery note;
- GRN;
- SCC;
- NCR/corrective action;
- vendor scorecard;
- improvement plan;
- closure reconciliation.

Each file should:

- state “SYNTHETIC DEMONSTRATION DATA — NOT FOR COMMERCIAL USE”;
- use no real signatures or identities;
- have meaningful content, not a blank page;
- use deterministic filenames;
- be attached through the controlled document mechanism;
- have type, owner, date, version and related-record metadata;
- satisfy file requirements without concealing missing structured data.

## 14. Field-completeness requirement

Build a validator that inspects every seeded record and classifies every field:

- populated;
- computed/populated by system;
- intentionally inapplicable;
- intentionally unavailable at this lifecycle stage;
- confidential and populated but not shown to the validating role;
- missing and erroneous.

At minimum validate:

- required ORM fields;
- fields visible on key forms;
- policy-required fields;
- route/playbook inputs;
- approval resolution inputs;
- document slots;
- monetary/currency/tax fields;
- dates/deadlines;
- owners/roles;
- relationships;
- state-dependent fields;
- portal contacts;
- evaluation and score fields;
- delivery/closure evidence.

The demo build must fail if a required or policy-required field is missing.

Do not populate:

- technical metadata users should never edit;
- computed fields directly;
- decision fields before the decision action;
- future-state evidence prematurely.

## 15. Relationship-integrity validation

Validate:

- PR ↔ lines ↔ catalogue/category;
- PR ↔ workflow instance/stage;
- PR ↔ approvals/tasks/timeline;
- PR ↔ budget validation/reservation;
- PR ↔ sourcing case/playbook/route;
- sourcing ↔ framework/shortlist;
- PR/sourcing ↔ tender/invitations;
- invitation ↔ vendor/portal identity;
- tender ↔ bids/clarifications/addenda;
- tender ↔ evaluation/committees/assignments/scores;
- evaluation ↔ ranking/recommendation;
- award ↔ vendor/bid/evaluation;
- award ↔ contract;
- contract ↔ Juro/framework/subcontractor where implemented;
- award/contract ↔ PO/readiness;
- PO ↔ delivery/receipt/NCR/change;
- delivery ↔ SCC/GRN;
- vendor ↔ scorecard/improvement/restriction;
- transaction ↔ documents/audit/comments/timeline;
- closure ↔ complete procurement file.

No orphaned transactional record is acceptable unless the scenario explicitly
tests orphan detection.

## 16. State/gate validation

For every scenario record, report:

- current state;
- how it reached the state;
- previous transition;
- responsible action/user;
- satisfied gates;
- unresolved blockers;
- expected next action;
- expected authority;
- whether the displayed status matches the underlying records.

Detect:

- direct state writes;
- approvals without a request/decision;
- released tender without minimum conditions;
- evaluation without valid bids;
- award without evaluation/approval;
- PO without readiness;
- SCC/closure without receipt evidence;
- completed performance task without evaluators;
- closure with missing records.

## 17. Role-access validation

For each persona, validate:

- expected landing page;
- visible Command Center workspaces;
- visible menus/actions;
- readable records;
- writable fields;
- available buttons;
- direct URL/RPC denials;
- confidential fields hidden;
- assigned My Work tasks;
- portal isolation.

Include negative tests:

- requester cannot read commercial bids;
- technical evaluator cannot read commercial prices;
- vendor cannot read another vendor's bid;
- external reviewer sees only assigned criteria;
- receiver cannot issue PO;
- buyer cannot satisfy final approval merely as maker;
- auditor cannot edit;
- system administrator does not silently count as a business approver in a
  production-style flow.

## 18. Data dates and lifecycle spread

Use dates relative to a deterministic demo anchor date or safely computed from
the current date.

Populate records across:

- due today;
- overdue;
- future;
- completed;
- expiring soon;
- expired;
- active;
- returned;
- rejected;
- cancelled;
- blocked;
- awaiting external action.

Avoid a demo database where every record is in Draft or Completed.

## 19. Command Center and page population

Ensure the dataset makes the five-workspace design meaningful:

### Buy Something

- reusable baskets/templates;
- catalogue suggestions;
- framework suggestion;
- incomplete draft;
- complete draft;
- expected policy preview.

### My Work

- due approval;
- overdue evaluation;
- claimable task;
- delegated task;
- Finance clearance;
- contract review;
- receipt;
- vendor scorecard;
- emergency ratification.

### My Requests

- draft;
- submitted;
- returned;
- sourcing;
- evaluation;
- contracted;
- PO issued;
- delivered;
- closed;
- rejected/cancelled.

### Procurement Cases

- route assessment;
- framework case;
- RFQ/RFP;
- released tender;
- open bidding;
- closed bidding;
- evaluation;
- award approval;
- blocked case;
- exception case.

### Suppliers & Contracts

- qualified vendors;
- expiring qualification;
- restricted vendor;
- active framework;
- formal contract;
- expiring contract;
- unsigned contract;
- delivery/NCR;
- performance evaluation;
- improvement plan;
- subcontracting data only where the engine supports it.

## 20. Idempotency and cleanup

Every synthetic record must have:

- stable external ID or deterministic lookup key;
- clear demo prefix/tag;
- update/reconcile behavior;
- safe cleanup classification.

Provide:

- build command;
- validate command;
- reset/rebuild command;
- selective scenario rebuild;
- cleanup command that removes only identified synthetic records.

Never use a broad delete against the database.

Before cleanup, verify resolved record IDs and demo markers.

## 21. Implementation sequencing

Deliver in batches:

### Batch 1 — configuration and master data

- organization;
- users/roles;
- spend/category/catalogue;
- finance/budget;
- policy routes/matrices/templates;
- vendor profiles.

### Batch 2 — requests and approvals

- PR scenarios;
- scope/documents;
- workflow;
- approvals/tasks;
- budget.

### Batch 3 — sourcing and tender

- sourcing cases;
- framework;
- shortlists;
- tenders;
- invitations;
- portal vendor responses;
- clarifications/addenda/bids.

### Batch 4 — evaluation and award

- committees;
- reviewers;
- scores;
- moderation;
- ranking;
- recommendations;
- award decisions.

### Batch 5 — contract through closure

- contracts/Juro state;
- POs;
- changes;
- delivery;
- GRN/SCC/NCR;
- performance;
- closure.

### Batch 6 — portals, UI and validation

- vendor/reviewer personas;
- role worklists;
- Playwright walkthrough;
- screenshots;
- completeness/integrity/access reports.

Each batch must be independently validated and must not corrupt prior demo
data.

## 22. Required reports

Generate:

- `DEMO_DATA_RECORD_INDEX.md`
- `DEMO_SCENARIO_MATRIX.md`
- `DEMO_FIELD_COMPLETENESS.md`
- `DEMO_RELATIONSHIP_INTEGRITY.md`
- `DEMO_GATE_VALIDATION.md`
- `DEMO_ROLE_ACCESS.md`
- `DEMO_POLICY_CONFORMANCE.md`
- `DEMO_KNOWN_LIMITATIONS.md`
- `DEMO_WALKTHROUGH.md`

Include clickable references or stable Odoo URLs where possible.

## 23. Acceptance criteria

The demonstration data is accepted only when:

1. Every required scenario is represented.
2. Every scenario is relationally complete.
3. Mandatory/policy fields are populated or explicitly classified as
   intentionally inapplicable.
4. State transitions were performed through real actions.
5. Approval and gate evidence exists.
6. At least three vendors participate in the main competitive tender.
7. Technical and commercial committees have complete assignments and reviews.
8. Evaluation arithmetic is independently verified.
9. Award, contract, PO, delivery, performance and closure are connected.
10. Negative/blocked scenarios fail for the correct reason.
11. Vendor and reviewer portals have realistic isolated data.
12. My Work and all five Command Center workspaces contain meaningful records.
13. The seed is idempotent.
14. Cleanup targets only synthetic records.
15. Full automated tests pass or baseline/delta failures are documented.
16. Playwright evidence covers the complete main happy path and critical
    exception paths.
17. No policy gap is disguised by fake final-state data.

## 24. First response required

Your first response must contain:

1. the current reusable demo-data assets you found;
2. the proposed scenario/reference naming convention;
3. the model and record-count estimate by batch;
4. policy-required capabilities that are not currently implemented;
5. the smallest safe first batch;
6. the exact commands/tests you will use;
7. any consequential decisions that require confirmation.

Do not begin bulk record creation until the inventory, scenario matrix and
known capability gaps have been reviewed.

---
