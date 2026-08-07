# BEAST PROC — Payroll Dimensions: Trigger/Bridge Design (2026-08-07)

**Status:** RULED (user, live-testing side discussion + main-thread
confirmation). Supersedes the side-thread draft on two points: the
eligibility rule is the trigger/bridge formulation below (not
"res.partner-linked models"), and line scoping is the per-RULE
"TAG in payroll" checkbox (not per-journal).

## The model

- **Trigger = the employee** — the thing that varies per payslip line.
- **A payroll dimension = a path from the trigger to an analytic
  account** through a BRIDGE model. Eligible bridge = reachable from
  hr.employee AND carrying a filled analytic-account m2o:
  - Department Cost Center: employee → department → department's AA
    (**field does not exist yet — to create**; verified 2026-08-07:
    no AA field on hr.department anywhere in the staging tree);
  - Function: employee → job position → its AA (**field to create**);
  - Employee: employee → own AA (**exists by construction**: the
    multilevel module auto-creates every employee's AA in the dedicated
    group `analytic_group_employee` at create).
- **Group homogeneity is a MUST**: all AAs set on a bridge model share
  ONE analytic group — that group IS the dimension's value set (aligns
  with the tree invariant "every enabled dimension links to a group").
  Enforcement by data validation:
  - at configuration: selecting a bridge validates every filled AA
    belongs to one group (mixed → refused, offenders listed; AAs
    without a group → "Connect group" remedial action);
  - ongoing: guard on the bridge (or at payslip time) against
    later-added out-of-group AAs;
  - precedent: the Employee bridge is homogeneous BY CONSTRUCTION
    (auto-create in a fixed group) — preferred pattern for the new
    department/function AA fields.

## Output side — "TAG in payroll" per salary rule

Verified 2026-08-07 — what actually exists today (the user's memory
maps to two real artifacts, neither literally named "TAG in payroll"):
- `account.analytic.default.is_payroll_rule` Boolean — constrained to
  AT MOST ONE rule database-wide (the "employee rule" the legacy
  employee wizard reads);
- `hr.salary.rule.analytic_tag_ids` + a constraint demanding tags
  whenever `account_credit` is set; the payslip JE stamps EMPLOYEE tags
  on debit lines and RULE tags on credit lines.

Ruling: a **"TAG in payroll" checkbox on the salary rule** is the line
scoping — flagged rules get the auto-detected dimension values stamped
on their move lines; unflagged rules (employer contributions, clearing
lines, …) stay dimension-free. Per-rule beats per-journal.

## Retire the previous logic

`multilevel_analytic_accounting/models/hr_payslip.py` (verified, matches
the B7 investigation): `_create_account_move` walks the employee's tag
distribution into `{int(levels): account}` and iterates
`range(1, len+1)` — **KeyErrors on non-contiguous distributions, never
fills levels 9–10, ignores the registry/schema entirely**;
`_prepare_line_values` does the debit/credit tag split. Retirement =
override the payslip JE generation in a BEAST module (vendor file
untouched — same sanctioned-extension pattern as the bill hooks), with
a migration path for employees carrying legacy tag distributions. Once
live and verified, remove the payroll journal from
`beast_mof.enforce_je_exclude_journals` so payroll JEs ride the same
R7 enforcement as everything else.

## Open decisions before build

1. Function AA field's home: hr.job (natural) — confirm.
2. Legacy tag-distribution migration: convert to the new bridge values,
   or start clean and backfill from department/contract?
