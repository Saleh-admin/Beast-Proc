# BEAST PROC — Payroll Dimension Context + Auto-Detect (rulings locked, 2026-08-07)

**Status:** READY TO FORK — trigger/bridge architecture, group-homogeneity
invariant, and "TAG in payroll" scoping all ruled in side discussion.
Three open decisions remain (marked at the end).
**Supersedes:** the legacy payslip tag-distribution walk in
`multilevel_analytic_accounting/hr_payslip.py` (B7 investigation on
record: KeyErrors on non-contiguous distributions, never fills levels
9-10, dead tag-only constraint — the reason payroll journals sit on
`enforce_je_exclude_journals` today).
**House rule:** the vendor module stays untouched — all overrides live in
a BEAST module (same pattern as the sanctioned bill hooks).

## PAY-1 — Payroll as a primary context
The dimension registry gains a **Payroll** context alongside
Corporate/Event (rides the R2 context machinery). Semantics: PR-context
dimensions are GL-granular (schema per GL, user-picked domained values);
payroll dimensions are NOT — a set applies against the payroll posting,
no per-GL granularity, values NEVER user-selected: static per posting,
derived by auto-detect.

## PAY-2 — The auto-detect engine (trigger/bridge architecture)
- **Trigger = the employee.** Every payroll dimension is a path from the
  employee to an analytic account.
- **Eligible bridge models** (validated at configuration time):
  1. reachable from the employee record;
  2. carry an AA m2o filled on EVERY record — else refused with the
     "Connect group" remedy (create/assign the group; link the model's
     AA records);
  3. **group homogeneity (MUST):** all the bridge's AAs share ONE
     analytic group — mixed groups refused naming offenders; picking the
     model DETECTS the dimension's value group (tree invariant
     satisfied); ongoing validation guards later records.
- **Seeded dimensions:** Department Cost Center (bridge = department —
  AA field must be created there, auto-create-in-dedicated-group per the
  employee precedent); Function (bridge = function/job — AA field must
  be created; home = open decision 1); Employee (terminal — AA on the
  CONTRACT, native v14 field; note the employee already auto-creates its
  own AA in analytic_group_employee — group-homogeneous by construction,
  the precedent pattern).
- **Output scoping:** "TAG in payroll" checkbox on salary rules — flagged
  rules get the auto-detected values stamped on their move lines;
  unflagged (employer contributions, clearing) stay dimension-free.
  (Formalizes today's per-rule analytic_tag_ids concept.)
- **Retirement:** payslip JE generation overridden BEAST-side; legacy
  tag-distribution walk retired. Migration = open decision 2.
- **Endgame:** payroll journals off enforce_je_exclude_journals;
  enforce_je_post rides like everything else.

## PAY-3 — Expense reports
Default rules at expense level from the selected GL (canonical
resolve_schema); at submit the user fills the mandated dimensions
(user-picked domained values — expenses ARE GL-granular, unlike
payroll); hard block vs prompt = open decision 3 (hard block
recommended, consistent with the enforce-everything posture); business
labels everywhere via the relabeler; expense JEs flow into the direct
detect-and-consume logic downstream.

## Build notes for the fork
Modules: registry/context + engine config in beast_proc_mof; payslip
override in a BEAST module extending hr_payslip (vendor untouched);
expense surfaces wherever hr_expense extensions live; relabeler wiring
per pattern. Scope ruling: a configured field-path resolver SCOPED to
the three seeded dimensions — not a generic framework (hardcoded
per-employee rejected: silent drift). Tests: config-time validations
(unfilled AA refused, mixed groups refused, Connect-group remedy),
per-bridge resolution, TAG-scoped stamping, homogeneity guard, expense
prompt/block, relabeled labels.

## Open decisions (attach on execute)
1. Function→AA field home: **Job Position (hr.job) recommended.**
2. Legacy tag distributions: migrate into bridge values vs start clean
   with a department/contract backfill vs dual-run until cutover.
3. Expense submit: **hard block recommended** vs prefill-and-confirm.
