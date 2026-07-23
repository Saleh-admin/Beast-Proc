# L1 Spend Domain, Sourcing and Committee Specification

**Date:** 23 July 2026
**Status:** implementation scope

## 1. Purpose

The top-level L1 Spend Domain is the financial and procurement-control anchor
for every descendant spend pool. It owns required accounting defaults and
links to sourcing/evaluation profiles. It does not hard-code one transaction
route or weaken global policy.

## 2. Required L1 fields

### Financial control

- Default GL — required;
- Hidden Fallback Product — required;
- company applicability;
- financial-dimension profile;
- active/effective dates.

Only L1 owns the default GL. Descendants inherit it. A governed exception may
exist only through the approved GL/dimension override mechanism; casual
lower-level GL editing is prohibited.

### Ownership

- Category Manager — required;
- Procurement Lead;
- Operational Estimation Coordinator;
- default business/technical owner.

### Sourcing

- Sourcing Policy — required;
- Framework-First behavior;
- minimum qualified vendors;
- lead-time profile;
- anti-splitting policy;
- route-deviation approval profile.

### Evaluation and committees

- Evaluation Profile — required;
- Technical Committee Template;
- Commercial Committee Template;
- Default Scorecard;
- Operational Addendum Profile;
- Required-Document Package.

## 3. Resolution model

The L1 domain supplies applicable defaults and execution profiles. The central
route engine determines the actual route from:

1. active MSA/framework coverage;
2. emergency/urgency;
3. estimated value;
4. event/corporate context;
5. qualified-vendor market depth;
6. L1 sourcing profile;
7. approved deviations.

Store an auditable route basis and immutable transaction snapshot.

The L1 profile may make controls stricter than global policy. It may not make
them weaker without an authorized deviation.

## 4. Route execution profiles

Configure one child row per applicable route:

| Route | Normal evaluation | Committee behavior |
|---|---|---|
| Framework Call-off | Contract coverage, price and call-off compliance | Procurement review; additional committee only when policy/value/complexity requires |
| Direct Award — Low Value | Evidence and price-reasonableness check | Applicable DoA; no automatic full committee |
| Direct Award — Urgent | Emergency justification and retrospective control | HoP/emergency authority and exception governance |
| RFQ | Commercial comparison plus technical compliance | Commercial review; Technical specialists when required |
| RFP | Full Technical and Commercial evaluation | Technical and Commercial Committees |
| Tender | Formal sealed evaluation | Formal committees and dual Commercial opening |

Each route profile can define:

- execution/workflow template;
- evaluation mode;
- minimum vendors;
- committee requirement and specialist roles;
- document package;
- lead time;
- additional controls.

It cannot redefine global policy thresholds informally.

## 5. Committee templates

### Technical Committee

Configure:

- required/conditional;
- minimum members and quorum;
- Chair role;
- required Business/Technical roles;
- permitted external specialists;
- COI;
- scoring mode;
- technical scorecard;
- 70/100 policy pass threshold;
- absolute prohibition on Commercial data.

### Commercial Committee

Configure:

- required route/value conditions;
- minimum members and quorum;
- Chair, Procurement and Finance roles;
- COI;
- Commercial scorecard;
- envelope-opening access;
- dual-opening requirements.

The template defines composition. Authorized users appoint actual people for
the transaction.

## 6. Route behavior

### Framework Call-off

- Validate coverage, supplier, price/UoM, dates, quantities and ceiling.
- Skip competitive tendering.
- Retain budget, DoA, call-off and PO authorization.
- Use a comparison where several framework vendors or policy require it.

### Direct — Low Value

- Require business need, evidence, budget and price reasonableness.
- Preserve requester/approver segregation.
- Apply applicable DoA.

### Direct — Urgent

- Require emergency reason and identified vendor.
- Enforce HoP/emergency decision timing and audit.
- Preserve post-event/recovery review.
- Urgency does not waive policy evidence.

### RFQ

- Administrative eligibility;
- technical compliance/pass-fail when applicable;
- Commercial comparison;
- Technical specialist where the L1 profile requires one.

### RFP

- Administrative eligibility;
- Technical Committee and T1–T9;
- minimum 70/100;
- Commercial Committee and C1–C5;
- sealed Commercial opening;
- fixed 60% Technical/40% Commercial.

### Tender

Use full RFP controls plus formal opening register, dual authorized Commercial
opening and the additional governance required by policy/value.

## 7. Mixed-domain PRs

Each PR line retains its own L1 domain. At sourcing:

- compatible profiles may be combined;
- incompatible route, committee, document or vendor-market requirements
  recommend separate packages;
- a deliberately combined package applies the strictest route, vendor floor,
  required documents, specialist roles and evaluation controls.

The system shows the reason for a split or stricter combined profile.

## 8. Evaluation-mode inheritance and overrides

Allow an evaluation mode at L1, any descendant spend pool and catalogue-item
level:

- `Inherit`;
- `Full policy scoring`;
- `Pass/fail technical + commercial comparison`;
- `Commercial comparison only`;
- `No separate evaluation process`.

Resolve the most specific explicit value:

`Catalogue Item → selected leaf/subdomain → nearest configured ancestor → L1 → route default`

The resolved value is a requested execution mode, not permission to bypass
policy. After resolution, enforce the global route/value policy floor:

- an active MSA/framework call-off may legitimately resolve to no separate
  evaluation where policy and contract terms allow;
- an eligible low-value/direct route may use the applicable evidence and
  price-reasonableness control without a committee scorecard;
- RFQ may resolve to pass/fail plus Commercial comparison where permitted;
- RFP/Tender must retain mandatory Technical/Commercial evaluation, thresholds
  and envelope controls where required by policy.

If the requested mode is weaker than the policy floor, block release and show:

`Configured evaluation mode conflicts with mandatory policy controls.`

Available actions are to use the mandatory evaluation, split the affected line
into a compatible package, change to a valid evidence-based route, or initiate
an expressly authorized policy deviation where policy permits.

Do not let `No separate evaluation process` become a Tender bypass. Even where
no committee workflow is required, retain eligibility, budget, DoA,
price/contract validation, award authority and audit.

For a package containing several lines, apply the strictest effective policy
floor and resolved mode. Recommend a split where one catalogue item is a
no-evaluation MSA call-off and another requires full evaluation.

Snapshot:

- configured values at every applicable level;
- winning lowest-level record;
- route policy floor;
- final effective mode;
- reason, resolver version and timestamp.

## 9. UI

The L1 form contains:

1. Financial Control
2. Procurement Ownership
3. Sourcing Policy
4. Evaluation and Committees
5. Route Execution Profiles
6. Applicability and Versions
7. Audit/Change History

Add `Evaluation Mode` to L1, subdomain and catalogue-item configuration. Show
`Inherited from ...` and `Policy minimum for route ...` previews.

The requester sees none of this configuration. They see the inherited
classification path and a plain-language explanation of the resolved route
after submission.

## 10. Blast radius

Affected areas include:

- spend-pool hierarchy and catalogue items;
- PR/GL/product/budget resolution;
- procurement playbook and `SOURCING.ROUTES`;
- framework coverage and vendor-market depth;
- route deviations and DoA;
- tender/evaluation templates;
- committee appointment and access;
- Operational Addendum applicability;
- package splitting, award/PO and reporting.

Reuse the existing central route engine and playbook resolver. Do not create a
second domain-specific routing engine.

## 11. Acceptance criteria

1. L1 cannot activate without GL and fallback product.
2. Descendants resolve exactly one L1 and inherit its GL.
3. Every transaction records the policy/profile/route basis.
4. Domain rules cannot weaken global minimum controls.
5. Every supported route resolves an execution profile.
6. RFP/Tender enforce T1–T9, C1–C5, 70 and 60/40.
7. Committee templates define roles; transaction appointments define people.
8. Mixed domains split or apply the strictest compatible profile.
9. Direct and framework routes retain budget, DoA and audit controls.
10. Historic records retain their frozen configuration snapshots.
11. Catalogue-item mode overrides subdomain/L1 only when policy permits.
12. A leaf/subdomain override beats ancestors when no item override exists.
13. A weaker override cannot bypass a mandatory RFP/Tender policy floor.
14. Mixed-mode packages split or apply the strictest required evaluation.
15. Resolution evidence identifies the winning level and policy floor.
