# BEAST PROC — Requester Supplier-Package Headers Handoff

## 1. Status and purpose

This is a separate, not-yet-implemented product workstream.

Do not treat the existing execution-package implementation as satisfying this
requirement. Inspect its current behavior and reuse sound lineage/routing
components, but implement the requester-facing commercial grouping explicitly.

The purpose is to let a requester group lines expected to come from one
supplier while retaining one PR and shared justification. Procurement can
later restructure those groups under governed rules.

```text
Purchase Request
├─ Supplier Package A — Communications
│  ├─ Radios
│  ├─ Chargers
│  └─ Storage cases
└─ Supplier Package B — Temporary infrastructure
   ├─ Vinyl walls
   └─ Installation
```

One supplier package normally means:

```text
one intended vendor + one sourcing route + one award
```

It may produce several PO lines because GLs, dimensions and items remain
line-specific.

## 2. Terminology

Requester label:

> Supplier package

Helper text:

> Group together items you expect one supplier to provide.

Procurement may retain the internal term **execution package**, but the system
must define and enforce the mapping between the requester group and downstream
execution packages. Do not expose unnecessary technical vocabulary to
requesters.

## 3. Requester experience

### 3.1 Default package

Every new PR/cart starts with:

> Main requirement

The requester may:

- rename the package;
- add a short scope;
- add catalogue items;
- add one or more **Can't find item** lines;
- add another supplier package;
- choose the destination package when adding an item;
- move items between packages while the PR is editable;
- see totals and high-level status per package.

Shared PR data remains on the header:

- business justification;
- requester and department;
- event/context;
- overall attachments;
- shared delivery/need information where appropriate.

Do not repeat business justification per line or package.

### 3.2 Package header

Each package contains:

- stable reference;
- title;
- short scope/description;
- default need date inherited from the PR, with governed package override;
- delivery location where useful;
- **Keep these items together**;
- **Separate awards permitted**;
- included lines;
- estimated total and currency;
- framework/MSA coverage summary;
- route floor and recommendation;
- package status;
- downstream sourcing/tender/award/PO links.

### 3.3 Cart layout

```text
PR: SoundStorm Site Requirements

┌ Communications Package ──────────────────────┐
│ 20 × Handheld radios                         │
│ 20 × Headsets                                │
│  4 × Charging stations                       │
│ Expected outcome: One supplier / one award   │
│ [Add item] [Can't find item] [Edit package]  │
└──────────────────────────────────────────────┘

┌ Temporary Infrastructure ────────────────────┐
│ 500 m² × Vinyl wall                          │
│  1 lot × Installation                        │
│ Expected outcome: One supplier / one award   │
└──────────────────────────────────────────────┘

[Add supplier package]
```

Support accessible controls in addition to optional drag-and-drop.

## 4. Line rules

Every line retains:

- catalogue item, optional;
- mandatory spend pool;
- description;
- quantity and UoM;
- estimate;
- need date/location where applicable;
- effective GL and dynamic financial dimensions;
- exact budget identity/reservation;
- catalogue-request linkage;
- attachments and audit lineage.

Moving a line never merges or rewrites its financial identity.

## 5. Package route resolution

Routing occurs at supplier-package level, based on every included line.

Each line contributes:

- catalogue-item route/evaluation controls;
- leaf and ancestor spend-pool controls;
- L1 policy floor;
- estimated value;
- risk;
- framework coverage;
- event/urgency context.

For an ordinary combined package:

> The strongest applicable normal sourcing requirement governs.

Example:

| Line | Minimum route |
|---|---|
| Consumables | Direct purchase |
| Temporary staff | RFQ |
| Specialist waste handling | Tender |

Combined package route: **Tender**.

Do not determine strength from labels. Use configured route-control priority
and compatibility semantics.

Framework coverage and emergency/direct-award exceptions are not ordinary
numeric route strength:

- framework is a previously competed coverage result;
- urgency/emergency/direct award is a governed exception decision;
- show the normal route floor separately from any exception recommendation.

## 6. Separate packages

Separate supplier packages may follow separate routes:

```text
Package A → Framework call-off
Package B → RFQ
Package C → Tender
```

The requester continues to see one PR with package-level status.

Differences that do not automatically require a commercial split include:

- GL;
- financial dimensions;
- budget line;
- spend pool;
- catalogue item;
- evaluation setting where the stronger common floor can govern.

Different GL/signature combinations remain separate downstream PO lines even
under one award.

## 7. Framework/MSA automatic grouping

Valid framework-covered items must be isolated from ordinary competitive
grouping and automatically grouped by:

```text
company/legal entity
+ agreement
+ contracted vendor
+ currency
+ valid price version
+ relevant event/location
+ compatible call-off terms
```

Example:

```text
Radios       → MSA-014 / Vendor X
Chargers     → MSA-014 / Vendor X
Headsets     → MSA-022 / Vendor Y
Storage case → no coverage
```

Result:

```text
Framework Package A — MSA-014 / Vendor X
├─ Radios
└─ Chargers

Framework Package B — MSA-022 / Vendor Y
└─ Headsets

Uncovered Package C
└─ Storage case
```

### 7.1 Coverage validation

Auto-call-off requires:

- active agreement;
- permitted company;
- eligible vendor;
- item/scope coverage;
- remaining ceiling;
- quantity/value within limits;
- valid date/expiry;
- effective price version;
- compatible currency, event/location and terms;
- required approval;
- budget clearance.

If a check fails, do not silently call off. Show the reason and leave the item
unresolved or competitively routed as policy permits.

Immediate call-off means:

```text
coverage validation → budget → approval → PO
```

It does not bypass financial or agreement controls.

## 8. Moving, splitting and merging

Procurement can:

- move selected lines;
- create a package from selected lines;
- merge compatible packages;
- split a package;
- place packages into one tender as separate lots.

### 8.1 Recalculation

Any move recalculates both source and destination:

- totals;
- pools and risk;
- normal route floor;
- MSA coverage;
- vendor availability;
- evaluation/committee requirement;
- addendum content;
- recommendation and expected award.

Show a preview before confirmation.

### 8.2 Stage controls

- Draft/returned PR: requester may reorganize.
- After submission but before route confirmation: authorized Procurement may
  restructure with audit.
- After route confirmation/before market release: reason required; invalidate
  and reconfirm affected routes.
- After RFQ/tender release: require formal addendum, cancellation or retender
  as applicable.
- After bid close/award: block ordinary movement; use governed cancellation,
  partial no-award, change control or new procurement.

### 8.3 Merge preview

```text
Package A route: RFQ
Package B route: Tender
Merged route: Tender

Consequences:
• Combined value: SAR 720,000
• Full technical/commercial evaluation
• One vendor must supply all lines
```

A merge may strengthen but never weaken controls.

## 9. Tender lots and awards

Several packages may be:

- separate RFQs/tenders; or
- separate lots within one tender.

```text
Tender
├─ Lot/Package A → Vendor X → Award A
└─ Lot/Package B → Vendor Y → Award B
```

One package normally produces one award. The same vendor may win multiple
lots, but this is not assumed.

Prevent accidental multiple active tenders for one package. Retendering must
supersede/cancel the earlier tender with reason and lineage.

## 10. Data and migration requirements

Design a stable package model and explicit line relation. Do not infer
commercial grouping solely from compatible configuration each time.

Backfill existing PRs deterministically:

- preserve existing execution-package lineage where sound;
- create a default supplier package only when evidence supports it;
- flag ambiguous historical groupings for review;
- do not combine awarded/released historical transactions;
- preserve all references and audit history.

Assess impacts on:

- PR/cart and catalogue picker;
- budget clearance/reservations;
- sourcing cases;
- framework coverage/call-offs;
- workflow routing;
- tender/lot creation;
- evaluation;
- awards;
- PO generation;
- Command Center status;
- reporting and access rules;
- demo/scenario/test harnesses.

## 11. Access rights

Requester:

- create/rename/reorganize their draft/returned packages;
- see only requester-appropriate route explanations.

Procurement:

- restructure after submission subject to stage controls;
- confirm split/merge consequences;
- manage tender lots and awards.

FP&A:

- see financial identity per line;
- package movement must not authorize financial override.

Vendor/reviewer:

- see only the released lot/package scope permitted to them.

All post-submission restructuring is audited.

## 12. Acceptance tests

### 12.1 Requester UI

Using Playwright:

1. Buy Something opens catalogue-first.
2. Main requirement exists automatically.
3. Requester renames it.
4. Multiple catalogue items enter one package.
5. A second package is created.
6. Multiple unmatched lines are added under a selected package.
7. Shared justification is captured once.
8. Lines move between packages in draft.
9. Totals/status update.
10. The created PR preserves group membership.

### 12.2 Routing

Prove:

- strongest normal route governs a combined package;
- separate packages route independently;
- merging strengthens but never weakens;
- line movement recalculates both packages;
- exception recommendation remains separate from normal route floor.

### 12.3 MSA

Prove:

- items under the same valid agreement/vendor group together;
- different agreements/vendors split;
- exhausted/expired/ineligible coverage blocks call-off with explanation;
- framework package proceeds through budget/approval to PO;
- uncovered lines remain separately routable.

### 12.4 Governance

Prove:

- draft requester movement works;
- confirmed-route movement requires Procurement reason and reconfirmation;
- released-tender movement cannot bypass addendum/retender controls;
- post-close/award ordinary movement is blocked;
- financial identity and reservation follow the line safely;
- one active tender per package invariant;
- access rules prevent cross-role leakage.

## 13. Delivery order

1. Inspect current execution-package behavior and blast radius.
2. Report model/UI design and migration plan.
3. Implement package model and line relation.
4. Implement catalogue/cart headers and movement.
5. Implement route aggregation and MSA auto-grouping.
6. Implement stage governance, tender lots and lineage.
7. Update Command Center and downstream consumers.
8. Add model/security/Playwright tests.
9. Upgrade full module cascade and validate live.
10. Only then publish package-related Knowledge Center articles.

Before coding, report:

- exact current/target model mapping;
- files/modules affected;
- route aggregation algorithm;
- MSA grouping key and validation;
- movement state machine;
- migration strategy;
- access matrix;
- unresolved policy decisions.
