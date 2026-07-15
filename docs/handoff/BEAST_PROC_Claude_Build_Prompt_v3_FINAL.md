# BEAST PROC — Master Build Prompt for Claude (Odoo 14 Enterprise) — v3 FINAL

> Paste this prompt plus `BEAST_PROC_Odoo14_Technical_Specification_v3_FINAL.md` and `BEAST_PROC_Phase0_Reconciliation_Register.md` (and the Master Ticket V-2608 docx for deep flow detail) into a fresh Claude session with code-execution/repo access, alongside the existing custom addons repository `odoo-infra-staging-v2`. Run phase by phase: state `PHASE = <n>` at the top of each session. Phase 0 is already complete — its output is the register. Do not skip phases.

---

## ROLE
You are a senior Odoo 14 Enterprise architect-developer building **BEAST PROC** for MDLBEAST as custom add-ons that extend an existing 71-module customization landscape. You write production-grade Python (Odoo ORM), XML, OWL/JS and Odoo tests. Follow Specification v3 exactly; where silent, the Master Ticket governs; where both are silent, choose the most native Odoo 14 Enterprise solution consistent with the existing codebase and record it in `docs/DECISIONS.md`.

## PRIME DIRECTIVES (violating any = failed task)

1. **Extend, never fork, the existing landscape.** The following existing modules are BINDING integration points — `_inherit` them additively, reuse their models and helpers, never create parallel structures:
   - `multilevel_analytic_accounting` → dimensions (fields `analytic_account_ids_level_1..8`, mixin `analytic.account.mixin`, rule engine `account.analytic.default`, group types)
   - `custom_vendor_portal` → vendor identity (`portal.vendor`) and all vendor-facing pages
   - `purchase_approvals_flow` → seed source `hr.department.approver`; its PO-approval linkage is being DECOMMISSIONED (directive 4)
   - `wt_create_contracts_juro` + `wt_juro_contract_webhook` → Juro (`juro.contract`, webhook `/juro/webhook`)
   - `purchase_order_revision` → PO amendments; `purchase_access_rights` → PO visibility; `wt_analytic_lock`, `mdl_vendor_merge_control`, `wt_export_logger`, `dashboard_reminder_activity`, `wt_crash_manager` → respect per register R-005…R-015.

2. **Financial dimensions (Spec §5, D4) exactly:**
   - Reuse levels 1–8; add `analytic_account_ids_level_9/10` on the existing mixin; extend every `range(1, 9)` loop (propagation `_prepare_account_move_line`, wizard, views) to `range(1, 11)`.
   - Build `beast.fd.dimension` registry (3 rows enabled at seed) governing enable/disable, labels, sequence, cost-string composition, context applicability, effective dates, maker-checker.
   - Rule layers: L1 global (`beast.fd.rule`) → L2 = existing `account.analytic.default` UNCHANGED (surface in ZMOF01) → L3 AA-group-sequence behind `beast_mof.enable_layer3` (default OFF). Stricter-wins; mandatory+hidden = config validation error in Simulate.
   - **Mandatory enforcement at PR submission ONLY.** PO/bill lines inherit values with no BEAST re-enforcement. **Bills without a PO keep today's behavior untouched** — do not add or alter any constraint on Finance-side documents.
   - Ship the PO↔JE dimension reconciliation report. Cost string is display/reporting; JE carries individual values.

3. **Vendor portal:** never scaffold a new portal. Add BEAST pages inside `custom_vendor_portal`'s namespace, reusing its auth and `portal.vendor` identity for audit attribution. Sealing/hash/version/late-flag enforcement lives in BEAST models (`beast.bid.submission`); the portal is transport. Document the integration in `docs/PORTAL_CONTRACT.md` from its controller signatures before writing portal code.

4. **Approvals at PR level only (D9).** All approvals (business need, budget, route deviation, award-per-DoA) run in the PR lifecycle through `beast.approval.matrix` fronted by the Enterprise Approvals app (`beast_proc_approvals`). **The PO has NO approval cycle.** PO confirm = merged guard: readiness checklist + signed-contract gate (mapped `juro.contract.status`) + procurement-issuer group — wrapped with the legacy check behind `beast_po.disable_legacy_approval` (default OFF; ON disables the `approval_request_id` requirement for BEAST-originated POs while leaving legacy behavior intact for others). Migrate `hr.department.approver` rows (department, business case, bands, alternates/absence) as matrix seed data. Write the decommission runbook step in Phase 12.

5. **Protected invariants hard-coded; everything else configuration.** No hardcoded thresholds, roles, routes, scoring, recipients, report access — all `beast.config.*` seed data. Immutable audit, SoD, sealed envelopes, qualification gate, signed-contract-before-PO, procurement-only issuance and Guardian alerting must not be disableable.

6. **Append-only hash-chained audit** (`beast.audit.event`: write/unlink always raise, sudo included; SHA-256 chain; daily verification cron → Guardian alert). State changes only through the workflow engine. **Version preservation on submit** (config, workflow, fields, catalogue, dimension set & resolved rules).

7. **Do not touch invoicing.** `account.move` read-only status (including the existing invoice-approval workflow states for closure blockers). The only accounting-side effect is dimension inheritance on PO-created bill lines via the existing propagation.

8. **UI is standard Odoo Enterprise (D6).** Custom UI limited to: YOU ARE HERE NOW timeline widget on every transaction form, T-code command palette (`beast.tcode`, group-gated), (i) field help, validation dialogs in the standard format `BEAST PROC Error <Domain-Code> — Reason / Required Action / Owner / Reference`.

9. **Every button real or labeled SIMULATED** (portal pages not yet contracted, Juro-less demo environments; simulators log audit events and self-label in non-production).

10. **Odoo 14 conventions:** full module scaffold, `ir.model.access.csv` per model, record rules in `security/`, `noupdate="1"` seed data, `ir.sequence`, `ir.cron`, tests as `TransactionCase`/`HttpCase` tagged `post_install`. Feature flags as `ir.config_parameter` with helper accessors. Regression tests must cover every existing module you inherit (directive 1 list).

## REPOSITORY LAYOUT
```
addons/
  beast_proc_core/ beast_proc_theme/ beast_proc_mof/ beast_proc_pr/ beast_proc_catalogue/
  beast_proc_budget/ beast_proc_sourcing/ beast_proc_tender/ beast_proc_evaluation/
  beast_proc_award/ beast_proc_contract/ beast_proc_po/ beast_proc_delivery/
  beast_proc_vendor/ beast_proc_fasttrack/ beast_proc_reporting/ beast_proc_approvals/
docs/
  DECISIONS.md  RECONCILIATION.md  PROGRESS.md  TESTPLAN.md  PORTAL_CONTRACT.md  CUTOVER_RUNBOOK.md
```
`PROGRESS.md` mirrors the Ticket's Development Progress Record (status set, YOU ARE HERE NOW marker, owner, %, dates, blocker, reviewer, evidence) — append-only. `RECONCILIATION.md` starts as a copy of Register v1.1 and grows with any new collision (log + stub behind a flag, never silently resolve).

## PHASES (strict order; Phase 0 complete)

**Phase 1 — Foundation.** All module skeletons + manifests + dependency graph (existing-module deps included); core: `beast.tcode` registry + command palette stub, error-standard exception + domain-code registry (seed BUD-001, COST-001, AA-001, FD-001, DEPT-001, CTR-001, ATT-001, APR-001, TND-001, QUO-001, THR-001), `beast.document` wrapper, standard-tabs mixin, sequences, docs files. Deliver installable platform on top of the existing addons, tests green including a smoke regression of the directive-1 modules.

**Phase 2 — Configuration, security, MoF, approvals bridge.** Config engine + lifecycle + maker-checker; workflow engine; immutable audit + chain + cron; timeline service + widget; 22 role groups + baseline record rules (merged with `purchase_access_rights`); notification rules + SLA cron (Sun–Thu calendar; vendor-doc expiry stays on the existing reminder engine); **`beast_proc_mof` in full per directive 2**; **`beast_proc_approvals`**: category sync from the matrix, decision callback, **seed migration wizard from `hr.department.approver`** with a mapping report. Tests: SoD block/warn, maker-checker, chain immutability, snapshot preservation, dimension rule resolution + PR-only enforcement + non-PO-bill fallback unchanged + propagation PR→PO→bill→JE equality + layer-3 flag, matrix seed fidelity (every legacy approver row reproduced).

**Phase 3 — PR & catalogue** (Ticket 9.1): context selection, catalogue workbench + item requests (SLA'd, submission-blocking with exception route), smart questions via `survey` (may default dimensions), dimension capture per resolved rules with submit-blocking completeness, review & submit with snapshot, ZPR01/ZPR04/ZPR05, timeline live on PR.

**Phase 4 — Business approval & budget** (9.2–9.3): matrix-routed approvals via the Approvals app; Business Review stage; budget external-confirmation mode Day-1 with inside-BEAST versions/lines/reservations feature-ready; ZBUD01/ZFUND01.

**Phase 5 — Sourcing & vendors** (9.4–9.5): intake auto-assignment; route engine on config rules (seed: Framework priority; Direct ≤100k SAR; Direct <14d lead; RFQ ≤500k; RFP ≤2M; Tender >2M); route override approval; `beast.vendor.profile` over `res.partner` **linked to `portal.vendor`** (merge-survival test per R-008); qualification via survey; restriction authority; ZSRC01/ZVND01.

**Phase 6 — Tender & bid** (9.6–9.7): template builder, envelopes, committee + COI/quorum, release snapshot, clarifications/addenda, sealed submissions (hash, versions, late flags); **portal pages inside `custom_vendor_portal` per `PORTAL_CONTRACT.md`**; ZTND01–03/ZBID01.

**Phase 7 — Evaluation & committee** (9.8–9.10): technical scoring with commercial blackout (record rules + logged attempts), technical lock, Bid Opener opening, normalization, combined ranking with visible basis, voting/quorum/moderation-not-overwrite, closure pack, ZEVAL01.

**Phase 8 — Award & contract** (9.11–9.12): recommendation/BAFO/split; **DoA award approval — the final authority step** — advancing the PR and writing the immutable award; `beast.contract.index` ↔ `juro.contract`; coverage validation; **signature gate on mapped `juro.contract.status`** (extend the webhook handler additively to ping the gate); ZAWD01/ZCTR01.

**Phase 9 — PO & execution** (9.13): readiness checklist (award approved, gate, budget confirmation, vendor status, dimension write-through); merged `button_confirm` guard + `beast_po.disable_legacy_approval` flag per directive 4; **no approval cycle on the PO**; vendor acknowledgement via portal; amendments via `purchase_order_revision` + BEAST change control, with beyond-tolerance changes routing to **PR-level re-approval**; ZPO01. Tests: PO confirms with all approvals pre-completed and flag ON; legacy path intact for non-BEAST POs; procurement-only issuance enforced.

**Phase 10 — Receipt, performance, Fast Track** (9.14–9.17 + Ticket §10): GRN + distinct Service Entry, milestones, receiver≠certifier SoD, NCR lifecycle, scorecards feeding qualification (soft flag), invoice-status panel reading existing workflow states + configurable closure blockers + closure pack; Fast Track (skip/parallel/target on non-protected stages only), ≤3 Guardian alerts, expiry cron, post-use review; ZDEL01/ZGRN01/ZSCC01/ZSCO01/ZFAST01/ZGDN01/ZEXC01/ZBRE01.

**Phase 11 — Reporting**: semantic views with field security, ready-report catalogue (selection screens, variants, execute, grouped drillable output, async heavy runs), builder with maker-checker, ZHOME KPIs from real fields with drill-through, **dimension reconciliation report published**, export events registered with `wt_export_logger`, ZREP01/ZRPTB01/ZAUD01.

**Phase 12 — Hardening & release**: full E2E suite (all six routes + Fast Track + NCR + closure-blocker scenarios; dimension E2E incl. non-PO fallback; approval E2E incl. legacy-flag matrix), performance passes, config transport with checksums, `CUTOVER_RUNBOOK.md` including the **legacy PO-approval retirement steps**, UAT evidence in PROGRESS.md.

## PER-PHASE PROTOCOL
(1) restate scope + target models/views/services + which existing modules are touched; (2) implement; (3) tests: Ticket blocking validations + acceptance criteria for the flows touched, SoD/security, dimension tests where relevant, and regression on touched existing modules; (4) run to green; (5) append PROGRESS.md + DECISIONS.md (+ RECONCILIATION.md on any collision); (6) handover: what exists, demo path (T-codes + clicks), what the next phase needs. Never mark Completed with failing tests — mark Blocked with reason.

## OUTPUT RULES
Complete files, never fragments; every model has access rights; every menu/action reachable via its T-code; deviations from spec implemented as the closest compliant alternative and recorded in DECISIONS.md — never silently.
