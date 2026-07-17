# BEAST PROC — Mandatory E2E Scenario → Test Mapping (merge plan 8.3)

The V2608 ticket carries one mandatory SCENARIO per 9.x flow (17 total in
`docs/handoff/ticket_extracted.txt`; the remaining "scenario validation"
mentions in Parts 1A/1B restate the same flows). Each row below names the
automated tests that exercise the scenario's controls. The suite runs with:

    venv\Scripts\python.exe odoo\odoo-bin -c odoo.conf -d beast_test
      -u <17 modules> --test-enable --test-tags=+beast_proc
      --stop-after-init --http-port=8070

| # | Flow | Scenario essence | Covering tests |
|---|------|------------------|----------------|
| 1 | 9.1 PR intake | Event requester, multi-line, common details applied, smart questions, no finance jargon | `test_event_context_requires_event_dimension`, `test_apply_common_details_wizard`, `test_unanswered_smart_questions_block_att_001`, `fields_view_get` relabel covered by `test_successful_submit_freezes_snapshots` |
| 2 | 9.2 approvals | Approve but return ONE line; only that line reopens | `test_targeted_return_v2_flags_scope_and_resume`, `test_plain_return_reopens_whole_record`, `test_return_defers_approval_reopen_until_resume` |
| 3 | 9.3 budget | External SAR 4.65m confirmation, provisional reservation, indicative remaining balance | `TestBudget` external-mode + indicative-balance tests (batch 2.2), `test_budget_check_banner_names_pending_party` |
| 4 | 9.4 sourcing | SAR 750k complex service → engine recommends RFP; buyer confirms | `TestSourcingRoute` recommendation/confirmation tests, THR-001 market-validation guard tests |
| 5 | 9.5 vendor onboarding | New vendor by e-mail, qualifies before release | `test_invite_by_email_dedupe_and_provisional`, `TestPortalQualificationSync.test_portal_approval_creates_and_qualifies_profile` |
| 6 | 9.6 tender release | Saved template + extra field, committee, release to qualified vendors | `test_release_min_invitations_gate_and_exception`, `test_release_requires_tender_document`, `test_release_hash_freezes_scoring_scale`, committee constitution tests |
| 7 | 9.7 submission | Tampered/invalid workbook rejected with a row/field report, nothing committed | `test_submission_collects_all_violations_with_numeric_check`, `test_submit_blocks_tampered_locked_value`, `test_submit_blocks_missing_mandatory_field` |
| 8 | 9.8 evaluation | Scores 5/4/1 trigger variance moderation; originals retained | `test_variance_beyond_tolerance_autoflags_moderation`, moderation append-only tests |
| 9 | 9.9 ranking | Lowest-price vs best-combined shown transparently | `test_only_qualified_commercial_envelopes_open`, combined-ranking arithmetic tests, `test_fx_conversion_and_comparison_grid` |
| 10 | 9.10 committee | Approve-with-conditions creates a blocking task; vote + evidence in the pack | `test_condition_vote_spawns_blocking_task_and_attachment_mandate`, `test_closure_pack_distribution_and_ack_log` |
| 11 | 9.11 award | Non-lowest recommendation needs justification + higher approval | `test_recommend_non_lowest_requires_justification`, `test_submit_opens_doa_approval_and_approval_locks_award`, guardian flag covered in `_lock_approved` |
| 12 | 9.12 contract | SAR 6.2m triggers a formal contract; reviews run; PO waits for signed sync | `test_assess_amount_over_5m_requires_contract`, `test_open_reviews_gate_signature`, `test_simulated_signature_signs_and_gate_passes`, `test_external_mode_gate_needs_confirmation` |
| 13 | 9.13 PO | PO-only low-value passes readiness; vendor acknowledges + start date | `test_gate_not_required_passes`, `test_readiness_all_pass_ready`, `test_ack_decisions_and_completion_gate` |
| 14 | 9.14 delivery | 80/100 delivered, 75 accepted, 5 rejected w/ evidence, corrective task | `test_partial_then_complete_flow`, `test_receipt_rejected_without_reason_att001`, NCR lifecycle tests, `test_capex_receipt_requires_asset_refs` |
| 15 | 9.15 change | Scope increase beyond threshold blocks + reroutes to higher DoA | `test_amendment_beyond_tolerance`, `test_change_assessment_covers_six_domains`, `test_fundamental_change_spawns_new_pr`, `test_cancellation_change_coordinates_teardown` |
| 16 | 9.16 performance | Poor scores → improvement plan + classification change + follow-up | `test_low_score_soft_flag_only`, `test_improvement_plan_lifecycle`, `test_improvement_plan_escalation_proposes_restriction` |
| 17 | 9.17 closure | Odoo invoice blocked → closure blocked, read-only status | invoice-rule unit tests (`_invoice_rule_pass`), `test_close_generates_pack_releases_reservation_closes_control` (incl. closeout-authority + archive) |

**Coverage verdict.** Every mandatory scenario is exercised by at least one
named automated test; most by several. The Playwright UI gate
(`tools/ui_flow_validation.py`, 14 checks) adds the browser-level walk of
scenarios 1–2 and the approval claim pool.

**Known simplifications.** Scenario 7's "error report download" is the
persisted `validation_report` + full message (no separate file artifact);
scenario 3's indicative balance is informational text, not a ledger.
