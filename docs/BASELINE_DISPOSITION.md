# beast_test Baseline Failure Disposition (44 tests)

**Date:** 23 July 2026 (R0). Release-gate artifact: every baseline failure has
a written disposition — "green-by-diff" is the *validation method*, this
document is the *evidence* behind it.

## Root cause (common to all 44)

`beast_test` cannot be built as a clean `--without-demo` install: the legacy
`odoo-infra-staging-v2` landscape (on the addons path, third-party) hard-fails
fresh installation (documented 2026-07-20: `psae_rental_base` menu refs,
`psae_rental_approval` fragile views, `wt_analytic_lock.nec_event` required
selection breaking every setUp on a demo-free DB). The practical test DB is a
`pg_restore` of `beast_dev`, which carries **demo data the test fixtures do
not expect**: extra demo approver users seeded into approval matrices, demo
budget versions/lines, demo dimension registry state (dimension 1 disabled),
demo workflow routes and catalogue records. The 44 failures are the stable
fingerprint of that drift — the same set across 10+ consecutive full runs on
2026-07-23 (zero churn all day), and every failure signature matches a
demo-record collision, not product logic.

**Disposition method:** (a) set-stability across runs; (b) per-family failure
signatures below; (c) the production-clone upgrade rehearsal (release gate)
exercises the same code against production-shaped data. Individually
re-running each test on a demo-free DB is blocked by the landscape constraint
(decision D10).

## Families

### F1 — Approval-matrix demo drift (13 tests) — disposition: ENVIRONMENT
Demo approver users (`beast_demo_approver*`) sit in the restored matrices, so
resolver counts/assignments differ from fixture expectations.
- TestApprovalMatrix.test_resolution_band_and_alternate
- TestApprovalsBridge.test_request_resolution_and_callback
- TestApprovalStageWiring — all 11 (6 ERROR + 5 FAIL): approver_activity,
  non_approver_decision, per_decision_delegation, refusal_returns,
  return_defers_reopen, targeted_refusal, sees_all_stage_approvers,
  entering_stage_opens_request, parallel_two_approvers,
  sequential_two_approvers, single_named_approver

### F2 — Budget demo drift (15 tests) — disposition: ENVIRONMENT
Demo budget versions/lines/policies collide with fixture-created ones
(duplicate version names, pre-existing reservations, changed availability).
- TestBudgetClearance — 4 (both_modes, duplicate_reservation,
  external_clears, reconcile_provisional)
- TestBudgetLineAutoGeneration — 2 (preexisting_versions, version_defaults)
- TestBudgetValidation — 2 (period_check, odoo_budget_location_tolerance)
- TestBudgetStageWiring — 3 (external_indicative_balance, mode_rule_overrides,
  pending_external_notifies)
- TestExternalEvidenceFlow — 4 (evidence_mandatory, mandate_off,
  pending_until_approver, rejection_voids)

### F3 — Dimension-registry demo drift (5 tests) — disposition: ENVIRONMENT
The restored registry has dimension 1 disabled / altered group links.
- TestDimensionSubstrate.test_registry_seed_and_enablement
- TestPrSubmission: static_dimension_auto_sets, event_context_requires_event
  _dimension, context_flip_clears_incompatible_keys, event_docs_mandatory

### F4 — PR/journey demo drift (8 tests) — disposition: ENVIRONMENT
End-to-end journeys traverse F1+F2 territory; catalogue/route fixtures collide
with demo records.
- TestDirectLowJourney.test_full_journey
- TestPrSubmission: catalogue_cycle_autolinks, targeted_return_v2,
  advance_stage_button, budget_check_banner, doa_preview_reads_matrix_live
- TestSourcingRoute — 3 (competitive_below_threshold, complete_strategy
  _advances, lead_time_without_vendor)

### F5 — Designer/route demo drift (2 tests) — disposition: ENVIRONMENT
Demo workflow routes/definitions present in the restored DB alter expected
row sets/ordering.
- TestWorkflowDesigner.test_designer_load_and_reorder
- TestWorkflowRoute.test_closest_match_precedence

## Standing rules

1. Any NEW failure outside this set = regression → fix before commit
   (enforced every batch via `comm -13 baseline <run>`).
2. Any test LEAVING this set gets investigated (a fixture that suddenly
   passes may mean demo data changed — re-baseline consciously).
3. This document is re-issued whenever the baseline is re-captured.
4. The release gate additionally requires the production-clone full-cascade
   upgrade rehearsal (master plan §12) — that, not this local DB, is the
   deployment-readiness evidence.
