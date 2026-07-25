# Fit Analysis — TOTAL_AGREED_CHANGES_2026-07-25

**Analyst pass:** 2026-07-25, against the shipped R0–R10c program
(101 commits on `additional-changes`). Verdict up front: the document
is coherent and implementable on the current codebase, and its §14 gap
list is **accurate** — every claim I could check against code held.
But it **supersedes four load-bearing decisions the program already
built to**, and two of those contradict OTHER standing artifacts, so
they need explicit re-confirmation before code moves.

## A. Already satisfied (confirm fit)

| Doc requirement | Shipped as |
|---|---|
| §3.2/3.3 pool mandatory / item optional per line | R1.2 line model (param-gated enforcement) |
| §3.14 MSA derived, never a checkbox | R3.1 `resolve_item_coverage`, computed status |
| §8 call-off skips competition only; contracted prices | R3.2a/b (+R8 issuance chain) |
| §9.4/9.7 sealed parents, no vendor reclassification | R6.1 `beast.rfp.parent.line` + constraint |
| §9.5 explicit response, blank ≠ zero | R6.1 `pricing_status` + `assert_parents_answered` |
| §9.6 vendor subitem → catalogue REQUEST, never master data | R6.2 `action_catalogue_vendor_defined` |
| §10.3 responsibility six-way; only MDLBEAST-responsible costs; unresolved blocks | R5.2 estimate lines (but see B5/C7) |
| §12 evaluation-mode chain + floors as config | R1.8 resolver (but see C1/C2) |
| §13 confidentiality walls, immutable schemas, audits | R4/R5/R7 (but see C8 company isolation) |
| P-1/P-2 policy alignments (70 floor, confirmation ceremony) | R7 |
| §7.7 transfer/reservation/commitment/actual kept distinct | R1/R8 reconciliation resolver (foundations) |
| §2 P1.1 requester-only navigation direction | R2.2 gating + R2.3 CC shell (menu level; RPC-level negative tests still owed) |

## B. SUPERSESSIONS — the doc reverses shipped/standing decisions

These are the items that must be consciously re-confirmed, because
each contradicts either shipped R-program behavior or another standing
artifact:

1. **One budget per line (§7.1, §18).** Reverses the R1 allocation
   ledger's split-funding capability — the R1 exit-gate test
   *deliberately* funds one line from two budget lines. The ledger
   model itself survives (line → allocation → reservation), but the
   multi-allocation-per-line path and any allocation UI for it must be
   retired, and resolution must become the exact
   company+GL+dimension-signature+period match (§7.3), replacing the
   GL-first scoring / `beast_budget.aa_gating` design (which the
   MoF GL-first Stage-2 architecture was built around).
2. **Addendum applicability (§10.1).** Reverses R3.3 AND the July-23
   MSA/addendum spec §8: the matrix's `required` column (including
   explicit exempt cells like Festival × Legal = No) no longer decides
   applicability. New rule: **event presence mandates the addendum**;
   pools resolve CONTENT only; missing pool config falls back to the
   governed default template instead of blocking release. The R3.3
   matrix becomes a content resolver; the release-time
   "required-but-no-template blocks" behavior becomes
   "fall back to default".
3. **DoA is not a permanent stage (§6.1, §18).** Reverses the locked
   2026-07-21 design decision ("keep stages" — recorded then as
   V2608-mandated) and the live protected `doa_approval` stage.
   The doc demands approval-time authority resolution + standing
   delegates with **no standalone stage**. Flagged as the highest-
   friction item: it contradicts a decision the user previously
   locked with a V2608 citation — re-confirm deliberately.
4. **Award-path PO generation (§11, §18).** The award anchor's
   `_po_order_line_vals` still proportionally scales requester
   estimates by `award/pr_total` — the doc names this exact behavior
   as a P0 retirement. Replacement: frozen awarded package content +
   buyer-chosen detailed/consolidated presentation + the
   award = payable-lines = PO-untaxed reconciliation identity.
   (The call-off anchor already complies — contracted prices.)

## C. CONFIRMED code-level gaps (doc §14 verified against source)

1. **#1 item-level mode ignored at release** — TRUE:
   `_assert_evaluation_mode_floor` (R7) calls
   `assert_evaluation_mode_allowed(route_code=...)` without the
   line's catalogue item.
2. **#2 RFQ floor not enforced** — TRUE: the same guard early-returns
   unless route ∈ ('rfp','tender'); the rfq pass/fail floor is never
   consumed.
3. **#3 pricelist resolved live** — TRUE: R5 `rate_for` reads the
   latest APPROVED at derivation time; no release-time snapshot.
4. **#4 cost-sheet partial mutation** — TRUE: the costsheet POST
   handler catches `BeastProcError` without a savepoint, so a
   validation failure after the line rebuild renders an error page
   while COMMITTING the partial rebuild. (The typed-addendum POST has
   the same catch pattern; lower blast because saves are
   intended-persist there.)
5. **#5 FX stored, not applied** — TRUE: `action_reserve` compares
   allocation amount to budget availability with no conversion despite
   fx_rate/fx_date fields (D4).
6. **#6 scoring/wildcard budget match** — TRUE by design of the
   GL-first engine; superseded per B1.
7. **#7 estimation defaults responsibility to MDLBEAST** — TRUE:
   `_add_line` hardcodes `responsibility='mdlbeast'` on derived
   lines; the doc wants responsibility resolved (from addendum
   responsibility answers / §3.4-style commercial treatment) with
   unresolved blocking.
8. **#8 pricelist multi-company isolation** — TRUE: the R5.1
   `ir.rule` is `[(1,'=',1)]` for the allowed roles — role-gated but
   NOT company-scoped.
9. **#9 L1 GL validity late** — TRUE: `selectable` is independent of
   `financial_control_ready()`; an unready domain is requester-
   selectable (wizard only warns).
10. **#15/#16 award scaling / no payable mapping** — TRUE (see B4).
11. **#17 addendum applicability** — TRUE (see B2).
12. **#18 DoA staging** — TRUE (see B3).
13. **#12 transfer not the failed-line flow** — TRUE:
    `beast.budget.transfer` exists but is not launched from a failing
    line, has no auto-created destination, no atomic recheck+reserve.
14. **#13 intake not cart-shaped** — TRUE: Buy Something (R2.4) is
    single-line; no catalogue multi-select cart.
15. **#14 package status view** — TRUE: no execution-package model;
    the sourcing case carries ONE route per PR (the R3.2 call-off
    split is the only per-line divergence).
16. **#19 vendor catalogue suite absent** — TRUE: no vendor-owned
    catalogue, no Excel import, no price versions, no response
    toggle. (R6's declarations/subitems are the tender-scoped
    precursor.)
17. **#10/#11 native budget lookup / budgetary positions** — consistent
    with the current budget module design; not re-verified line-by-line
    this pass.

## D. Internal discrepancies INSIDE the new document (minor)

1. §2 P2.1.5 says lines "populate under their relevant spend-pool
   sections" while §10.1 allows a default addendum with no
   pool-specific config — fine together, but the auto-population rule
   needs a stated fallback (populate under a default/general section)
   for pool-less templates.
2. §12 lists "weighted survey with automatic recommendation / survey
   with manual decision" as modes — the shipped mode vocabulary is
   none/commercial/passfail/full (R1.8). Mapping needed: either the
   doc's five labels become the new Selection, or they map onto the
   existing four + committee config. Not contradictory, but the seed
   and `ROUTE_POLICY_FLOOR` need one vocabulary.
3. §9.9 says the response toggle is per "tender/event"; §2 P3.4 says
   per tender. Assume tender-level with an event default.
4. Acceptance #6 ("event PR automatically resolves addenda by event
   and spend pool") reads like the OLD matrix semantics; per §10.1 it
   must mean content resolution, not applicability. Worth one
   clarifying sentence in the doc.

## E. Impact on the running program

The doc effectively REPLACES the remaining master-plan tail (R10
rollout/R11 demo) with its own P0→P3 order, and re-opens parts of
R1 (budget resolution), R2.4 (cart intake), R3.3 (applicability),
R5 (responsibility + snapshot), R7 (floor wiring) and the award→PO
path. Recommended immediate sequence (aligned to doc §16, smallest
risk first):

1. **Quick P0 code fixes on shipped surface** (no design conflict):
   floor wiring gains catalogue_item + rfq (C1/C2); cost-sheet
   savepoint atomicity (C4); pricelist company isolation (C8);
   pricelist release snapshot (C3); FX-at-reserve (C5).
2. **Re-confirm the four supersessions (B1–B4)** — especially DoA
   (B3) against the earlier V2608-locked ruling — then execute:
   exact-match budget resolution + one-per-line + in-context
   transfer; addendum applicability inversion; DoA de-staging;
   awarded-content PO generation with presentation choice.
3. **Cart intake + execution packages** (P1), then the design gate.
4. **P2 estimation responsibility + auto-population; P3 vendor
   catalogue suite.**
