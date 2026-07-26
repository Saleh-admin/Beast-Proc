# BEAST PROC — Claude corrective handoff

## Purpose and governing priority

This handoff corrects four connected implementation failures:

1. PR-line GL derivation and actionable budget clearance, evidenced by
   `PR/26/00291`.
2. Universal, configuration-driven financial dimensions everywhere in the
   system, including budgetary transfers and POs.
3. The requester catalogue-first shopping and "Can't find item" exception
   flow.
4. Tender idempotency and test-data isolation, evidenced by
   `PR/26/00239`.

Policy and financial integrity take precedence over UI convenience. The UI
must nevertheless make the compliant action the easiest action.

Do not start coding from this document alone. First inspect the latest branch,
the live `beast_dev` records, the rendered pages, the recent S1/UI commits, and
the server-side methods actually called by those pages. Report the confirmed
causes and intended file/method changes before implementation.

---

# 1. PR/26/00291 — confirmed GL and clearance defect

## 1.1 Evidence

`PR/26/00291` has database ID `291` and two lines:

### Line 372

- Description: `sdfxcgx`
- Amount: `55,453`
- Spend pool: `DJ acts`
- Path: `Artist, Talent & Content / Artist Booking & Fees / DJ acts`
- L1 domain: `Artist, Talent & Content`
- L1 default GL: `E2E62 E2E Comms Expense`
- Stored `line.gl_account_id`: empty
- Expected effective GL: `E2E62`

### Line 373

- Description: `xdgsdfs`
- Amount: `444,535`
- Spend pool/L1: `Event Production & Technical Services`
- L1 default GL: `DEMO62 Demo Comms Expense`
- Stored `line.gl_account_id`: empty
- Expected effective GL: `DEMO62`

These lines must resolve independently. They must not share a GL merely
because they belong to one PR.

## 1.2 Confirmed cause

The code already contains:

```python
beast.proc.request.line.effective_line_gl()
```

Its precedence is:

1. governed explicit line GL;
2. catalogue-item GL;
3. spend pool → top/L1 domain default GL.

The new clearance implementation nevertheless reads
`line.gl_account_id` directly in important paths, including the per-line
preview and internal clearance execution. Consequently, the clearance reports
"no GL" even when the L1 domain supplies one.

The current wizard also exposes one header-level GL and an
`Apply GL & Derive Dimensions` action capable of applying one GL to all blank
lines. That is incorrect and dangerous for a heterogeneous PR such as 00291.

## 1.3 Required correction

- Use one canonical effective-financial-signature resolver everywhere.
- Every clearance consumer must use the effective line GL, not the raw stored
  field.
- Resolve every PR line independently.
- Never apply one wizard GL across heterogeneous lines.
- Remove the `Apply GL & Derive Dimensions` button.
- Derivation is automatic; only a governed override may be manual.
- If an authorized user corrects a GL, change only that line and record:
  old value, inherited/resolved value, new value, reason, user and timestamp.
- Re-resolve dimensions and the exact budget identity immediately.
- Do not silently change sibling lines.

Audit at minimum:

```text
effective_line_gl()
line_clearance_preview()
_clear_internal()
_apply_gl_to_lines()
find_or_create_for()
resolve_exact()
```

Retire or rewrite any legacy header-level path that can contradict the
per-line path.

---

# 2. One actionable budget-clearance workspace

Showing a read-only table that says a line is blocked is not a completed
workflow. The user needs to resolve the problem in the same view.

## 2.1 Budget version first

At the top of clearance, the authorized FP&A/budget user selects:

- company;
- budget version;
- fiscal period/date where applicable.

Default the applicable active version, but display it and permit selection
among eligible versions. Do not silently use the first active version.

Opening or using clearance must not automatically:

- create a budget version;
- activate a draft version;
- supersede another version.

Those are separate governed actions.

## 2.2 One row/card per PR line

Show:

- description;
- catalogue item, if any;
- spend-pool path and L1 domain;
- GL source: override, catalogue item, or inherited L1;
- effective GL;
- amount required;
- effective configured dimensions;
- current values and their source;
- exact destination budget line;
- planned, reserved and available values;
- shortfall;
- clearance status;
- direct action required.

Multiple lines and GLs must coexist in the workspace.

## 2.3 Per-line actions

The applicable action must be available directly:

1. **Use existing exact line** — confirm the exact signature in the selected
   version.
2. **Correct dimensions** — change permitted values with mandatory reason and
   immediate re-resolution.
3. **Create destination line** — governed zero-balance materialization when
   the signature is correct but missing.
4. **Transfer budget** — choose a valid source and fund the fixed destination.
5. **Clear/reserve** — create one reservation for that PR line when funded.

The PR amount must never manufacture budget. A different budget line is a
transfer source, not an alternative destination.

If "Clear all ready lines" is used, preserve the configured all-or-nothing
policy and make the operation atomic.

## 2.4 Official budgets

Investigate and explicitly document why a line currently cannot always be
added when the budget is official. Distinguish:

- BEAST budget-version state; and
- Odoo `crossovered.budget` state.

Do not merely remove protection.

An active/official total cannot be casually rewritten. A new zero-balance
destination signature may, however, be materialized through a governed
clearance or transfer operation. The method must validate:

- role/capability;
- company and selected version;
- GL and complete configured dimensions;
- absence of a duplicate exact signature;
- zero starting balance;
- linked clearance/transfer context;
- mandatory audit.

Generic unauthorized create/edit remains blocked. Moving value into the new
line happens only through an authorized transfer, preserving the total.

---

# 3. Universal dynamic financial-dimension architecture

The GL/dimension rules are not a budget-clearance feature. They apply anywhere
a GL or financial dimension is captured, derived, displayed, copied,
transferred, validated or posted.

This includes at minimum:

- PR and catalogue-item lines;
- budget lines, clearance, reservations and transfers;
- execution packages;
- estimates and cost records;
- tenders/awards where financial identity is retained;
- MSA/framework call-offs;
- PO lines and PO change control;
- receipts;
- supplier bills/invoice lines;
- accounting preparation/posting;
- commitments, actuals and financial reporting;
- all relevant wizards.

## 3.1 One authoritative service

Create or consolidate one central configured resolver:

```python
schema = financial_dimension_service.resolve_schema(
    company=company,
    gl_account=gl_account,
    context_type=context_type,
    department=department,
    effective_date=effective_date,
)
```

It returns:

- applicable levels;
- stable dimension identity/code;
- configured business label;
- relational model and domain;
- mandatory/optional status;
- default;
- permitted values;
- hierarchy/tree constraints;
- rule source;
- GL-specific deviation;
- effective version/date;
- missing values and conflicts.

Do not independently reimplement this logic in PR, budget, transfer, PO or
accounting modules.

## 3.2 Precedence

Resolve from:

1. company MoF dimension structure/tree;
2. inherited tree rules;
3. governed per-GL rule/exception;
4. analytic-account default rules;
5. explicit transaction values, subject to validation and override authority.

Report the source of every value/rule.

## 3.3 Dynamic UI everywhere

For the effective GL and context:

- show only applicable dimensions;
- use configured labels, not generic level labels;
- apply configured relational domains;
- mark mandatory fields;
- prefill safe defaults;
- hide non-applicable levels;
- refresh automatically when an upstream input changes;
- retain and flag conflicts rather than silently discarding values;
- provide a separate governed override.

Do not hard-code Levels 1–3. Use the supported governed dimension registry.

## 3.4 Server-side enforcement

Before confirmation, approval, reservation, transfer, issue or posting,
validate:

```text
GL + effective configured schema + supplied values
```

Block:

- missing mandatory values;
- values outside domains;
- values incompatible with the GL;
- non-applicable populated dimensions;
- stale values copied from another GL;
- downstream PO/bill values that no longer reconcile with the approved
  financial identity.

An override requires authority, reason, old/new values, user/time, origin,
impact and guardian/audit evidence.

## 3.5 Propagation

Preserve the financial identity through:

```text
PR line → execution package → award → PO line → receipt/bill/accounting
```

Carry:

- GL and dimensions;
- source signature/lineage;
- schema/rule snapshot or version;
- any governed override.

Revalidate at policy control points. Never silently remap.

Consolidated PO presentation must not lose the underlying allocation. Lines
with different GLs or incompatible signatures cannot become one PO line.

---

# 4. Automatic derivation — no "derive" button

Users must not press a button for a configuration result the system can
resolve.

Automatically re-resolve when any relevant input changes:

- spend pool;
- catalogue item;
- explicit GL override;
- company;
- context;
- department;
- event;
- budget version/period;
- analytic-default input;
- source or destination GL in a transfer.

The UI presents the result and asks only for information that cannot safely be
derived:

```text
Effective GL: 620100 — Event Operations
Source: inherited from L1 Event Operations

Automatically resolved
✓ Legal Entity: MDLBEAST LLC
✓ Event: SoundStorm 2026

Action required
! Cost Centre: select a value
```

The only manual mapping action is a governed **Override financial mapping**,
not normal derivation.

---

# 5. Budgetary transfers and cross-schema mapping

Both transfer sides are complete, independently validated financial
signatures:

```text
Budget version + company + GL + configured dimensions + period
```

## 5.1 Source and destination

Show the source version, GL, configured dimensions, signature, original
budget, reservations, availability, proposed transfer and remaining balance.

The destination is either:

- an existing exact line; or
- a governed zero-balance line materialized in this transfer.

The user must not leave the transfer form to configure the destination
elsewhere.

## 5.2 Different GL schemas

Source and destination GLs may require different structures.

Example:

```text
Source GL requires:
Legal Entity + Department + Event

Destination GL requires:
Legal Entity + Cost Centre + Event + Project
```

Do not assume that a numeric level has the same meaning on both sides.
Map by stable dimension identity/code, such as:

```text
LEGAL_ENTITY
DEPARTMENT
COST_CENTRE
EVENT
PROJECT
LOCATION
```

Then validate the value under the destination GL.

Expected result:

| Dimension | Source | Destination | Status |
|---|---|---|---|
| Legal Entity | MDLBEAST LLC | MDLBEAST LLC | Reused |
| Department | Event Operations | N/A | Not applicable |
| Cost Centre | N/A | Site Operations | Required/new |
| Event | SoundStorm 2026 | SoundStorm 2026 | Reused if permitted |
| Project | N/A | Festival Delivery | Required/new |

If schemas and values are fully compatible, prefill automatically. If only
one dimension differs, ask only for that dimension.

Even with the same stable identity, reuse only if the destination domain
permits the value. Preserve source-only values in the audit snapshot but do
not treat them as destination keys.

## 5.3 Automatic destination derivation

When the destination GL changes:

1. resolve its schema automatically;
2. map compatible source values by stable identity;
3. retain only destination-valid values;
4. show missing destination-only requirements;
5. flag incompatible values;
6. recalculate the exact destination signature;
7. reuse an exact destination if present;
8. otherwise offer governed zero-balance materialization.

There is no `Derive destination dimensions` button.

## 5.4 Transfer types

The standard clearance transfer offers same-GL sources only.

If policy allows a cross-GL transfer, implement it as a separately governed
class requiring additional authority, source and destination schema
validation, accounting/FP&A review, reason, evidence and complete audit.
Never silently permit cross-GL movement through standard clearance.

## 5.5 Atomic execution

Execution must:

1. lock/recheck source availability;
2. validate source signature;
3. validate destination signature;
4. prevent duplicate destination signatures;
5. materialize a zero-balance destination if authorized;
6. execute the approved transfer;
7. prove total reconciliation;
8. recheck the originating PR line;
9. reserve it when sufficient;
10. write all audits;
11. commit together.

Any failure rolls back everything. Concurrent transfers must not overspend.

---

# 6. Requester catalogue-first flow

The current `Buy Something` form is backwards. A Many2one item dropdown,
description and spend-pool field on the first screen is not a catalogue-first
experience.

## 6.1 First screen

`Buy Something` must open a real browsable catalogue with:

- clean item cards/list;
- search and filters;
- spend-pool/category navigation;
- item name, image, description and UoM;
- MSA/framework indicator;
- Add to Cart;
- multi-select;
- persistent cart summary.

The requester can add multiple existing catalogue items.

## 6.2 "Can't find item" exception

Display a clear **Can't find an item?** action. It allows one or more
unmatched lines with:

- mandatory spend pool per line;
- description;
- quantity;
- UoM;
- estimate where required;
- need date/location;
- additional specification.

A catalogue item is optional. Do not force immediate product creation.

The line remains a valid first-class PR line, carries
`needs_cataloguing = True`, and creates/links a governed item request routed
to the correct category manager. It should not block the requester solely
because master data is incomplete unless policy explicitly requires that
gate.

## 6.3 Mixed cart and shared header

One cart may contain existing catalogue items and unmatched requirements.
Capture shared information once after the cart:

- business justification;
- event context;
- documents;
- requester/department context.

Do not repeat business justification per line.

---

# 7. PR/26/00239 — duplicate tender cause and correction

## 7.1 Confirmed evidence

`PR/26/00239` has one legitimate sourcing case:

```text
SRC/2026/00016
selected route: tender
```

It has eight draft tenders:

```text
TND/2026/00005
TND/2026/00006
TND/2026/00007
TND/2026/00008
TND/2026/00009
TND/2026/00010
TND/2026/00011
TND/2026/00017
```

All are named `SoundStorm Cleaning Tender (cycle test)`. Seven also have
separate in-progress evaluations.

## 7.2 Confirmed cause

`tools/ui_full_cycle.py`:

1. searches for the first PR with `org_unit_ref = OPS-CLEANING`;
2. reuses that PR's sourcing case;
3. unconditionally creates a tender on every run;
4. unconditionally creates an evaluation and related artifacts.

The normal `action_complete_strategy()` searches for an existing active
tender, but direct RPC/model creation bypasses that workflow guard. The model
has no sufficient idempotency/uniqueness protection.

## 7.3 Required correction

- The harness must use a dedicated disposable test PR or an explicit fixture.
- Never select an arbitrary business PR using `search(..., limit=1)`.
- Give each repeatable test an explicit run/fixture identity.
- Reuse or clean its own artifacts deterministically.
- Add model-level protection against multiple active tenders for one sourcing
  case/execution package.
- A legitimate rebid/retender must use an explicit governed action that
  cancels/supersedes the previous tender and preserves lineage and reason.
- Direct RPC/admin create must not bypass the invariant.
- Do not delete PR 00239 artifacts until the business identifies which tender,
  if any, is the record to retain.

---

# 8. Blast-radius requirement

Inventory every caller/model containing:

- `gl_account_id`;
- analytic/dimension fields;
- schema/rule snapshots;
- cost strings/financial signatures;
- budget-line or reservation references;
- downstream accounting mapping;
- tender creation by sourcing case/execution package.

Produce:

| Surface/model | Resolves GL/schema | Dynamic UI | Validates | Copies downstream | Idempotent | Change required |
|---|---:|---:|---:|---:|---:|---:|

No completion claim is valid until applicable surfaces use the shared service
or have a documented reason not to.

---

# 9. Required tests

## 9.1 PR 00291 regression

Create a PR with two free-text lines under different L1 domains and no stored
explicit GL. Prove:

- each line derives its own L1 GL;
- dimensions resolve independently;
- each resolves its own exact budget line;
- reservations are separate;
- no single-GL bulk write occurs;
- preview and execution use the same resolver.

## 9.2 Universal dimension tests

Run equivalent configured-schema tests against:

- PR line;
- budget line;
- transfer destination;
- PO line;
- bill/accounting preparation where available.

Cover tree inheritance, GL exception, dynamic labels/domains, mandatory
values, defaults, GL changes, conflicts, override audit, downstream
propagation and frozen historical snapshots.

## 9.3 Transfer tests

Cover:

1. same GL/different dimensions;
2. source requires three dimensions, destination four;
3. same stable dimension at different stored levels;
4. same stored level with different stable identities;
5. destination domain rejecting a reusable source value;
6. destination-only mandatory input;
7. source-only audit retention;
8. fully compatible automatic prefill;
9. existing destination reuse;
10. zero-balance destination creation;
11. duplicate prevention;
12. insufficient funds/concurrency;
13. cross-GL standard-flow block;
14. reconciliation;
15. automatic PR recheck/reservation;
16. rollback on any failure.

## 9.4 Catalogue-first Playwright test

Prove through rendered UI and underlying records:

1. Buy Something opens catalogue first.
2. Multiple existing items enter the cart.
3. Can't find item adds multiple unmatched lines.
4. Spend pool is mandatory per unmatched line.
5. Catalogue item remains optional.
6. Both line types coexist.
7. shared justification is entered once;
8. created PR preserves every line and classification.

## 9.5 Tender idempotency test

Prove:

- rerunning the harness does not create another tender/evaluation on a
  business PR;
- direct create cannot produce multiple active tenders for the same execution
  package;
- explicit retender supersedes the old record with reason and lineage;
- fixture cleanup affects only fixture-owned records.

---

# 10. Delivery sequence

1. Diagnosis and blast-radius report.
2. P0 canonical financial resolver and PR 00291 regression.
3. P0 automatic per-line clearance workspace.
4. P0 universal transfer/PO enforcement.
5. P0 tender idempotency and test isolation.
6. P1 catalogue-first requester UI.
7. Full module-cascade upgrade and restart.
8. Live validation of PRs 00291 and 00239.
9. Targeted tests plus full-suite diff.
10. Screenshots, record IDs, audit evidence and exact results.

---

# 11. Non-negotiable rules

- Do not patch only UI visibility.
- Do not use raw `line.gl_account_id` where effective GL is required.
- Do not use one wizard GL for a heterogeneous PR.
- Do not retain a normal derivation button.
- Do not show a blocked line without an action.
- Do not silently pick the first active budget version.
- Do not manufacture budget from the PR amount.
- Do not treat a transfer source as the destination.
- Do not match dimensions by numeric level alone.
- Do not copy a value unless valid under the receiving GL.
- Do not hard-code three dimensions.
- Do not allow consolidation to erase financial identity.
- Do not make catalogue-item selection mandatory.
- Do not put spend pool at request-header level.
- Do not call a dropdown form "catalogue-first."
- Do not let test harnesses select arbitrary business records.
- Do not rely only on workflow UI to enforce tender uniqueness.
- Do not delete historical/test-polluted records without explicit disposition.
- Do not claim success from unit tests or "green-by-diff" alone.

Before coding, respond with the confirmed diagnosis, blast radius, migration
plan, and exact files/methods to change.
