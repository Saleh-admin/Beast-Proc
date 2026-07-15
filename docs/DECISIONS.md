# BEAST PROC — Build Decisions Log

Append-only log of decisions made during the build where the Specification/Ticket are silent or where the closest compliant alternative was chosen. Format: date · phase · decision · rationale.

| # | Date | Phase | Decision | Rationale |
|---|---|---|---|---|
| BD-001 | 2026-07-15 | A | Model namespace: registry/control models use `beast.*` (e.g. `beast.proc.request`, `beast.fd.dimension`), modules use `beast_proc_*` — following Spec v3 / Build Prompt v3. The Ticket's Part-3A supplement uses `beast.proc.*` for some models; Spec v3 governs per precedence. | Ticket §8 vs Part-3A namespace discrepancy; Spec is higher authority. |
| BD-002 | 2026-07-15 | A | `purchase_approvals_flow` manifest declares version `15.0.2.0.0` on an Odoo 14 codebase. Treated as cosmetic; no action. | Functionally 14.0 (uses 14-era APIs); renaming an existing module's version is out of scope (extend, never fork). |
| BD-003 | 2026-07-15 | A | Local dev environment: native Windows, Python 3.10, Odoo 14.0 source, PostgreSQL 17 (existing service). Enterprise addons to be supplied by MDLBEAST (subscription copy). Fallbacks: Python 3.9 if 14.0-on-3.10 friction; secondary PostgreSQL 14 instance if PG17 incompatibility appears. | User decision 15 Jul 2026; machine has no Docker/WSL; PG17 already running. |
| BD-004 | 2026-07-15 | A | Build sequencing: develop all 12 phases first, then install/test at the end against the integration-subset of existing modules only (not all 71). Tests are authored per phase but executed in the final environment; PROGRESS.md keeps phases at "Under Review" until tests run green. | User decision 15 Jul 2026. |
