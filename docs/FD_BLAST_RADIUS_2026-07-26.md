# Financial-dimension / effective-GL blast radius (2026-07-26)

Step 1 deliverable of `docs/CLAUDE_HANDOFF_FINANCIAL_DIMENSIONS_CLEARANCE_CATALOGUE_TENDER_IDEMPOTENCY.md`
(§8): the inventory of every surface that reads, resolves, validates or copies
the GL / financial-dimension signature, plus tender-creation idempotency, with
the change verdict per surface. Verified against the live `beast_dev` records
(PR/26/00291, PR/26/00239) and the current `additional-changes` tree.

Column key — **Resolves**: duplicates GL/schema resolution logic locally.
**Dynamic UI**: renders dimensions from the registry (labels/domains/hidden).
**Validates**: enforces signature completeness before a state transition.
**Copies**: writes GL/dimensions onto another record. **Idempotent**: safe to
re-run (tender surfaces only). **Change**: required by the corrective program
(B-batch reference) or `no`.

## 1. Resolution & registry (beast_proc_mof)

| Surface / model | Where | Resolves | Dynamic UI | Validates | Copies | Change |
|---|---|---|---|---|---|---|
| `beast.fd.dimension` registry | `beast_fd_dimension.py:27-127` | is the registry | n/a | config only | no | **B1**: add stable `code` (unique); `by_code()` helper |
| `field_name` level→column map | `beast_fd_dimension.py:147-150` | yes | n/a | no | no | B1: resolver owns the map |
| `get_enabled` / `value_domain` | `beast_fd_dimension.py:177-200` | yes | n/a | no | no | B1: become resolver primitives (12 direct callers) |
| `_beast_relabel_arch` | `beast_fd_dimension.py:202-233` | yes | **canonical** | no | no | B1: absorb the 2 forks |
| `compose_cost_string` | `beast_fd_dimension.py:238-271` | partly | n/a | flags `complete` | no | B1: take a schema object |
| `check_line_dimensions` | `beast_fd_dimension.py:276-294` | no | n/a | **yes — the ONLY mandatory-FD gate today** | no | **B4**: callable at every control point |
| `beast.fd.gl.dimension` (L2 layer) | `beast_fd_gl_dimension.py:29-157` | n/a | n/a | log-only | no | B1: resolver input; company/date scoping |
| `beast.fd.rule.resolve_line` | `beast_fd_rule.py:30-170` | **yes — the de-facto resolver** | n/a | no | no | **B1**: canonicalize as `resolve_schema()`; keep as compat wrapper |
| `validate_configuration` | `beast_fd_rule.py:172-190` | yes | n/a | config only | no | B1: schema invariant |
| `analytic.account.mixin` L9/L10 ext | `analytic_mixin_ext.py:17-52` | n/a | yes | no | no | no (correct dynamic constant; `range(1,11)` copy-pasted ~12×) |
| `account.analytic.default` seeding | `analytic_mixin_ext.py:55-142` | yes | no | no | no | B1: seed via schema |
| `purchase.order.line._prepare_account_move_line` | `purchase_order_line_ext.py:22-27` | no | no | no | **yes → JE (levels 9-10 only)** | **B4**: dynamic levels + signature reconcile |

## 2. PR intake & line signature (beast_proc_pr)

| Surface / model | Where | Resolves | Dynamic UI | Validates | Copies | Change |
|---|---|---|---|---|---|---|
| `PROTECTED_*_FIELDS` freeze lists | `beast_pr.py:57-69` | no | n/a | freeze | no | B1: derive from schema |
| `_event_dimension` (identity by config flag) | `beast_pr.py:459-464` | yes | no | no | no | **B1**: stable code `EVENT` |
| `_apply_header_dimensions` header→line fill | `beast_pr.py:470-490` | yes | no | no | **yes → lines, no per-GL applicability filter** | **B2**: filter by line's effective-GL schema (the 00291 stale-copy source) |
| `fields_view_get` relabel FORK | `beast_pr.py:499-537` | dup | yes | no | no | B1: merge into canonical |
| `_submission_checklist` | `beast_pr.py:965-989` | dup | no | preview | no | **B2**: raw `line.gl_account_id` → effective GL |
| `_onchange_dimension_defaults` (header, GL-less) | `beast_pr.py:1111-1130` | yes | no | no | header | B2: dead under GL-first — retire |
| Submit gate (`_assert_line_classified`) | `beast_pr.py:1466-1474, 2125-2157` | yes | no | **yes** | no | B2: align with effective-GL chain |
| Capex gate (raw GL code) | `beast_pr.py:1576-1595` | yes | no | yes | no | **B2**: effective GL |
| Submit step 6/7 (resolve+validate, `block=True`) | `beast_pr.py:1669-1695` | no | no | **yes — THE gate** | no | B4: keep; also cost_string per line (today only line 0's) |
| Line `gl_account_id` + snapshots | `beast_pr.py:1819-1838` | n/a | no | no | no | B1: snapshot = schema contract |
| `_compute_is_capex` | `beast_pr.py:1872-1878` | yes | no | no | no | **B2**: effective GL |
| `_resolve_and_apply_dimensions` | `beast_pr.py:1979-2038` | yes | no | yes when `block` | no | **B1/B4**: refactor onto resolver |
| `_backfill_item_from_fpa` | `beast_pr.py:2040-2070` | no | no | no | **yes → catalogue item** | B1: shared apply helper |
| **`effective_line_gl()` — ZERO production callers** | `beast_pr.py:2112-2123` | yes | no | no | no | **B1/B2**: becomes the canonical contract (mixin) |
| `_onchange_catalogue_item_id` / `_apply_catalogue_presets` / `_onchange_line_gl_defaults` | `beast_pr.py:2159-2246` | 3 dups | no | no | **yes** | B1: one apply helper |
| `_check_editable` GL-writeback escape | `beast_pr.py:2251-2284` | no | no | governance | no | B4: post-submit GL edits re-validate |
| `_SIGNATURE_FIELDS` + `_audit_dimension_corrections` | `beast_pr.py:2296-2345` | no | no | **audit only — nothing re-validates** | no | **B4**: highest-value hook — enforce re-validation |
| `beast.budget.allocation` snapshot | `budget_allocation.py:94-99,192-207` | no | no | freeze | stores | B1: snapshot shape |
| `_compute_exact_budget_status` | `budget_allocation.py:488-525` | yes | no | verdict | no | **B2**: raw GL + `_get_key_levels` → effective |
| `beast.pr.apply.common.wizard` (bulk GL/dims) | `apply_common_wizard.py:33-101` | dup (relabel fork) | yes | **no** | **yes → lines** | **B4**: validate; B1: merge relabel fork |
| `beast.fd.override.wizard` | `dimension_override_wizard.py:21-95` | partly | no | role/route only — **no re-validation, no snapshot update** | writes line | **B3**: governed correction w/ full audit + immediate re-resolution |
| Version snapshot labels (`Dimension L%d`) | `beast_pr_version.py:149-152` | yes | no | no | no | B1: registry labels/codes |
| Buy wizard GL preview | `buy_wizard.py:174` | partial dup of effective-GL chain | no | no | no | B6 |

## 3. Budget engine (beast_proc_budget)

| Surface / model | Where | Resolves | Dynamic UI | Validates | Copies | Change |
|---|---|---|---|---|---|---|
| Budget line fields (levels declared off-mixin) | `beast_budget.py:158-198` | n/a | relabel ok | no | no | B1: resolver special-cases |
| `rank_candidates` / `rank_with_partials` | `beast_budget.py:251-366` | yes | no | no | no | B1: schema-driven; numeric `L%d` labels → codes |
| `_aa_gating` | `beast_budget.py:368-375` | yes | no | no | no | B1: fold into schema |
| **`_get_key_levels`** (param `key_levels`='1,2,3') | `beast_budget.py:377-389` | **yes — 3rd schema source** | no | no | no | **B1**: code-keyed, resolver-backed |
| **`_gl_mandatory_levels`** (dup of L2-over-L1 logic) | `beast_budget.py:391-418` | **yes (dup)** | no | feeds transfer gate | no | **B1**: thin wrapper over `resolve_schema` |
| **`_effective_key_levels`** | `beast_budget.py:420-436` | **yes (dup)** | no | no | no | **B1**: same |
| `resolve_exact` (budget identity) | `beast_budget.py:438-488` | yes | no | signature (no-GL reject) | no | **B1/B2**: consume canonical schema |
| **`find_or_create_for`** (aa1-3 only; creates L1-3 only; auto-creates/ACTIVATES versions) | `beast_budget.py:493-660` | yes | no | BUD-001 | **yes → budget line** | **B3**: full `level_values`; never mutate versions from clearance |
| `clear_for` entry | `beast_budget.py:788-857` | no | no | delegates | reservation | B2/B3 |
| `_line_clearance_lines` duck-typing | `beast_budget.py:938-950` | yes | no | no | no | B1: mixin contract |
| **`line_clearance_preview`** | `beast_budget.py:1052-1110` | yes | no | verdict | no | **B2**: effective GL + effective levels; **B3**: version param, actionable rows |
| **`_clear_internal_per_line`** | `beast_budget.py:1112-1200+` | yes | no | **yes — money control point** | no | **B2**: effective GL |
| `resolve_context` (raw GL union) | `budget_validation.py:113-171` | yes | no | no | no | **B2**: per-line effective GLs |
| `_funding_source_value` (level '6') / `_locate_odoo_budget_line` (level '1') / `_reservation_touches_account` (L1 fallback) | `budget_validation.py:173-272` | yes | no | no | no | **B1**: stable codes |
| `validate` / `_check_context` / `_check_mapping` | `budget_validation.py:277-386` | yes | no | **yes — but demands values the GL may not make applicable** | no | **B4**: schema-aware (applicable-filtered) |
| `assert_valid` | `budget_validation.py:553-574` | no | no | **yes — the callable control points use** | no | B4: add signature assertion |
| `ensure_reservation` (`gl_accounts[:1]` for multi-GL!) | `budget_validation.py:579-604` | yes | no | no | reservation | **B2**: per-line path governs; single-coordinate = line-less only |
| Transfer cross-GL gate | `budget_transfer.py:144-185` | via dup | no | yes | no | **B4**: resolver-backed; cross-GL = governed class |
| Transfer `_recheck_clearance` | `budget_transfer.py:269-317` | yes | no | delegates | no | B4 |
| Transfer `version_id` default (limit=1) | `budget_transfer.py:45` | yes | no | no | no | **B3/B4**: eligible-version logic |
| Clear wizard L1-3 fields + `find_or_create_for(aa1..)` | `clear_wizard.py:79-87, 203-266, 513-545` | yes | relabel ok | no | budget line | **B3**: dynamic levels, version-first |
| Clear wizard `default_get` first-line GL | `clear_wizard.py:395-410` | yes | no | no | no | **B2**: remove |
| **Late-GL bulk write-back** (`_apply_gl_to_lines`, auto on clear) | `clear_wizard.py:425-514` | no | no | **no (block=False)** | **yes → PR lines** | **B2**: REMOVE — replaced by per-line governed correction |
| `_materialize_destination` (levels 1-2 only) | `clear_wizard.py:307-348` | yes | no | no | budget line | **B3**: all effective levels + §2.4 checklist |
| Workflow `_assert_budget_cleared` | `budget_workflow_ext.py:114-121` | no | no | yes | no | B4: control point keeps |

## 4. Downstream propagation (sourcing → award → PO → JE)

| Surface / model | Where | Resolves | Dynamic UI | Validates | Copies | Change |
|---|---|---|---|---|---|---|
| `_package_signature` (excludes GL/dims by design) | `sourcing_case.py:263-287` | no | no | no | no | **no — DECISION below** |
| Route-basis text (hardcoded L1-3) | `sourcing_case.py:619-632` | yes | no | no | no | B1 (cosmetic) |
| Award confirm (`assert_valid` budget only) | `beast_award.py:431-433` | no | no | budget only | no | **B4**: signature assertion |
| PO readiness codes (no GL row; snapshot-only DIMENSIONS check skips un-snapshotted lines) | `po_control.py:75-86, 342-370` | snapshot | no | soft | no | **B4**: GL/signature readiness; live re-resolve |
| **`_pol_dims_from_pr_line` — copies dims, NO GL** | `po_control.py:618-630` | no | no | **no** | **yes → PO line** | **B4**: carry `beast_gl_account_id` (effective) |
| `_pol_signature_key` (raw GL) | `po_control.py:632-646` | yes | no | no | no | **B2**: effective GL |
| MSA call-off copy loop | `po_calloff_ext.py:189-195` | 5th copy | no | **no** | **yes → PO line** | **B4**: shared helper + GL + validation |
| PO confirm (`assert_valid('po')` budget only) | `purchase_order_ext.py:178-216` | no | no | budget only | no | **B4**: signature assertion |
| Spend-pool financial control | `beast_spend_pool_ext.py:38-53`, `spend_pool_ext.py:19-40` | yes | no | helper | no | B1: link of the effective-GL chain |
| Delivery / receipts, estimates / cost records, contracts (excl. call-off), subcontract, evaluation, vendor, fasttrack | (no GL/dim awareness at all) | no | no | **no** | no | receipts/bills: **B4** hook; estimates/cost records: **OUT OF SCOPE** (documented below) |

## 5. Catalogue & reporting

| Surface / model | Where | Resolves | Dynamic UI | Validates | Copies | Change |
|---|---|---|---|---|---|---|
| `beast.catalogue.item.gl_account_id` preset | `beast_catalogue_item.py:29, 86-89` | no | no | no | source of copies | B4: validate preset on publish |
| Catalogue request mapping gate (GL presence only) | `beast_catalogue_request.py:284-293` | no | no | partial | no | **B4**: full schema check |
| `_link_pr_lines_and_notify` (6th copy loop) | `beast_catalogue_request.py:353-364` | no | no | **no** | **yes → PR lines** | **B4**: shared helper + validation |
| `create_provisional` (forces item creation) | `beast_catalogue_item.py:229+` | no | no | no | no | **B6**: no longer the only "can't find" path |
| Dimension reconciliation (all 10 levels) | `dimension_reconciliation.py:14, 45-68` | yes | no | detect-only | no | B4: applicable-levels only |
| `beast.event.analytic_account_id` "the L9 Event analytic" | `beast_event.py:40-47` | yes | no | no | no | **B1**: stable code `EVENT` |
| Budget views show only L1-L3 | `budget_views.xml:74-78, 147-149, 167, 462-464` | n/a | **no** | n/a | n/a | **B3**: dynamic levels |
| PR / apply-common / catalogue views (all 10 levels + relabel) | `beast_pr_views.xml:203-232, 400-411` etc. | n/a | yes | n/a | n/a | no (correct pattern) |

## 6. Tender creation surfaces (idempotency)

| Surface | Where | Idempotent | Change |
|---|---|---|---|
| `beast.tender.event.create()` | `tender_event.py:350-356` | **NO — no constraint, no lookup** | **B5**: `@api.constrains` one active tender per sourcing case |
| Workflow guard | `workflow_ext.py:192-245` | Python-body only; `state != 'cancelled'` scoped | B5: keeps working atop the constraint |
| Evaluation autogen | `beast_proc_evaluation/models/workflow_ext.py:27-48` + `unique(tender_id)` (`evaluation.py:312-315`) | yes | no |
| `action_cancel(reason)` | `tender_event.py:789-811` | n/a | **B5**: add lineage (`predecessor/superseded_by`) + `action_retender` |
| `tools/ui_full_cycle.py` | `:102-103` business-PR `search(limit=1)`; `:108-150` unconditional creates | **NO — the PR 00239 cause** | **B5**: own fixture PR + `UIFC-CYCLE-*` markers |
| `tools/e2e_full_cycle.py` | `_ref/_set` markers `:207-213`, guards `:433-436, 483` | yes | no |
| `tools/seed_sourcing_scenarios.py` | name-keyed search-first `:113-118` | weak | note only |
| `tools/seed_beast_dev_demo.py` | `beast_demo.seed_version` param | yes | no |

## 7. Structural findings

1. **`effective_line_gl()` is dead code in production** — defined at `beast_pr.py:2112`, referenced only by tests. Every consumer reads `line.gl_account_id` raw (14+ sites, §2-4 above). This alone explains PR/26/00291.
2. **No stable dimension identity** — `beast.fd.dimension` is keyed by `level_index` only; semantics pinned to magic numbers in ≥6 places (`funding_source_level='6'`, `odoo_budget_level='1'`, `key_levels='1,2,3'`, L1 fallback, `aa1..aa3` kwargs, Event=L9 convention).
3. **Four parallel partial resolvers** (`resolve_line`, `_get_key_levels`, `_gl_mandatory_levels`, `_effective_key_levels` + `resolve_context`), **six copies** of the fill-empty apply loop, **three forks** of the arch relabeler.
4. **Validation fires at exactly one control point** (PR submit). Award, PO readiness/confirm, bill prep, overrides, bulk-apply, catalogue auto-link re-check nothing or a stale snapshot.
5. **The GL stops at the PR** — PO lines carry dims but no GL; JE prep appends only L9/L10.
6. **The signature-mutation hook exists but is audit-only** (`_audit_dimension_corrections`) — the natural place to enforce re-validation.

## 8. Decisions (with rationale)

- **Execution-package signature stays GL/dim-free** (`_package_signature`, `sourcing_case.py:263-287`): packages split on coverage/pool/eval-mode/need-date because financial readiness matures later by design. Financial identity is preserved where it must be — the PO consolidation key (`_pol_signature_key`) already includes the GL and all 10 levels and is switched to the effective GL in B2 — so lines with different GLs/incompatible signatures can never merge into one PO line even when they share a package. No code change.
- **Estimates / cost records carry no financial signature today** and none is added by this program: they estimate price, not accounting identity; the signature attaches at PR-line level and propagates from there. Revisit only if costing ever posts to accounting directly.
- **PR/26/00239 artifacts are preserved** (8 draft tenders + 7 evaluations) until the business disposes which record, if any, is retained. The new uniqueness constraint fires on create/write only, so legacy rows are untouched.

## 9. §2.4 investigation — why a line "cannot always be added when the budget is official"

Two distinct state machines govern:

1. **BEAST `beast.budget.version`** (`draft → active → superseded/closed`). There is NO model-level write guard on `beast.budget.line` tied to version state; the controls are: (a) ACLs — `ir.model.access.csv`: `group_beast_user` read-only (1,0,0,0), `group_role_budget_approver` create/write (1,1,1,0), admin full; (b) UI — the version form's `line_ids` is readonly only for `superseded/closed` (`budget_views.xml:63-64`), so an ACTIVE version's lines ARE editable by the Budget Approver on the version form. What blocks "adding the missing destination line" in practice is therefore *who you are* (requesters/FP&A-viewers lack create rights) and *where you are* (the clearance wizard offers no create action; the wizard's `_materialize_destination` exists but writes only levels 1-2 and is reachable only via the transfer path).
2. **Odoo `crossovered.budget`** (`draft/confirmed/validated/done/cancel`) governs only the PLANNED-AMOUNT source in `find_or_create_for` (`state not in (draft, cancel)`, `beast_budget.py:604-606`) — it never blocks BEAST line creation.

Program consequence (implemented in B3): an active/official version's TOTAL stays untouchable by generic edits, but a **governed zero-balance destination materialization** is allowed from clearance/transfer context when ALL of: Budget-Approver authority; the SELECTED version (company + FY, no silent pick); complete GL + schema-mandated dimensions (resolve_schema); no duplicate exact signature; zero starting balance; linked clearance/transfer context recorded; `BUD-LINE-AUTOCREATE` audit. Value then moves only via the governed transfer, preserving the version total. Generic unauthorized create/edit stays blocked by the existing ACLs.
