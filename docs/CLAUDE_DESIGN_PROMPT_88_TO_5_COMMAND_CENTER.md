# Claude Design Prompt — BEAST PROC “88 to 5” Command Center

Copy the prompt below into Claude from the root of the BEAST PROC repository.

---

## Prompt

You are working in the BEAST PROC repository, an Odoo 14 Enterprise procurement platform for MDLBEAST.

Your objective is to redesign the user experience from **88 user-visible menu actions into five role-aware primary workspaces**, without weakening, bypassing or duplicating the existing procurement controls.

The five primary workspaces are:

1. **Buy Something**
2. **My Work**
3. **My Requests**
4. **Procurement Cases**
5. **Suppliers & Contracts**

These may be presented as sections of a role-aware **Command Center**. Reporting, Audit and Configuration remain available as restricted utilities, not daily primary workspaces.

### First: inspect before designing

Before proposing or implementing changes, read:

- `HANDOFF.md`
- `Procurement Policy.docx`
- `docs/CPO_POLICY_AUTOMATION_ARCHITECTURE_REVIEW_2026-07-23.md`
- `docs/UI_EVERY_PAGE_ONE_WEEK_REPORT_2026-07-23.md`
- `docs/UIUX_VISUAL_REPORT.md`
- `docs/FLOW_ONE_PAGE_PLAN.md`
- `docs/CONFIG_AUTHORITY.md`
- `docs/PR_HUB_BLAST_RADIUS.md`
- `docs/handoff/TICKET_DIGEST.md`
- all custom `beast_proc_*` manifests;
- the existing menus, actions, views, ACLs and record rules;
- existing UI screenshot evidence under `docs/uiux/`;
- existing Playwright/UI tools under `tools/`.

Enumerate the current BEAST PROC menus from the live database or XML definitions and reconcile them against the 88-page register in the UI report.

Do not assume a screen is redundant merely because its name is technical. Determine:

- which business control it performs;
- which roles use it;
- whether it belongs in a primary workspace;
- whether it should be embedded contextually;
- whether it should remain an admin utility;
- whether it is a confirmed legacy surface.

### Critical operating constraints

1. **Policy is the highest authority.** Usability improvements cannot remove required approvals, evidence, segregation of duties, confidentiality or auditability.
2. **The workflow engine remains the sole PR state mutator.**
3. **Do not change PR stage codes** as part of this UX program.
4. **Do not delete underlying models in the first iteration.** Hide, redirect or embed actions first. Model retirement requires data migration and separate approval.
5. **Do not create a second workflow, approval, notification, document, reporting or task engine.**
6. **Reuse existing models and actions.** The five workspaces are orchestration and presentation over current capabilities.
7. **Configuration remains configuration-driven.** Do not hard-code approvers, thresholds, stages, scorecards or recipients.
8. **Server-side authorization is mandatory.** Hiding a menu or button is not a security control.
9. **Preserve tender confidentiality.** Requesters, technical evaluators and external reviewers must not gain unauthorized commercial or bidder information.
10. **Recommendations are explainable and never auto-approve or auto-award.**
11. Every visible action must work or be explicitly labelled unavailable in the current environment.
12. Retain the established BEAST visual language and Odoo-native components unless a custom component materially improves the workflow.

### UI architecture direction — clean BEAST experience over Odoo

Do not make the five primary workspaces look like ordinary Odoo list/form
screens merely because Odoo is the backend.

Use a **hybrid application architecture**:

- Odoo remains the system of record, workflow engine, ORM, access-control
  layer, audit store and integration platform.
- Build the Command Center and the five primary workspaces as polished custom
  Owl/client-action experiences inside the authenticated Odoo web application.
- Reuse Odoo RPC/model methods and existing business actions. Do not reproduce
  policy logic in JavaScript.
- Retain native Odoo forms as advanced/detail screens behind an **Open Full
  Record** action where rebuilding every administrative field would add risk
  without improving normal work.
- Configuration, audit and rare exception-management screens may remain
  well-styled native Odoo views because they are not the daily user experience.

Do **not** build a separate React/Vue/headless application in the first
delivery unless a separately approved architecture decision covers:

- authentication/SSO and session management;
- CSRF and API security;
- record rules and field-level confidentiality;
- activity, chatter, attachment and audit behavior;
- portal coexistence;
- deployment, versioning and rollback;
- accessibility and browser support;
- a materially longer delivery schedule.

The first release should feel like a purpose-built procurement product while
remaining technically inside Odoo.

### Visual direction

Aim for a calm, modern, highly legible enterprise interface:

- minimal persistent navigation;
- generous but efficient spacing;
- clear typography and hierarchy;
- neutral surfaces with restrained BEAST brand accents;
- one dominant action per state;
- compact, readable worklists rather than oversized cards;
- progressive disclosure instead of long forms;
- consistent status chips and risk colors;
- contextual side panels/drawers for task decisions;
- skeleton loading states rather than blank pages;
- helpful empty states;
- responsive desktop-first layouts;
- accessible focus, contrast and keyboard operation.

Avoid:

- the standard Odoo purple/plum visual identity;
- crowded top bars;
- duplicated breadcrumbs, statusbars and journeys;
- excessive tabs;
- multiple competing primary buttons;
- giant KPI tiles that hide operational work;
- exposing model names, XML IDs, T-codes or engine terminology;
- decorative dashboards without drill-through;
- custom components that duplicate an already adequate Odoo control.

Create a small BEAST design system before building screens:

- color, typography, spacing, radius, shadow and density tokens;
- buttons, inputs, status/risk chips and alerts;
- command-center tile;
- attention item;
- worklist/table;
- task drawer;
- journey;
- readiness checklist;
- document/evidence item;
- policy explanation;
- empty/loading/error states.

Use these shared components across all five workspaces. Do not style each page
independently.

### Delivery boundary for the one-week pilot

For a one-week deadline, implement a visually polished shell and the highest
frequency vertical slice:

1. Command Center navigation and role-aware landing;
2. Buy Something guided intake;
3. My Work list and task drawer;
4. My Requests tracker;
5. a Procurement Case overview that links to existing detailed sourcing,
   tender, evaluation and award records;
6. a Supplier/Contract overview that links to existing detailed records.

The deeper case sections can initially open existing Odoo forms. Replace them
incrementally after the pilot based on usage and visual review.

### Known environment issue to verify first

The previous review found:

- intermittent connection resets while serving the large Odoo backend JavaScript asset bundles;
- blank backend pages as a result;
- an `odoo.conf` path referencing `Beast Proc` instead of `Beast Proc Copy`;
- internal administrator login redirecting to `/vendor`.

Before doing visual implementation:

1. confirm which repository, commit and database the live server is running;
2. confirm that authenticated `/web` loads reliably in a clean browser profile;
3. correct role-specific landing destinations;
4. do not treat blank transitional screenshots as page-specific UI defects.

If the runtime is not aligned with the repository, stop implementation and report the exact mismatch.

---

# A. Command Center

Build one role-aware Command Center that answers:

- What must I do?
- What am I waiting for?
- What is at risk?
- Where do I start?

## Persistent header

Provide:

- global search across PR, procurement case, tender, vendor, contract and PO references;
- permission-aware Create action;
- notifications;
- current role or “Working as” context;
- company, department and event scope where applicable;
- contextual Help/Policy guidance;
- user profile.

## Role-aware summary

Show only meaningful measures for the current role:

- actions due today;
- overdue actions;
- requests waiting on others;
- policy exceptions requiring attention;
- active-work value;
- average completion time.

Every tile must drill into the exact filtered records behind the number.

## Urgent attention panel

Support:

- overdue approval;
- uncleared budget;
- tender deadline approaching;
- fewer than three qualified vendors;
- bid-opening discrepancy;
- expiring contract, insurance or vendor document;
- blocked PO;
- late delivery;
- overdue emergency ratification;
- unapproved subcontractor;
- incomplete closure file.

Each alert must show:

- record/reference;
- problem;
- policy basis;
- responsible person;
- due date;
- direct action.

## Role landing behavior

Configure:

| Role | Default Command Center focus |
|---|---|
| Requester | Buy Something, My Requests, requester corrections |
| Department Head | Business approvals and department requests |
| Procurement Buyer | Procurement Cases, deadlines and blockers |
| Category Manager | Category pipeline, frameworks, supplier performance and aggregation |
| Finance | Funding clearances, exceptions, transfers and reconciliation |
| Technical/Commercial Evaluator | Assigned evaluations only |
| Legal/Contract Manager | Contract reviews, signatures and expiries |
| Receiver/BU Representative | Deliveries requiring inspection or confirmation |
| Vendor Performance Owner | Qualification, performance and improvement plans |
| Head of Procurement | high-value approvals, exceptions, compliance, bottlenecks and savings |
| Auditor/Guardian | exceptions, breaches, overrides and completeness |
| Vendor | Vendor Portal |
| External Reviewer | My Reviews portal |

Internal roles must never land on the Vendor Portal.

---

# B. Workspace 1 — Buy Something

Rename and redesign Create PR as **Buy Something**.

## Entry choices

Provide plain-language choices:

- Buy goods
- Engage a service
- Event-related requirement
- Use an existing contract/framework
- Emergency requirement
- Request a new catalogue item

Do not initially ask the requester to choose RFQ, RFP, tender, single source or sole source. The sourcing engine recommends the method.

## Guided steps

### 1. Need

Capture:

- need description;
- business justification;
- goods/services;
- catalogue item/category;
- quantity/UoM;
- estimated price/currency;
- need-by date;
- delivery location;
- event/project.

Provide:

- catalogue suggestions;
- similar prior requests;
- framework coverage;
- duplicate/open-demand alerts;
- reusable baskets/templates.

### 2. Scope

Dynamically collect:

- deliverables;
- acceptance criteria;
- milestones;
- service levels;
- quantities/frequency;
- responsibilities;
- dependencies;
- pricing assumptions;
- event logistics, safety and resource plans where relevant.

Generate or maintain the controlled scope package/SOW from this data. Do not force a first-time requester to assemble policy sections manually if structured data can produce them.

### 3. Funding and coding

Derive where possible:

- department;
- cost center;
- event/project;
- GL account;
- financial dimensions;
- budget availability;
- value excluding VAT;
- VAT;
- value including VAT.

If financial coding cannot be derived, create a Finance task rather than exposing technical accounting configuration to the requester.

### 4. Supplier context

Ask:

- Is there an existing supplier?
- Did a supplier help define the requirement?
- Is only one supplier believed capable?
- Is this recurring?
- Is there an existing agreement?
- Is it an emergency?
- Is subcontracting expected?

These answers inform controls. They do not let the requester bypass the recommended method.

### 5. Review and submit

Show:

- recommended purchasing approach;
- policy basis;
- required documents;
- expected competition;
- expected approvals;
- estimated lead time;
- budget result;
- missing information;
- responsible Procurement owner.

Actions:

- Submit Request
- Save Draft
- Send for Input
- Cancel Draft

After submission, transition naturally into My Requests without exposing technical administration.

---

# C. Workspace 2 — My Work

Create a universal task and decision inbox over the existing task, approval, evaluation, receipt and review mechanisms.

Do not create another task model unless an existing technical limitation is proven and documented.

## Tabs

- Due Today
- Overdue
- Upcoming
- Waiting/Blocked
- Available to Claim
- Delegated
- Completed by Me

## Supported tasks

Include:

- business approval;
- budget clearance/exception;
- shortlist endorsement;
- tender-release approval;
- bid opening;
- technical/commercial evaluation;
- committee vote;
- award decision;
- contract review;
- PO issuance;
- receipt/inspection;
- service completion;
- vendor scorecard;
- restriction/suspension decision;
- emergency ratification;
- breach investigation;
- subcontractor approval;
- returned-request correction.

## Worklist information

Show:

- priority;
- action required;
- reference;
- concise subject;
- value;
- stage;
- due date/SLA;
- waiting time;
- assignment/claim status;
- policy reason.

## Task detail

Show enough evidence to decide:

- request summary;
- value/budget;
- relevant supplier;
- relevant documents;
- prior decisions;
- evaluation/recommendation summary;
- policy rule;
- conflicts/exceptions;
- timeline.

Task-specific actions:

- Approve
- Return for Correction
- Reject
- Claim/Release
- Delegate
- Request Clarification
- Declare Conflict and Recuse
- Open Full Record

Return/rejection must require a reason, correction instruction, owner and return destination.

Managers additionally receive team workload, unassigned work, absence/delegation risk and SLA bottlenecks.

---

# D. Workspace 3 — My Requests

Build a requester-facing tracker that eliminates status-chasing email.

## Tabs

- Drafts
- Submitted
- Waiting on Me
- In Progress
- Delivered
- Closed
- Returned/Rejected

## List

Show:

- reference;
- need/title;
- event/project;
- value;
- submission date;
- current phase;
- current owner;
- next action;
- expected completion;
- risk/status.

## Request page

Header:

- reference;
- title;
- amount;
- current phase;
- expected completion;
- current owner;
- next required action.

Use one simplified journey:

- Request
- Business Approval
- Budget
- Procurement Assessment
- Sourcing/Tender
- Evaluation/Award
- Contract/PO
- Delivery
- Closure

Do not show both a full horizontal statusbar and a full vertical journey. Select one primary progress visualization.

Requester-visible sections:

- Request and Items
- Scope and Documents
- Approvals
- Budget Summary
- Procurement Progress
- Awarded Supplier, when disclosure is permitted
- PO Status
- Delivery/Receipt
- Issues/Corrections
- Timeline/Messages

Requester actions:

- Edit Draft
- Provide Information
- Upload Evidence
- Respond to Return
- Cancel Request
- Confirm Delivery
- Report a Problem
- Request Amendment
- Message Procurement

Protect:

- confidential shortlist;
- unopened bids;
- competitors' commercial data;
- internal evaluation deliberations;
- investigation/restriction intelligence;
- other departments' records.

Use understandable status messages even when details are confidential.

---

# E. Workspace 4 — Procurement Cases

Create one source-to-award workspace over Sourcing, Tender, Bidding, Evaluation and Award.

Do not merge the domain models in this UX iteration. Orchestrate them through their existing relations and actions.

## Portfolio view

Filters:

- My Cases
- Category
- Buyer
- Department
- Event
- Method
- Phase
- Value Band
- Risk
- Deadline
- Exception
- Framework Opportunity

Columns:

- case reference;
- request;
- category;
- ex-VAT value;
- buyer;
- method;
- competition health;
- current phase;
- next milestone;
- deadline;
- blocker;
- policy status.

Alerts:

- unassigned approved PR;
- overdue sourcing assessment;
- fewer than three vendors;
- qualification expiry;
- tender deadline;
- bid deadline;
- incomplete evaluation;
- quorum risk;
- award approval;
- contract/PO blocker.

## Case sections

### Overview

- linked PR;
- need;
- category;
- value excluding VAT;
- buyer/category manager;
- policy version;
- recommended method;
- approved deviation;
- next action/deadline;
- competition status.

### Strategy

- route recommendation and calculation basis;
- framework coverage;
- market assessment;
- single/sole-source justification;
- minimum vendors;
- timetable;
- evaluation methodology;
- committee requirements;
- document requirements;
- strategy approval.

### Vendor Shortlist

Per vendor:

- qualification;
- policy tier;
- performance rating;
- restriction/quarantine;
- document expiry;
- local content;
- conflict;
- prior performance;
- framework status;
- shortlist decision.

Require distinct BU endorsement and Procurement approval. Formalize the fewer-than-three-vendor exception.

### Tender

- scope/RFP/RFQ;
- operational addendum;
- cost sheet;
- response requirements;
- immutable evaluation snapshot;
- deadlines;
- invitations;
- release approval;
- addenda.

### Bids and Clarifications

- invited/accepted/declined/submitted counts;
- portal clarification log;
- equal-distribution/broadcast controls;
- addendum acknowledgements;
- sealed status;
- late status;
- bid-opening register.

Enforce technical/commercial confidentiality and the unlock sequence.

### Evaluation

- M1-M5 pass/fail;
- technical scoring;
- moderation;
- technical threshold;
- commercial C1-C5;
- evaluated true cost;
- combined ranking;
- evaluator COI;
- quorum/completeness;
- explainable calculation.

### Recommendation and Award

- system recommendation;
- buyer recommendation;
- lowest-cost comparison;
- justification for override/non-lowest decision;
- risk/performance/local-content/subcontracting summary;
- BAFO/split award;
- approval route;
- decision;
- outcome-notification status.

### Contract and PO Readiness

Summary:

- contract requirement;
- business/Legal/Finance reviews;
- signature;
- subcontractor approvals;
- budget reservation;
- PO readiness/issuance.

### Record

- documents;
- communications;
- approvals;
- exceptions;
- breaches;
- timeline;
- audit evidence.

---

# F. Workspace 5 — Suppliers & Contracts

Create a supplier-governance and contract-execution workspace.

## Landing sections

- Suppliers
- Qualifications Due
- Restricted/Quarantined
- Contracts
- Expiring Contracts
- Subcontracting Approvals
- Deliveries and Receipts
- Performance Evaluations
- Improvement Plans

## Supplier profile

### Summary

- identity;
- qualification;
- policy tier;
- performance rating;
- categories;
- Saudization/local content;
- restriction/quarantine;
- active contracts/exposure;
- expiries;
- category manager.

### Qualification

- CR/MISA;
- Nitaqat/Saudization;
- VAT/Zakat;
- licences/certificates;
- UBO;
- COI;
- anti-bribery/Vendor Code;
- insurance;
- expiry/history.

Protect banking and sensitive compliance information through field- and record-level access.

### Engagement history

- invitations;
- bids;
- awards;
- contracts;
- POs;
- deliveries;
- NCRs;
- cancellations/disputes.

### Performance

- post-event and annual evaluations;
- five-band rating;
- trend;
- critical failures;
- improvement plans;
- vendor responses;
- renewal eligibility.

### Restrictions

- reason;
- dates;
- authority;
- evidence;
- investigation;
- corrective action;
- reinstatement.

## Contract workspace

### Overview

- contract reference;
- supplier;
- related award/PR;
- agreement type;
- value/currency;
- term;
- owner;
- status;
- ceiling/consumption;
- expiry/renewal;
- Juro signature state.

### Reviews

- business owner;
- Legal;
- Finance;
- DoA signatory;
- conditions/open work.

### Commercial Terms

- pricing/rates;
- payment terms;
- liabilities;
- guarantees;
- insurance;
- SLAs;
- variations;
- renewal/termination.

### Subcontractors

Reserve this section for the separately governed subcontracting workstream.
Its complete policy, model, approval, portal, delivery, security, migration and
test design is defined in:

- `docs/CLAUDE_SUBCONTRACTING_POLICY_ENGINE_PROMPT.md`

The Command Center work must provide the integration points described there,
but must not implement a simplified free-text or attachment-only substitute.

### POs and Call-Offs

- PO reference/value;
- contract ceiling/headroom;
- pricing compliance;
- acknowledgement;
- amendments;
- delivery.

### Delivery and Receipt

- milestones;
- GRN/SCC;
- accepted/rejected quantities;
- NCR/corrective action;
- invoice readiness.

---

# G. Restricted utilities

Do not create a sixth ordinary-user workspace.

## Reporting utility

- My Reports
- CPO Command Center
- Compliance
- Financial/Supplier Analytics

## Audit/Oversight utility

- Audit Center
- Exception Register
- Breach Register
- Override Log
- Integration Monitor

## Configuration utility

- Policy Pack
- Workflow Designer
- Approval Matrix
- DoA Delegation
- SoD
- Playbooks
- Evaluation Templates
- Financial Rules
- SLA/Notifications
- Role Assignments

These must be role-gated and omitted from ordinary navigation.

---

# H. Existing-page disposition

Use the following rules:

## Keep as primary or portfolio pages

- My Launchpad/Command Center
- My Role Workspace
- My Requests/PR list
- Sourcing Workbench as Procurement Cases
- Tender Monitor within cases
- Evaluation Center within cases
- Award Center within cases
- Vendor Master & Qualification
- Contract Register
- PO Readiness
- Delivery/Receipt/Closure, contextualized
- Reporting Center for authorized roles

## Embed contextually

- Clear Budget
- New Item Request
- Access Request
- Master Data Request
- Scope Package
- Document Log
- Comments
- Committee Review
- Recommend Vendor
- PO Change
- Emergency Recovery Review
- Subcontractor Approval

## Admin utility only

- Configuration Versions
- Workflows/Designer
- Approval Matrix
- Delegations
- SoD
- Policy/Thresholds
- Role Assignments
- Playbooks
- Evaluation Templates
- Committees
- Financial Dimensions/Budget Policy
- T-Code Registry
- Error Codes
- SLA/Notifications
- Juro Status Map
- Integration/Execution Logs
- Semantic Datasets

## Hide/freeze as legacy or migration surfaces

- Migrate Legacy DoA Seed
- legacy Template Builder if it is still based on retired response templates;
- Field & Template Simulator tied to that legacy layer;
- separate Workflow Routes menu if routes are already fully managed in the designer;
- retired committee-survey configuration.

Before hiding a legacy action, prove which active records or flows still reference it.

---

# I. UX standards

1. Plain business language before technical terminology.
2. One dominant primary action per state.
3. Show next action, owner, due date and policy reason.
4. Use progressive disclosure.
5. Hide unavailable actions, but enforce authorization server-side.
6. Every validation message states:
   - problem;
   - policy basis;
   - responsible role;
   - exact corrective action.
7. Every empty state states:
   - why it is empty;
   - who can create the first item;
   - what the user should do next.
8. Avoid duplicate progress indicators.
9. Make confidential sections visibly classified and role-restricted.
10. Support keyboard operation, zoom, focus, contrast and screen-reader labels.
11. Prepare labels/layout for Arabic/RTL even if English is the first release.
12. Desktop enterprise is primary; agree tablet support explicitly.

---

# J. Access and security

Create a proposed access matrix for:

- Requester
- Department Head/delegate
- Buyer
- Category Manager
- Head of Procurement
- Finance Reviewer/Head of Finance
- Technical Evaluator
- Commercial Evaluator
- Bid Opener
- Committee Member/Chair
- Legal/Contract Manager
- PO Issuer
- Receiver/BU Representative
- Vendor Performance Owner
- Procurement Committee
- Executive Procurement Committee
- CEO/COO/CFO
- Guardian/Auditor
- System Administrator
- Vendor
- External Reviewer

Test both:

- menu/button visibility;
- direct URL/RPC access.

Review the broad shared-user ACLs on:

- audit events;
- timeline events;
- workflow instances;
- override logs;
- documents.

Ordinary users must not directly create or alter immutable/governance evidence outside controlled business actions.

Never use administrator or `su` tests as the sole evidence of access correctness.

---

# K. Required deliverables

Do not begin a broad code rewrite immediately.

Deliver in this order:

## Deliverable 1 — Current-state reconciliation

Provide:

- all current menu actions grouped into the five workspaces/admin utilities;
- reuse/embed/admin/hide/retire classification;
- source model/action/view;
- current roles;
- policy control served;
- migration/dependency risk.

## Deliverable 2 — Information architecture

Provide:

- Command Center wireframe;
- five workspace wireframes;
- primary navigation;
- role variants;
- page hierarchy;
- contextual entry/deep-link map.

Use Mermaid or compact ASCII wireframes in Markdown if no design tool is required.

## Deliverable 3 — Component and interaction specification

Define:

- header;
- KPI tiles;
- attention panel;
- worklist;
- task detail;
- readiness checklist;
- journey;
- policy explanation;
- confidential panel;
- evidence/document panel;
- empty/loading/error states;
- responsive behavior.

## Deliverable 4 — Access matrix

Provide role × workspace × action × record-scope mapping and identify ACL/record-rule changes.

## Deliverable 5 — Implementation plan

Create independently shippable batches:

1. runtime/asset and landing-page correction;
2. navigation/menu gating;
3. Command Center;
4. Buy Something;
5. My Work;
6. My Requests;
7. Procurement Cases;
8. Suppliers & Contracts;
9. admin utility consolidation;
10. legacy-surface migration/retirement.

For each batch provide:

- files/models/views touched;
- reused behavior;
- risks;
- tests;
- screenshots;
- rollback.

## Deliverable 6 — Prototype

Implement the smallest vertical prototype covering:

- Requester: Buy Something → Submit → My Requests
- Approver: My Work → Approve/Return
- Buyer: Procurement Cases → open one case

Do not implement all five workspaces until the prototype is visually reviewed and accepted.

## Deliverable 7 — Verification evidence

Provide:

- Playwright screenshots;
- browser-console/network results;
- non-admin role tests;
- direct-URL denial tests;
- accessibility checks;
- full automated-suite result;
- before/after navigation count;
- unresolved limitations.

---

# L. Acceptance criteria

The redesign is accepted only when:

1. An ordinary requester sees no more than the five relevant primary destinations.
2. A first-time requester can submit a representative request without knowing T-codes, sourcing methods or accounting terminology.
3. Every user can find all assigned actions in My Work.
4. Requesters can identify current owner, next action and expected completion without contacting Procurement.
5. Buyers can operate sourcing through award from one Procurement Case workspace.
6. Supplier qualification, contracts, subcontractors, delivery and performance are navigable from one supplier/contract context.
7. No policy approval or evidence requirement has been removed.
8. No second workflow/task/approval engine has been created.
9. Confidential tender/commercial information remains protected.
10. Direct URL/RPC access matches the role matrix.
11. The application boots reliably in a fresh browser profile.
12. The running server source/commit is known.
13. Existing in-flight transactions continue to function.
14. Full automated tests pass or all baseline/delta failures are explicitly documented.
15. Critical screens have accepted before/after screenshots.

---

# M. Working method

1. Start with a concise evidence-backed assessment.
2. State assumptions and unresolved policy decisions.
3. Prefer reversible menu/view changes before model deletion.
4. Use existing engines and relations.
5. Keep the PR hub contract stable.
6. Implement one batch at a time.
7. Run focused tests, then the full suite.
8. Capture visual evidence after every UX batch.
9. Do not silently omit a current capability.
10. If a requested simplification conflicts with policy or segregation of duties, stop and explain the conflict before proceeding.

Your first response should contain:

1. a five-line summary of the current UX problem;
2. the proposed 88-to-5 mapping at a high level;
3. the runtime blockers you verified;
4. the three most consequential design decisions requiring confirmation;
5. the exact first prototype batch you recommend.

Do not write production code until the current-state mapping and prototype scope have been reviewed.

---
