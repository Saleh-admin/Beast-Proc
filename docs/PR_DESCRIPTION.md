# BEAST PROC — Additional Changes: config → award (cost-sheet era) + audit remediation + emergency redesign

Reworks the procurement lifecycle end-to-end — from configuration and budget
dimensions, through PR intake, DoA, sourcing routing, the cost-sheet tender/bid
redesign, evaluation, and award/PO — then completes the **irregularity-audit
remediation program** (config-first authority, dead-code retirement,
de-duplication) and the **emergency/fast-track redesign**. Plus demo data and
an end-to-end test harness, and a model-boundary **control-hardening pass**
from an external review. **63 commits, ~200 files (+8,800 / −1,750).**

Validated **green-by-diff** on `beast_test` after every batch: the change tree
holds a fixed ~44-failure demo-drift baseline with **zero regressions**.

---

## 1. Configuration, dimensions & budget (GL-first)
- **MoF GL-first Stage 2**: L1 dimension-tree invariant + governed L2 per-GL
  override layer (`beast.fd.gl.dimension`) with deviation logging (`3875244`,
  `77772b1`, `f8d43ea`).
- **Budget matching is GL-primary** — analytic accounts record actuals, they
  don't gate (`9d50592`).
- Dynamic dimension labels + per-dimension value domains across surfaces;
  Clear-Budget wizard with selectable candidate-line cards (`a4cd384`,
  `b599cf5`, `fcd0466`, `f3dd015`).

## 2. Approvals visibility & least-privilege config reorg
- Approvals **visibility** on the PR + requester **least-privilege** (Batches
  A / B1 / B2): hide back-office config from requesters via scoped record rules
  (`3ad47ca`, `a7d2a1e`).
- **Config reorg** into role-based sections; retire the legacy Rules L1/L3 menu
  (`4a30442`, `a7fbcbc`). Fix the Approvers-by-stage list crash (`c8a9f17`).

## 3. PR intake (catalogue-first) & category routing
- Prominent **catalogue-first intake** ("Browse Catalogue") + multi-select
  picker with UoM and auto-set dimensions (`ec32abb`, `3c55338`).
- Route new-item / provisional tasks to the **specific category manager**
  (`840a078`); reverse-engineer FP&A late-GL mapping onto the catalogue item
  (`175cd80`); requester recommend-vendor with reason + docs (`f2ea2b8`).

## 4. Delegation of Authority (policy-aligned)
- **P1-DoA**: department-head resolution (`pr.department_id.manager_id`),
  standing `beast.doa.delegate`, and the requester-can't-approve **SoD
  invariant** (policy V2608) (`afc247b`).

## 5. Sourcing & routing
- Routing stays **config-first** (SOURCING.ROUTES value bands / conditions /
  params); **sourcing is the sole route trigger** — the event/addendum are
  preconditions, never overrides (`da17269`).

## 6. Tender content — operational addendum & category package (Track E1/E4)
- **Operational addendum** = the cost-sheet-era RFP definition (versioned,
  Tender-Admin publish, immutable once published): qualitative questions + a
  spend-classification structure with expected priced line items
  (`e8167be`, `18489e9`).
- **Category package** = configurable required-documents set, resolvable by
  context/department (`9fae924`).
- Addendum set at the **event** level ("tender template"), auto-routing by
  context (`0de4b96`).

## 7. Bidding — the vendor cost sheet (Track E3/E6)
- **Vendor cost-sheet page** (portal): renders the addendum questions + per
  spend-classification priced lines (Overall = Qty × Duration × Unit);
  `submit_cost_sheet` builds the bid lines + stores answers; totals roll up to
  **Anticipated True Cost** (`0630b96`).
- **Removed vendor-filled surveys from the bid path** — a bidder's qualitative
  input now comes from the addendum questions, not surveys (`79fada8`).

## 8. Evaluation (Track E2/E5)
- **Weighted commercial scorer** (policy §3.4.2 C1–C5): Anticipated True Cost
  feeds the C1 price criterion; default competitive scorecard = **PP-TENDER-STD**
  (`6800920`, `5a06a52`, `dafa01f`).
- **External committee reviewers** (`member_kind`) barred from the commercial
  committee (§3.3.3) (`5a77ddc`); **external-reviewer scoring portal**
  (`/reviewer/beast`) with least-exposure record rules — scores as the reviewer
  (APR-001), bidder identity only, no commercial data (`8ec9b50`).
- **Hid the retired committee-survey layer** from the committee form — internal
  review runs off the fixed scorecard criteria (`949c02b`).
- Fix: closure-pack compute crashed on an evaluation with no main committee
  (`15f959f`).

## 9. Award / PO (Batch G)
- The PO carries **VAT** (config-first) + payment terms + a **WHT reference**
  (policy §4.3.2) (`d24e300`).

## 10. Emergency path (Batch F → redesigned, see §15)
- Procurement-initiated **emergency PR** + Emergency Recovery Review (ERR) that
  auto-seeds a fillable "why it happened" root-cause record per fast-tracked EPA
  and auto-raises at event closure (part of `e8167be`). The wizard entry point
  was later replaced by the on-PR red button (§15).

## 11. Testing, demo & scenarios
- **SoundStorm Cleaning demo** — event + published addendum + category package +
  rate variables + a ready-to-source PR (`e0fdf7b`, `39efd11`).
- **Playwright full-cycle harness** (`tools/ui_full_cycle.py`) driving the
  cost-sheet bid + reviewer portal end to end; caught and fixed **3 real
  reviewer-portal bugs** (portal-layout 500, two vendor-profile access errors)
  (`bf4e00f`). Report: `docs/uiux/full_cycle/CYCLE_TEST_REPORT.md`.
- **Scenario seed** (`tools/seed_sourcing_scenarios.py`) — event-context PRs
  across every value band + urgency + emergency + multi-category, a
  tendering-stage tender (3 vendors bidding) and an evaluation-stage tender
  (`c16ea46`, `b4a69c0`).

## 12. Config-first authority — Track B complete (34/34 gates)
- **`beast.authority.mixin`** (field-free, in core): every role gate resolves
  from `ir.config_parameter` (`beast_authority.<action>` per-action /
  `beast_authority.role.<xmlid>` per-role), falling back to the shipped group —
  default behaviour unchanged until the business reconfigures it. Batches 1–3
  converted 24 gates (`c621d3d`, `6e0cac4`, `9e308b5`); batch 5+7 added the
  mixin to the master-data models (catalogue request/item, budget transfer,
  master/access request) and converted their 6 gates, plus named
  `BUSINESS_REVIEW_STAGE_CODE` / `FPA_GROUP_XMLID` once in core (`a4acf8f`).
- **Bid-envelope full access** resolves config-first
  (`tender.envelope_full_access`) with the negative technical-evaluator scope
  kept verbatim; proof test included (`0766071`).

## 13. Dead-code retirement — Track D
- **Write-only / unreachable / inert code removed** (each verified by a
  read-only audit before deletion): PR `budget_validation_json`; the
  unreachable `approved`→`begin_sourcing` handoff; the never-validated
  `allowed_sourcing_routes` route field + designer wiring (`ad26db7`); five
  unread evaluation-template fields (NB: policy_pack's "Policy-fixed" 60/40
  split was silently unimplemented — now honestly documented); four
  never-assigned award `basis_type` options; the unread scorecard
  `engagement_score` (`4a46ca2`); the retired `beast.fd.rule` L1/L3 config
  layer (the model stays as the live GL-first resolution service) and the
  ignored reporting `selection_fields`/`measure_fields` (`7709f9c`).

## 14. De-duplication — Track C
- **The parallel committee-survey scoring engine is fully retired** (`794d940`,
  −636 lines): criteria engine only; the chair reason gate repointed to
  `committee._criteria_outcome()`; upgrade-safe via a pre-migration (Odoo 14's
  metadata GC crashes on deleted models' selection rows) + early view deletes.
- **One shared home per rule**: scoring disciplines (`beast.scoring.rules`,
  config-first extreme bounds, one weight tolerance — `fa67f84`); committed
  PO spend + open-PO aging on `beast.po.control` (decision: committed = at
  issue; the contract ceiling and the dashboard finally agree — `2b07502`);
  PO re-approval owned solely by change-control (the beyond-tolerance detector
  now auto-opens ONE draft material change instead of double-firing —
  `7b7b3d7`); frozen-child immutability mixin + tender exit-gate helper +
  milestone/receipt state dedup (`6f81b17`).
- **One DoA resolution for the preview AND the real request**
  (`resolve_effective_chain`: record-sourced dimensions, record-bound
  approvers, requester-SoD). The consolidation **surfaced and fixed a latent
  bug** — the request-creation SoD exclusion called a method that never
  existed on the matrix; short-circuit evaluation had hidden it, so that
  exclusion had never actually worked (`3f3fc29`).
- Claimed dups verified as intentional and **deliberately kept**:
  `context_type` (instance value) vs `context_applicability` (config scope),
  the vendor_profile_id denormalization chain, the two-layer committee
  template design.

## 15. Emergency / fast-track redesign
- **Emergency requests ARE PRs** — the standalone wizard/menu is retired
  (with its DB migration). The PR carries a **red "Emergency request"
  button**: mandatory reason, guardian audit, and an eligibility window —
  event PRs gate on the event's production dates, corporate PRs on the
  configured lead time. The request **auto-opens a draft EPA** and puts the
  **24h written-HoP-decision clock** on the worklist (previously stamped but
  enforced by nothing). Any requester may ask; HoP decides (`d87535c`).
- **Event Essentials** on the event (from the SS24 category cheat-sheet):
  Pre-Production / Event Live / Load-Out date ranges + per-event emergency
  lead time.
- **`skippable` stage flag** (designer-editable; protected stays absolute):
  the emergency simplest path skips exactly what the business marks
  skippable. And the **universal vendor floor survives emergencies** — a
  skip over the vendor-selection stages requires at least one identified
  vendor (recommendation or tender invitation), closing the
  skip-the-tender-entirely hole. The last two hard-coded fasttrack HoP gates
  go config-first (`81cea36`).

## 16. Control hardening (external review — 8 verified findings fixed)
- **Cost sheet joined the bid lifecycle**: submission requires an
  acknowledged invitation + an open window + the deadline; the C1 price
  basis freezes once submissions close (`1f52bdc`).
- **Evaluation-history migration archives** (tables renamed to `legacy_*`)
  instead of dropping; **FT rejection** carries approval's authority + SoD;
  **reviewer scores are atomic** (savepoint); the **24h HoP deadline** is
  enforced (late decision → guardian-flagged breach); **FT expiry is
  synchronous** at execution; the **frozen-child guard validates before
  insert**; the **emergency request has a server-side state gate**.
- Reviewed-and-kept: method-level config-first authority intentionally
  leaves ACLs/UI on shipped groups (capability-group architecture is a
  separate workstream).
- **Round 2** (`6116399`): the cost sheet gets the full sealed-envelope
  treatment — CRUD frozen at the model boundary once the window closes
  (governed HoP-authority override with reason + guardian audit), the
  opening ceremony stamps a SHA-256 fingerprint (`OPEN-COSTSHEET`), and
  ranking consumes the anticipated true cost only through that stamp
  (unstamped = sealed forever; mismatch = `SEC-COSTSHEET-TAMPER`, ranking
  aborts). Controller-level reviewer-portal atomicity regression test
  (HttpCase); the late-HoP breach now also writes an exception-register
  entry.

## Design docs
`docs/BEAST_PROC_PROGRAM_PLAN.md`, `docs/POLICY_FIT_REVIEW_2026-07.md`,
`docs/PR_HUB_BLAST_RADIUS.md`, `docs/TENDER_EVAL_REDESIGN.md`,
`docs/WORKSTREAM_II_DECISIONS.md`, `docs/HANDOFF_TRACKS_BCD.md`.

## Upgrade notes
- `-u beast_proc_core` (full cascade) is required — partial upgrades break on
  cross-module view rewrites (removed fields referenced by stored views).
- Two pre-migrations run automatically: `beast_proc_evaluation` 14.0.1.1.0
  (survey-layer metadata) and `beast_proc_pr` 14.0.1.1.0 (emergency-wizard
  metadata).

---
🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01MTeCAe2NHG3tYQgv6ZUb9w
