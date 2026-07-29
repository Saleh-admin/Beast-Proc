# BEAST PROC — Contextual Guidance and Knowledge Center Handoff

## 1. Scope

Implement only:

1. Self-explaining workflow pages.
2. Contextual **Help with this step** panels.
3. A lightweight, governed Procurement Knowledge Center for Odoo 14.
4. Automatic delivery of relevant articles by role, page, stage and record.

Supplier-package headers are a separate, unfinished product workstream governed
by `CLAUDE_HANDOFF_REQUESTER_SUPPLIER_PACKAGE_HEADERS.md`. Do not claim that
feature exists or implement its business models inside this knowledge
workstream.

The Knowledge Center must be able to explain package headers once that
workstream is installed. Package-specific seed articles may be prepared as
draft content, but must not be published until the corresponding UI and
server-side behavior exist and have passed acceptance testing.

Do not implement in this workstream:

- AI chatbot;
- Live Chat;
- Helpdesk integration;
- eLearning courses;
- product tours;
- autonomous actions.

The content architecture should be reusable by a future assistant.

Before coding, inspect the current branch, rendered pages, procurement policy,
agreed requirements and access rules. Report contradictions rather than
inventing policy.

## 2. Required user outcome

Every important page must answer:

1. Where am I?
2. What must I do?
3. Why is it required?
4. What has the system done automatically?
5. What blocks progress?
6. What happens next?
7. Who owns the next action?
8. Where can I read more?

The compliant action must be obvious without weakening server-side controls.

## 3. Self-explaining pages

Every major page needs a compact guidance area with:

- purpose;
- stage and owner;
- primary action;
- short control explanation;
- automatic system actions;
- next stage;
- related articles.

Use progressive disclosure:

```text
Short guidance sentence
[Why?] [What happens next?] [Help with this step]
```

A blocked control must state:

- what is wrong;
- why it matters;
- exact correction;
- action owner;
- direct action, where permitted;
- policy/configuration reference.

Distinguish policy, configuration, calculated facts, user input and exceptions.

## 4. Contextual help panel

Build one reusable **Help with this step** component. It is collapsed by
default, role/page/stage/record-aware, accessible, and available internally
and on relevant portals.

Standard structure:

```text
What you are doing
What the system has already done
What you need to do
Why this matters
What happens next
Related guidance
```

It may safely show the current stage, package total, pools, route basis,
framework result, budget result, missing controls, deadlines, assignments and
next owner. It must never expose data outside the user's existing access.

## 5. Procurement Knowledge Center

Create a focused Odoo 14 model such as:

```text
beast.knowledge.article
```

Fields:

- title and stable code/slug;
- short answer and full body;
- audience roles;
- process area and workflow stages;
- applicable models/pages/actions;
- optional pools, routes and error codes;
- policy/configuration references;
- related articles and media;
- keywords/tags;
- owner, version and effective/review dates;
- publication state, company scope, priority and active status.

Governance:

```text
Draft → Review → Published → Superseded
```

Only published articles appear. Preserve versions; audit authorship, review,
publication and supersession; flag overdue reviews; restrict editing and
publishing.

Provide search, topics, role/stage filters, relevant/recent content and links
back to the applicable BEAST action.

## 6. Context resolution

Resolve help from:

```text
role + model/page + stage + action + record context
+ pool + route + error/control code
```

Rank exact error-code matches first, then exact model/stage, role/process and
route/pool matches.

Use one service:

```python
articles = knowledge_service.resolve(
    user=user,
    model=record._name,
    record=record,
    stage=stage,
    action=action,
    error_code=error_code,
)
```

Use stable codes, not translated labels. Enforce least privilege. In
particular, requester, admin, technical reviewer, external reviewer, commercial
reviewer and vendor content must remain appropriately separated.

## 7. Article content contract

Generate real intermediate-level content, not placeholders. Every article has:

1. Short answer.
2. When it applies.
3. Responsible role.
4. Numbered instructions.
5. Automatic system behavior.
6. Blockers.
7. Next step.
8. Confirmed policy/configuration references.
9. Related articles.
10. Common mistakes.

Use plain language and realistic BEAST examples. Mark configuration-dependent
behavior. Never invent thresholds, authorities or policy.

## 8. Required seeded article library

### 8.1 Getting started

- BEAST PROC overview
- Command Center
- Roles and responsibilities
- Tasks and notifications
- Statuses and next actions
- Attachments and audit history
- Reporting incorrect master data

### 8.2 Requester and catalogue

- How to buy something
- Browsing/searching the catalogue
- Adding multiple items
- Using **Can't find an item?**
- Catalogue versus free-text requirements
- Selecting a spend pool
- Supplier-package headers
- Grouping items for one supplier
- Creating multiple packages
- Moving items
- Automatic package separation
- Shared business justification
- Selecting an event
- Event versus corporate procurement
- Need-date sourcing consequences
- Delivery locations and line dates
- Submitting and correcting a request
- Tracking packages under one PR
- Catalogue-item requests

### 8.3 Spend pools and financial coding

- Spend-pool purpose
- L1 GL inheritance
- Item GL versus pool GL
- Dynamic dimensions
- Different GL schemas
- MoF tree and GL exceptions
- Inherited/defaulted/overridden values
- Dimension conflicts
- Governed overrides
- Downstream financial identity

### 8.4 Budget clearance and transfers

- Clearance overview and per-line checking
- Selecting a budget version
- Exact budget signature
- Existing budget lines
- Zero-balance destination creation
- Insufficient budget
- Same-GL dimension transfers
- Differing source/destination schemas
- Destination value compatibility
- Official-budget protection
- Transfer approval/evidence
- Automatic recheck/reservation
- Planned/reserved/available amounts
- Clearance errors
- Budget identity on the PO

### 8.5 Supplier packages and sourcing

- Package versus PR
- Multiple sourcing paths
- Strongest-route calculation
- Merging and splitting
- Moving a line and recalculation
- Movement after tender release
- MSA auto-grouping
- Different MSA packages
- Framework validation/blockers
- Qualified-vendor checks
- Route recommendations
- Route deviations
- Urgency versus emergency
- Need-date impact
- Direct/single-source exceptions
- Sourcing approval and handoff

### 8.6 Framework call-offs

- Call-off overview
- Catalogue-to-agreement linkage
- Ceiling/capacity
- Price versions
- Expiry and eligibility
- Direct-to-PO conditions
- Required approvals
- Competitive sourcing when coverage fails
- Multiple agreements in one PR
- Call-off audit trail

### 8.7 RFQ and tender preparation

- RFQ/RFP/tender differences
- Tender creation from a package
- Packages as tender lots
- Response templates
- Operational addendum
- Event addendum applicability
- Technical/commercial fields
- Envelope classification
- Vendor invitations and competition minimum
- Deadlines
- Evaluation-template selection
- Readiness checklist
- Release approval and immutability
- Formal addenda
- Retendering/supersession
- One active tender per package

### 8.8 Vendor participation

- Vendor workspace
- Acknowledge/decline
- Clarifications and published answers
- Technical response
- Commercial response
- Documents
- Tender line items
- Catalogue-response requirement
- Review and submit
- Deadlines/late bids
- Submission locking
- Governed correction
- Confidentiality

### 8.9 Envelopes and opening

- Envelope separation
- Technical/commercial contents
- Closing and sealing
- Integrity fingerprints
- Technical opening
- Authorized openers and preparer segregation
- Technical lock
- Commercial opening
- Late/excluded submissions
- Integrity mismatches
- Opening audit evidence

### 8.10 Evaluation and committees

- Evaluation overview and strength modes
- Weighted automatic/manual and manual methods
- Evaluation templates
- Standing versus live committees
- Committee templates and constitution
- Chair/secretary/voters
- Quorum and conflicts
- Replacements
- External technical reviewers
- Commercial-access restriction
- Assignments
- Technical/commercial reviews
- Reasons/evidence
- Extreme/disqualifying scores
- Pass thresholds and technical lock
- Moderation and retained originals
- Chair endorsement
- Variance from calculated ranking
- Committee recommendation

### 8.11 Award and PO

- Award recommendation
- Committee versus award authority
- Approval segregation
- Partial awards/lots
- One package/one award
- Awarded content
- Detailed versus consolidated PO
- Financial-signature PO splitting
- Vendor prices
- VAT/payment terms/WHT
- Budget reconciliation
- Call-off PO
- PO amendments/reapproval
- Award-to-PO lineage
- No-award/cancellation

### 8.12 Emergency and exceptions

- Emergency request
- Event eligibility windows
- HoP decision and 24-hour control
- Skippable versus protected stages
- Emergency vendor floor
- Recovery review
- Late-decision breach
- Emergency versus poor planning
- Exception register

### 8.13 Administration

- Spend-pool tree and L1 GL
- MoF dimensions and GL rules
- Analytic defaults
- Sourcing routes, priority and lead time
- Framework coverage
- Evaluation inheritance/floors/templates
- Standing committees
- Response templates and addenda
- Configuration publication/versioning
- Testing and blast radius
- Knowledge-article governance

## 9. Coverage matrix

Before implementation, produce:

| Role | Page/stage | Guidance panel | Primary articles | Dynamic facts |
|---|---|---|---|---|

Cover every major BEAST menu, form, wizard and portal page.

## 10. Acceptance tests

Prove:

- draft/review articles are hidden;
- published versions appear;
- superseded versions remain auditable;
- role/company restrictions and publishing authority work;
- overdue review is flagged;
- exact error and page/stage matching works;
- requester/admin/reviewer/vendor guidance remains isolated;
- context resolution never bypasses record rules.

Using Playwright, prove contextual guidance on the currently shipped requester
flow. Run the separate supplier-package-header acceptance suite only after
`CLAUDE_HANDOFF_REQUESTER_SUPPLIER_PACKAGE_HEADERS.md` is implemented.

Complete a page-by-page internal and portal review with role, guidance,
articles, dynamic facts, access result and screenshot.

## 11. Delivery order

1. Read policy, requirements and implementation.
2. Produce coverage and contradiction reports.
3. Implement governed knowledge models/security.
4. Implement reusable resolver/component.
5. Generate and seed the article library; retain unshipped-feature articles
   in draft.
6. Integrate panels across internal/portal pages.
7. Run security/model/Playwright tests.
8. Deliver page-by-page evidence and article inventory.

Before coding, report:

- architecture and models;
- access groups;
- content inventory;
- context-resolution design;
- files/modules affected;
- unresolved policy/configuration contradictions.
