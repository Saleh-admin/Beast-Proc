# BEAST PROC — Staging Handoff Checkpoint & Redo Ledger

**Written:** 2026-08-06 · **Checkpoint commit:** `689bed0` (2026-07-29 20:48,
"Developer handoff: full-cycle handoff master, guide, live-cycle ledger")

## The facts (verified 2026-08-06)

- The dev team's staging repo lives at `C:\Users\User\Desktop\Beast Proc - Staging`
  (GitHub `MDLBEASTHQ/odoo-beast-proc`, branch `main`, your code arrived via
  branch `Saleh` / PR #1; a `staging3` auto-deploy GitHub Actions workflow is
  attached — every merged commit deploys, which is their step-by-step review
  mechanism).
- Layout differs: modules sit at the **repo root** (no `addons/` folder), and
  the infra modules (`custom_vendor_portal`, `custom_footer`, …) are in the
  same repo. Line endings are LF (this repo: CRLF) — diff/patch with
  `--strip-trailing-cr` / `git am -p2 --ignore-whitespace`.
- **Every `beast_proc_*` module in staging is identical to this repo at
  `689bed0`** (whole-tree diff, line endings ignored). The dev team's
  "production DB fit" changes are in the deploy layer / DB, not in our module
  code. The only Saleh→main delta is `.github/workflows/deploy-staging3.yml`.
- Checkpoint documents of that commit: `docs/CLAUDE_FULL_CYCLE_HANDOFF.md` +
  `docs/ADDITIONAL_CHANGES_LIVE_CYCLE_2026-07.md` (ledger up to the handoff).

## Changes made AFTER the checkpoint — must be redone on staging

**Module code — grouped by module (one staging commit per module):**

### beast_proc_evaluation
Files: `models/committee.py`, `models/evaluation.py`, `views/evaluation_views.xml`, `tests/test_evaluation.py`, `tests/test_auto_assignments.py`

| Source commit | Date | What |
|---|---|---|
| `722683e` | 07-30 | Confirm Qualified button reachable from the evaluation form + UI-caller test |
| `4b1c251` | 08-03 | Auto-flagged variance moderations survive the failed lock (own transaction) |
| `1086fc3` | 08-03 | My Moderations menu — the evaluator's editable surface |
| `0dfe0a0` | 08-03 | Committee voting as tie-breaker only (`beast_evaluation.vote_tiebreak_only`) |

### beast_proc_pr
Files: `models/beast_pr.py`

| Source commit | Date | What |
|---|---|---|
| `825b069` | 08-05 | FD-001 error names the missing dimension level (live) |

### beast_proc_tender
Files: `security/ir.model.access.csv`

| Source commit | Date | What |
|---|---|---|
| `97e620b` | 08-06 | Technical/commercial evaluator read ACLs on `beast.response.template(.field)` |

**Config (not code) to apply on the staging DB after the code lands:**

- `beast_evaluation.vote_tiebreak_only = 1` (system parameter; it is set on
  `beast_dev`).

**Tools (repo-side only — carry over if the staging repo should own them):**
`3779304`/`ee2fcc4`/`9c11ac8`/`2113213` (make_business_templates.py),
`c6ec483`/`8d53be7`/`399f243` (role-guide build scripts),
`f6e913d`/`825b069` (tools/seed_dummy_test_data.py).

**Docs-only (no staging action):** role guide pack, PDF edition, support-bot
knowledge files, business templates workbook.

## Going forward

New work happens against staging in reviewable, per-change commits (their
auto-deploy reviews each step). Anything still done in this repo after
2026-08-06 must be added to the table above.
