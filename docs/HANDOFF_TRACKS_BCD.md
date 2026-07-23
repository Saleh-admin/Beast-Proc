# BEAST PROC — Handoff: Tracks B / C / D (+ parked items)

**Branch:** `additional-changes` (NOT pushed — `gh` is not installed and the
session git identity `SalehLafi24` lacks push access to `Saleh-admin/Beast-Proc`
(403); the user pushes/PRs themselves. PR body ready at `docs/PR_DESCRIPTION.md`).
**As of:** 2026-07-23. Audit findings + progress log: `C:\Users\User\.claude\plans\playful-fluttering-wirth.md`.
Memory: `beast-proc-irregularity-audit-remediation.md`, `beast-proc-config-first-principle.md`, `beast-proc-dev-environment.md`.

---

## 0. How to work here (READ FIRST)

- **Serialized single-writer only.** One process mutates the tree at a time.
  Never run parallel forks/agents that edit files (a past incident: parallel
  git-stash collisions dropped changes). Read-only Explore agents are fine.
- **Validate green-by-DIFF, never absolute green.** `beast_test` carries ~44
  nondeterministic demo-drift failures. Recipe:
  ```
  PYTHONIOENCODING=utf-8 venv/Scripts/python.exe odoo/odoo-bin -c odoo.conf \
    -d beast_test -u beast_proc_core --test-enable --test-tags=+beast_proc \
    --stop-after-init --http-port=8071 --logfile=$TEMP/run.log
  ```
  then extract sorted `: (ERROR|FAIL): Class.method` names and
  `comm -13 $TEMP/trackA_baseline_set.txt <changeset>` — **zero ONLY-IN-HEAD = pass**.
  The baseline set (44 distinct) lives at `$TEMP/trackA_baseline_set.txt`
  (regenerate from a clean `main`/HEAD run if lost).
- Always `PYTHONIOENCODING=utf-8`. Windows; venv at `venv\Scripts\python.exe`.
- Dev server: `beast_dev` on :8069 (demo + seeded scenarios). Backend web
  client renders BLANK under automated Chromium (cold-bundle/single-worker) —
  only the lightweight portal pages automate; verify backend via
  `fields_view_get` (RPC) or the user's own browser.
- Commit only when the user asks; one validated batch per commit.

---

## 1. Track B — config-first cleanup (IN PROGRESS: 24/34 gates)

Convert hard-coded authority `has_group()` gates to
`self._beast_user_in_authority(group_xmlid, param_key='...')`
(`beast_proc_core/models/beast_mixins.py:100`). The resolver falls back to the
shipped group when no `beast_authority.<key>` (or `beast_authority.role.<xmlid>`)
param is set → **default behaviour unchanged**; it also treats `su` + `group_beast_admin`
as authorised.

**DONE (green-by-diff, committed):**
- B1 `c621d3d` — 13 single-group gates (tender addendum/clarification/response_template/operational_addendum; sourcing route_deviation/strategy_approve; delivery closure/receipt.receive; vendor classification/renew/restrict/scorecard_approve; po.issue).
- B2 `6e0cac4` — 6 multi-group/identity gates. **Multi-group (A-or-B) pattern:** two resolver calls sharing ONE `param_key` — `self._beast_user_in_authority('A', param_key='k') or self._beast_user_in_authority('B', param_key='k')` (default = A-or-B; one param overrides). Preserve identity branches (`== requester`, `== evaluator_id`) verbatim.
- B3 `9e308b5` — 2 non-mixin HOPS (call the resolver via a related mixin-carrying record): PR-line via `request_id`; vendor-improvement via `vendor_profile_id`.

**LEAVE-EXPLICIT exceptions (do NOT convert — learned the hard way):**
- **Gates that must deny `su`** → the resolver exempts su, which regresses
  strict-SoD tests. Example: `beast_contract.py` legal terminate /
  confirm_external_signature (`TestContract.test_external_mode_gate_needs_confirmation`).
- **Methods on ARBITRARY / non-mixin records** → no reliable record to hop
  through. Example: `beast.override.log.record()` (target can be `beast.event`,
  which has no transaction mixin → `AttributeError`).

**REMAINDER (pending) — from the classified inventory:**
1. **Add `beast.transaction.mixin`** to these models, then convert their gates
   (this is a **schema change** — new audit columns; validate carefully):
   - `beast_proc_catalogue/models/beast_catalogue_request.py:121` (`FPA_GROUP` → `budget.fpa`) and `:384` (`catalogue.merge`)
   - `beast_proc_catalogue/models/beast_catalogue_item.py:310` (`catalogue.publish`)
   - `beast_proc_budget/models/budget_transfer.py:77` (`budget.transfer`)
   - `beast_proc_pr/models/master_requests.py:87` (`masterdata.step`) and `:312` (`access.decision`)
   (Alternative to adding the mixin: hop via a related record if one always exists.)
2. **`bid_submission.py:392/395`** — envelope-separation gate: a positive
   3-tuple `FULL_ACCESS_GROUPS` (`:44-48` tender_admin/bid_opener/admin) PLUS a
   **negative** `technical_evaluator` check. Convert the positive set (paired
   resolver calls) but keep the negative role scope. Bespoke — test it hard.
3. **B4 (cosmetic config-first):** `'business_review'` stage literal is inlined
   at `beast_proc_po/models/po_change.py:182` and `purchase_order_ext.py:348`
   (`pr.beast_return_to('business_review', ...)`) — extract a module constant
   like the existing `BUDGET_STAGE_CODE` in `budget/workflow_ext.py:26`. Unify
   the two same-group constants `FPA_GROUP_XMLID` (`budget/workflow_ext.py:27`)
   and `FPA_GROUP` (`catalogue_request.py:118`) → one name.
4. **Deferred (overlaps emergency redesign — see §4):** `beast_fasttrack.py:200`
   (`fasttrack.edit`) and `:386` (`fasttrack.approve`) — HoP hard-coded instead
   of the DoA engine. Handle inside the emergency redesign, not here.

**Correctly SKIPPED (do not touch):** admin/su-only `has_group('group_beast_admin')`
exemptions, UI-visibility `is_buyer` computes, `base.*` group checks, the
resolver body itself, and committee-membership gates where the real authority is
membership not a role group.

---

## 2. Track C — de-duplication (NOT STARTED)

Order after B (consolidated logic should sit on the resolver). Behavior
consolidation → **small batches, each green-by-diff**. Line refs below have
DRIFTED since the audit — re-grep before editing. Items (from the plan §C):

1. **Two scoring engines** — criterion (`beast.evaluation.score` → ranking →
   award, authoritative) vs survey (`beast.committee.survey` →
   `committee._compute_committee_score`, chair-reason only, reaches no gate).
   *Partly handled:* the committee-survey UI is already HIDDEN (`949c02b`); full
   retirement (remove the model / repoint the chair pass/fail gate to the
   criteria technical score) is the Track-C step. User previously chose
   "hide-only" — reconfirm before deleting the model.
2. **Scoring-validation (weight=100 / extreme-evidence / mandatory-reason) coded
   5×** — `evaluation_score.py`, `vendor_scorecard.py`, `evaluation_template.py`,
   `tender_event.py` → one shared mixin in `beast_proc_core`.
3. **"Committed PO spend" computed 3×** with different state filters —
   `beast_contract.py`, `home_dashboard.py`, `closure.py` → one helper on
   `beast.po.control`.
4. **"Open-PO aging" computed 2×** (`closure.py` honors `beast_delivery.aging_days`;
   `home_dashboard.py` ignores it) → one helper.
5. **PO value-change → PR re-approval implemented twice** — `purchase_order_ext.py`
   and `po_change.py` both call `pr.beast_return_to('business_review')`; can both
   fire for one edit → converge to one path.
6. **"Effective approval mode" (strictest-wins) resolved twice** —
   `approval_bridge.py` vs `beast_pr.py` (DoA preview can drift from real request).
7. **PR GL/dimension auto-derivation duplicated 3–4×** in `beast_pr.py`
   onchange/preset/submit → one shared derivation method.
8. **Tender A/B exit-gate duplicated** — `tender/workflow_ext.py` re-implements
   the bidding sealed-gate on the tendering branch.
9. **Immutability write-guards near-identical 3×** — `beast_award.py`,
   `tender_event.py`, `response_template.py` → shared guard mixin.
10. **Field-level dups (plan §D):** `context_type` vs `context_applicability`
    (normalize the name — wide, lockstep rename); `milestone.state` mirrors
    `receipt.state`; contract `vendor_profile_id` stored vs related elsewhere;
    committee config copied across `committee.template` /
    `evaluation.template.committee` / live `committee`.

---

## 3. Track D — dead-code removal (NOT STARTED)

Last (once nothing live depends on it). Each self-contained; good "visible win"
batches. Items (plan §E):

1. **MoF L1/L3 rule engine — `beast.fd.rule` is a retired shell** (biggest
   orphan). `_matching_rules`/`_apply_rule` have no callers; `resolve_line`
   ignores the params callers pass; config fields have zero effect; orphan
   action/tree view + misleading `rule_explanation_html`. Retire the model +
   views + the dead crosswalk path.
2. **Eval-template fields never read:** `min_score`, `mandatory_reviewer_ids`,
   `approval_requirement`, `spend_pool_code`, `combined_weights`.
3. **Award `basis_type`** half-built (`best_value`/`split`/`multi_vendor`/`bafo`
   never differentiated downstream).
4. **Inert engagement-score fields** — `beast.vendor.engagement.score` (always 0),
   `beast.vendor.scorecard.engagement_score` (captured, never used).
5. **PR `budget_validation_json`** — written, read by nothing.
6. **Dead `approved` handoff** — `approved` is `auto_advance=True`, so the PR
   never rests there; `begin_sourcing` handoff + `approved` in
   `ADVANCEABLE_STAGES` can't fire.
7. **`SOURCING_ROUTE_CODES` constant unused**; `allowed_sourcing_routes`
   validated nowhere.
8. **Reporting variant model** (`selection_fields`/`measure_fields`) saved but
   never applied at execution.

---

## 4. PARKED — Emergency / fast-track redesign (scoped, NOT built)

User's requirements (verbatim intent):
- Emergency requests **are PRs** with a summarized, recorded cycle — not a
  separate wizard/model. Fold onto the PR; the ERR (`beast.err`) may stay ONLY
  because it **auto-generates** records (auto-seeds a "why it happened"
  root-cause row per fast-tracked EPA; auto-raises at event close).
- The continuity flag button must be **red, labelled "Emergency request"**
  (currently a plain `business_continuity` boolean at `beast_pr_views.xml:145`).
- **Emergency is a REQUEST, not automatic.** Eligibility gate: only when the
  PR's need-by is within a configured window of the event dates.
- **Event config needs an "Event Essentials" section** (from the SS24 sheet):
  **Pre-Production Dates, Event Live Dates, Load-Out Dates** (+ name/venue/
  contact/RFP/category which map to existing event/addendum fields). The event
  model today has only `date_start`/`date_end` — add these + an emergency
  lead-time threshold. Need-by is computed against production/live dates.
- Once fast-tracked, take the **simplest path** — skip every stage marked
  skippable. NB: the stage model (`beast.workflow.stage`) has NO positive
  `skippable` flag, only `protected` (never-skippable); `skip_to()` skips all
  non-protected stages. Consider adding an explicit skippable concept, and make
  the emergency/bidding path **require picking ≥1 vendor** (today a fast-tracked
  PR can skip the tender entirely, bypassing the universal min-vendor gate).

Full code map is in the session history (wizard `beast.emergency.request.wizard`;
ERR in `beast_proc_fasttrack/models/beast_err.py`; PR emergency fields
`business_continuity`/`emergency_initiated`/`emergency_reason`/`emergency_hop_deadline`).
This overlaps Track-B fasttrack gates (§1.4) and Track-C scoring — do it as its
own workstream.

---

## 5. What's already shipped this branch (context)

Track A (correctness) + Track E (cost-sheet tender/bid/eval redesign: operational
addendum, category package, cost-sheet portal, external-reviewer portal, survey
removal, demo) + Batch F (emergency path v1) + Batch G (PO VAT/WHT) + P1-DoA +
GL-first budget + approvals-visibility/least-privilege/config-reorg (Batches
A–D of the *additional-changes* program) + Playwright full-cycle test (3 reviewer
bugs fixed) + committee-survey-UI hidden + closure-pack crash fix + Track B
B1–B3. See `git log --oneline main..additional-changes` (~48 commits).

**Seeded in `beast_dev` for testing:** SoundStorm Cleaning demo + `tools/seed_sourcing_scenarios.py`
scenarios (event-context PRs across every value band, urgency, emergency,
multi-category; a tendering-stage tender with 3 bidding vendors; an
evaluation-stage tender) + a properly-released demo tender (#20, Release-Freeze
hash populated). Helper scripts: `tools/ui_full_cycle.py`, `tools/ui_walkthrough.py`,
`tools/ui_portal_record.py`.

**Recommended next-session order:** finish Track B remainder (§1) → Track D
(self-contained, low-risk, visible) → Track C (riskier consolidation) → emergency
redesign as its own workstream. Or take the emergency redesign first if the user
prioritises it.
