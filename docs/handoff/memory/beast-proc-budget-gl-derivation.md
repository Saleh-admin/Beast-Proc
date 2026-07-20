---
name: beast-proc-budget-gl-derivation
description: Budgeting-stage GL write-back re-derives dimensions (L2=GL Account Defaults); GL-first hard budget-line tiering; shared line derivation method
metadata: 
  node_type: memory
  type: project
  originSessionId: ae0cca20-6c2b-44d1-904d-693f842260cf
  modified: 2026-07-20T14:11:40.453Z
---

Shipped 2026-07-20 (commit 9368776, suite 534→540). Governed by [[beast-proc-config-first-principle]]. Builds on the FD engine (see [[beast-proc-evaluation-engine-program]] neighbours) and the multi-level analytic accounting.

**Problem:** requester rarely knows the GL at PR time; FP&A sets it at the `budget_check` stage. The FD rule engine (`beast.fd.rule.resolve_line`) previously ran ONCE at submit, so the **L2 GL layer = "GL Account Defaults" = `account.analytic.default`** never derived dimensions when the GL arrived late. GL + `analytic_account_ids_level_*` are in `PROTECTED_LINE_FIELDS` (frozen post-submit). Budget matching let AA levels outweigh the GL.

**What was built (all in beast_pr.py / beast_proc_budget):**
- `beast.proc.request.line._resolve_and_apply_dimensions(context_type, department, reference=None, block=False)` — SHARED method extracted from `action_submit` step 6. Fills EMPTY levels from resolved defaults (explicit values kept), freezes `dimension_rules_snapshot`, recomputes `cost_string`, FLAGS conflicts into new field `dimension_conflict_note` (existing value now outside the GL-narrowed domain `[('group_id','=',vg.id)]` — never silently changed; Overrider fixes via existing `action_override_dimension`). `block=True` = submit's FD-001/COST-001 enforcement (unchanged). `action_submit` now calls it.
- Governed late-GL unlock in `_check_editable`: permits gl+level writes post-submit ONLY under `context.get('beast_budget_gl_writeback')` + state `budget_check` + Budget Approver/admin/su. (State writes themselves still need `beast_workflow_engine` ctx — the sanctioned engine key; used in tests to reach budget_check.)
- Clear-Budget wizard ZFUND01 (`beast_budget_clear_wizard.py`): `apply_gl_to_lines` bool + `derivation_summary` Html; `action_apply_gl` writes the GL onto lines lacking one (writeback ctx), audits `PR-GL-BUDGET-SET` on the PR, re-derives, renders summary; `action_clear` applies it when checked. GL field moved to an always-visible group (default mode is `external`).
- GL-first HARD tiering in `beast.budget.line.rank_candidates`: if a GL is supplied and any candidate is GL-exact, ONLY GL-exact lines are eligible (AA levels/org/availability rank within); else current scoring. `rank_with_partials`/`_clear_internal` inherit. GL-wildcard fallback reachable only via the audited override. (User confirmed "hard tiering".)
- Live path: `_onchange_line_gl_defaults` fills L2 defaults when a GL lands on the line (submit still authoritative).

**Tests:** `beast_proc_budget/tests/test_gl_derivation.py` (tiering + fallback; fpa write-back+derive; conflict flag; freeze holds w/o ctx; role gate). Updated `test_budget.test_rank_candidates_and_logged_override` to the GL-first intent (len 2→1).

**MoF GL-FIRST REDESIGN (2026-07-20, commit 7f11352, Stage 1 — full doc docs/MOF_GL_FIRST_REDESIGN.md):** dimensions now derive SOLELY from the GL. `beast.fd.rule.resolve_line` rewritten GL-first — DROPS L1 (context/dept/category) + L3 (AA-group-sequence); keeps L2 = `account.analytic.default` (GL Account Defaults) match crossed with the registry flags. Per-level group TYPE ⇒ applicable + domain narrowed to that AAG; static account ⇒ default; registry `mandatory_default` decides mandatory (only when applicable); new `applicable` key. Signature kept backward-compatible (legacy context/dept/category/dim0 kwargs accepted+ignored). `compose_cost_string(resolved=...)` composes only over applicable dims. `beast.fd.rule` model kept as dormant shell (no migration). **Stage 2 TODO:** unified GL-first config UI + retire the "Rules L1/L3" menu (mof_views). Tests moved to GL-model (seed `account.analytic.default`, NOT `beast.fd.rule`). GOTCHA: setting a GL on a PR line triggers the `is_capex` compute reading `account.account.type` → can tip the Odoo ormcache LRU late in a full-suite run (flaky) — keep heavy account.account creation out of late/e2e tests.

**Key facts:** budget key levels = config `beast_budget.key_levels` (default 1,2,3). PR line GL = `beast.proc.request.line.gl_account_id`; header has NO gl. Catalogue item `gl_account_id` is FP&A's mapping, copied to the line by `_onchange_catalogue_item_id`.
