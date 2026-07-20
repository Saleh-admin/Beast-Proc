# MoF Dimensions → GL-first unification

**Status:** APPROVED — building · **Date:** 2026-07-20

## Decision (confirmed)
Unify the dimension **registry** (`beast.fd.dimension`) and **GL Account
Defaults** (`account.analytic.default`, the old "L2") into ONE GL-driven flow:

- **Trigger:** dimensions derive **only** from the GL account. No GL → nothing.
- **`resolve = GL rule + registry flags`.** L1 (context/department/category)
  and L3 (AA-group-sequence) are **removed**.
- **Registry** (per dimension): `enabled`, `mandatory`, `include-in-cost-string`,
  and its bound **AAG** (`group_type_id` / `analytic_group_ids`).
- **GL rule** (per GL, stored in native `account.analytic.default`): per
  dimension, an **AAG** (dynamic → any account in the group) **or a static**
  account; this is what makes a dimension *applicable* for that GL.
- **Cost string:** ordered concatenation of the *applicable* dimensions flagged
  `include-in-cost-string` (no named formats).
- **Store:** reuse `account.analytic.default` (no new model — avoids
  re-implementing the multi-level-AA best-match engine).

## Applicability rule
For a GL, dimension L is **applicable** iff the GL's `account.analytic.default`
best-match record activates level L (a per-level analytic **group type** set,
or a **static** account set). An applicable dimension is visible; it is
**mandatory** iff the registry flag says so; its **domain** is the AAG group
type; its **default** is the static account (if any). Non-activated enabled
dimensions are simply not part of that GL's set. Registry `mandatory` therefore
only bites when the GL activates the dimension.

## Changes

### Core engine — `beast_proc_mof`
- **`beast.fd.rule.resolve_line`** — rewrite to GL-first: drop the L1 rule
  search and the L3 block; keep the `account.analytic.default.account_get(...)`
  match; cross with `beast.fd.dimension.get_enabled()`. Return
  `{level: {label, field, visible, mandatory, default, domain, applicable}}`.
  **Signature stays backward-compatible** (accepts the old `context_applicability`
  / `department` / `category` / `dim0_account` kwargs and ignores them) so the
  ~8 callers need no change.
- **`beast.fd.dimension`** — `get_enabled()` no longer filters by
  `context_applicability` (GL-first); `compose_cost_string()` gains an optional
  `resolved` arg so it composes only over *applicable* + `cost_string_include`
  dimensions (an included-but-not-applicable dim must not mark the string
  incomplete). Registry keeps its fields; `context_applicability` / `source_mode`
  become dormant (not deleted — no migration).
- **`beast.fd.rule` L1/L3** — the model is retired from resolution. Keep the
  model shell for now (avoid data migration), but **remove its config menu**
  ("Rules L1/L3") and stop seeding L1 rows; the unified config is the GL rule +
  registry.

### Callers (`beast_proc_pr`, simulator)
No signature change needed. `_resolve_and_apply_dimensions` passes the resolved
dict to `compose_cost_string`. `_onchange_dimension_defaults` (header, pre-GL)
becomes a no-op under GL-first (no context defaults) — left harmless or removed.

### Config UI (Stage 2)
One configurator: per GL account, set each dimension's AAG (dynamic) or static
value (over `account.analytic.default`), with the registry flags
(enabled/mandatory/cost-string) shown alongside — "same context and flow".
Retire the standalone "Rules L1/L3" menu.

### Tests (Stage 1, same batch)
Rewrite the FD tests that assumed L1/L3 to the GL-first model — seed
`account.analytic.default` GL rules instead of `beast.fd.rule` L1 rows:
`beast_proc_mof/tests/test_mof.py`, `beast_proc_budget/tests/test_gl_derivation.py`
(its derivation test currently seeds an L1 static rule), and any PR/e2e tests
that seed L1. New tests: GL activates dims → applicable/mandatory/domain/default;
non-activated enabled dim → not required; cost string over applicable dims.

## Stages
1. **Engine + tests** — GL-first `resolve_line` + `compose_cost_string` +
   `get_enabled`; rewrite broken FD tests; retire L1 seed. Suite green.
2. **Unified config UI** + retire Rules L1/L3 menu.
3. (Optional) delete the `beast.fd.rule` model + data once the UI is proven.

Each stage: build → full suite green → deploy beast_dev → report.
