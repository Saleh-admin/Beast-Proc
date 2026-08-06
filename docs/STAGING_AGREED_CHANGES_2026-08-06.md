# BEAST PROC — Staging Round-1 Agreed Changes (2026-08-06)

**Status:** rulings LOCKED by the product owner during staging testing.
**Scope:** vendor checkpoint, context-split dimension registry, procurement
estimate checkpoint, merged dimension model, the Master/Revision budget
redesign, and downstream analytic enforcement.
**Supersedes:** D10 ("external at Day-1") and the whole budget operating-mode
concept. Naming is **Master / Revision** — the words "external" and
"internal" leave the product vocabulary.

---

## R1 — Vendor checkpoint: portal is the single gate

- Everywhere a vendor is connectable (PR "Recommend a Vendor", tender
  invitations, sourcing, award, PO, contract), the selectable set is
  **`portal.vendor` in state `approved`**. The portal is THE checkpoint;
  no flow may reach a vendor around it. Sweep every vendor-typed field/
  domain across modules to enforce this.
- **Requester suggestions auto-join the tender's vendor list** — whether or
  not they have passed onboarding yet (visibly flagged un-approved).
  Suggestions can be **rejected with a mandatory reason** (audited); a
  rejected suggestion never becomes an invitation.

## R2 — Registry: one row per (level, context)

- `beast.fd.dimension` currently enforces `unique(level_index)`. Relax to
  **unique per (level, context applicability)**.
- Context values: **corporate/BU vs event ONLY** (plus "both" as the default
  applicability — a "both" row conflicts with any same-level row).
- Schema resolution becomes context-aware end-to-end: `resolve_schema`,
  derivation, FD-001 validation, budget key levels, L2 defaults, snapshots.
  A transaction resolves exactly ONE dimension per level through its context.

## R3 — Procurement estimate checkpoint + zero gate

- Procurement gets **edit rights on line estimates** while the PR is
  pre-budget: allow the requester's estimate or set their own.
- Implemented as a **checkpoint inside Business Review** (their checklist
  gains an "estimate confirmed" item) — NOT a new stage.
- **Hard gate: no PR with value 0 may enter the budget phase** (request
  total > 0; no 0-amount line reservation).

## R4 — One dimension-rules model, one view

- Merge the MoF registry (`beast.fd.dimension` L1 tree) and the per-GL layer
  (`account.analytic.default` + `beast.fd.gl.dimension` L2) into **a single
  governed model with ONE view**.
- **Keep the GL Account Defaults visual setup** — the user prefers it; the
  registry data folds into that presentation. Implementation may keep
  `account.analytic.default` as the storage spine ("whatever is easiest"),
  but configuration happens in one place.
- R2's context applicability lives on this merged model.

## R5 — Budget redesign: Master / Revision

**Vocabulary:** the set-once plan is the **Master** (budget version); every
change after activation is a **Revision**. Operating mode
(`beast_budget.mode`, `beast.budget.mode.rule`, the external attestation
clearance path) is **removed entirely — one process for all budgets.**

- The Master has a named **Budget Owner (FP&A user)**.
- **PR creation precondition: an active budget version must exist** (even
  with zero lines). No active Master → no PRs at all.
- FP&A-facing UX: every budget action (Reserve / Commit / Consume / Release /
  Revise / Transfer) explains what it does on the button/dialog — the
  lifecycle must be readable from the UI, not tribal knowledge.

### R5a — Allocation (builds the Master)
- Allowed **only while the version is NOT active** (draft). Active Master →
  allocations refused; growth goes through Revisions.
- An allocation = **budget line + budgetary position, atomically**:
  requires GL + dimensions resolved from the merged model (R4/R2);
  **auto-creates its budgetary position 1:1** (position-per-allocation is
  accepted — realization requires a position to exist; volume is fine).

### R5b — Reservation lifecycle (the only thing a PR does)
- Rename **"Clear Budget" → "Reserve Budget"** everywhere (wizard, buttons,
  stage labels, notifications).
- States: **reserved** (PR) → **committed** (PO confirmed) → **consumed**
  (vendor bill completed). **released** keeps its meaning: funds returned to
  budget when a PR/PO dies. Wiring runs through the budgetary positions;
  the PR shows consumed/committed/released status automatically.

### R5c — Revision (governed change to an active Master)
- Row action **"Revise Budget"** on budget lines; separate, slower flow.
- A Revision carries: GL, dimensions per the merged rules, **reason**,
  **source** (where the money comes from), and a **requirement** — a linked
  PR or a description/attachment.
- Approval: **configurable approval matrix keyed on amount + context** —
  the CEO is wired in AS A MATRIX BAND, never hard-coded. A PR-side stage
  for revision-pending is acceptable if needed.
- Budget lines gain a **"revision amount" column** + revisions list;
  Master amount stays the set-once base.

### R5d — Transfer (unchanged)
- String-to-string between existing budget lines only; **never
  dimension-to-dimension** — a transfer cannot create or reclassify a
  dimension combination.

### Data disposition (staging)
- Existing external-mode clearances on staging: **discard** (test data,
  unnecessary to migrate).

## R7 — Downstream analytic enforcement (POs, bills, JEs)

- The `multilevel_analytic_accounting` dev is **not working as intended**:
  it must FORCE purchase orders, vendor bills and journal entries to carry
  the analytic setup under the exact same rules (merged model, R4/R2) as the
  PR side — same mandatory levels, same allowed values, same context logic.
- First step is an investigation of what it does today vs intended; fix in
  place or enforce via `beast_proc_mof`'s analytic mixin on the accounting
  documents — whichever is cleaner, but ONE rule source (R4).

---

## Model-by-model change map

| Area | Model(s) | Change |
|---|---|---|
| Vendor gate | every vendor m2o/domain in pr/sourcing/tender/award/po/contract | domain → approved `portal.vendor`; suggestion auto-join + reject-with-reason on tender |
| Registry | `beast.fd.dimension` | + context_applicability (corporate/event/both); constraint unique(level, context); context-aware resolve everywhere |
| Merged rules | `account.analytic.default`, `beast.fd.gl.dimension`, `beast.fd.dimension` | single model/view (GL-defaults visual kept); migration of existing rows |
| Estimate | `beast.proc.request(.line)` | procurement edit rights pre-budget; Business-Review checklist item; >0 gate into budget stage |
| Budget core | `beast_budget.mode` param, `beast.budget.mode.rule`, clear wizard external path | REMOVE (mode machinery + attestation fields) |
| Master | `beast.budget.version` | budget_owner_id (FP&A); set-once semantics; PR-create precondition |
| Allocation | `beast.budget.line` + budgetary position | allocation flow gated on draft version; auto position 1:1 |
| Reservation | `beast.budget.reservation` | states: reserved/committed/consumed/released; rename cleared→reserved; PO/bill wiring via positions |
| Revision | NEW `beast.budget.revision` (+ budget line revision_amount) | matrix-approved (amount+context bands, CEO as band); reason/source/requirement |
| Transfer | `beast.budget.transfer` | unchanged; assert string-to-string invariant |
| Enforcement | `multilevel_analytic_accounting`, PO/bill/JE models | investigate + force same-rules analytic setup |

## Suggested delivery order

1. **B1 Foundation:** R2 context registry + R4 merged model (everything else
   resolves through it).
2. **B2 Budget core:** mode removal, Master semantics, owner, PR
   precondition, allocation + auto positions (R5, R5a).
3. **B3 Lifecycle:** Reserve rename + reserved/committed/consumed/released
   wiring through PO and bills (R5b).
4. **B4 Revision flow:** model, matrix bands, line columns, PR stage (R5c).
5. **B5 Vendor checkpoint sweep** + tender suggestion auto-join/reject (R1).
6. **B6 Estimate checkpoint + zero gate** (R3).
7. **B7 Downstream enforcement** after B1 (R7).

Each batch ships as module-grouped commits on the staging repo
(`carryover-by-module` precedent) for the dev team's per-commit review.
