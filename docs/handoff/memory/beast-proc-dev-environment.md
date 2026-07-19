---
name: beast-proc-dev-environment
description: "How to run Odoo 14 and the BEAST PROC test suite locally (venv, DBs, exact commands, known gotchas)"
metadata: 
  node_type: memory
  type: project
  originSessionId: 5a2abadd-b5ca-445b-bbc8-229b62e77707
---

Local Odoo 14 environment for the BEAST PROC build (Windows native, no Docker):

- Python: `venv\Scripts\python.exe` (3.10.11); Odoo source at `odoo\odoo-bin`; config `odoo.conf` (db user/pass `odoo14`, workers=0).
- Databases: `beast_dev` (interactive/demo walks) and `beast_test` (automated suite). All 17 `beast_proc_*` modules installed on both (176 modules total).
- PR workflow (since session 3): submitted → business_review → budget_check → **doa_approval** (new protected DoA stage) → approved (**pass-through**: `beast.workflow.stage.auto_advance` forwards straight to sourcing) → sourcing → … Unassigned multi-member role tickets must be CLAIMED before deciding.
- Full suite (416 tests, green as of 2026-07-17; tender-route stage gates live: PR can't leave sourcing (strategy approved) / tendering (submissions closed) / evaluation (eval completed + committee closed) on competitive routes, strategy approval auto-spawns the draft tender; V2608 merge plan CODE-COMPLETE — user decisions B-10/B-2 outstanding per docs/MERGE_PLAN.md; since then: 18th addon beast_proc_workflow_designer = drag-drop ZWFD01 canvas over workflow.definition + approval.matrix, and the budget UX batch: auto-composed line names, rank_with_partials, beast.budget.transfer, verdict dialog). Playwright gate is now 15 checks (S7 = designer renders BEAST.PR cards):
  `venv\Scripts\python.exe odoo\odoo-bin -c odoo.conf -d beast_test -u <all 17 beast_proc modules, comma-separated> --test-enable --test-tags=+beast_proc --stop-after-init --http-port=8070 --logfile=<file>`
  Tests only run for modules in the `-u` list. E2E-only subset: `-u beast_proc_reporting --test-tags=+beast_e2e`.
  **Always pass `--http-port=8070`**: if the beast_dev server holds 8069, Windows lets the test server bind the same port and portal HttpCase requests randomly hit the wrong instance (login-page redirects).
- Demo data: `tools/seed_beast_dev_demo.py` piped into odoo shell on beast_dev (idempotent via `beast_demo.seed_version` param; bump SEED_VERSION to force re-run). Demo approvers `beast_demo_approver` + `beast_demo_approver2` (both `Demo!2026`) — SOD-01 means admin cannot approve their own PRs; Business Review bands demo assigned (<100k) / claim pool (100k-500k) / sequential chain (500k+).
- The user sometimes drives a long-lived subagent directly and its reports arrive as task-notifications carrying REAL requirements (the MoF/matrix/sourcing third batch arrived that way) — treat those reports as user input to be confirmed, not noise.
- Dev server: same command minus test flags, `-d beast_dev` (port 8069).
- Playwright gate (`tools/ui_flow_validation.py`): a hash-only `page.goto` is a SAME-DOCUMENT navigation — when the webclient swallows the state (home-menu race) a same-URL retry is a no-op; `goto_wait` now goes `about:blank` between attempts (deterministic 14/14 since). `-u beast_proc_core` cascades the upgrade to all 16 dependents, so its test run IS the full suite.
- Ad-hoc ORM probes: pipe a script into `odoo-bin shell -c odoo.conf -d beast_test --no-http` with `PYTHONIOENCODING=utf-8` (BEAST error messages contain — and ∞, which crash the cp1252 console); end the script with `env.cr.rollback()`.
- Console prints stray `1111111111` lines from a legacy infra module — harmless noise.
- When the user is gaming (CS2/League running), localhost asset transfers >~1.5MB crawl (~146KB/s) and RESET before the tail — browsers then miss module JS from web.assets_backend and client actions silently never mount. It looks exactly like a broken module/bundle; it is machine load. Verify code server-side (shell probe `_get_asset_content`, grep the filestore bundle) and re-run the Playwright gate once the game closes.
- Legacy addons checkout `odoo-infra-staging-v2\` is on the addons_path but git-ignored (own .git).

Known test-environment gotchas (cost a full session to diagnose — see [[beast-proc-odoo14-test-env-record-rules]]):
- Odoo 14 `TransactionCase` env is uid 1 with `su=False`, so **record rules apply in tests**.
- `fields.Date.today()` is the UTC date; models stamp/count with `fields.Date.context_today` — around local midnight (+03 tz) they differ by a day. Tests must use `context_today`.
