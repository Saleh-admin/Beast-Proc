# Execution Packages — design (TOTAL_AGREED §6 / P0.3)

Status: batch a in progress (2026-07-26). Governing doc:
`docs/TOTAL_AGREED_CHANGES_2026-07-25.md` §6 — "One PR with line-level
execution": the requester keeps ONE PR; after approval the system creates
one or more sourcing/execution packages by grouping only compatible
lines; the requester sees per-package progress with source-line lineage.

## Model decision

**`beast.sourcing.case` IS the execution package.** The case already
carries the entire route machinery (assessment, deviation governance,
strategy approval, framework call-off execution, tender linkage through
`beast.tender.event.sourcing_case_id`), buyer assignment and audit — a
parallel "package" model would duplicate all of it. What changes is
cardinality (one PR → N cases) and scope (a case owns a SET of PR
lines, not the whole PR).

## Line ownership & legacy bridge

- `beast.proc.request.line.sourcing_case_id` (m2o) /
  `beast.sourcing.case.line_ids` (o2m): explicit line-to-package
  lineage. A line belongs to at most one package (m2o).
- `case.package_lines()` accessor: the case's own lines when scoped,
  else ALL PR lines — every pre-existing (un-scoped) case keeps exactly
  today's whole-PR behaviour. Zero-regression bridge.
- The `pr_uniq` SQL constraint is retired (migration drops it); a
  Python constraint keeps legacy semantics honest: at most one
  UN-SCOPED case per PR (scoped packages are unlimited).

## Package-scoped machinery (batch a)

- `amount_sar` sums the package lines (qty × estimate) when scoped —
  route value-banding assesses the PACKAGE, not the PR total.
- `_execute_framework_calloff` iterates `package_lines()`.
- Tender sealed parents (`_generate_rfp_parent_lines`) seal the
  TENDER'S CASE lines, not all PR lines.
- PR stage advance out of `sourcing` (strategy approval) waits until
  EVERY package of the PR is completed/cancelled.

## Intake grouping (batch b)

`create_packages_for_pr(pr)` (workflow entry) groups lines by the
compatibility signature OBJECTIVELY KNOWN at intake:

- resolved framework coverage (coverage id — the call-off group);
- spend-pool L1 domain;
- effective evaluation mode (pool/item resolution);
- currency, need date.

Company/event/addendum requirement are PR-header-level post-S2 (never
split within one PR). Contracting constraints and financial readiness
mature later than intake and are enforced by their own downstream gates
(documented subset of §6's list — honest limit). Config-first:
`beast_sourcing.package_grouping` (default True); single resulting
group ≡ today's one case owning all lines.

Route selection stays per package (assessment on the package amount);
a deliberate consequence: heterogeneous PRs stop being value-banded on
their combined total.

## Known honest limits

- Two+ TENDER-routed packages on one PR share the PR's stage ladder;
  the stages track the furthest package while each tender/award/PO
  chain stays package-scoped. The per-package progress view (batch c)
  is the requester's truth; the PR statusbar is an umbrella.
- Grouping runs once at sourcing entry; later route deviations don't
  re-group (buyer splits by cancelling a case and re-running grouping).

## Batches

- **a** (this batch): line ownership + multi-case capability +
  package-scoped amount/call-off/sealed-parents + all-packages-complete
  advance guard. No grouping yet — nothing creates scoped cases in
  production flows, so behaviour is bit-identical.
- **b**: `create_packages_for_pr` + workflow wiring + grouping tests.
- **c**: PR "Execution Packages" tab / Command Center per-package
  progress + lineage (feeds P1.12).
