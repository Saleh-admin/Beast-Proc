# BEAST PROC — Development Progress Record

**Append-only.** Mirrors the Ticket's Development Progress Record (§16.1). Statuses: Not Started · In Development · Blocked · Under Review · Completed · Approved.
Per build decision BD-004, phases stay at **Under Review** (code + tests authored) until tests execute green in the local environment (Parts C/D), then move to Completed.

## Phase status board

| Phase | Scope | Status | % | Owner | Blocker |
|---|---|---|---|---|---|
| 0 | Codebase reconciliation register | **Approved** | 100 | handoff | — |
| A | Repo bootstrap, docs, portal contract | Completed | 100 | Claude build session | — |
| 1 | Foundation: skeletons, tcode, errors, document, tabs mixin | Under Review | 100 | Claude build session | tests execute in Part C (BD-004) |
| 2 | Config engine, workflow, audit chain, timeline, roles/SoD, MoF, approvals bridge | Under Review | 100 | Claude build session | tests execute in Part C (BD-004) |
| 3 | PR & catalogue (9.1) | **Under Review — YOU ARE HERE NOW** | 100 | Claude build session | tests execute in Part C (BD-004) |
| 4 | Business approval & budget (9.2–9.3) | Under Review | 100 | Claude build session | tests execute in Part C (BD-004) |
| 5 | Sourcing & vendors (9.4–9.5) | **In Development — YOU ARE HERE NOW** | 60 | Claude build session | vendor module done; sourcing route engine building |
| 6 | Tender & bid (9.6–9.7, portal pages) | Not Started | 0 | | |
| 7 | Evaluation & committee (9.8–9.10) | Not Started | 0 | | |
| 8 | Award & contract (9.11–9.12, Juro gate) | Not Started | 0 | | |
| 9 | PO & execution (9.13, merged guard) | Not Started | 0 | | |
| 10 | Receipt, performance, Fast Track (9.14–9.17, §10) | Not Started | 0 | | |
| 11 | Reporting | Not Started | 0 | | |
| 12 | Hardening, cutover runbook, E2E | Not Started | 0 | | |
| C | Local Odoo 14 environment | Not Started | 0 | | **Enterprise addons needed from MDLBEAST** |
| D | Test execution + interactive E2E | Not Started | 0 | | blocked by C |

## Log (append entries below; never edit or delete prior entries)

### 2026-07-15 — Session 1
- Phase 0 register received as handoff (v1.1, BINDING) — recorded as Approved.
- Part A started: git repo initialized at `C:\Users\User\Desktop\Beast Proc`; layout `addons/` + `docs/`; v3 FINAL handoff docs copied to `docs/handoff/`; Master Ticket text extraction (13,412 lines) at `docs/handoff/ticket_extracted.txt` with structured digest at `docs/handoff/TICKET_DIGEST.md`.
- Codebase scan verified the R-001…R-004 hook points against source (see RECONCILIATION.md "Phase-0 verification notes").
- Environment facts: Windows 11, PostgreSQL 17 service running, Python 3.13/3.14 only (3.10 to be installed for Odoo 14), no Docker/WSL. Enterprise addons acquisition pending on MDLBEAST side (options documented in the build plan).
- **Part A completed** (commit `3429ad7`).
- **Phase 1 implemented — Under Review** (tests authored, execution deferred to Part C per BD-004):
  - All 17 `beast_proc_*` module scaffolds with the Spec §2 dependency graph (validated: no cycles; external deps = base/mail/web/account/purchase/survey/approvals + the 5 binding existing modules).
  - `beast_proc_core`: `beast.error.code` registry + `BeastProcError` (standard format, UserError subclass per R-015) with the 11 seeded domain codes; `beast.tcode` registry with the full 40-code canonical catalogue (lazy action resolution — unbuilt screens answer honestly per directive 9; group-gated `resolve_code`); `beast.document` controlled-document wrapper (type, envelope, version chain, expiry, confidentiality, SHA-256, stage-lock, append-only access log, optional SharePoint metadata per R-009); `beast.transaction.mixin` (document-log surface; workflow/timeline/tasks/audit plug in Phase 2); document sequence; base groups `group_beast_user`/`group_beast_admin`; menus + admin views.
  - `beast_proc_theme`: functional T-code command palette (systray widget, server-side resolution — client cannot bypass gating); CSS; timeline widget lands Phase 2.
  - Tests authored: error standard format/catalogue/catchability; T-code catalogue/gating/unknown/unbuilt; document hash/version-chain/stage-lock/append-only access log.
  - Demo path (once installed): systray terminal icon → type `ZCFG01`-adjacent admin menus under BEAST PROC → Configuration; `ZPR01` answers "not yet available" as designed.
  - Static validation: all .py AST-parse, all .xml well-formed, ACL CSVs consistent, manifests reference only existing files.
- **Phase 2 implemented — Under Review** (commit follows; tests authored, execution deferred per BD-004):
  - `beast_proc_core`: immutable `beast.audit.event` (SHA-256 per-object chain, write/unlink raise incl. sudo, daily verification cron → admin/Guardian alert, AUD-family catalogue); configuration engine (`beast.config.version/rule`, Draft→…→Published lifecycle, maker-checker structurally enforced, published versions immutable + supersession, checksums, `snapshot_refs` for version preservation); workflow engine (`beast.workflow.definition/stage/instance` — SOLE state mutator, protected stages unskippable even by Fast Track, targeted return with mandatory instruction, append-only `beast.timeline.event`, `get_timeline` projection with YOU ARE HERE NOW); `beast.role.assignment` (effective-dated, scoped, delegation reasoned, group-membership sync cron) + the 22 canonical role groups; `beast.sod.rule` engine (block/warn against the audit trail; 7 seed rules per Ticket §5.2); `beast.approval.matrix` (entity × business case × band × stage; alternate-window mechanics; resolution + approver-user resolution); `beast.task` + Sun–Thu SLA calendar + escalation cron; `beast.notification.rule` (NTF catalogue shape; non-blocking dispatch; Teams channel enum reserved); crons; views/actions for ZCFG01 ZPOL01 ZWF01 ZSOD01 ZSLA01 ZUSR01 ZROL01 ZMYW01 ZAUD01; mixin now exposes timeline/audit surfaces + engine shortcuts.
  - `beast_proc_theme`: YOU ARE HERE NOW timeline field widget (`beast_timeline`) + styling.
  - `beast_proc_mof` (directive 2 / R-001): levels 9–10 + type fields added on the EXISTING `analytic.account.mixin` (auto-present on PO line/move line/analytic default); `_prepare_account_move_line` extended via super() for 9–10; L2 per-level config columns (9/10) added to `account.analytic.default`; `beast.fd.dimension` registry (10 rows seeded, 3 enabled, business labels placeholder pending Finance); L1/L3 `beast.fd.rule` with stricter-wins resolution, L2 = existing `account_get` engine consumed unchanged, L3 behind `beast_mof.enable_layer3` (seeded OFF); cost-string composer (JE carries values, never the string); PR-only enforcement helper (`check_line_dimensions` — FD-001); ZMOF01 center (registry, L1/L3 rules, L2 surfaced, simulation wizard with mandatory+hidden config-error check).
  - `beast_proc_approvals` (D1/D9/R-003/R-004): `approval.category` namespaced "BEAST PR — …" synced from matrix stages; `approval.request` extension with engine callback on approve/refuse (re-validates SoD + matrix authority; non-BEAST approvals cannot move BEAST states); `beast.doa.seed.migration` wizard (hr.department.approver → matrix @ award stage, dry-run + mapping report, idempotent via legacy_ref); ZAPR01.
  - Tests authored: audit chain link/verify/immutability(sudo)/DB-tamper detection; config maker-checker + published immutability + supersession + snapshot; SoD block/warn/seeds; workflow lifecycle/timeline/YOU-ARE-HERE-NOW/protected-stage Fast-Track refusal/append-only; Sun–Thu SLA calendar; matrix band resolution + alternate windows; MoF substrate fields on all mixed models, propagation 1–10, registry enablement, cost string, stricter-wins, mandatory+hidden config error, L3 flag matrix, PR-only FD-001 helper, structural non-PO-fallback check; approvals category namespacing, request resolution + engine callback, non-BEAST isolation, DoA seed fidelity/idempotency/dry-run.
- **Phase 3 implemented — Under Review** + budget & vendor modules landed early (parallel build agents):
  - `beast_proc_catalogue`: `beast.catalogue.item` (lifecycle draft/published/archived with role-gated publish + CAT-* audit, availability windows/context/company, GL mapping, smart-question survey link, versioning) + `beast.catalogue.request` (new-item request with SLA'd Category-Manager task, approve→draft item, mandatory-reason reject); 3 sample published items; ZCAT01/02/03. 7 tests.
  - `beast_proc_pr` (flow 9.1): `beast.proc.request(.line)` with the ordered submission validations — one-context XOR (DEPT-001), org unit (DEPT-001), lines/qty/UoM/need-date (THR/ATT-001), catalogue availability + unresolved-request block (AA/ATT-001), smart questions (ATT-001), dimension resolve→default→snapshot→enforce (FD-001) → cost string (COST-001) — then config+catalogue snapshot, PR-SUBMIT audit, engine hand-off. Line inherits `analytic.account.mixin` (levels 1–10 native on PR lines). Post-submit freeze via PROTECTED_*_FIELDS guards (returned state reopens). BEAST.PR workflow seeded (13 stages; business_review/budget_check/awarded/contracted protected+approval). ZPR01/04/05. 17 tests.
  - `beast_proc_budget` (flow 9.3 core): versions/lines (key-level subset configurable), reservations (official/provisional, before/after balances, version preservation), external confirmations, `clear_for()` all-or-nothing API (BUD-001, duplicate guard, both modes → same cleared outcome), reconcile_provisional, ZBUD01/ZFUND01 + clearance wizard. Mode default external (D10). 11 tests.
  - `beast_proc_vendor` (9.5/9.16 foundations): `beast.vendor.profile` linked additively to `portal.vendor` (KYC via related fields, R-002), qualification lifecycle + expiry cron, restriction with Head-of-Procurement authority + guardian-flagged suspension, `assert_invitable()` QUO-001 gate for Phase 6, classification, merge-survival helpers (R-008); `beast.vendor.scorecard` (weights=100, reason-mandatory, SoD approve≠create, rolling score, low-score soft flag per D10). ZVND01/ZSCO01. 14 tests.
  - Note: Phase 3 build agent hit a session limit at the very end of its run; work was verified complete on inspection (all files present, 0 static errors, all T-code actions defined).
- **Phase 4 completed — Under Review** (flows 9.2–9.3 wiring):
  - `beast_proc_approvals/models/workflow_ext.py`: entering an `is_approval` stage auto-opens a matrix-resolved Approvals-app request (idempotent — one live request per instance+stage); the record supplies context via protocol fields (amount_total/amount_sar, business_case, context_type, org_unit_ref). Decision callback (Phase 2) advances/returns the transaction after re-validating SoD + matrix authority.
  - `beast_proc_budget/models/workflow_ext.py`: `advance()` from the `budget_check` stage blocks (BUD-001) unless a **cleared** reservation exists for the record — full amount, all-or-nothing; released reservations do not satisfy the gate; both operating modes (internal official / external provisional+confirmation) satisfy the same gate.
  - Tests: approval stage auto-open + approve→advance + refuse→return-to-first + idempotency; budget gate blocked/unblocked/released matrix.
