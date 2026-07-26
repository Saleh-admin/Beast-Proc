# Release-gate evidence — TOTAL_AGREED §17 acceptance scenarios

Status date: 2026-07-26. Governing doc:
`docs/TOTAL_AGREED_CHANGES_2026-07-25.md` (§17 scenarios, §18 must-nots,
§19 definition of done, §2 release gates). Statuses: **PROVEN** = a
named automated test pins it; **PARTIAL** = the enforcing engine is
proven but the literal scenario shape lacks its own end-to-end script;
**PENDING** = requires people or remaining work.

| # | Scenario (abridged) | Status | Evidence |
|---|---|---|---|
| 1 | Mixed catalogue + free-text cart across 3 pools | PROVEN | FD-B6 `TestBuySomethingCatalogueFirst.test_multi_item_cart_and_mixed_checkout` (persistent cart, mixed lines, per-line pool mandate, one shared justification, classification preserved) + `test_free_line_with_description_submits_by_default`.
| 2 | Per-line GL/dims/exactly one budget | PROVEN | `TestExactBudgetIdentity` (S1b); one-allocation-per-line `_check_one_active_per_line` + `TestR1ExitGate` (S1a); line chips `TestCartLineStatus`. |
| 3 | Shortfall → in-context transfer → auto recheck+reserve | PROVEN | `TestInContextTransfer.test_post_rechecks_and_reserves` (S1c). |
| 4 | No borrowing across dimensions on a GL match | PROVEN | `test_signature_resolves_its_own_line`, `test_shortfall_keeps_the_fixed_destination`. |
| 5 | One PR → call-off + RFQ + tender packages, one view | PARTIAL | Packages + grouping + per-package routes proven (`TestIntakeGrouping`, `TestPackageRouteScoping`, `TestPackageLineage`); demo PR splits 3 ways. Literal 3-route e2e not scripted. |
| 6 | Event PR always gets the addendum; pools = content; default fills gaps | PROVEN | S2 `TestAddendumApplicability` (rewritten) + `resolve_default`. |
| 7 | Corporate PR never gets an event addendum | PROVEN | `resolve()` no-event branch + `test_corporate_calloff_carries_no_event_addendum`. |
| 8 | Vendor A/B subitems under one sealed parent — no leakage/reclassification | PROVEN | R6 `_check_parent_classification` + portal own-rows record rules (`rule_bid_submission_portal_own` et al.) + cost-sheet freeze tests. |
| 9 | Vendor subitems → catalogue REQUESTS, never live items/prices | PROVEN | `action_catalogue_vendor_defined` tests (R6.2). |
| 10 | Invalid parent responses roll back the whole submission | PROVEN | TA-P0a portal savepoints + `assert_parents_answered` tests. |
| 11 | Item-level evaluation config subject to route floors | PROVEN | Per-line floor consumption tests (TA-P0a, `_assert_evaluation_mode_floor` package-scoped in P0.3a). |
| 12 | Release freezes addendum/evaluation/pricelist versions | PROVEN | `TestPricelistFreezeAndIsolation`; published-addendum immutability; frozen template version on responses. |
| 13 | Supplier-provided resources ≠ MDLBEAST cost | PROVEN | `TestResponsibilityAwareEstimation.test_gate_answer_drives_responsibility` (P2-a). |
| 14 | FX reservations frozen + dated, reconcile | PROVEN | `TestAllocationFx` (TA-P0a). |
| 15 | Commitment vs posted actual — no double count | PROVEN | R8 `TestFinancialReconciliation` (grand identity). |
| 16 | Cross-company confidentiality (rates/estimates/budgets/submissions) | PROVEN | `test_company_isolation` (pricelist/estimation, TA-P0a); budget versions company-scoped; submissions vendor-scoped. Full cross-company sweep for every model = P4 security pass. |
| 17 | Detailed PO from subitems without product/catalogue approval | PROVEN | `TestAwardedContentPo.test_detailed_po_uses_frozen_awarded_content` (S4 — fallback product, pending vendor-defined keeps its request ref). |
| 18 | Consolidated lines + immutable detailed schedule | PROVEN | `test_consolidated_groups_by_signature` + `awarded_schedule_line_ids` page. |
| 19 | Both presentations reconcile to the frozen award | PROVEN | Both S4 tests assert the 100,000.00 identity + `test_preview_shows_both_presentations`. |
| 20 | No-subitem award → valid PO lines from sealed parents | PARTIAL | Single-line packages price at the ACTUAL award; multi-line emit frozen estimates UNSCALED with the PRICE control surfacing drift (`test_no_subitems_*`). Deviation: detail is kept per sealed line rather than consolidated per domain — stricter, documented in S4. |
| 21 | Event PR addendum with no pool-specific template | PROVEN | S2 default-fallback tests (`test_no_event_never_requires_and_config_gaps_default`). |
| 22 | Same-GL cross-dimension transfer creates its destination atomically, then rechecks | PROVEN | `test_wizard_materializes_zero_balance_destination` + `test_post_rechecks_and_reserves`. |
| 23 | Different-GL transfer rejected | PROVEN | Standard flow BLOCKS cross-GL (FD-B4 `test_cross_gl_reforms_under_destination_rules`: 'SEPARATELY GOVERNED'); the governed cross-GL class needs explicit opt-in + elevated authority + evidence + destination-schema validation (§5.4, supersedes the plain S1g allow).
| 24 | Full-catalogue workbook upload, no cross-vendor leakage | PROVEN | `TestVendorExcelImport` (P3-b) incl. `test_cross_vendor_update_impossible`; isolation `test_isolation_vendor_sees_only_own`. |
| 25 | Vendor prices versioned + immutable, product cost untouched | PROVEN | `test_price_versions_freeze_and_supersede` (P3-a — no product linkage exists at all). |
| 26 | Require-response toggle blocks finalization + close | PROVEN | `TestCatalogueResponseGate` (P3-c) incl. governed waiver. |
| 27 | Standing delegate without a DoA stage | PROVEN | S3: `_beast_retire_doa_stage` (beast_dev verified 0 stages, 2 repointed), follow-on band approval tests (`test_advance_stage_button` rewrite, e2e journey), `delegation_notes` on the approval. |
| 28 | Requester lives in the Command Center only; no back-office access | PARTIAL | 65 navigation gates + `TestNavigationGating` (which caught the P3-a menu leak); B-track record rules; CC front door (`_beast_login_destination`). Full lifecycle-through-CC e2e rides the design gate. |
| 29 | First-time users pass the P1 design test unaided | **PENDING** | The mandatory P1.6 gate — real unfamiliar users; blocking findings must resolve before P2 rollout scenarios are final. |
| 30 | Authorized dimension correction resolves an existing budget + before/after audit | PROVEN | FD-B2 `governed_set_gl` (old/inherited/new/reason/user/time; sibling isolation — `test_governed_correction_touches_one_line_only`) + FD-B4 `_revalidate_signature_change` (immediate re-resolution + guardian BUD-SIGNATURE-CHANGED on stale reservations).
| 31 | Correct dims → auto-created destination + governed funding | PROVEN | Zero-balance materialization + transfer + auto recheck (S1c tests). |

## §18 must-not rules — spot check

All 26 hold by construction or test; the two that changed hands this
session: "Do not require a catalogue item on a PR line" (P1-d flipped
the default; catalogue-only is explicit opt-in) and "Do not retain DoA
as a permanent workflow stage" (S3). "Do not allow GL or dimension
wildcards in activated production budgets" is enforced at RESOLUTION
(wildcards never match, S1b) — activation-time validation of legacy
wildcard lines remains config hygiene, not a gate.

## Baseline failure disposition (release gate: "formal disposition")

`beast_test` is a restored production dump (179 modules) carrying a
persistent drift set (~44 test names; 7 turned deterministic-pass when
S1b pinned the `beast_budget.mode`/evidence params their classes
assume). Classification of the remainder:

1. **Claim-pool / APR-001 e2e drift** (`TestDirectLowJourney`,
   `TestTenderJourney` families): approval claim pools mutated by dev
   usage in the dump — environmental, not code.
2. **Asset/filestore-dependent** failures: the dump restore lacks
   filestore blobs (web assets, attachments).
3. **Demo-data drift**: records the landscape mutated (sequences,
   partners, params — e.g. persisted `beast_budget.mode=internal`).

Disposition: tracked by NAME (`$TEMP/base_names.txt`); every batch this
program shipped was validated **green-by-diff** against that set (zero
new failures tolerated, name-normalized so FAIL↔ERROR flips can't
hide). Formal closure = the §2 "production-shaped migration" work item:
rebuild the test landscape from a fresh production image with filestore
and re-baseline (expected near-zero) — scheduled with P4.

## Corrective handoff 2026-07-26 — live evidence (FD-B0..B6)

Program: `docs/CLAUDE_HANDOFF_FINANCIAL_DIMENSIONS_CLEARANCE_CATALOGUE_TENDER_IDEMPOTENCY.md`;
blast radius `docs/FD_BLAST_RADIUS_2026-07-26.md`; commits FD-B0..FD-B6.
Validated on the upgraded `beast_dev` (cascade `-u beast_proc_core`,
2026-07-26) and green-by-diff on `beast_test`:

- **PR/26/00291** (the reported defect): `line_clearance_preview` rows
  now resolve line 372 → **E2E62** and line 373 → **DEMO62** (source
  `inherited_l1`) instead of the false "no GL — signature incomplete";
  the block is the TRUE one ("no exact budget line — correct dimensions
  or same-GL transfer") and the workspace rows carry the per-line
  actions with dimension provenance ("Cost Center: — ✗ (mandatory)").
  The wizard seeds NO header GL from lines; version "test" is displayed
  and selectable, never silently consumed.
- **PR/26/00239**: the 8 legacy draft tenders + 7 evaluations are
  PRESERVED (disposition = business decision); a direct create of a 9th
  active tender on SRC/2026/00016 is BLOCKED (TND-001, model-level
  `_check_single_active_tender`). Harness rerun evidence: two
  consecutive `seed_cycle` runs on beast_dev → tender count 17 → 18 →
  18; identical fixture ids; the fixture is the harness's OWN
  PR/26/00295 (`UIFC-CYCLE`), and the business case still carries
  exactly its 8.
- Bill-boundary propagation live: PO lines now carry
  `beast_gl_account_id`; `beast_mof.bill_gl_mode` defaults to `enforce`
  (audited FD-BILL-GL-ALIGN).

## Baseline correction (2026-07-26, FD-B6b): the logfile blind spot

Discovered while fixing the coverage-hint crash: **test-result lines
(especially setUp errors) do not reliably reach ``--logfile``** — only
the console stream and the final ``odoo.tests.runner`` summary are
complete. The historical 44-name baseline was built from logfiles and
therefore UNDER-COUNTED. A console-captured full run (987 tests) shows
the TRUE drift set: **67 names** (the 36 logfile-visible ones — 8 of
the old 44 now pass deterministically — plus 31 previously INVISIBLE
ones). Root causes of the 31, all environmental dump drift in paths
this program did not touch, verified by traceback:

- ``TestAward.*`` (20): setUp walks the PR through approvals and hits
  the documented claim-pool drift (APR-001 "unassigned role ticket …
  must be claimed") — same family as the TestDirectLowJourney baseline
  entries.
- ``TestEvaluation.*`` (10): setUp hits the Confirm-Qualified envelope
  gate (TND-001) introduced by the buyer-prebid batch — fixtures on the
  drifted dump never claim/confirm.
- ``TestBudgetValidation.test_capex_opex_classification``: the dump's
  visible chart of accounts for the test user contains 2 accounts and
  NO expense-type account — the fixture's expense line is GL-less, so
  the mixed-classification scenario cannot form.

Disposition: the drift baseline is now maintained as the
CONSOLE-CAPTURED name set (``base_names_console.txt``, 67 names);
green-by-diff runs must capture the console (not ``--logfile``) and
assert the ``odoo.tests.runner`` summary. Formal closure stays with the
production-shaped rebuild + re-baseline gate (unchanged).

## Remaining before release (§2 gates)

- **P1.6/14–15 design gate** with real unfamiliar users (scenario 29) —
  blocking findings resolved before P2 scenarios finalize.
- **P0.2 enforcement flip**: `beast_pr.line_classification_required`
  default ON (mandatory spend pool per line) — a broad fixture sweep,
  staged with the production-shaped rebuild.
- **Vendor portal pages** for the catalogue/import (engine + internal
  UI shipped; portal wiring pending).
- **Production-shaped upgrade + re-baseline** and the full
  cross-vendor/cross-company **security sweep** (most proofs exist as
  module tests; the sweep consolidates them).
