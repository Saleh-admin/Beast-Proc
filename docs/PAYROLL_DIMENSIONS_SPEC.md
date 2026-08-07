# BEAST PROC — Payroll Dimension Context + Auto-Detect (DRAFT 2026-08-07)

**Status:** DRAFT — awaiting rulings on the open questions below.
**Supersedes:** the legacy payslip tag-distribution walk
(multilevel_analytic_accounting/hr_payslip.py — KeyErrors on
non-contiguous distributions, never fills 9-10; why payroll sits on the
JE-enforcement exclusion today). Verified existing mechanics: employee
analytic_tag_ids drive debit lines, salary-rule analytic_tag_ids drive
credit lines — the "TAG in payroll" memory is the per-rule tag field.

## PAY-1 — Payroll as a third registry context
Registry context gains 'payroll' beside corporate/event (R2 machinery).
Semantics differ: PR contexts are GL-granular with user-picked values;
payroll dimensions apply AS A SET against the payroll account, values
NEVER user-selected — static per posting, derived by auto-detect.

## PAY-2 — Auto-detect engine (employee is the trigger)
Per payroll dimension: Auto-detect ON + source model picker.
- Eligibility 1: model needs an AA m2o filled on EVERY record; missing →
  "Connect group" remedy (create/assign the group, link all the model's
  AAs — satisfies the tree invariant; the group then auto-detects).
- Eligibility 2 (confirm): only employee-reachable models.
- MUST: all AAs on a source model share ONE group (data validation).
- Seeded config: Department Cost Center (dept AA via employee),
  Function (needs a NEW Function→AA field — question), Employee (AA on
  the CONTRACT — v14 native analytic field there).
- Payslip JE resolves all values from the employee via this config;
  printed only on salary rules with the new checkbox; legacy walk
  retired (our extension supersedes; vendor module untouched).
- Once live: payroll journal OFF enforce_je_exclude_journals; JE
  enforcement can ride like everything else.

## PAY-3 — Expense reports
Default rules apply at expense level from the selected GL (canonical
resolve_schema); at submit the user fills what the schema mandates;
business labels everywhere (relabeler), never L1/L2. Posted expense JEs
flow into the same budget detect/consume logic.

## Open questions (answer to unlock the build)
1. Eligibility 2 confirmed — only models reachable from the employee?
2. Function→AA: create the field on the job position (hr.job)? Who
   maintains it — HR or FP&A?
3. Same-group validation: enforced when auto-detect is switched ON for
   a model (with Connect-group remedy) AND as an ongoing constraint on
   new records of that model?
4. Salary-rule checkbox ("Print BEAST dimensions"): dimensions land only
   on lines of ticked rules — debit, credit, or both? (Today's legacy
   splits employee-tags/debit vs rule-tags/credit.)
5. Expense submit: hard-block until mandated dimensions filled, or
   prefilled prompt the user can pass through?
6. Engine scope: generic framework vs SCOPED field-path resolver for
   exactly the three seeded dimensions (recommended), vs hardcoded
   per-employee (rejected by config-first unless you overrule).
7. After go-live + verification: flip enforce_je_post ON with payroll
   included?
