# PR Hub — Blast-Radius Analysis (Track E + Policy-Fit changes)

The PR (`beast.proc.request`) is the central hub: 8 modules extend it via `pr_ext.py`
(tender, evaluation, sourcing, fasttrack, contract, award, delivery, po), and it is
referenced across ~78 files. Every planned change must be classified as either
**PR-transparent** (contained in a sub-transaction, the PR only observes outcomes) or
**PR-moving** (touches the hub contract). This doc sets that boundary technically so we
never move the hub by accident. Companion to `docs/POLICY_FIT_REVIEW_2026-07.md` and
`docs/TENDER_EVAL_REDESIGN.md`.

## 1. The PR hub contract (the invariant surface — the blast-radius boundary)

These are the things a change may NOT alter without an explicit, isolated migration batch:

1. **The stage graph** (`beast_proc_pr/data/beast_pr_workflow.xml`):
   `submitted(10) → business_review(20, is_approval) → budget_check(30, is_approval) →
   doa_approval(35, is_approval) → approved(40, auto_advance) → sourcing(50) → tendering →
   bidding → evaluation → awarded(is_approval) → contracted → po_issued → delivered →
   closed`. Stage **codes** are a public contract: consumed by the engine, the approvals
   bridge, the sourcing/tender/eval workflow_ext gates, `NEXT_ACTION_HANDOFFS`, matrix
   seeds, and PR-spanning tests.
2. **Engine is the SOLE state mutator.** Sub-transactions (`beast.sourcing.case`,
   `beast.tender.event`, `beast.evaluation`, `beast.award`) never write `pr.state`; they
   advance the PR only through `beast_advance()` gated by `workflow_ext.advance()`.
3. **The stage-exit gate contract** (`beast_proc_tender/models/workflow_ext.py`,
   `beast_proc_sourcing`): a competitive PR cannot leave `sourcing` (strategy approved),
   `tendering` (released), `bidding` (submissions closed+sealed), or `evaluation`
   (evaluation locked + committee closed + ruling verdict not rejected) until the nested
   transaction hits its milestone. **This is the seam that keeps Track E out of the PR.**
4. **The approvals-bridge contract** (`beast_proc_approvals/approval_bridge.py`): entering
   an `is_approval` stage auto-opens a `beast.approval.matrix`-resolved request keyed by
   `(stage_code, amount_sar, department/org, category)`. Decisions advance the PR.
5. **`pr_ext` link fields** (the 8 extensions): additive tabs/fields/computes on the PR
   form. Downstream reads (e.g. reporting `home_dashboard.py`, e2e journeys) depend on them.
6. **The budget/dimension gate** at `budget_check` (cleared full-amount reservation) and
   the financial-dimension resolution at submit.

## 2. Classification of the planned changes

### A. PR-TRANSPARENT — contained downstream, do NOT move the hub

These operate entirely inside a sub-transaction; the PR interacts only via existing
`pr_ext` links + the existing stage-exit gate. **Blast radius on the PR = none**, provided
the gate signatures (§1.3) are unchanged and new rules are added as extra *conditions
inside* the existing gate, not as new PR stages.

- **Track E**: operational addendum, spend-classification cost sheet, cost lines, event
  ops-cost rate catalog, true-cost rollups, C1←true-cost, **C2–C5 commercial scorer**,
  Lead-Time criterion, M1–M5 gate, committee-survey technical scoring, external reviewers
  + reviewer portal. All on `tender.event`/`evaluation`/`bid.submission`/`ranking.line`/
  `committee`. The PR sees only: the existing `tender_event_ids`/`evaluation_ids` links and
  the existing `evaluation`-stage exit gate (which already reads eval-locked + committee-
  closed + ruling verdict — Track A A1 added the verdict condition *inside* that gate,
  the model for how to extend without moving the PR).
- **Downstream policy items**: subcontracting engine, vendor Tier 1–4, critical-failure
  register, 5-band rating / PIN / dispute clocks, LOI + unsuccessful-vendor notifications,
  contracting review trio, PO VAT/payment-terms, PO scope-change sign-off, closure
  invoice check. All on `vendor`/`contract`/`delivery`/`po` — PR-transparent.

**Guardrail for group A:** any new stop condition (e.g. "M1–M5 must pass before award")
is implemented as an added check *within* `workflow_ext.advance()` for the relevant stage
(or the award readiness gate), reusing the Track-A pattern. No new PR stage, no stage-code
change → the hub does not move.

### B. PR-MOVING — touches the hub, bounded and explicit

| # | Change | PR touchpoint | Blast | Containment |
|---|--------|---------------|-------|-------------|
| B1 | **PR DoA redesign** (dept-head/delegate approver; de-dup `business_review` vs `doa_approval`) | Stage graph + approver resolution + matrix seeds | **HIGH if the stage set changes; MEDIUM if only resolution changes** | Prefer changing **approver RESOLUTION only** (derive department head + standing delegate in the bridge) and keep both stage codes → medium blast. Removing/merging a stage = schema+data migration of `beast.workflow.stage` records **and in-flight `beast.workflow.instance` rows** + full regression (below). Do it as one isolated batch. Tied to the **parked DoA decision** — don't start until reopened. |
| B2 | **Category package replaces PR `SUBMISSION_DOC_SLOTS`** | PR submit doc validation + PR form binary slots (`beast_pr.py:49-54,1242-1251`) | **MEDIUM** | Add the category-package requirement **additively**; keep existing slots functioning; flip enforcement behind a config flag; migrate event-context doc mandate. |
| B3 | **SOW mandatory for Corporate + section enforcement; single/sole justification at PR** | New PR field(s) + submit validation | **LOW–MED** | Additive fields; config-gated enforcement; no stage change. |
| B4 | **Threshold breakpoints 100k/500k/1M + >1M→CEO** | Matrix + sourcing band **seed data** resolved at PR approval stages; new CEO role | **CONFIG (+ new role group)** | Data re-seed + new `res.groups`; no PR code change, but it changes *which approver* a given PR amount routes to → regression on approval-resolution tests + demo matrices. |

## 3. Guardrails (apply to every batch)

- **Engine-only mutation.** No batch writes `pr.state` directly; transitions go through the
  engine. (Already an invariant — keep it.)
- **Stage-graph changes are the only HIGH-blast operation.** Any add/remove/rename of a PR
  stage code is: (a) its own isolated batch, (b) a data migration of stage records +
  in-flight instances, (c) validated against the **full PR-spanning regression set**, and
  (d) never bundled with feature work. When a policy goal can be met by an added *gate
  condition* instead of a new stage, choose the condition (group A pattern).
- **`pr_ext` additive-only.** No change removes/renames a PR field or tab that a downstream
  module or report reads; new links are additive.
- **Bridge contract stable.** Changing approver *resolution* (who) is far lower-blast than
  changing the *stage set* (when). DoA redesign should favour resolution changes.
- **Sub-transaction seam is the firewall.** Track E richness stays behind the
  `workflow_ext` stage-exit gates; the PR never learns about cost lines, C2–C5, M1–M5, or
  external reviewers except as pass/fail at a gate it already has.

## 4. PR-spanning regression set (run in the DIFF for any group-B batch)

- `beast_proc_pr/tests`: `test_pr`, `test_next_action`, `test_workflow_route`,
  `test_scope_package`, `test_action_hq`.
- `beast_proc_tender/tests/test_route_gates` (7 stage-gate refs) + `test_tender`.
- `beast_proc_award/tests/test_award` (its fixture WALKS the PR through
  business_review → budget_check → doa_approval → sourcing → … → awarded — the canonical
  full-hub walk; any stage change breaks it first).
- `beast_proc_reporting/tests/test_e2e_journeys` (end-to-end PR journeys — note the
  Direct-Low journey is a pre-existing demo-drift failure; diff, don't chase absolute green).
- Full-suite DIFF via `-u beast_proc_core` (cascades to all dependents), comparing the
  change-tree failure SET to the clean baseline (~45 nondeterministic drift failures).

## 5. Bottom line

The overwhelming majority of the redesign + policy work (**all of group A**) is
**PR-transparent** — it lives in the sourcing→awarded sub-transactions behind the existing
stage-exit gates and never moves the hub. Only **four items (B1–B4)** touch the PR, and of
those only **B1 (DoA)** is potentially high-blast — and only if it changes the stage set
rather than approver resolution. The containment strategy is: keep the stage graph frozen,
express new controls as gate conditions (the Track-A A1 pattern), keep `pr_ext` additive,
and treat any stage-graph edit as a dedicated, fully-regressed migration batch.
