---
name: beast-proc-evaluation-engine-program
description: "Active program — 2-template evaluation engine, bidding stage, reviewer portal, recommendation→accept/override→confirm; exists-vs-build map"
metadata: 
  node_type: memory
  type: project
  originSessionId: 103fc53c-95ff-48ed-a474-eaca10134af6
---

Program kicked off 2026-07-19 from a run of user messages. Governed by [[beast-proc-config-first-principle]]. Builds on [[beast-proc-reengineering-program]].

**User's target model (two template LEVELS):**
1. **Tender template** (vendor-facing): clears an already-onboarded vendor in the ENGAGEMENT after he fills the result; approved by 1+ committees per config. Each committee optionally has a survey; by weight one dept/committee has the RULING vote. The committee HEAD (or delegate) approves; the winner is the weight leader in config. Survey is SENT TO THE VENDOR.
2. **Evaluation template** (internal): an internal survey, set per committee, filled by a POOL of reviewers stored as a MAILING TEMPLATE; answers weighed for a final result; sent to INTERNAL users, each committee weighted, survey optional. Total answers weighed on the SAME weights as the tender template.
Then: system produces a RECOMMENDATION → requesting department ACCEPTS the auto-suggestion OR files an OVERRIDE (pick another option + reason) → HEAD OF PROCUREMENT confirms.

**Exists-vs-build map (from code survey 2026-07-19):**
- EXISTS/reuse: `beast.evaluation.template` (+committee lines w/ `weight`, `is_approving`, `survey_line_ids` `kind`=self/vendor/engagement); `beast.response.template` (bid envelope, singular per tender); committee `weighted_score`/head approve-reject-delegate/reason-on-override; `beast.award` chain (system proposes rank-1 → buyer recommend → chair endorse → DoA approve); engagement distribution to vendors (`tender_event.action_distribute_engagement`, `beast.vendor.engagement`); workflow engine `beast.workflow.definition`/`.stage`/`.instance` + `beast.approval.matrix` (stage_code) + `beast.workflow.route`.
- BUILD (does NOT exist): (a) weight-leader RULING VOTE among committees; (b) internal-reviewer POOL distribution + reusable reviewer MAILING TEMPLATE (self surveys are currently member-scored, not sent); (c) requester ACCEPT/OVERRIDE-with-reason step in award chain; (d) explicit stored system-recommendation (only rank-1 dashboard HTML today); (e) reviewer PORTAL dashboard (PR full picture + scope package + vendor inputs); (f) "Bidding" workflow stage (separate vendor-lock from bid-close; buyer officially closes bidding to proceed); (g) workflow-level config: allowed tender templates (buyer picks; all tenders allowed, template is the constraint), requester "suggest vendor" permission (invite existing + onboard new; workflow-level), requester "build survey from PR" permission (separate); (h) tender visible + buyer-editable from PR.

**Confirmed decisions:** all tenders allowed — the TENDER TEMPLATE is specified on the workflow (a dept can have several to pick from). Requester suggest-vendor = BOTH invite-existing + onboard-new, set at WORKFLOW level, SEPARATE from survey-build permission. Surveys almost always come from a template. Buyer can always edit; requester gated by config.

**SHIPPED (all committed + deployed + full suite green):**
- invitation-stats bug (3ee682b) — `_compute_workspace`/`_compute_rfq_health` had NO `@api.depends`; PR `_compute_tender_related_counts` depended only on `tender_event_ids`; added invitation/submission/clarification deps.
- Ruling vote (3ee682b) — `beast.evaluation.ruling_committee_id`/`engagement_verdict`/`_html` = highest-weight APPROVING committee decides ("primary shareholder"); "Committees & Verdict" page on the evaluation form.
- Bidding stage (6c01f89) — new `bidding` PR state + workflow stage (seq 65, DATA). `workflow_ext.advance()` is config-aware/dual-mode: with a Bidding stage, Tendering exits on RELEASED and Bidding exits on submissions-closed; without one, legacy Tendering→Evaluation. action_release auto-advances Tendering→Bidding; action_close_submissions Bidding→Evaluation. PR buttons Open Bidding / Close Bidding.
- Config-first authority (2cc02c7) — resolver on `beast.transaction.mixin` (`_beast_authority_xmlids`/`_beast_user_in_authority`): per-action `beast_authority.<key>` → per-role `beast_authority.role.<group_xmlid>` → shipped default. `_assert_group` (tender+award) takes `param_key`. Keys: tender_award, tender_cancel, award_no_award, award_cancel. Docs: docs/CONFIG_AUTHORITY.md. Suite at 528.
- #38 workflow allowed tender templates (0d6c3f7) — `beast.workflow.route.allowed_template_ids` (m2m→`beast.evaluation.template`) added VIA beast_proc_evaluation `workflow_route_ext.py` (*_ext pattern; empty=all allowed). PR `_allowed_evaluation_template_ids()` = `route_id or _resolve_workflow_route()` (works in draft) → computed `route_allowed_template_ids` (allowed-else-all) drives the m2o domains; `@api.constrains` on PR `suggested_evaluation_template_id` AND evaluation `applied_template_id`; buyer-facing `_raise` guard in `action_apply_template`; `_autogenerate_evaluation` clamps a conflicting default to `allowed[:1]` (workflow wins). Views: route form field + dynamic domains. New test_route_allowed_templates.py (6). Suite 528→534.

**NEXT (tasks #39-42):** #39 requester suggest-vendor + build-survey-from-PR perms (workflow-level — likely 2 booleans on `beast.workflow.route`, mirror the #38 *_ext pattern; buyer always can, requester gated; move requester straight to survey building from PR); #40 tender editable from PR; #41 reviewer portal (emailed token → PR summary + survey, no login, stored by email); #42 recommendation → requester accept/override(reason) → procurement-head confirm (wire into beast.award; highest weighted-score vendor = recommendation).

**OPEN design questions (asked 2026-07-19, awaiting answers):** two-template as 2 records vs 1 with 2 sections; exact weight-leader ruling-vote semantics; reviewer channel (portal vs mail vs both) + "mailing template" = reusable reviewer list per committee; where to insert requester accept/override vs existing DoA "confirm".
