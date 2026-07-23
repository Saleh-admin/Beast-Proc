# Requester Spend-Pool and Vendor RFP-Line Specification

**Date:** 23 July 2026
**Status:** implementation scope

## 1. Purpose

The requester defines what MDLBEAST needs and owns the initial spend
classification. Procurement packages the approved requirement but does not
silently replace the requester's classification. Vendors then add and price
their own Commercial sub-items beneath the issued RFP lines.

This scope is separate from the Operational Addendum:

- RFP Commercial lines describe what the vendor offers and charges;
- Operational Addendum lines describe what the vendor needs MDLBEAST to
  provide and feed an internal operational estimate.

## 2. Requester line-entry flow

A PR can contain several requirement lines. For each line, show:

> How would you like to add this requirement?

- `Search the Catalogue`
- `Describe What I Need`

### 2.1 Known catalogue item

The requester selects an existing catalogue item. The system supplies:

- spend pool and complete classification path;
- UoM and technical Odoo product;
- top-level L1 domain;
- inherited GL;
- default description;
- MSA/framework coverage, if applicable;
- effective evaluation-mode indicator for internal routing.

The requester enters:

- quantity;
- required date;
- delivery location;
- event/project context;
- notes and attachments.

The item's spend pool is read-only on the request line unless a governed
reclassification process is used.

### 2.2 Unknown or non-catalogue requirement

The requester must provide:

- Spend Pool;
- Requirement Title;
- Description/Specification;
- Quantity;
- UoM, if known;
- Estimated Value;
- Required Date;
- Delivery Location;
- attachment, where relevant.

The line has no catalogue item. It resolves the L1 domain, GL and hidden
fallback product from the selected spend pool.

A linked provisional catalogue request may be created for Category Manager
review, but it must not create master data silently or block the procurement
unless a genuine classification/accounting control is unresolved.

## 3. Multiple lines and classifications

One PR may contain catalogue and descriptive lines across several spend pools.
Every line retains its own:

- spend pool;
- optional catalogue item;
- description;
- GL/product resolution;
- estimate;
- budget allocation lineage;
- category ownership;
- sourcing-package membership.

The request header may show a summary such as `Multiple classifications`, but
must not overwrite line-level truth.

## 4. Procurement review

Procurement may:

- validate the selected classification;
- return an incorrect line to the requester;
- propose a reclassification with reason and audit;
- map a provisional description to an existing catalogue item;
- split/group approved lines into sourcing packages.

Procurement must not silently change the spend pool. Reclassification can
change GL, budget matching, category ownership, sourcing, committee rules and
reporting, so it requires visible before/after values and revalidation.

## 5. Issued RFP parent lines

Each approved requester line becomes, or is traceably mapped into, an RFP
parent line containing:

- source PR/line;
- spend pool and classification path;
- optional catalogue item;
- required scope/description;
- requested quantity/UoM;
- delivery requirements;
- mandatory specification/evidence;
- package and envelope identity.

Procurement can clarify and package the scope, but the source classification
and lineage remain visible.

## 6. Vendor Commercial sub-items

Vendors add their own sub-items beneath each RFP parent line. Capture:

- item/service name;
- detailed description/specification;
- quantity;
- UoM;
- unit price;
- taxes, where applicable;
- line total;
- delivery period;
- brand/manufacturer/model, where relevant;
- inclusions, exclusions and variations;
- attachments.

Each sub-item automatically inherits:

- parent RFP line;
- spend pool;
- event/package;
- currency;
- Commercial envelope.

The vendor cannot change the parent spend classification.

A catalogue item may carry an explicit evaluation-mode override. It takes
specificity priority over subdomain and L1 configuration, but only within the
mandatory route/policy floor defined in
`L1_SPEND_DOMAIN_SOURCING_AND_COMMITTEE_SPEC.md`.

### 6.1 Existing catalogue item

The vendor may map a sub-item to an applicable existing catalogue item. The
system validates that it belongs to the inherited spend pool.

### 6.2 New vendor item

If the item is not listed, the vendor enters the required fields and submits
it as:

`Vendor-added item — Procurement review required`

Submission creates a Catalogue Item Request, not an active product. Procurement
or the Category Manager may:

- approve it as a reusable catalogue item;
- map it to an existing item;
- accept it for this tender only;
- request clarification;
- reject it with reason.

The sealed vendor wording, quantity, UoM and price never change. Normalization
is stored as a separate internal mapping.

## 7. Commercial calculation and comparison

Vendor sub-item total:

`vendor quantity × vendor unit price`

The Procurement comparison groups sub-items by RFP parent line and normalized
comparison item while preserving the original submission.

Statuses distinguish:

- priced;
- included elsewhere;
- excluded;
- no-bid;
- clarification required;
- vendor-defined item;
- mapped/normalized.

Blank must never be treated as zero.

## 8. Access and lifecycle

- Requesters create/edit their PR lines before submission and during returns.
- Procurement reviews classifications and packages approved lines.
- Vendors edit only their own invitation's Commercial sub-items during the bid
  window.
- Vendor sub-items freeze at submission/close.
- Technical evaluators cannot see unit prices or Commercial totals.
- Category Managers review catalogue requests without rewriting sealed bids.
- Governed corrections require authority, reason and audit evidence.

## 9. Blast radius

Affected areas include:

- PR header/line models and views;
- catalogue picker, provisional-item requests and category routing;
- spend-pool/GL/product resolution;
- budget validation/allocation;
- sourcing package generation;
- tender scope and invitation cost lines;
- portal Commercial submission;
- comparison/evaluation C1;
- award/PO lines and reporting;
- migrations and historic PR/tender rendering.

Do not implement this as a detached vendor item table without source PR-line
and RFP-parent lineage.

## 10. Acceptance criteria

1. A requester can mix catalogue and descriptive lines in one PR.
2. Every line has one spend pool; catalogue selection supplies it.
3. Unknown requirements require spend pool and description.
4. GL and fallback product resolve server-side from the L1 domain.
5. Procurement reclassification is reasoned, audited and revalidated.
6. Every RFP parent line traces to approved requester scope.
7. Vendors can add several priced sub-items beneath a parent.
8. Vendor sub-items inherit and cannot change the parent spend pool.
9. New vendor sub-items create governed catalogue requests.
10. Catalogue review never mutates the sealed vendor submission.
11. Blank, excluded, included and zero are distinct.
12. Commercial data remains invisible to Technical reviewers.
13. Item-level evaluation configuration wins over pool/domain configuration
    only where it does not weaken mandatory policy controls.
