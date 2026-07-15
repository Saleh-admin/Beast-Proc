# BEAST PROC — Test Plan

Coverage per Ticket §17 + Spec v3 §13. Tests are authored with each phase (`tests/` in each module, `TransactionCase`/`HttpCase`, tagged `post_install`) and executed in the local environment (Parts C/D). This file tracks the suites and the mandated cross-cutting assertions.

## Cross-cutting mandatory assertions (Spec v3 §13)

| ID | Assertion | Suite |
|---|---|---|
| T-DIM-1 | Dimension E2E: PR line → PO line → bill line → JE line values equal (levels 1–10, enabled set) | beast_proc_mof |
| T-DIM-2 | Non-PO bill fallback: behavior identical to pre-BEAST (existing `account.analytic.default` + posting constraint untouched) | beast_proc_mof |
| T-DIM-3 | PR submit blocks on missing mandatory dimension (FD-001/COST-001); PO and bill do NOT block | beast_proc_pr / mof |
| T-DIM-4 | Rule layers: global vs GL conflict → stricter wins; mandatory+hidden → config validation error in Simulate; layer-3 flag OFF/ON matrix | beast_proc_mof |
| T-APR-1 | Approval E2E: business need, budget, deviations, award all resolved pre-PO; PO confirm has no approval requirement | beast_proc_approvals / po |
| T-APR-2 | Legacy flag matrix: `beast_po.disable_legacy_approval` OFF → legacy `approval_request_id` requirement intact for non-BEAST POs; ON → BEAST-originated POs confirm via merged guard only | beast_proc_po |
| T-APR-3 | Matrix seed fidelity: every `hr.department.approver` row reproduced in `beast.approval.matrix` (department→context, bands, sequence, alternates/windows) | beast_proc_approvals |
| T-AUD-1 | `beast.audit.event` write/unlink raise (incl. sudo); SHA-256 chain verifies; tamper simulation → Guardian alert | beast_proc_core |
| T-SOD-1 | Seed SoD rules block/warn per Ticket §5.2 (self-approval, preparer-opens-own-bid, pre-lock price visibility, score overwrite, buyer-sole-award-approver, FT-user-sole-Guardian, config maker-checker) | beast_proc_core |
| T-SEAL-1 | Envelope record rules hide commercial data from Technical Evaluators until technical lock; access attempt logged | beast_proc_evaluation |
| T-VER-1 | Version preservation: config change after submission does not mutate in-flight transaction's resolved rules | beast_proc_core |
| T-GATE-1 | Juro signature gate: unmapped/unsigned status blocks PO confirm; mapped signed status releases; webhook status transition pings gate | beast_proc_contract |
| T-POR-1..6 | Portal contract tests per PORTAL_CONTRACT.md §4 | beast_proc_tender / po |
| T-REG-1 | Regression smoke: touched existing modules (`multilevel_analytic_accounting`, `purchase_approvals_flow`, `custom_vendor_portal`, Juro pair, `purchase_order_revision`) install + happy paths pass with BEAST installed | all |
| T-E2E-1..9 | Route journeys: framework call-off, direct-low, direct-lead(+deviation), RFQ(sealed, non-lowest justified), RFP(envelopes, COI, moderation, committee), Open Tender(late-bid exclusion, BAFO, split award, executive DoA), Fast Track+Guardian+post-use review, NCR cycle, closure blocked→released by invoice status | beast_proc_* (Phase 12 suite) |

## Per-phase suites

Filled in as each phase lands (module, test file, cases, status).

### Phase 1 — `beast_proc_core/tests/test_phase1_foundation.py` (tag `beast_proc`)
- TestErrorStandard: seeded codes present · standard message format (+format-context substitution) · BeastProcError is a UserError subclass (R-015)
- TestTcodeRegistry: 40-code canonical catalogue seeded · unknown code → error · unbuilt screen answers "not yet available" (directive 9) · group gate refuses/permits correctly · non-BEAST user refused
- TestControlledDocuments: SHA-256 + sequence reference · version chain (prev/current flags) · stage-lock blocks content edits, allows metadata · access log append-only (write/unlink raise)
- Status: **EXECUTED GREEN** (Part D, 2026-07-16)

### Phase 2 — core/mof/approvals suites (tag `beast_proc`)
- `beast_proc_core/tests/test_phase2_core.py`: TestAuditChain (T-AUD-1: link/verify, sudo immutability, DB-level tamper detection) · TestConfigLifecycle (maker-checker SOD-07, published immutability + supersession, snapshot_refs T-VER-1) · TestSodEngine (T-SOD-1 seeds, block raises, warn returns) · TestWorkflowEngine (lifecycle + timeline + YOU ARE HERE NOW, protected stage unskippable even with Fast Track, mandatory return reason, append-only timeline) · TestSlaCalendar (Sun–Thu, D10) · TestApprovalMatrix (band resolution, alternate windows, include_both)
- `beast_proc_mof/tests/test_mof.py`: TestDimensionSubstrate (levels 9/10 on all mixed models — no parallel fields; T-DIM-1 propagation slice incl. 1–8 regression; registry 3-enabled seed; cost string) · TestRuleResolution (T-DIM-4 stricter-wins + mandatory+hidden config error + L3 flag OFF/ON; T-DIM-3 FD-001 helper; T-DIM-2 structural account.move non-extension check)
- `beast_proc_approvals/tests/test_approvals_bridge.py`: TestDoaSeedMigration (T-APR-3 fidelity, idempotency, dry-run) · TestApprovalsBridge (R-004 namespacing, matrix→request resolution, engine callback advance, non-BEAST approval isolation, missing-band block)
- Status: **EXECUTED GREEN** (Part D, 2026-07-16)

### Phases 3–11 — per-module suites (tag `beast_proc`), all **EXECUTED GREEN** (Part D, 2026-07-16)
- `beast_proc_catalogue` (7) · `beast_proc_pr` (17: flow 9.1 validations, freeze, snapshots, dimension block, defaults) · `beast_proc_budget` (11 + 3 stage-wiring) · `beast_proc_vendor` (14: gate QUO-001, restriction authority, expiry cron, scorecard SoD + soft flag, merge emulation) · `beast_proc_approvals` (+3 stage-wiring) · `beast_proc_sourcing` (14: bands, framework priority, urgency, deviation, market validation, anti-splitting, config-missing) · `beast_proc_tender` (17 + portal HttpCase: envelope separation, release freeze/hash, addendum ack gate, sealed/late/versioned submissions, envelope access logging) · `beast_proc_evaluation` (21: COI/quorum, score immutability + moderation, opening SoD, ranking arithmetic + basis, votes, frozen pack) · `beast_proc_award` (11) + `beast_proc_contract` (15: triggers, gate matrix, SIMULATED path, coverage, status map) · `beast_proc_po` (T-APR-1/2 legacy-flag matrix, readiness, dimension write-through, gate re-check, tolerance) · `beast_proc_delivery` (19: quantity control, SoD certify, COC, NCR lifecycle + guardian flags, closure blockers + pack, invoice-rule unit tests) · `beast_proc_reporting` (6 classes: field/dataset security, maker-checker, reconciliation, ZHOME drills)

### Phase 12 — E2E journeys (`beast_proc_reporting/tests/test_e2e_journeys.py`, tags `beast_proc`, `beast_e2e`)
- TestDirectLowJourney (T-E2E slice: PR→approve→budget gate block/pass→sourcing route→audit chain integrity) · TestDimensionE2E (T-DIM-1/2/3 cross-module) · TestFastTrackJourney (guardian alert + exception register + protected-stage refusal) · TestReportingOverJourney (semantic layer + clean reconciliation)
- Competitive-route full journey (tender→evaluation→award→gate→PO) is covered by chaining the module suites; the interactive walk in Part D exercises it end-to-end per the Business Explanation scripts.
- Status: **EXECUTED GREEN** (Part D, 2026-07-16) — full run: 249 tests, 0 failures, 0 errors (`-u` all 17 modules, `--test-tags=+beast_proc`, DB `beast_test`)
