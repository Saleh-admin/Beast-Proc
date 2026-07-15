# BEAST PROC — Odoo 14 Technical Specification
**Version:** 3.0 — FINAL, ready for development (supersedes v2.0)
**Baseline:** Master Ticket V-2608 Revised + client clarifications (14–15 Jul 2026) + Phase 0 codebase scan of `odoo-infra-staging-v2` (71 add-ons)
**Date:** 2026-07-15

---

## 0. Sources, Precedence and Confirmed Decisions

| Precedence | Source | Role |
|---|---|---|
| 1 | Law & MDLBEAST Procurement Policy / DoA | Control minimum — may be strengthened, never weakened |
| 2 | **Client decisions D1–D10 (below)** | Override everything else where they conflict |
| 3 | Master Ticket V-2608 Revised | Authoritative functional & control baseline (flows §9.1–9.17, screens, invariants, statuses, T-codes) |
| 4 | **Phase 0 Reconciliation Register v1.1** | Binding integration contract with the existing codebase |
| 5 | Odoo 14 Enterprise native framework | Preferred substrate |
| 6 | Lovable prototype + reports | Reference/seed values only |

### Confirmed decisions
- **D1 — Odoo 14 Enterprise.** Native Approvals app available; Documents/Sign optional. SSO = Microsoft 365 (already live: `wt_sso_ms365_login`, `external_user_login`, 2FA modules).
- **D2 — Native-first, balanced.** Chatter, activities, `survey`, `res.partner`, `purchase.order`, analytic accounts/groups, `ir.attachment`, mail templates are the substrate; bespoke `beast.*` only where no native/existing equivalent.
- **D3 — Invoicing untouched.** Odoo Accounting (incl. `wt_invoice_approval_workflow`, ZATCA `l10n_sa_edi_v14`) is the sole invoice/payment system; BEAST reads `account.move` status only. Closure blockers read the *existing* invoice-approval states.
- **D4 — Financial dimensions: ADOPT + EXTEND `multilevel_analytic_accounting`** (R-001, refined by client note 1):
  - Existing levels 1–8 (`analytic_account_ids_level_1..8` on the `analytic.account.mixin`) ARE BEAST dimensions 1–8; BEAST adds levels 9–10. No parallel fields; the existing PO-line→JE-line propagation (`_prepare_account_move_line`) is reused as-is (extended to the new range).
  - New governance layer `beast.fd.dimension` (registry): enable/disable per dimension (**3 enabled at seed**, matching today's use), sequence, business labels, cost-string inclusion/order, context applicability, effective dates, maker-checker.
  - **Mandatory enforcement at PR level ONLY** (client note 1): dimension completeness per the resolved rule set is a blocking validation at PR submission. PO lines and bill lines **inherit** values from the PR/PO without re-enforcement by BEAST.
  - **Fallback preserved:** bills created *without* a PO keep today's behavior unchanged — the existing `account.analytic.default` engine and its posting constraint remain the authority for non-PO documents. BEAST adds no new constraint on Finance-side documents until explicitly decided ("until we want to do that").
  - **Known iteration differences to bridge (not erase):** 8 vs 10 levels; existing per-level `finance/procurement` type visibility vs registry governance (registry maps onto, does not replace, the type mechanism); per-rule static-account vs group-type behavior (both surfaced in ZMOF01); tag-based posting constraint (untouched, non-PO fallback).
- **D5 — Vendor portal: INTEGRATE `custom_vendor_portal`** (R-002, client agreed). Same-database portal; BEAST adds PR-related pages inside it; `beast.vendor.profile` links to `portal.vendor` (no KYC duplication); sealing/hash/late-flag enforcement stays in BEAST models; portal auth and vendor identity reused for audit attribution.
- **D6 — UI: standard Odoo Enterprise.** No re-skin. Custom UI limited to the YOU ARE HERE NOW timeline widget (every transaction form), T-code command palette, (i) field help, standard-format validation dialogs.
- **D7 — Surveys:** native `survey` engine for smart questions, vendor qualification, technical/commercial scorecards, vendor proposal templates, wrapped with envelope/sealing/version controls.
- **D8 — Juro: CONSUME the existing integration** (R-004). `wt_create_contracts_juro` + `wt_juro_contract_webhook` provide template sync, contract creation and status via webhook `/juro/webhook`. `beast.contract.index` links `juro.contract`; the **signature gate reads a configurable mapping of `juro.contract.status`**. BEAST adds coverage validation, work items/SLA, amendment index, audit on status transitions. Simulator only for environments without Juro credentials.
- **D9 — Approvals consolidated at PR level** (R-003, client note 3): all procurement approvals (business need, budget clearance, route/strategy deviations, award per DoA) are resolved **during the PR lifecycle**. **By PO creation nothing remains to approve: the PO has NO approval cycle.** PO issuance requires only the readiness checklist, the signed-contract gate where required, and membership of the procurement-issuer group. The existing PO-level approval (`purchase_approvals_flow`: `approval.request` on PO + `button_confirm` requirement) **will be removed**: disabled via feature flag for BEAST-originated POs at rollout, module linkage decommissioned at cutover. `hr.department.approver` rows (department × business case × amount bands × alternates) migrate as **seed data for the PR-level `beast.approval.matrix`**, preserving today's authorities and the alternate/absence mechanics.
- **D10 — Assumption set** (unchanged defaults from the questionnaire, each overturnable): JE carries values not the concatenated string · optional parent-dimension constraints, none seeded · global registry with per-context applicability · Finance owns dimensions with maker-checker · submission-time dimension set preserved · budget keyed GL × configurable dimension subset · Capex fields separate from dimensions · multi-company aware · thresholds in SAR at submission-date rate (reuse `purchase_multi_currency`/`xe_currency_rate_fix` helpers) · budget outside-BEAST at go-live with inside-mode ready · GRN as control records, `stock` optional · Teams channel post-go-live · English go-live, AR-ready · Sun–Thu calendar · new transactions only at cutover · standalone catalogue with optional product link · one route per PR (split via PR split) · regularization via Fast Track with declaration · low vendor score = soft flag.

**Protected invariants (never configurable off):** immutable audit & timeline · role security & record rules · SoD · sealed technical/commercial envelopes · vendor qualification before tender participation · policy/DoA approvals at PR level & documented deviations · signed-contract-before-PO where required · procurement-only PO issuance · Guardian alerting on Fast Track/override · Odoo Accounting ownership of invoicing.

---

## 1. Objective, Scope and Systems of Record

BEAST PROC carries a transaction from PR creation → business approval → budget clearance → sourcing route → vendor qualification → tender/RFQ/RFP → sealed bids → technical/commercial evaluation → committee → **award approval (final authority step)** → Juro contract & signature gate → PO issuance (procurement-only, no further approval) → delivery/GRN/service entry → non-conformance → vendor performance → invoice-status visibility → procurement closure.

| Domain | Authoritative system | BEAST behavior |
|---|---|---|
| Identity | MS365 SSO + 2FA (existing modules) | Consumes; stores role assignments & workflow context |
| Vendor & PO core | Odoo Purchase / Contacts + `custom_vendor_portal` | Extends `res.partner`, `purchase.order`, links `portal.vendor` |
| Accounting / invoices / JE | Odoo Accounting + existing invoice workflow + ZATCA | Read-only status; dimension values ride PO→bill→JE via existing propagation |
| Contracts | Juro via existing integration | Index + coverage + signature gate on `juro.contract.status` |
| Vendor-facing UI | Existing vendor portal (same DB) | Adds PR pages; Phase-6 tender pages; BEAST enforces sealing |
| Procurement control | BEAST PROC add-ons | Authoritative for PR, sourcing, tender, evaluation, award, Fast Track, Guardian, receipt control, closure |

## 2. Add-on Architecture

| Add-on | Scope | Key deps |
|---|---|---|
| `beast_proc_core` | Config versions/rules, workflow engine, role glue, immutable audit + timeline, tasks/SLA, document controls, notification orchestration, T-code registry, error standard | `base`, `mail`, `web` |
| `beast_proc_theme` | Timeline widget, T-code palette, validation dialog | `web` |
| `beast_proc_mof` | Dimension registry + layer-1 rules + cost string over `multilevel_analytic_accounting`; levels 9–10; ZMOF01 | `multilevel_analytic_accounting`, `core` |
| `beast_proc_pr` | PR header/lines, context, catalogue, smart questions, dimension capture (PR-level mandatory), snapshot, change control | `core`, `mof`, `catalogue` |
| `beast_proc_catalogue` | Catalogue master, item types, visibility, GL/dimension mappings, new-item requests | `core`, `account` |
| `beast_proc_budget` | Budget versions/lines, reservations, external-confirmation mode (Day-1), reconciliation | `core`, `mof` |
| `beast_proc_sourcing` | Intake, route engine, framework coverage, shortlist, strategy approval | `core`, `pr` |
| `beast_proc_tender` | Tender builder, envelopes, invitations, clarifications, addenda, sealed submissions; portal pages in `custom_vendor_portal` namespace | `core`, `sourcing`, `survey`, `custom_vendor_portal` |
| `beast_proc_evaluation` | Scorecards (survey), COI, moderation, quorum, voting, closure pack | `core`, `tender`, `survey` |
| `beast_proc_award` | Recommendation, BAFO, split award, **DoA approval — the final approval step**, immutable award | `core`, `evaluation` |
| `beast_proc_contract` | `beast.contract.index` ↔ `juro.contract`, coverage validation, work items, amendments, signature gate | `core`, `award`, `wt_juro_contract_webhook` |
| `beast_proc_po` | Readiness checklist, `purchase.order` extension, merged confirm guard (flagged), issue/ack, amendments via `purchase_order_revision`, closeout | `core`, `contract`, `purchase`, `purchase_order_revision` |
| `beast_proc_delivery` | Delivery, GRN, service entry, milestones, NCR, corrective action | `core`, `po` |
| `beast_proc_vendor` | Vendor profile over `res.partner` + `portal.vendor` link: qualification, restrictions, scorecards | `core`, `purchase`, `custom_vendor_portal` |
| `beast_proc_fasttrack` | Fast Track, override, Guardian, exception & breach registers, post-use review | `core` |
| `beast_proc_reporting` | Semantic layer, ready reports, builder, variants, scheduling, drill-down | `core`, all |
| `beast_proc_approvals` | Enterprise Approvals app fronting `beast.approval.matrix` **for PR-lifecycle stages only**; migration of `hr.department.approver` seed; decommission shims for PO-level approval | `approvals`, `purchase_approvals_flow`, `core` |

Dependency rule: everything through `core`; modules `_inherit` existing customizations additively; feature flags wherever behavior replaces existing behavior (`beast_po.enable_gate`, `beast_po.disable_legacy_approval`, `beast_mof.enable_layer3`).

## 3. Core Framework (`beast_proc_core`)
Unchanged from v2 §4, in brief: configuration engine (`beast.config.version/rule`, `beast.workflow.definition/stage`, `beast.field.definition`, `beast.approval.matrix`, `beast.sod.rule`) with lifecycle Draft → Validate → Simulate → Under Review → Approved → Published → Superseded and maker-checker; **version preservation** — Submit snapshots config/workflow/field/catalogue/dimension-set versions onto the transaction; workflow engine as sole state mutator with protected stages, activity creation, notifications, timeline+audit on every transition; **immutable `beast.audit.event`** (append-only, SHA-256 per-object hash chain, daily verification cron → Guardian alert); timeline projection with YOU ARE HERE NOW on every transaction form; standard tabs mixin (Workflow | Timeline | Document Log | Comments | Attachments | Tasks | Audit | Related); error standard `BEAST PROC Error <Domain-Code> — Reason / Required Action / Owner / Reference` with seeded code registry; `beast.tcode` registry + command palette with group-gated access (full canonical catalogue per Ticket §18.1). BEAST errors remain catchable by `wt_crash_manager` (R-015); report exports register with `wt_export_logger` (R-013).

## 4. Security, Roles, SoD
One `res.groups` per canonical Ticket role (22); `beast.role.assignment` effective-dated and scoped (entity, BU/Event, category, amount band, method, stage) with audited time-bound delegation; record rules by company + context; envelope record rules hiding commercial data from Technical Evaluators until technical lock with logged access attempts; SoD engine (block/warn + reason) seeded per Ticket §5.2. PO visibility keeps compatibility with `purchase_access_rights` department scoping (merged rule, not competing).

## 5. Financial Dimensions (`beast_proc_mof`) — D4 final design
1. **Registry** `beast.fd.dimension`: `sequence, name(label), level_index (1..10), analytic_group_ids / group_type_id (mapping onto existing account.analytic.group.type), enabled, mandatory_default, cost_string_include, cost_string_seq, context_applicability, company_ids, effective_from/to`. Seed: 3 enabled rows mirroring today's live levels. Enabling more = configuration only.
2. **Fields**: reuse levels 1–8 from the existing mixin; add `analytic_account_ids_level_9/10` (+ type fields) via `_inherit` on the mixin, and extend every `range(1, 9)` loop (propagation, wizard, views) to `range(1, 11)`.
3. **Rule layers**: L1 global (`beast.fd.rule`, evaluated first: visible/hidden, mandatory, defaults by context/entity/category) → L2 GL = the **existing `account.analytic.default` engine unchanged**, surfaced read/write in ZMOF01 → L3 AA-group-sequence behind flag `beast_mof.enable_layer3` (default OFF). Stricter-wins; mandatory+hidden = config validation error caught in Simulate.
4. **Enforcement**: blocking validation **at PR submission only** (FD-001/COST-001 family) against the snapshotted resolved rule set. PO/bill lines inherit without BEAST re-enforcement. **Non-PO bills: existing posting logic untouched (fallback).**
5. **Propagation**: PR line → PO line (BEAST write-through at PO creation, a readiness item) → bill/JE line (existing `_prepare_account_move_line`, extended range). **Reconciliation report**: PO-line vs posted JE-line dimensions, divergence flagged for Finance.
6. **Cost string**: composed from enabled `cost_string_include` dimensions in order (codes, configurable separator, full/short form, completeness status); stored on PR/PO for display/search/reporting; JE carries individual values. Requesters see business labels, never "Analytic Account".
7. **ZMOF01**: registry admin, L1 rules, L2 defaults surfacing, L3 (flagged), simulation (sample PR line → applicable dimensions, mandatory flags, resulting cost string), versioned publication with maker-checker. Respects `wt_analytic_lock` locks in selection domains (R-005).

## 6. Master Data Model
As v2 §7 with: PR line carries levels 1–10 + resolved-rule snapshot; `beast.vendor.profile` one2one to `res.partner` **plus link to `portal.vendor`** (qualification status, restriction, classification, scorecard; survives partner merges — test hook per R-008); `beast.contract.index` m2o `juro.contract`; `beast.po.control` readiness checklist (award approved, signature gate, budget confirmation, vendor status, dimension write-through) — **no approval fields** (D9); all other models per v2 (sourcing case, tender event, invitation, sealed submission with envelope/version/hash, evaluation score, committee, award with immutable lines, receipt/service entry, NCR, scorecard, fasttrack, guardian review, report definition/variant, integration event with idempotency/retry/dead-letter).

## 7. Functional Flows (Ticket §9.1–9.17) — deltas from v2
- **9.1 PR capture:** dimension capture per §5; completeness is a submit blocker; smart questions may default dimensions.
- **9.2/9.3:** business-need and budget approvals routed via `beast.approval.matrix` through the Enterprise Approvals app (`beast_proc_approvals`); external budget-confirmation mode Day-1.
- **9.4:** route engine on config rules (seed bands: Framework priority; Direct ≤100k SAR; Direct <14d lead; RFQ ≤500k; RFP ≤2M; Tender >2M); overrides need configured approval + reason.
- **9.5–9.7:** qualification/invitation/clarification/addenda/sealed submission through the **existing portal**; BEAST seals, hashes, versions, flags late.
- **9.8–9.10:** unchanged (blackout, lock, opening SoD, normalization, visible ranking, quorum, moderation-not-overwrite, closure pack).
- **9.11 Award:** **the final approval authority step** — DoA-matrix routed (seeded from `hr.department.approver` incl. business-case dimension and alternates); approval advances the PR and writes the immutable award.
- **9.12 Contract:** coverage validation; gate on mapped `juro.contract.status`; parallelizable reviews via Fast Track but the gate itself is protected.
- **9.13 PO:** readiness + gate + **issuance by procurement group — no approval cycle** (D9). Merged `button_confirm` guard replaces the legacy approval-request requirement for BEAST-originated POs (`beast_po.disable_legacy_approval`). Vendor acknowledgement via portal. Amendments via `purchase_order_revision` + BEAST change-control audit; amendments that change value/vendor/scope beyond configured tolerance route back to **PR-level re-approval** (matrix), never to a PO approval.
- **9.14–9.17:** unchanged (GRN vs service entry with receiver≠certifier SoD, milestones, NCR lifecycle, scorecards, invoice-status panel read-only incl. existing invoice-approval states, configurable closure blockers, closure pack, Closed locks the chain).

## 8. Fast Track & Guardian
Unchanged from v2: statuses Draft…Closed; skip/parallel/redirect on non-protected stages only; ≤3 Guardians alerted on every activation with acknowledgement SLA and escalation; Overrider ≠ processor; reason/evidence/residual controls/expiry (cron) /post-use review; ZEXC01/ZBRE01 registers.

## 9. Approvals Architecture (D9, final)
- `beast.approval.matrix` (entity, context incl. business case, category, value band SAR, risk, **PR-lifecycle stage**, approver role, mode single/sequential/parallel/quorum) is the single rule authority. Seed migration: `hr.department.approver` → matrix rows (department→context mapping table, band copy, alternate/absence mechanics preserved as stage features).
- `beast_proc_approvals` generates/maintains `approval.category` records per PR stage; approve/refuse calls back into the workflow engine (re-validating SoD + authority); audit written; non-BEAST approval requests cannot move BEAST states.
- **Decommission plan for PO-level approval:** Phase 9 ships `beast_po.disable_legacy_approval` (default OFF); rollout flips it ON for BEAST-originated POs (legacy flow keeps governing any residual non-BEAST POs during transition); at cutover the `purchase_approvals_flow` PO linkage is retired per runbook. Reviewer-layer modules (`wt_approval_and_closed_po`, `psae_approval_reviewer`) remain valid for the PR-stage approvals they now front.

## 10. Configuration Center, Notifications, Reporting
Unchanged from v2: ZCFG01 + satellites with versioning/simulation/maker-checker (existing transactions keep their submitted version); notification rules (in-app + email Day-1, Teams later) with SLA engine on the Sun–Thu calendar, no double-reminders on vendor documents (R-014 routes those through the existing reminder engine); reporting = governed semantic layer with field security, ready-report catalogue (selection screens, variants, execute, grouped drillable output, async heavy runs), report builder with maker-checker, ZHOME KPIs from real fields with drill-through, **dimension reconciliation report** published, ZAUD01 audit explorer.

## 11. Integrations
All through `beast.integration.event` (idempotency, payload hash, retry/backoff, dead-letter, reconciliation, admin queue). Juro = existing webhook + API modules (extend additively; status-mapping table for the gate). Portal = same-DB controller extension (contract documented in `PORTAL_CONTRACT.md` from `custom_vendor_portal` signatures). SSO = existing MS365 stack, no BEAST work. Email via existing SMTP/OAuth stack. SharePoint/Documents untouched; `beast.document` metadata optionally carries SharePoint refs (R-009). Simulators only where credentials absent, always visibly labeled SIMULATED and audit-logged.

## 12. Reconciliation Register
Maintained as the companion document (v1.1). Binding resolutions: R-001 adopt+extend with PR-level enforcement and non-PO fallback; R-002 integrate portal; R-003 PR-level approvals + PO-approval decommission; R-004 consume Juro; R-005…R-015 as registered. Any new collision found during build: log, stub behind a flag, never silently resolve.

## 13. Testing & Definition of Done
Coverage per Ticket §17 (unit, functional, security/SoD, integration, performance, audit, configuration, UAT, regression) plus, specific to final decisions: dimension E2E (PR line → PO line → bill → JE equality; non-PO bill fallback behaves exactly as today; PR-submit blocks on missing mandatory dimension; PO/bill do NOT block), approval E2E (all approvals complete before PO; PO confirm succeeds with legacy flag ON→OFF matrix; legacy path intact for non-BEAST POs), gate tests (Juro status mapping), portal contract tests, hash-chain verification, regression suite over touched existing modules (`multilevel_analytic_accounting`, `purchase_approvals_flow`, `custom_vendor_portal`, Juro pair, `purchase_order_revision`). Mandatory E2E scenarios: one per route (framework, direct-low, direct-lead, RFQ, RFP, tender with BAFO + split award) + Fast Track with Guardian + NCR + closure with invoice-status blocker. DoD per flow: Ticket acceptance criteria pass, audit chain verifies, SoD green, timeline renders, T-code gate enforced, tests green, UAT evidence appended to the progress record.

## 14. Build Phasing (12 steps, Ticket §16.2)
Phase 0 **complete** (register v1.1). 1 Foundation → 2 Configuration, security & **MoF** (registry, L1, levels 9–10, propagation range, ZMOF01, approvals-app bridge, matrix seed migration from `hr.department.approver`) → 3 PR & catalogue → 4 Business approval & budget → 5 Sourcing & vendors (profile↔`portal.vendor`) → 6 Tender & bid (portal pages, sealing) → 7 Evaluation & committee → 8 Award & contract (final-authority award approval; Juro gate) → 9 PO & execution (**merged guard, legacy-approval decommission flag, no PO approval**) → 10 Receipt, performance & Fast Track → 11 Reporting → 12 Hardening, cutover runbook (incl. legacy PO-approval retirement), UAT. Progress tracked in the append-only Development Progress Record with YOU ARE HERE NOW.
