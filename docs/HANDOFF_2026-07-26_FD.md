# BEAST PROC — corrective-handoff session handoff (2026-07-26, FD program)

Continuation of `docs/HANDOFF_2026-07-26.md`. This session executed the
FULL corrective handoff
`docs/CLAUDE_HANDOFF_FINANCIAL_DIMENSIONS_CLEARANCE_CATALOGUE_TENDER_IDEMPOTENCY.md`
end to end (its §10 delivery sequence), one validated commit per batch.

## Shipped (all green-by-diff on beast_test, deployed to beast_dev)

- **FD-B0** `dcbdd7e` — diagnosis + blast radius
  (`docs/FD_BLAST_RADIUS_2026-07-26.md`; the handoff doc checked in).
- **FD-B1+B2** `3669f99` — canonical resolver + PR/26/00291 correction:
  `beast.fd.rule.resolve_schema()` (tree baseline → GL defaults → per-GL
  L2 replacement set, `source`-stamped), STABLE dimension codes
  (`beast.fd.dimension.code`: COST_CENTRE…EVENT; `key_levels` accepts
  codes), `beast.financial.line.mixin.effective_line_gl()` consumed by
  EVERY clearance surface (raw `gl_account_id` reads fixed in preview,
  per-line engine, checklist, capex, validation context, PO key…), the
  bulk "Apply GL & Derive Dimensions" REMOVED, `governed_set_gl()` =
  the per-line correction, header→line inheritance schema-filtered.
- **FD-B5** `2ee54c2` — PR/26/00239 correction: model-level
  one-active-tender-per-case constraint, `superseded` state + lineage +
  `action_retender`, `tools/ui_full_cycle.py` on its OWN fixture
  (`UIFC-CYCLE-1.*` markers, `--reset`).
- **FD-B3** `c44c7ec` — version-first ACTIONABLE clearance workspace:
  visible/selectable budget version (no silent picks anywhere;
  `find_or_create_for` no longer creates/activates versions and takes
  full 1-10 `level_values`), per-row actions Reserve / Correct GL /
  Correct Dims / Create Line (§2.4 `materialize_zero_destination`) /
  Transfer; engine `clear_lines_for` for per-line reserving.
- **FD-B6** `f638d04` — catalogue-FIRST Buy Something: the tile opens a
  published-items kanban (images, searchpanel by pool, Add to Cart,
  persistent per-user cart + banner with Checkout / "Can't find an
  item?"); checkout = mixed cart (free-text lines first-class, pool
  mandatory per unmatched line, NO forced item creation) + shared
  context once (`business_justification` on the PR); governed item
  requests carry the REAL justification.
- **FD-B4** `632f1e2` — universal enforcement + propagation:
  `assert_signature()` wired at award + PO confirm; PO readiness
  re-resolves LIVE per line; post-submission signature mutations
  re-resolve + guardian-flag stale reservations; PO lines carry
  `beast_gl_account_id`; bills reconcile to the approved GL
  (`beast_mof.bill_gl_mode`: enforce/flag/off, default enforce);
  transfers map source↔destination by STABLE identity with automatic
  derivation + in-form zero-balance materialization; cross-GL is a
  SEPARATELY GOVERNED class (opt-in + elevated authority key
  `budget.transfer.cross_gl` + evidence + destination-schema
  validation).
- **FD-B7** — beast_dev cascade upgrade + live validation (see
  `docs/RELEASE_GATE_EVIDENCE.md` "Corrective handoff 2026-07-26"
  section): 00291 rows resolve E2E62/DEMO62 with actionable remedies;
  00239 direct create blocked, harness rerun 17→18→18 on fixture
  PR/26/00295, business case untouched.

## Semantics locked this session (differ from pre-session behavior)

1. Effective GL (explicit → item → L1 domain) is THE clearance/PO
   identity; the stored line GL stays empty unless governed correction.
2. Clearance NEVER mutates budget versions; the version is displayed
   and selectable (§2.1).
3. Curated per-GL L2 rows are the GL's LAW: they override tree
   enablement AND context scoping (matches resolve_line canon);
   `resolve_schema` is the single service — `resolve_line` is legacy
   for its existing callers.
4. Out-of-domain / non-applicable values now BLOCK at readiness, award,
   PO confirm and cross-GL transfer (fixtures were made domain-valid).
5. Cross-GL: standard flow blocks; governed class required (S1g refined
   per §5.4).
6. Bills book to the APPROVED GL by default (audited align) —
   `beast_mof.bill_gl_mode` is the rollout dial.

## Open threads

1. User live-testing continues — their findings stay top priority.
2. §8 residue (documented in FD_BLAST_RADIUS): estimates/cost records
   carry no financial signature (out of scope by decision); receipts
   validate via the PO chain only.
3. Magic-level params (`funding_source_level='6'`,
   `odoo_budget_level='1'`) now ACCEPT codes but deployments still use
   numbers — flip configs to codes when convenient.
4. Buy Something banner links use `/web#action=` hrefs; if the webclient
   hash-navigation quirk bites (see dev-environment memory), revisit.
5. P1.6 design gate + production-shaped rebuild + security sweep remain
   the §2 release gates (unchanged).

Environment/testing recipes: unchanged from `docs/HANDOFF_2026-07-26.md`.
