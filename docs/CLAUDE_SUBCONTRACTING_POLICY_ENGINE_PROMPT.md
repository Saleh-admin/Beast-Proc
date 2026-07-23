# Claude Design Prompt — BEAST PROC Subcontracting Policy Engine

Copy the prompt below into Claude from the root of the BEAST PROC repository.

---

## Prompt

You are working in the BEAST PROC repository, an Odoo 14 Enterprise
procurement platform for MDLBEAST.

Design and implement a complete, policy-controlled **Subcontracting Engine**.
Subcontracting is a separate workstream from the “88 to 5” Command Center
redesign. It must integrate with that experience, but it must be independently
specified, tested and deployable.

## 1. Read before acting

Read:

- `HANDOFF.md`
- `Procurement Policy.docx`, especially section 5.3;
- `docs/CPO_POLICY_AUTOMATION_ARCHITECTURE_REVIEW_2026-07-23.md`;
- `docs/UI_EVERY_PAGE_ONE_WEEK_REPORT_2026-07-23.md`;
- `docs/CLAUDE_DESIGN_PROMPT_88_TO_5_COMMAND_CENTER.md`;
- `docs/CONFIG_AUTHORITY.md`;
- `docs/PR_HUB_BLAST_RADIUS.md`;
- `docs/handoff/TICKET_DIGEST.md`;
- all models, views, security and tests in:
  - `beast_proc_vendor`
  - `beast_proc_tender`
  - `beast_proc_evaluation`
  - `beast_proc_award`
  - `beast_proc_contract`
  - `beast_proc_po`
  - `beast_proc_delivery`
  - `beast_proc_fasttrack`
  - `beast_proc_reporting`
  - `beast_proc_core`

First verify the current implementation. The previous review found only one
subcontracting reference in executable custom-module data:

- the post-event KPI criterion `E4 Subcontractor Management`.

It found no structured subcontractor record, declaration, percentage,
approval request, delivery confirmation or policy gate. Confirm or correct
that finding before designing.

## 2. Policy requirements

Implement the policy rules without weakening them:

1. No vendor may engage a subcontractor without prior written Procurement
   approval.
2. The Primary Vendor remains accountable for subcontractor performance,
   compliance, quality and conduct.
3. A subcontractor may not subcontract again. Second-tier subcontracting is
   prohibited.
4. Contract assignment is distinct from subcontracting and requires Head of
   Procurement approval.
5. Up to 30% of total contract value requires Head of Procurement approval.
6. More than 30% and up to 50% requires Procurement Committee approval.
7. More than 50% is outside the normal policy limit and requires an Executive
   Procurement Committee-approved exception.
8. Unauthorized subcontracting is a material breach and must support
   suspension, stop-work, breach, corrective-action and termination decisions.
9. Repeat unauthorized subcontracting must affect the Primary Vendor's
   Approved Vendor List standing.
10. Subcontractor performance must contribute to the Primary Vendor's
    post-engagement evaluation.
11. Saudization and local-content requirements apply.
12. Preference must be given to Saudi-registered subcontractors where capable
    alternatives exist.
13. A proposed non-Saudi subcontractor requires evidence of genuine local
    market outreach.

## 3. Required lifecycle

Subcontracting must be controlled at four points.

### A. Tender response — vendor declaration

Every vendor response must answer:

> Will any part of this engagement be subcontracted?

If Yes, require a declaration for every proposed subcontractor:

- proposed subcontractor identity;
- subcontracted scope and deliverables;
- estimated subcontract value;
- percentage of the total engagement value;
- reason the Primary Vendor will not perform the scope directly;
- Saudi/non-Saudi registration;
- Saudization ratio;
- local-content position;
- licences and certifications;
- Commercial Registration or MISA details;
- UBO disclosure;
- conflict-of-interest declaration;
- sanctions/restriction status;
- evidence attachments.

This declaration becomes part of the immutable bid submission. It is not yet
the final approval.

### B. Evaluation and award — risk and comparison

Expose subcontracting in the evaluation/award evidence:

- proposed subcontractors;
- total subcontracting percentage;
- local-content contribution;
- concentration risk;
- compliance/evidence status;
- prior performance or restrictions;
- missing approval/evidence;
- policy routing that will be required.

Do not automatically penalize or reject a compliant proposal unless the
approved evaluation methodology says so. Do block award readiness where the
proposal exceeds policy limits or mandatory evidence is incomplete.

### C. Contract — authoritative approval

Create the authoritative Subcontracting Request under the contract or contract
index. It must reference the originating tender declaration where one exists.

Formal approval must occur before work begins.

### D. Delivery, receipt and SCC — actual-use confirmation

At relevant delivery milestones, GRN, receipt or Service Completion
Certificate, ask the Business Unit:

> Which subcontractors were actually used to deliver this scope?

Show approved subcontractors and permit:

- Approved subcontractor used
- No subcontractor used
- Different subcontractor observed
- Undeclared subcontractor observed
- Approved subcontractor exceeded approved scope/value

Any discrepancy must create an actionable exception/breach workflow and block
final closure until Procurement decides.

## 4. Proposed model

Prefer a dedicated model such as:

- `beast.subcontract.request`
- `beast.subcontract.request.line` only if one request must contain multiple
  subcontractors and separate approval decisions are not required.

Evaluate whether one record per subcontractor is clearer for approvals,
history and audit. Prefer one record per Primary Vendor + contract +
subcontractor + approved scope/version unless code evidence supports a better
shape.

### Required fields

Identity and linkage:

- reference/sequence;
- company;
- PR;
- sourcing case;
- tender;
- bid submission;
- evaluation/award;
- contract index/Juro contract;
- PO(s);
- Primary Vendor profile/partner;
- subcontractor profile/partner;
- request source: tender declaration, post-award request, amendment or
  delivery discovery.

Scope and value:

- scope description;
- deliverables;
- quantities;
- agreed pricing;
- currency;
- subcontract value;
- governing contract value;
- calculated percentage;
- cumulative approved subcontract percentage;
- start/end dates;
- affected milestones/sites/events.

Compliance:

- justification;
- CR/MISA;
- UBO;
- COI;
- licences/certifications;
- restriction-list result;
- sanctions result;
- Saudization ratio;
- local-content position;
- Saudi-registered flag;
- local-alternative outreach evidence;
- insurance/HSE evidence where applicable;
- no-second-tier declaration;
- Primary Vendor accountability acknowledgement.

Governance:

- state;
- policy version;
- resolved threshold/rule;
- required authority;
- approval request(s);
- approver/committee;
- decision date;
- decision reason;
- conditions;
- validity period;
- approved scope/value/percentage;
- rejection reason;
- revocation/suspension;
- superseded/amended relationship;
- actual-use status;
- breach/exception/guardian links.

Evidence:

- controlled-document links;
- immutable audit events;
- timeline;
- comments/communications;
- vendor acknowledgement.

## 5. Percentage and threshold calculation

Calculate percentage from the total approved subcontracted value divided by
the full governing contract value, excluding VAT unless the Policy Owner
formally decides otherwise.

Do not assess each subcontractor independently if that allows cumulative
subcontracting to evade a threshold.

Example:

- Subcontractor A = 20%
- Subcontractor B = 18%
- Cumulative subcontracting = 38%
- Required authority = Procurement Committee

Prevent:

- splitting one subcontract into multiple records to remain below 30%;
- assessing only the latest amendment;
- using PO value instead of total contract value where this understates the
  true percentage;
- negative or zero contract denominators;
- currency comparison without a governed SAR/base conversion where required.

Recalculate and re-route when:

- contract value changes;
- subcontract value changes;
- another subcontractor is approved;
- a subcontract is revoked or completed;
- scope is amended.

Store the calculation inputs and result used at the decision time.

## 6. Approval routing

Use the existing workflow/approval-matrix and configurable-authority
architecture. Do not hard-code named users.

Required policy outcomes:

- cumulative percentage `>0 and <=30%`:
  - Head of Procurement;
- cumulative percentage `>30% and <=50%`:
  - Procurement Committee;
- cumulative percentage `>50%`:
  - normal approval blocked;
  - create a policy exception requiring Executive Procurement Committee;
- second-tier subcontracting:
  - prohibited;
  - no normal override unless the Policy Owner explicitly changes the policy;
- contract assignment:
  - separate case type;
  - Head of Procurement approval.

Resolve real authority groups for:

- Head of Procurement;
- Procurement Committee;
- Executive Procurement Committee.

If those roles do not exist, add them through the approved role/configuration
pattern and include them in role-assignment and SoD testing.

## 7. State model

Propose a concise state model such as:

- Draft
- Submitted
- Compliance Review
- Pending Approval
- Approved with/without Conditions
- Rejected
- Active
- Suspended
- Revoked
- Expired
- Superseded
- Completed
- Breach Review

Use the minimum states necessary. Do not duplicate status with independent
boolean fields.

Define:

- who may enter each state;
- required fields/evidence;
- permitted corrections;
- whether a decision is immutable;
- how amendment/supersession works;
- which downstream gates read the result.

## 8. Gates

Add non-bypassable server-side gates:

### Tender/award

- declared percentage does not exceed the normal 50% limit unless an approved
  exception exists;
- required declarations and evidence exist;
- second-tier subcontracting is blocked.

### Contract

- subcontracting request is formally approved before contract readiness where
  subcontracting was declared;
- approved scope/value matches contract terms;
- all conditions are satisfied or represented as blocking work items.

### PO

- PO issuance does not authorize an unapproved subcontractor;
- subcontractor approval remains valid;
- cumulative approved percentage remains compliant after PO/contract changes.

### Delivery/SCC

- actual subcontractors used are confirmed;
- undeclared/substituted/excess use creates a blocking review;
- final SCC/closure cannot complete while a material subcontracting discrepancy
  remains unresolved.

### Vendor qualification and future awards

- restricted or sanctioned subcontractor blocks approval;
- unauthorized subcontracting affects the Primary Vendor's compliance and
  performance history;
- repeated cases are visible during future shortlist and award decisions.

## 9. Unauthorized subcontracting

When discovered:

1. create a subcontracting discrepancy/breach record;
2. create a Guardian alert;
3. link Primary Vendor, subcontractor, contract, PO and delivery;
4. capture who observed it, date, scope, evidence and operational impact;
5. block final SCC/closure where material;
6. notify Procurement and the responsible Business Unit;
7. route stop-work, cure, replacement, suspension or termination decisions;
8. trigger a vendor performance assessment;
9. increment repeat-offence history;
10. preserve the complete audit trail.

Do not automatically terminate or suspend the Primary Vendor unless the policy
and authority model expressly authorizes automatic action. Immediate quarantine
or transaction blocking may be appropriate while the formal decision is made.

## 10. UI integration

The subcontracting workstream should integrate with the clean BEAST Command
Center without becoming another ordinary-user root application.

### Buy Something

Ask only:

> Is subcontracting expected?

Do not require the requester to complete the vendor's subcontractor evidence.

### My Work

Show:

- subcontracting compliance review;
- HoP approval;
- Procurement Committee decision;
- Executive Committee exception;
- delivery discrepancy review;
- corrective-action confirmation.

### My Requests

Show a non-confidential summary only:

- subcontracting expected/not expected;
- approval complete/pending;
- whether it blocks contract/PO/delivery.

Do not expose sensitive UBO, sanctions or investigation content.

### Procurement Cases

Show per bidder/award:

- declared subcontracting percentage;
- proposed subcontractors;
- compliance status;
- local-content position;
- approval route/risk;
- unresolved evidence.

### Suppliers & Contracts

This is the authoritative detailed UI:

- Subcontractors tab on the contract;
- Request Subcontractor Approval action;
- approved/rejected/active history;
- cumulative percentage;
- evidence;
- conditions;
- actual-use confirmation;
- breach/discrepancy links.

### Command Center alerts

Include:

- unapproved subcontractor;
- threshold/percentage exceeded;
- missing evidence;
- approval overdue;
- expiry approaching;
- undeclared/substituted subcontractor;
- unresolved delivery discrepancy.

## 11. Vendor portal

Allow the Primary Vendor to:

- declare subcontractors during bidding;
- submit a post-award subcontractor request;
- upload required evidence;
- respond to clarification/correction requests;
- accept approval conditions;
- report proposed substitutions before use;
- view only its own submissions and decisions.

Do not allow the vendor to:

- mark itself approved;
- change immutable bid declarations after submission;
- access internal risk, sanctions, committee or investigation notes;
- substitute a subcontractor without a new approved request.

## 12. Security and segregation of duties

Define least-privilege access for:

- Primary Vendor portal user;
- Requester/BU representative;
- Procurement Buyer;
- Category Manager;
- Head of Procurement;
- Procurement Committee;
- Executive Procurement Committee;
- Legal;
- Finance;
- Receiver/SCC roles;
- Vendor Performance Owner;
- Guardian/Auditor;
- System Administrator.

At minimum:

- the requester cannot approve subcontracting;
- the Primary Vendor cannot approve or alter decisions;
- the maker cannot satisfy the required approval merely by holding a broad
  technical group;
- committee decisions are auditable;
- sensitive UBO/sanctions/investigation fields are restricted;
- direct URL/RPC access is tested;
- administrator status does not count as business authority in production
  workflows.

## 13. Reporting

Provide definitions or datasets for:

- subcontracted spend and percentage;
- subcontracting by Primary Vendor;
- subcontractor concentration;
- Saudi versus non-Saudi subcontractors;
- local-content/Saudization contribution;
- approvals by threshold;
- >50% exceptions;
- unauthorized/undeclared cases;
- repeat offences;
- approval cycle time;
- expiring approvals/evidence;
- performance impact;
- contracts/POs blocked by subcontracting;
- subcontractors appearing under multiple Primary Vendors.

## 14. Notifications and SLAs

Configure, do not hard-code:

- submitted for compliance review;
- missing evidence;
- approval requested;
- approved/conditional/rejected;
- expiry approaching;
- substitution request;
- threshold exceeded;
- delivery discrepancy;
- breach/Guardian alert;
- overdue approval/corrective action.

Use the existing notification/task/SLA engines.

## 15. Required tests

At minimum:

1. 25% routes to Head of Procurement.
2. 30% boundary routes to Head of Procurement.
3. 30.01% routes to Procurement Committee.
4. 50% routes to Procurement Committee.
5. 50.01% blocks and requires Executive Committee exception.
6. 20% + 18% cumulative routes at 38%.
7. split-request threshold avoidance fails.
8. second-tier declaration is blocked.
9. restricted subcontractor is blocked.
10. missing mandatory evidence blocks submission/approval.
11. non-Saudi subcontractor requires market-outreach evidence.
12. approved request permits downstream readiness.
13. rejected/expired/revoked request blocks downstream readiness.
14. contract amendment recalculates percentage and authority.
15. subcontract-value amendment recalculates percentage and authority.
16. actual approved subcontractor use passes delivery confirmation.
17. undeclared subcontractor creates breach/Guardian action and blocks closure.
18. substituted subcontractor requires a new approval.
19. excess actual scope/value triggers review.
20. performance evaluation includes subcontractor management.
21. requester cannot approve.
22. vendor cannot access internal decision fields.
23. unrelated vendor cannot access another vendor's requests.
24. auditor is read-only.
25. in-flight PR/contract/PO processes remain stable.

Run focused tests and the full BEAST PROC suite.

## 16. Migration

Plan for existing engagements where subcontracting may already exist only in:

- bid documents;
- contracts;
- scope attachments;
- clarifications;
- delivery notes;
- scorecard comments.

Provide:

- an import/reconciliation template;
- “legacy declaration” source;
- effective-date handling;
- evidence linkage;
- no false representation that historical approval occurred in BEAST;
- a review queue for active contracts.

Do not manufacture backdated approvals.

## 17. Deliverables

Produce in this order:

1. Current-state confirmation and gap analysis.
2. Policy requirement-to-control matrix.
3. Model/data design.
4. State and approval-routing design.
5. UI wireframes for tender, contract, portal, My Work and delivery.
6. Access matrix.
7. Integration/gate map.
8. Migration plan.
9. Test plan.
10. Independently shippable implementation batches.
11. Small vertical prototype.
12. Full implementation only after design review.

## 18. Implementation boundaries

- Keep the PR stage graph stable.
- Prefer downstream gates over new PR stages.
- Do not create a second approval or workflow engine.
- Do not store only a free-text declaration.
- Do not rely only on attachments.
- Do not hard-code approvers or thresholds in Python/JavaScript.
- Do not let UI visibility substitute for server authorization.
- Do not auto-approve or auto-waive.
- Do not delete or rewrite existing tender/contract/delivery records without a
  controlled migration.

## 19. Acceptance criteria

The work is accepted only when:

1. Every subcontractor is declared, assessed, approved and traceable.
2. Cumulative percentage drives the correct authority.
3. Second-tier subcontracting is blocked.
4. >50% cannot proceed without the correct exception.
5. Tender declaration, contract approval and actual delivery use reconcile.
6. Undeclared/substituted use creates a governed breach response.
7. Primary Vendor accountability is preserved.
8. Saudization/local-content evidence is captured.
9. Downstream contract, PO, SCC and closure gates are server-enforced.
10. Role and portal isolation tests pass.
11. Reports reconstruct the complete decision history.
12. Existing procurement workflows and in-flight records remain stable.

Your first response should provide:

1. confirmation of the actual current-state gap;
2. the recommended model placement/module ownership;
3. the cumulative-percentage calculation;
4. the approval and exception routing;
5. the smallest safe vertical implementation batch.

Do not write production code until those design decisions have been reviewed.

---
