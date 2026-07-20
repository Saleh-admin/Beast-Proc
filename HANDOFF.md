# BEAST PROC — Session Handoff

**Last updated:** 2026-07-20 · **Branch:** `main` · **Suite:** 542 tests, 0 failed (MoF GL-first Stage 1 shipped).

This file lets a fresh Claude session (or a human) pick up exactly where we
left off. Read this first, then `docs/handoff/memory/` for the full context
(those are copies of the machine-local Claude memory, which does NOT travel
between machines — the copies in the repo are the source of truth on a new
machine).

---

## 1. What this project is

Odoo 14 **Enterprise** procurement platform ("BEAST PROC") for MDLBEAST —
~19 `beast_proc_*` addons under `addons/`. The Purchase Request (PR) is the
hub of the whole lifecycle (intake → approvals → sourcing → tendering →
bidding → evaluation → award → contract → PO → delivery → close).

**Repo scope:** only the project is tracked (493 files: `addons/`, `docs/`,
`odoo.conf`, `requirements-win310.txt`, `tools/`). Odoo core (`odoo/`),
`enterprise/`, and `odoo-infra-staging-v2/` are **gitignored** — they are
cloned/installed separately on each machine.

### ⚠️ External dependency NOT in this repo
`odoo-infra-staging-v2/custom_vendor_portal` (the `portal.vendor` model) is a
pre-existing custom module the tender/vendor flows integrate with. It is
gitignored. On a new machine you must obtain it separately and place it on
the addons path, or the vendor-portal integration (invites, engagement,
reviewer portal) won't load. The code guards `'portal.vendor' not in env`, so
tests skip gracefully, but the live features need it.

---

## 2. Environment & exact commands (Windows, native)

- Python venv: `venv\Scripts\python.exe`
- DBs: `beast_dev` (interactive, :8069), `beast_test` (tests, :8070), dev
  upgrades on :8071.
- Shell: Git Bash (the `Bash` tool) and PowerShell both available.

**Full test suite** (upgrading `beast_proc_core` cascades ALL dependents =
whole suite):
```
venv/Scripts/python.exe odoo/odoo-bin -c odoo.conf -d beast_test \
  -u beast_proc_core --test-enable --test-tags=+beast_proc \
  --stop-after-init --http-port=8070 --logfile=<scratchpad>/suite.log
```
Result line to grep: `N failed, M error(s) of K tests`.

**Focused test:** `--test-tags=":TestClassName"` with `-u <module>` (and any
modules whose data/models the test needs, e.g. `-u beast_proc_pr` to get new
workflow-stage seed data created).

**Deploy rhythm to beast_dev:**
1. Kill 8069: `pid=$(netstat -ano | grep ":8069" | grep LISTENING | head -1 | awk '{print $NF}'); taskkill //PID $pid //F`
2. Upgrade on 8071: `... -d beast_dev -u <modules> --stop-after-init --http-port=8071 --logfile=...`
3. Restart 8069 (backgrounded): `... -d beast_dev --logfile=...`
4. Verify: `curl -s -o /dev/null -w "%{http_code}" http://localhost:8069/web/login` → `200`
- NOTE: a background "Restart beast_dev server failed exit 1" notification is
  the OLD killed 8069 task closing — harmless.

**Git commits:** heredoc `git commit --quiet -F -`, end body with
`Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>`.

---

## 3. Architecture facts you must know

- **Workflow engine is config-driven and the SOLE state mutator.**
  `beast.workflow.definition` + `beast.workflow.stage` (stage `code` == the
  transaction `state` value) + `beast.workflow.instance` (runtime). The PR
  lifecycle is `data` in `addons/beast_proc_pr/data/beast_pr_workflow.xml`.
- **Approval matrix** `beast.approval.matrix` (keyed by `stage_code`, value
  bands) defines WHO approves; the stage defines WHERE (`is_approval`).
- **Config-first principle (standing directive):** NO hard-coded approvals /
  roles / stages. See `docs/CONFIG_AUTHORITY.md`.
- **Dependency-correct extension:** a downstream module extends the PR (or
  workflow.route) via its own `*_ext.py` (`_inherit=...`); base modules never
  reference higher modules. Use `self.env.get('model')` / `'model' not in
  self.env` guards for optional cross-module models.
- **Two-template evaluation model** (user's mental model, confirmed
  2026-07-19): (1) **Tender template** = vendor-facing ENGAGEMENT; committees
  each optionally have a survey + a weight; the head says yes/no but the
  **highest-weight ("primary shareholder") committee rules**. (2)
  **Evaluation template** = INTERNAL survey filled by a POOL of reviewers,
  weighted → highest-scoring vendor is the **system recommendation**; the
  requesting dept may override with a reason → procurement head confirms.
  Today both are modelled as ONE `beast.evaluation.template` with per-committee
  survey `kind` (self / vendor / engagement) — kept as one record by decision.

---

## 4. Active program: Evaluation Engine (started 2026-07-19)

Full detail in `docs/handoff/memory/beast-proc-evaluation-engine-program.md`.
Tracked as tasks #36–42.

### ✅ Shipped this session (all committed, deployed, suite green)
| Commit | What |
|---|---|
| `0d6c3f7` | **#38 — Workflow allowed tender templates.** `beast.workflow.route.allowed_template_ids` (m2m→`beast.evaluation.template`) added via `beast_proc_evaluation/workflow_route_ext.py` (`*_ext`; empty=all). PR `_allowed_evaluation_template_ids()` (route_id or live resolve → works in draft) → computed `route_allowed_template_ids` drives dynamic domains; `@api.constrains` on PR `suggested_evaluation_template_id` + eval `applied_template_id`; `_raise` guard in `action_apply_template`; auto-gen clamps a conflicting default to the route set. New `test_route_allowed_templates.py` (6). |
| `3ee682b` | **Invitation-stats bug fix** (`@api.depends` were missing on `_compute_workspace`/`_compute_rfq_health`; PR counts depended only on `tender_event_ids`) + **ruling vote** (`beast.evaluation.ruling_committee_id`/`engagement_verdict`, "Committees & Verdict" page) |
| `6c01f89` | **Bidding stage** — split Tendering; new `bidding` PR state + workflow stage (seq 65); `workflow_ext.advance()` config-aware/dual-mode; auto-advance release→bidding, close→evaluation; Open/Close Bidding buttons |
| `2cc02c7` | **Config-first authority** — resolver on `beast.transaction.mixin` (`_beast_user_in_authority`), `_assert_group(param_key=...)`; keys `tender_award`/`tender_cancel`/`award_no_award`/`award_cancel`; `docs/CONFIG_AUTHORITY.md` |
| (earlier) `43f7a29` | vendor invite → custom_vendor_portal onboarding + "see all vendors" views |

### ⏳ Remaining (in priority order)
- **#39 — Requester permissions (workflow-level).** `can suggest vendor`
  (BOTH invite-existing + onboard-new) and, SEPARATELY, `build survey from
  PR`. Buyer always can; requester gated by these flags. Set on the workflow
  (route) level. Move the requester straight to survey building from the PR.
- **#40 — Tender editable from the PR.** Surface the tender on the PR so users
  who need it can open it; buyer (and permitted requesters) edit it there.
  Today the Tendering tab is read-only; Action HQ opens it. Add an Open/edit
  path from the tab.
- **#41 — Reviewer portal (Batch 2).** Internal reviewers get an EMAILED
  token link to ONE page showing the PR full-picture summary (scope package +
  vendor inputs) AND the survey, fillable WITHOUT login; responses stored by
  email; feed committee weighted scores. Reusable reviewer list ("mailing
  template") per committee. Use native `survey.user_input` tokens; a portal
  controller renders PR-summary + survey by token. PR summary is the SAME for
  all reviewers.
- **#42 — Recommendation → accept/override → confirm (Batch 3).** Highest
  weighted-score vendor = system recommendation (today only rank-1 dashboard
  HTML — make it explicit). Requesting dept ACCEPTS or OVERRIDES with a reason
  → procurement head (matrix/config-configurable) approves/denies the
  override. Wire into `beast.award` (which already has propose→recommend→
  endorse→DoA-approve; INSERT the requester accept/override step).

---

## 5. Key model map (from a 2026-07-19 code survey)

- `beast.evaluation.template` (methodology): `criterion_ids`, `committee_ids`
  (each: `weight`, `is_approving`, `committee_template_id`, `survey_line_ids`
  with `kind` self/vendor/engagement), `response_template_code`,
  `mandatory_reviewer_ids`, `combined_weights`.
- `beast.response.template` = the bid-response ENVELOPE (fields per envelope),
  NOT a scored survey. Tender `template_id` → this.
- `beast.committee` / `beast.committee.survey` (`kind`, `weight`, `min_pass`,
  `result_score`); committee `weighted_score`/`score_pass`, head
  approve/reject/delegate, `decision`/`decision_reason`.
- `beast.evaluation`: `applied_template_id`, `committee_ids`, ranking
  (`ranking_line_ids`), `dashboard_html` (renders rank-1 "recommendation"),
  NEW `ruling_committee_id`/`engagement_verdict`. No stored recommendation /
  no requester accept-override yet (that's #42).
- `beast.award` (`beast_proc_award`): full award chain — `action_propose`
  (system proposes rank-1) → `action_recommend` (buyer) → `action_endorse`
  (chair) → `action_submit_for_approval` (DoA matrix) → `_lock_approved`
  (calls `tender.action_mark_awarded`). `action_no_award`, `action_cancel`.
- Engagement distribution to vendors:
  `tender_event.action_distribute_engagement` (native `survey.user_input` per
  approved invited vendor) → `beast.vendor.engagement`.
- Workflow: `beast.workflow.definition`/`.stage`/`.instance` +
  `beast.approval.matrix` + `beast.workflow.route` (preconditions per
  context/dept/workflow; has `allow_dimension_override`).
- Reviewers: internal `self` surveys are currently MEMBER-scored, NOT sent —
  #41 adds the pool/mailing distribution + no-login portal page.

---

## 6. Gotchas / lessons

- **Test env runs as uid 1 (su).** Some ACL/record-rule behaviours differ;
  see `docs/handoff/memory/beast-proc-odoo14-test-env-record-rules.md`.
- **Non-stored computes need `@api.depends`** or the web client won't
  re-fetch them (that was the invitation-stats bug).
- **Orphan `ir.actions.act_window`** left by removed Enterprise modules
  (`followup.send`, `documents.account.folder.setting`) were deleted from
  `beast_dev` — if you restore an old backup they may reappear and break
  `get_bindings` (KeyError on view load); delete the orphan action(s).
- **User prefers plain-text decisions** over the AskUserQuestion modal for
  routine choices (use the modal only for genuinely consequential/branching
  calls).
- `AskUserQuestion` was explicitly invited for accuracy on 2026-07-19 —
  answers captured in the program memory.

---

## 6b. Resuming in a FRESH Claude session (avoid context/brain drain)

A new session starts blank — it only knows what is written in this repo, not
our previous conversation. To reconstruct the working context:

**Paste this as the first message to the new session:**
```
Read HANDOFF.md and every file in docs/handoff/memory/ in this repo, then
give me a 5-line summary of where the Evaluation-Engine program stands and
what task #39 is. Then continue the program at task #39 (requester
workflow-level permissions), following the config-first principle.
```

**Optional — re-seed Claude's persistent memory on the new machine** so it
auto-recalls next time (the memory dir is machine-local and starts empty):
copy `docs/handoff/memory/*.md` into that machine's Claude memory folder
(`~/.claude/projects/<this-project-slug>/memory/` — the slug is derived from
the project path). `MEMORY.md` is the index; the rest are the entries.

**What is NOT in git** (recreate per machine, see §7 / LAPTOP_SETUP.md):
Odoo core + enterprise + custom_vendor_portal; the `beast_dev`/`beast_test`
databases (fresh `-i beast_proc_core` gives clean data — dump/restore the DB
only if you need the exact records/config from the original machine).

## 7. How to resume

1. Read this file + `docs/handoff/memory/*.md`.
2. `git log --oneline -8` to see the latest state.
3. Run the full suite (§2) → expect 534 green.
4. Start beast_dev (§2 step 3) and verify login 200.
5. Pick up at **task #39** (requester permissions at the workflow level).
6. On a new machine: follow **`docs/LAPTOP_SETUP.md`** — install Odoo 14
   Enterprise into `odoo/` + `enterprise/`, obtain
   `odoo-infra-staging-v2/custom_vendor_portal`, `cp
   docs/odoo.conf.local.example odoo.conf` (edit paths/creds), create the
   `beast_dev`/`beast_test` DBs (`-i beast_proc_core` cascades all), `pip
   install -r requirements-win310.txt`.
