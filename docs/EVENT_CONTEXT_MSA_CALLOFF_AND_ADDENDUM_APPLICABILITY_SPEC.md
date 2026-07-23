# Event Context, MSA Call-off and Addendum Applicability Specification

**Date:** 23 July 2026
**Status:** implementation scope

## 1. Purpose

This specification defines:

- how Event and Business Unit requests select context;
- when Event is mandatory;
- how MSA-covered catalogue items take the streamlined call-off route;
- how Event and Spend Pool together determine Operational Addendum
  applicability.

These are independent decisions:

- MSA/framework coverage determines the procurement route;
- Event plus Spend Pool determines Operational Addendum applicability.

## 2. Request contexts

### 2.1 Event procurement

Requests started from the Event workspace or created as Event procurement:

- require `event_id`;
- cannot select General Business;
- prefill/lock the Event when launched from an Event page;
- cannot submit without an active permitted Event.

UI:

> Event Request  
> Event *  
> This request cannot be submitted without an Event.

### 2.2 Business Unit procurement

Ask:

> Is this request connected to a specific event?

- `No — General business requirement`
- `Yes — This supports an event`

Selecting Yes makes Event mandatory. Selecting No keeps Event empty and
disables Event Operational Addendum resolution.

### 2.3 Validation

- Event procurement always has an Event.
- Event-related BU procurement always has an Event.
- General BU procurement has no Event.
- One PR relates to one Event.
- Different Events require separate PRs.
- Changing Event after budget/approval requires revalidation.
- Event cannot change after sourcing release without governed amendment.

## 3. MSA-covered catalogue items

A catalogue item may use the streamlined Framework Call-off route when an
active governed coverage line proves:

- MSA/contract and supplier;
- covered catalogue item and spend pool;
- contracted product/UoM and price schedule;
- effective dates;
- company/Event applicability;
- quantity/minimum/maximum rules;
- lead time;
- contract ceiling/headroom;
- tax, payment and delivery terms;
- active status and call-off authority.

Do not rely on a stale `Under MSA` checkbox. Display it as a computed status
from valid coverage.

## 4. Fast call-off flow

```text
Select MSA-covered catalogue item
→ enter quantity/dates/location
→ validate coverage and calculate commitment
→ reserve budget
→ complete applicable PR/DoA approval
→ create framework call-off
→ generate draft PO
→ authorized PO issue
```

The route skips competitive sourcing, invitations, bid evaluation and award
recommendation. It does not skip business authorization, budget, DoA, contract
coverage, segregation of duties, PO authority or audit.

An applicable catalogue-item `No separate evaluation process` setting is
normally realized through this valid framework call-off route. It must not
suppress evaluation while retaining an RFP/Tender route whose policy floor
mandates evaluation.

If coverage is expired, suspended, exhausted, incompatible or otherwise
invalid, create `MSA coverage exception — Procurement review required` and use
the appropriate normal route.

## 5. Multi-line behavior

- Compatible lines on the same MSA/supplier may consolidate into one call-off
  PO.
- Different MSAs/suppliers split into separate POs.
- Mixed MSA and non-MSA PR lines split execution automatically while preserving
  one requester-facing PR.
- Each execution package retains source PR-line, classification, GL and budget
  allocation lineage.

## 6. Role of spend pools in estimation

For an MSA catalogue item:

- the item supplies the spend pool;
- L1 supplies GL;
- MSA supplies supplier, UoM and contracted price;
- the commitment is calculated from contract terms.

For a non-catalogue requirement:

- requester selects the spend pool;
- requester enters description and estimate;
- the pool supplies GL, ownership, sourcing/evaluation profile and relevant
  estimation configuration;
- the route engine determines execution.

## 7. Operational Addendum applicability

The addendum applies only when:

```text
event_id exists
AND spend pool is set
AND Event Profile × Spend Pool mapping requires an addendum
```

The Event supplies:

- name, venue and operational dates;
- Event Profile and instructions;
- Event Operational Pricelist;
- estimation teams and deadlines.

The Spend Pool supplies:

- addendum applicability/profile;
- relevant sections/questions/resources;
- evidence and internal owners.

The sourcing route controls when/how the vendor receives the resolved form.

## 8. Applicability matrix

Configure a versioned matrix:

| Event Profile | Spend Pool | Addendum Template | Required |
|---|---|---|---|
| Major Festival | Cleaning Services | Festival Service Addendum | Yes |
| Major Festival | Temporary Structures | Physical Goods/Installation | Yes |
| Major Festival | Catering | Catering Addendum | Yes |
| Major Festival | Legal Services | — | No |
| Corporate | Any | — | No |

An Event inherits its Event Profile and may have an authorized override.

The system—not the requester—resolves and freezes the applicable addendum
version.

## 9. Multiple spend pools

Evaluate every sourced line:

- deduplicate compatible sections/questions into one vendor form;
- preserve which spend pools triggered each requirement;
- create separate forms where packages/vendors/templates are incompatible;
- never combine Commercial responses merely to simplify the addendum UI.

## 10. MSA and addendum interaction

An MSA call-off can still require an Event Operational Addendum.

Example:

- Soundstorm cleaning under MSA: fast call-off route, but the supplier must
  complete the Event Operational Addendum before the configured gate
  (PO issue or mobilization).
- Corporate office cleaning under the same MSA: no Event, therefore no Event
  Operational Addendum.

Framework coverage must not suppress Event operational requirements.

## 11. Existing-architecture migration

The current single Event-level `operational_addendum_id` is insufficient for
Event × Spend Pool resolution.

Required approach:

- preserve existing Event/addendum references for historic records;
- introduce versioned applicability records;
- resolve new transactions through Event Profile × Spend Pool;
- freeze resolved versions on invitation/call-off;
- use compatibility rendering for historic tenders;
- never mutate published addenda or submitted responses.

## 12. Acceptance criteria

1. Event procurement cannot exist without an Event.
2. BU procurement explicitly chooses general or event-related context.
3. Event-related BU requests require an Event.
4. General BU requests do not generate Event addenda.
5. MSA status derives from live coverage, not a checkbox.
6. Valid MSA items auto-generate call-off/draft PO after mandatory gates.
7. Invalid coverage falls back to Procurement review.
8. Event plus Spend Pool resolves addendum applicability.
9. MSA call-off does not suppress a required Event addendum.
10. Multiple spend pools deduplicate compatible addendum content.
11. Historic Event/addendum records remain readable.
12. Every resolution records its Event, pool, profile, template/version and
    reason.
