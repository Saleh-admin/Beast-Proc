# BEAST PROC — Master Implementation Plan (consolidated)

**Date:** 23 July 2026 (late-night consolidation)
**Inputs:** Master Development Handoff + 4 implementation-scope specs
(Event/MSA/Addendum-applicability, Requester/Vendor-RFP-lines, L1 Spend
Domain, Operational-Addendum Automated Estimation) + 3 design prompts
(88→5 Command Center, Subcontracting Engine, Full-Cycle Dummy Data) +
Procurement Policy.docx + V2608 ticket + both canonical spreadsheets.
**Baseline:** branch `additional-changes` @ `6116399` (audit remediation
A/B/C/D + emergency redesign + 2 hardening rounds complete; 44-failure
demo-drift baseline, green-by-diff discipline).

---

## 1. Fit verdicts per document

| Document | Verdict | Notes |
|---|---|---|
| Master Handoff (P0–P7) | Spine of the program | §4.3/§3.3 partially superseded by the newer estimation spec (see conflict N1) |
| L1 Spend Domain spec | Fits P1 — absorb | Reuses spend-pool tree, central route engine, playbooks (all exist); adds L1 required fields, route execution profiles, evaluation-mode inheritance + policy floor |
| Requester/Vendor RFP-lines spec | Fits P1 (requester side) + P3 (vendor side) | Vendor **sub-items under RFP parent lines** are a new structure; statuses (priced/included/excluded/no-bid/…); blank ≠ zero |
| Event/MSA/Applicability spec | New phase between P1 and P2 | framework_coverage model exists (sourcing + contract bridge); adds computed coverage status, fast call-off→draft PO, coverage exceptions, multi-line PO splitting, Event Profile × Spend Pool addendum matrix (replaces single event-level addendum link) |
| Addendum Estimation spec | **Redefines P2/P3** | The addendum captures FACTS; answers auto-derive INTERNAL estimation lines priced from a confidential Event Operational Pricelist by estimator teams. NOT the vendor cost sheet |
| 88→5 Command Center prompt | P7 + an early pilot slice | Hybrid Owl-inside-Odoo; pilot = CC shell + Buy Something + My Work + My Requests; detailed workspaces later |
| Subcontracting Engine prompt | Expanded P6, own workstream | 30%/50% cumulative thresholds; four control points; Procurement Committee + Executive Procurement Committee roles DO NOT EXIST yet |
| Dummy-data prompt | New final phase | 20 policy-aligned scenarios + 6 validators + walkthrough; scenario fixtures accumulate per phase |

### Already-shipped foundations these documents build on (do not rebuild)
Config-first authority mixin (34/34 gates) · unified DoA resolver
(`resolve_effective_chain`) · single criteria engine (survey engine retired) ·
cost-line freeze + SHA-256 ceremony fingerprint + tamper abort · atomic portal
submissions · archival (`legacy_*`) migration pattern · Event Essentials dates
+ emergency-as-PR red-button flow + skippable stages + vendor floor ·
PP-TENDER-STD T1–T9/C1–C5 (weights verified == policy) · dual-control
commercial opening · framework_calloff route + coverage model · VAT/WHT PO
fields · workflow designer / approval matrix / playbooks.

### Conflict N1 (needs a one-word ruling)
Master handoff §4.3: the invitation owns a **vendor-priced** operational cost
sheet; Arkaz = vendor response example. Estimation spec (newer, explicit):
"The Operational Addendum is **not** the vendor's Commercial cost sheet";
Arkaz 910,465.60 = **MDLBEAST internal operational support estimate** derived
from Arkaz's stated requirements × confidential internal rates.
**Recommended ruling: estimation spec wins** (newest, explicit). Vendor prices
live ONLY in Commercial sub-items under RFP parent lines; operational
requirements feed the internal estimate; ATC = vendor quote + internal
estimate. (Current code's direct-vs-operational line split already leans this
way.) The reconciliation test then exercises the ESTIMATION engine.

---

## 2. Phases in priority order

**R0 — Release guards, rulings and current-state map** *(2–3 batches)*
Policy-constant extraction from the .docx (60/40, 70 floor, T/C weights,
thresholds) into a frozen constants doc + conformance citations; the N1 ruling
+ open decisions recorded; characterization fixtures for legacy addenda /
invitations / single-reservation PRs; per-test disposition of the 44-failure
baseline; migration rollback/evidence-retention notes; missing supporting docs
(CPO review, UI one-week report, SPEND_INTAKE requirements) delivered or
struck. *Exit: old records render; current behavior reproducible in tests.*

**R1 — Classification-first PR + L1 domain + allocation ledger + context rules**
*(8–10 batches — the critical financial workstream, never split UI/finance)*
Line-level hierarchical spend classification on `beast.spend.pool` (selectable
flag, path selector, one-top-domain validation); L1 required fields (GL,
fallback product, ownership, sourcing profile, committee templates, route
execution profiles); evaluation-mode inheritance resolver with policy floor +
snapshot; event/BU context gating (event mandatory rules, one PR = one event);
requester line flow (catalogue vs describe-what-I-need); server-side GL/product
resolution; **`beast.budget.allocation` ledger** (PR line → allocations →
1 reservation each; balancing invariants; concurrency-safe atomic reserve;
amendment lineage; historic reservation migration); DoA/routing/PO/reporting
compatibility. *Exit: mixed-classification PR reserves, approves, amends,
sources, issues, releases with zero reconciliation drift.*

**R2 — Command Center pilot (88→5 vertical slice)** *(3–4 batches)*
Runtime/asset + landing fixes; BEAST design tokens/components; CC shell with
role-aware landing; **Buy Something** guided intake over the R1 line model;
**My Work** aggregation + task drawer over existing tasks/approvals;
**My Requests** tracker. Deeper case sections open existing forms. *Exit:
requester→approver→buyer pilot journey accepted visually + by access tests.*

**R3 — MSA / framework fast call-off** *(3–4 batches)*
Computed coverage status (never a stale checkbox); call-off flow → draft PO
after budget/DoA gates; coverage-exception fallback; multi-line consolidation/
split with allocation lineage; Event Profile × Spend Pool **addendum
applicability matrix** (versioned; system resolves + freezes); call-off still
subject to a required Event addendum gate. *Exit: valid MSA item auto-executes
to draft PO; invalid coverage falls back with an exception record.*

**R4 — Operational Addendum v2 (typed, versioned, applicable)** *(5–6 batches)*
Typed sections/questions/repeatable rows alongside the existing engine
(schema_version; historic renderer; release-time snapshot); envelope class on
every field; the exact 11-section canonical form from
`100126_RFP-Operational-Addendum.xlsx`; Event Essentials + Supplier Info
inherited read-only (+ add venue/festival-contact to `beast.event`); Cleaning
applicability package seeded. *Exit: attached form reproduced; historic
addenda readable; new version leaves old tenders untouched.*

**R5 — Internal estimation workspace + Event Operational Pricelist** *(4–5)*
Quantity-driver mappings (count, count×days, area×days, people×service-days,
rooms×nights, trips, weight, fixed package — no formula language); internal
resource catalogue; **confidential** Event Operational Pricelist (versioned,
approved, frozen at evaluation, invisible to vendors/technical reviewers);
estimator team routing (Logistics/Travel/Catering/Ops/HSE/Risk); section
statuses; responsibility + double-counting control; finalization blockers;
**Arkaz reconciliation test = SAR 910,465.60** derived through the engine.
*Exit: vendor facts → traceable internal estimate; Arkaz reconciles; rates
leak nowhere.*

**R6 — Vendor Commercial response (RFP parent lines + sub-items)** *(4–5)*
RFP parent lines traceable to approved PR lines; vendor-priced sub-items
(qty × unit price; inherit pool/envelope/currency; cannot change parent
classification); vendor-defined items → governed catalogue request (sealed
wording never mutates); statuses incl. blank ≠ zero; guided portal with
autosave; freeze/hash reuses the shipped fingerprint machinery;
apples-to-apples comparison grouping. *Exit: 3 vendors submit distinct
complete responses; no leakage; no post-close mutation.*

**R7 — Envelope sequence + policy evaluation completion** *(4–5)*
Field-level envelope A/B/C classification + automated negative access tests;
**Administrative eligibility verdict model** (pass/fail, pre-qualification);
**Procurement per-vendor qualification confirmation** (recorded; ceremony
consumes the confirmed set; divergence guardian-blocks); three committee
modes; 70 floor validation (+ EVT-LOW reseed); 60/40 final split (param
reseed + committee-split demotion); C2–C5 scoring surfaces; evidence-complete
Technical Evaluation Report. *Exit: every forbidden early-access/bypass path
proven blocked by automated tests.*

**R8 — Award → PO → financial reconciliation** *(3)*
Award authority + notifications; contract/PO from line classifications +
allocations; consumption/release through amendment/cancellation; call-off
consolidation POs; closure pack tracing; request = allocations = award = PO =
ATC reconciliation. *Exit: end-to-end totals reconcile.*

**R9 — Subcontracting engine** *(5–6, independently deployable)*
New roles: Procurement Committee + Executive Procurement Committee (config
pattern + SoD tests); `beast.subcontract.request` (one per vendor+contract+
scope-version); four control points (bid declaration → evaluation evidence →
contract approval → delivery actual-use confirmation); cumulative-percentage
engine (anti-splitting; recalc on amendments); 0–30% HoP / 30–50% Committee /
>50% Executive exception; second-tier prohibition; breach/discrepancy flow;
Saudization/local-outreach evidence; portal + My Work integration; the
25-test matrix. *Exit: no subcontractor works without evidence + approval.*

**R10 — Command Center full rollout + restricted utilities** *(4–5)*
Procurement Cases workspace (portfolio + case sections over existing models);
Suppliers & Contracts workspace; admin utility consolidation; legacy-surface
disposition (prove-before-hide); access matrix + direct-URL/RPC tests;
accessibility; before/after navigation evidence. *Exit: first-time users
complete the representative cycle without back-office navigation.*

**R11 — Policy-aligned full-cycle demonstration dataset** *(4–6)*
Idempotent seed tooling (personas, 8-vendor portfolio, committees, budget
coordinates); the 20 scenarios (incl. expected-failure/blocked ones — never
faked-through); 6 validators (completeness, relationships, gates, access,
policy conformance, arithmetic recomputation); Playwright walkthrough +
narrated screenshots; cleanup/reset. *Exit: every workspace meaningful for
every role; validators green; no policy gap disguised by data.*

**Total: ~45–57 validated batches** (green-by-diff + commit each), executed
serially. Roughly double the pre-spec estimate — driven by the estimation
workspace (R5), vendor sub-items (R6), subcontracting (R9) and the demo
program (R11), none of which were in the original P0–P7 sizing.

---

## 3. Decisions required

| # | Decision | Recommendation |
|---|---|---|
| N1 | Arkaz/addendum reinterpretation — does the estimation spec supersede handoff §4.3/§3.3? | Yes (newest + explicit); vendor prices only in Commercial sub-items |
| N2 | Command Center pilot timing | Early (R2, right after the financial foundation) — usability value + it orchestrates existing records |
| N3 | Create Procurement Committee + Executive Procurement Committee roles | Required for R7/R9 and high-value DoA; create via the config-first role pattern in R0/R1 |
| N4 | Event Operational Pricelist: rate-approval authority + confidentiality owner | Propose FP&A owns rates; HoP approves; guardian-audited corrections |
| N5 | Three referenced-but-missing docs (CPO review, UI one-week report, SPEND_INTAKE requirements) | Deliver into docs/ or strike the references in R0 |
| D1 | 60/40: param-with-deviation-audit vs hard constant | Param seeded 60,40 + deviation audit (config-first) |
| D3–D10 | Carried from the earlier analysis (backfill rule, FX, Event Pricelist scope→now answered by R5, sign-off owners, workspace coexistence→answered by R2/R10, catering modifiers, Cleaning-only first release, clean-install disposition) | Answer during R0/R1 |

Prior policy rulings already locked: 70 = floor (EVT-LOW reseed);
Procurement-confirmation step before commercial opening; commercial score
Σ(score×weight) max 100 (verified conformant); corporate emergencies eligible
on lead time; wizard menu retired; any requester may press the red button.
