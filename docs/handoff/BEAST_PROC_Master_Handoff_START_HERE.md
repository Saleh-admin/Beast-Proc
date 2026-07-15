# BEAST PROC — Master Hand-Off Package (START HERE)
**Version:** 1.0 · **Date:** 15 July 2026 · **Status:** Ready for development
**Project:** BEAST PROC — Procurement, Sourcing, Tendering & Closeout control platform on Odoo 14 Enterprise for MDLBEAST

This single file tells anyone — developer, PM, auditor, or a Claude build session — what the project is, what's in the package, what has been decided, and exactly how to start building. Depth lives in the referenced artifacts; this file is the map.

---

## 1. What is being built (one paragraph)

BEAST PROC guides every MDLBEAST purchase through one governed journey — request → business approval → budget clearance → sourcing route → vendor qualification → RFQ/RFP/Tender with sealed bids → evaluation & committee → award approval (the final authority step) → Juro contract & signature gate → PO issued by Procurement only, with **no PO approval cycle** → delivery/GRN/service entry → non-conformance → vendor performance → invoice-status visibility → closure with a complete evidence pack. It is built as custom Odoo 14 Enterprise add-ons that **extend** MDLBEAST's existing 71-module customization landscape (never fork it), with an immutable hash-chained audit trail and a YOU ARE HERE NOW timeline on every record.

## 2. Package manifest — what each file is and its authority

| # | File | Role | Authority |
|---|---|---|---|
| 1 | `BEAST_PROC_Odoo14_Technical_Specification_v3_FINAL.md` | The build baseline: decisions D1–D10, architecture, models, flows, security, dimensions, testing, phasing | **Primary — build to this** |
| 2 | `BEAST_PROC_Claude_Build_Prompt_v3_FINAL.md` | The execution contract for a Claude build session: 10 prime directives, repo layout, 12 phases, per-phase protocol | **Primary — run with this** |
| 3 | `BEAST_PROC_Phase0_Reconciliation_Register.md` (v1.1) | Binding integration contract with the existing codebase: R-001…R-015 resolutions | **Binding** |
| 4 | `BEAST_PROC_Master_End_to_End_Odoo_Development_Ticket_V2608_Revised-_Final.docx` | Deep functional detail: 17 flows with validations/acceptance criteria, 34 screen scripts, Screen Atlas, catalogues | Reference of record where the spec summarizes |
| 5 | `odoo-infra-staging-v2.zip` | The existing custom addons (71 modules) — the code being extended | **Required input** — keep current |
| 6 | `BEAST_PROC_Business_Explanation_v3_FINAL.md` | Non-technical narrative + one full example per sourcing route | Optional — UAT scripts & stakeholder comms |
| 7 | `BEAST_PROC_Clarification_Questionnaire.md` | Historical record of open questions; unanswered items became the D10 defaults | Archive |

**Precedence when documents conflict:** Law/Policy → client decisions (D1–D10 + notes of 15 Jul) → Master Ticket → Reconciliation Register → Odoo native conventions → prototype references.

## 3. Confirmed decisions (D1–D10, condensed)

1. **D1** Odoo 14 **Enterprise**; native Approvals app in use; SSO = Microsoft 365 (already live).
2. **D2** Native-first: chatter, activities, `survey`, `res.partner`, `purchase.order`, analytic accounts/groups, `ir.attachment`, mail templates are the substrate; bespoke `beast.*` only where nothing exists (config versioning, workflow engine, SoD, immutable audit, sealed envelopes, Fast Track/Guardian, semantic reporting).
3. **D3** Invoicing untouched: Odoo Accounting (+ existing invoice-approval workflow + ZATCA) is sole authority; BEAST reads status only.
4. **D4** Financial dimensions = **adopt + extend `multilevel_analytic_accounting`**: existing levels 1–8 are BEAST dimensions 1–8; add levels 9–10; `beast.fd.dimension` registry governs enable/disable (**3 enabled at seed**), labels, cost-string; rule layers = L1 global (new) → L2 existing `account.analytic.default` unchanged → L3 AA-group-sequence behind flag, default OFF. **Mandatory enforcement at PR submission only**; PO/bill lines inherit; **bills without a PO keep today's behavior — no new Finance-side constraint.** Existing PO-line→JE-line propagation reused. Cost string is display/reporting; the JE carries individual values.
5. **D5** Vendor portal = **integrate `custom_vendor_portal`** (same DB): add BEAST pages inside it, link `beast.vendor.profile` ↔ `portal.vendor`, reuse its auth for audit attribution; sealed-bid enforcement stays in BEAST models.
6. **D6** UI = standard Odoo Enterprise. Only custom UI: YOU ARE HERE NOW timeline widget, T-code command palette, (i) field help, standard-format error dialogs.
7. **D7** Surveys engine for smart questions, vendor qualification, technical/commercial scorecards, proposal templates (with envelope/sealing/version wrappers).
8. **D8** Juro = **consume the existing integration** (`wt_create_contracts_juro` + `wt_juro_contract_webhook`); signature gate reads a configurable mapping of `juro.contract.status`; BEAST adds coverage validation, work items, amendments, audit.
9. **D9** **All approvals at PR level** (business need, budget, route deviations, award-per-DoA). **The PO has no approval cycle** — confirm requires only readiness + signed-contract gate + procurement-issuer group. Legacy PO approval (`purchase_approvals_flow`) is decommissioned via flag `beast_po.disable_legacy_approval`, retired at cutover; `hr.department.approver` rows migrate as seed for the PR-level approval matrix (business cases normal/soundstorm/artist_fees, bands, alternates preserved).
10. **D10** Standing defaults: budget confirmed **outside** BEAST at go-live (inside-mode built and ready) · GRN as control records (`stock` optional) · thresholds evaluated in SAR at submission-date rate · multi-company aware · Teams notifications post-go-live · English go-live, Arabic-ready · Sun–Thu calendar · new transactions only at cutover · one sourcing route per PR · regularization via Fast Track with declaration · low vendor score = soft flag.

## 4. Protected invariants (hard-coded, never configurable off)
Immutable append-only audit with SHA-256 hash chain · role security & record rules · SoD (no self-approval, preparer never opens own bid, receiver ≠ certifier, maker ≠ checker on config) · sealed technical/commercial envelopes (prices hidden from technical evaluators until lock; attempts logged) · only qualified vendors invitable · DoA approvals & documented deviations at PR level · signed-contract-before-PO where policy requires · procurement-only PO issuance · Guardian alerting (≤3 named users) on every Fast Track/override, with post-use review · Odoo Accounting owns invoicing · version preservation: every transaction keeps the config/rules in force at its submission.

## 5. Binding integration points in the existing codebase
Extend additively (`_inherit`), never fork; regression-test every one you touch:

| Existing module | BEAST relationship |
|---|---|
| `multilevel_analytic_accounting` | Dimension substrate (mixin `analytic.account.mixin`, fields `analytic_account_ids_level_1..8`, engine `account.analytic.default`, group types, PO→JE propagation) |
| `custom_vendor_portal` (+ `wt_vendor_invoice_portal`, `wt_vendor_soa_request`, `wt_vendor_data_protection_form`) | The vendor portal; `portal.vendor` = vendor identity/KYC |
| `purchase_approvals_flow` | `hr.department.approver` = DoA seed source; PO-approval linkage being decommissioned (D9) |
| `wt_create_contracts_juro`, `wt_juro_contract_webhook` | Juro API + `juro.contract` + webhook `/juro/webhook` — the signature-gate source |
| `purchase_order_revision` | PO amendment mechanism (BEAST adds change-control audit; beyond-tolerance → PR re-approval) |
| `purchase_access_rights` | Department-scoped PO visibility (merge, don't compete) |
| `wt_analytic_lock` · `mdl_vendor_merge_control` · `wt_export_logger` · `dashboard_reminder_activity` · `wt_crash_manager` · `odoo_sharepoint`/`documents_auto_allocate` · `purchase_multi_currency`/`xe_currency_rate_fix` · `wt_invoice_approval_workflow`/`l10n_sa_edi_v14` | Respect per register R-005…R-015 (locks in domains, merge survival, export logging hook, no double reminders, catchable errors, doc metadata, rate helpers, read-only invoice states) |

## 6. Target architecture (17 add-ons)
`beast_proc_core` (config/workflow/audit/timeline/tasks/notifications/T-codes/errors) · `beast_proc_theme` (timeline widget + command palette) · `beast_proc_mof` (dimensions, depends on `multilevel_analytic_accounting`) · `beast_proc_pr` · `beast_proc_catalogue` · `beast_proc_budget` · `beast_proc_sourcing` · `beast_proc_tender` (portal pages in `custom_vendor_portal` namespace) · `beast_proc_evaluation` · `beast_proc_award` · `beast_proc_contract` (↔ `juro.contract`) · `beast_proc_po` · `beast_proc_delivery` · `beast_proc_vendor` (↔ `portal.vendor`) · `beast_proc_fasttrack` · `beast_proc_reporting` · `beast_proc_approvals` (Approvals-app bridge + DoA seed migration).

**Feature flags:** `beast_po.disable_legacy_approval` (retire PO approval, default OFF) · `beast_po.enable_gate` (staged gate rollout) · `beast_mof.enable_layer3` (AA-group-sequence rules, default OFF).

## 7. Key seed values (configuration data, never code)
- **Sourcing routes (SAR):** Framework call-off if active coverage → Direct ≤100,000 → Direct if lead time <14 days with approved vendor → RFQ 100,001–500,000 → RFP 500,001–2,000,000 → Open Tender >2,000,000. Route override = reason + configured approval.
- **PR statuses:** Draft, Submitted, Business Review, Budget Check, Approved, Sourcing, Tendering, Evaluation, Awarded, Contracted, PO Issued, Delivered, Closed, Returned, Rejected, Cancelled.
- **Dimensions at seed:** 3 enabled (mirroring today's live levels 1–3); registry supports 10.
- **DoA seed:** migrate `hr.department.approver` (department × business case × min/max band × sequence × alternate windows).
- **Error codes seeded:** BUD-001, COST-001, AA-001, FD-001, DEPT-001, CTR-001, ATT-001, APR-001, TND-001, QUO-001, THR-001 — format: `BEAST PROC Error <Code> — Reason / Required Action / Owner / Reference`.
- **T-codes (canonical, per Ticket §18.1):** ZHOME, ZMYW01, ZPR01/04/05, ZCAT01–03, ZBUD01, ZFUND01, ZSRC01, ZVND01, ZTND01–03, ZBID01, ZEVAL01, ZAWD01, ZCTR01, ZPO01, ZDEL01, ZGRN01, ZSCC01, ZSCO01, ZFAST01, ZGDN01, ZEXC01, ZBRE01, ZAUD01, ZREP01, ZRPTB01, ZCFG01, ZUSR01, ZROL01, ZWF01, ZAPR01, ZSOD01, ZSLA01, ZPOL01, ZMOF01.
- **Roles:** 22 groups per Ticket §5 (Requester → Auditor), assignments effective-dated and scoped.

## 8. How to run the build

**Session setup (each phase):** open a fresh Claude session with code execution + the repo; attach files 1, 2, 3 (and 4 for flow detail); mount/extract file 5 as `existing_addons/`; first line of your message: `PHASE = <n>`.

**Phase sequence (Phase 0 already complete = the register):**
1 Foundation (skeletons, core services, error/T-code registries) → 2 Configuration, security, **MoF**, approvals bridge + DoA seed migration → 3 PR & catalogue → 4 Business approval & budget → 5 Sourcing & vendors → 6 Tender & bid (portal pages) → 7 Evaluation & committee → 8 Award & contract (Juro gate) → 9 PO & execution (merged guard, legacy decommission flag) → 10 Receipt, performance, Fast Track & Guardian → 11 Reporting → 12 Hardening, cutover runbook (incl. legacy PO-approval retirement), UAT.

**Per-phase exit bar:** Ticket acceptance criteria for the flows touched pass · SoD/security tests green · dimension tests green where relevant · regression on touched existing modules green · `PROGRESS.md` appended (append-only, YOU ARE HERE NOW marker) · `DECISIONS.md`/`RECONCILIATION.md` updated · demo path documented (T-codes + clicks). Never mark Completed with failing tests — Blocked with reason.

**Repo docs maintained by the build:** `DECISIONS.md`, `RECONCILIATION.md` (starts as register v1.1), `PROGRESS.md`, `TESTPLAN.md`, `PORTAL_CONTRACT.md` (derived from `custom_vendor_portal` controllers before any portal code), `CUTOVER_RUNBOOK.md`.

## 9. Mandatory end-to-end scenarios (UAT gate)
One complete journey per route — framework call-off · direct low-value · direct lead-time (with deviation approval) · RFQ (sealed quotes, justified non-lowest award) · RFP (envelopes, COI, moderation, committee) · Open Tender (late-bid exclusion, BAFO, split award, executive DoA) — plus Fast Track with Guardian alert and post-use review · NCR correction cycle · closure blocked then released by invoice status · dimension E2E (PR→PO→bill→JE equality; non-PO bill fallback unchanged; PR blocks on missing mandatory dimension, PO/bill do not) · approval E2E (all approvals pre-PO; legacy flag matrix; procurement-only issuance). Narrative versions of the route journeys are in the Business Explanation for UAT scripting.

## 10. Open items on MDLBEAST's side (not blocking Phase 1–3)
1. Nominate the **Guardian** users (up to 3 per rule) and confirm the DoA matrix values beyond the migrated seed.
2. Confirm Day-1 **sourcing thresholds** (100k/500k/2M SAR, 14-day rule) or supply revised bands — configuration either way.
3. Supply/confirm the **catalogue** master data and Finance's authoritative dimension labels for the registry.
4. Rank the **top-5 Day-1 reports** to sequence Phase 11.
5. Decide timing for extending dimension enforcement beyond PR level (parked by design — "until we want to do that").
6. Keep the codebase snapshot **current**: if `odoo-infra-staging-v2` changes during the build, hand the session the updated zip and have it re-verify the register entries it touches.

## 11. Version history
- v1.0 spec/prompt (14 Jul) → v2.0 after client adjustments (dimensions configurable, existing portal, surveys, Enterprise, no re-skin) → **v3.0 FINAL** after Phase 0 codebase scan + client notes (adopt+extend dimensions with PR-level enforcement and non-PO fallback; portal integration agreed; approvals consolidated at PR level with PO-approval decommission). Reconciliation Register v1.1 is the binding companion.
