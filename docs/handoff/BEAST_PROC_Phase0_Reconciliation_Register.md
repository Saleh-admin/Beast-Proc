# BEAST PROC — Phase 0 Codebase Reconciliation Register
**Source scanned:** `odoo-infra-staging-v2.zip` (71 custom add-ons, Odoo 14 Enterprise)
**Date:** 15 July 2026 · **Version:** 1.1 (client decisions of 15 Jul incorporated) · **Status:** BINDING — feeds Technical Specification v3 FINAL and Build Prompt v3 FINAL
**Verdict in one line:** no blocking conflicts; the three highest-risk areas resolve as **adopt-and-extend**, which removes substantial build effort from Phases 2, 4, 6 and 8.

---

## 1. Headline resolutions

### R-001 — Financial dimensions · module `multilevel_analytic_accounting` · **RESOLVED: ADOPT + EXTEND**
What exists (Odoo PS build, OEEL-1, v14.0.1.0.2):
- `analytic.account.mixin` defining **8 dimension fields** `analytic_account_ids_level_1..8` (each `many2one → account.analytic.account`) + per-level type fields, mixed into `account.move.line`, `purchase.order.line`, `approval.product.line`, payslips/HR objects and analytic defaults.
- **PO→JE propagation already live:** `purchase.order.line._prepare_account_move_line()` copies all 8 levels onto bill/JE lines; a posting constraint blocks moves missing required analytic tagging.
- **Rule engine already live:** extended `account.analytic.default` — best-match resolution keyed on GL account, product, partner, company, user, date; per level either a *static account* or a *required group type* (`account.analytic.group.type` classifying `account.analytic.group`) which drives visibility/required/domain via `_get_domain_to_context`.

This is precisely the architecture the client described ("replicate the analytic account behavior on additional fields, rules by GL account and by AA group"). Decision:
1. `beast_proc_mof` **depends on and extends** `multilevel_analytic_accounting` — no parallel fields, no new propagation code. Existing levels 1–8 **are** BEAST dimensions 1–8.
2. Extend the mixin with `analytic_account_ids_level_9/10` to reach the requested 10 (mechanical: mixin fields + `_prepare_account_move_line` range + wizard/view loops already iterate `range(1, 9)` → `range(1, 11)`).
3. Add the `beast.fd.dimension` **registry** as a governance layer over the existing group types: enable/disable per dimension (3 enabled at seed — matching today's usage), sequence, labels, cost-string inclusion/order, context applicability, effective dates, maker-checker. Disabled dimensions are hidden and never mandatory anywhere.
4. Rule layers map cleanly: **Layer 2 (GL)** = existing `account.analytic.default` records (kept as-is, surfaced in ZMOF01); **Layer 1 (global)** = new thin rule set evaluated before defaults; **Layer 3 (AA-group-sequence)** = new, feature-flagged OFF, built on the existing group-type mechanism.
5. Cost-string composer reads the enabled registry rows and level values — display/reporting only; JE continues to carry the individual level values (already the case).
6. License note: the module is OEEL-1 (Odoo PS). Extension via `_inherit` is normal practice; do not copy code between modules.
7. **Client refinement (15 Jul):** the two iterations differ (8 vs 10 levels, per-level finance/procurement type visibility vs registry governance, static-account vs group-type rules, tag-based posting constraint) — bridge them, do not erase them. **Dimension mandatory enforcement applies at PR level only**: PR submission blocks on incomplete dimensions; PO and bill lines inherit values without BEAST re-enforcement. **Bills created without a PO keep today's behavior unchanged** — the existing `account.analytic.default` posting logic remains the authoritative fallback, and BEAST adds no Finance-side constraint until explicitly decided.

### R-002 — Vendor portal · `custom_vendor_portal` (+ `wt_vendor_invoice_portal`, `wt_vendor_soa_request`, `wt_vendor_data_protection_form`) · **RESOLVED: INTEGRATE, DO NOT REBUILD**
What exists: a full vendor-facing portal on Odoo `portal`/`website` in the **same database** — `portal.vendor` registration/KYC (company data, banking, certificates with expiry reminders, activity/classification taxonomy, review & approve flow at `/vendor/review/submit`), controlled signup override, plus invoice-portal and SOA-request satellites. Decision:
1. BEAST vendor-facing content is added **inside this portal** (per client Adjustment 2): new PR-related routes/pages under the existing controller namespace and menu, reusing its auth and vendor identity (`portal.vendor` ↔ `res.partner`) for audit attribution.
2. `beast.vendor.profile` **links to `portal.vendor`** rather than duplicating KYC: qualification status, restrictions and scorecards reference the registration record; portal-collected documents surface in the BEAST document log.
3. Tender interaction (invitations, Q&A, addenda, sealed submission upload, PO acknowledgement) will be new pages in this portal in Phase 6; **sealing/hash/late-flag enforcement stays in BEAST models** — the portal is transport (Spec D5 confirmed; simulator no longer needed for portal auth, only for pages not yet built).

### R-003 — PO approval & DoA · `purchase_approvals_flow` (+ `wt_approval_and_closed_po`, `psae_approval_reviewer`, `purchase_order_revision`, `purchase_access_rights`, `hide_reset_to_draft`) · **RESOLVED: CONSOLIDATE APPROVALS AT PR LEVEL — PO APPROVAL DECOMMISSIONED**
What exists:
- PO approval already runs on the **Enterprise Approvals app**: `approval.request` linked to `purchase.order`; `button_confirm` **already blocked** unless an approval request exists; cancel/draft synchronization; approval attachments copied to bills.
- An existing DoA table: `hr.department.approver` — department × business case (`normal / soundstorm / artist_fees`) × min/max amount band × sequence, with time-bound alternate approvers, absence checks and a maintenance cron. Reviewer layer adds a review activity before approval.
- `purchase_order_revision` re-triggers approval on revisions and guards bill posting; `purchase_access_rights` scopes PO visibility by department; `hide_reset_to_draft` locks posted docs.
Decision (revised per client note 3, 15 Jul — **PO-level approval will be REMOVED**):
1. **All approvals are consolidated at PR level.** Business need, budget, route deviations and award-per-DoA are resolved during the PR lifecycle via `beast.approval.matrix`; by the time a PO is created there is nothing left to approve — **the PO has no approval cycle**.
2. `hr.department.approver` rows (department × business case × amount bands × alternates/absence) migrate as **seed data for the PR-level matrix**, preserving today's authorities and alternate mechanics as stage features.
3. The existing `button_confirm` approval-request requirement is **decommissioned**: feature flag `beast_po.disable_legacy_approval` (default OFF) disables it for BEAST-originated POs at rollout while leaving legacy behavior intact for residual non-BEAST POs; the `purchase_approvals_flow` PO linkage is retired at cutover per the runbook. The BEAST confirm guard enforces only: readiness checklist + signed-contract gate + procurement-issuer group.
4. `purchase_order_revision` remains the PO amendment mechanism; amendments beyond configured tolerance route back to **PR-level re-approval**, never to a PO approval. Reviewer-layer modules (`wt_approval_and_closed_po`, `psae_approval_reviewer`) remain valid for the PR-stage approvals they now front.

### R-004 — Juro · `wt_create_contracts_juro` + `wt_juro_contract_webhook` · **RESOLVED: EXTEND EXISTING INTEGRATION**
What exists: live Juro API v3 integration — template sync (`juro.template`, field mapping to `approval.request`/`purchase.order` fields incl. table rows), per-company authentication, contract creation from Odoo, `juro.contract` records receiving **status via public webhook `/juro/webhook`**, linkage to PO/CRM/account.move. Decision:
1. `beast_proc_contract` **does not build a Juro adapter** — it consumes `juro.contract`: `beast.contract.index` links to it; the **signature gate reads `juro.contract.status`** (mapping table for status values, e.g. signed) via the existing webhook flow.
2. Additions only: coverage validation (entity/vendor/scope/dates/ceiling), contract work items with SLA, amendment index, and audit events on status transitions; webhook handler extended (additively) to notify the BEAST gate.
3. Simulator scope shrinks to demo environments without Juro credentials.

---

## 2. Secondary reconciliation entries

| # | Module(s) | Finding | Resolution |
|---|---|---|---|
| R-005 | `wt_analytic_lock` | Analytic account locking behavior | Respect locks in dimension selection domains; surface lock state in ZMOF01 |
| R-006 | `psae_serial_assets` | Serial/asset ↔ analytic account linkage | Keep; BEAST Capex fields (Spec A10) reference, not replace |
| R-007 | `external_user_login`, `wt_sso_ms365_login`, `two_factor_authentication`, `totp_reauthenticate`, `login_tracking` | SSO (MS365) + 2FA + login audit already live | BEAST consumes as-is; questionnaire D4q (IdP) answered: **Microsoft 365**; no auth work in BEAST scope |
| R-008 | `mdl_vendor_merge_control` | Vendor merge governance | Keep; BEAST vendor profile must survive partner merges — add merge hook test |
| R-009 | `odoo_sharepoint`, `documents_auto_allocate` | SharePoint sync + Documents auto-filing | `beast.document` must not break auto-allocation rules; add SharePoint columns to document log as optional metadata |
| R-010 | `wt_invoice_approval_workflow`, `l10n_sa_edi_v14`, `reflecting_payment_terms`, `wt_payment_voucher_prefix` | Finance-side invoice workflow + ZATCA e-invoicing | Confirms D3: BEAST stays read-only on `account.move`; closure blockers must read the *existing* invoice approval states, not native ones only |
| R-011 | `purchase_multi_currency`, `xe_currency_rate_fix` | PO multi-currency + rate handling | Threshold evaluation in SAR (Spec C5) must use the same rate source; reuse their conversion helpers |
| R-012 | `custom_po_pdf_merge`, `custom_footer` | PO PDF output customization | BEAST PO issuance uses the existing report; no new PO PDF |
| R-013 | `access_rights_cr`, `wt_export_logger`, `wt_share_favorite_filter` | Access tweaks, export logging | Export logger complements BEAST audit — register report exports as audit events via its hook |
| R-014 | `dashboard_reminder_activity` | Reminder engine used by portal document expiry | BEAST SLA engine coexists; do not double-remind on vendor documents — route vendor-doc expiry through the existing reminder |
| R-015 | `wt_crash_manager`, `wt_fish_gateway`, helpdesk modules | Error→helpdesk piping | BEAST standard errors should remain catchable by crash manager (no bare exceptions) |

**Out of BEAST scope (no interaction beyond regression safety):** HR suite (`wt_bio_time`, `wt_biotime_integration`, `wt_custom_employee`, `wt_employee_profile`, `hr_career_history`, `hr_digest_dashboard`, `employee_final_payment`, `wt_employee_year_end_outcomes`, `wt_wfh_limit`, `mdlbeast_wps`, `hr_exp_force_paid_button`), rentals (`psae_rental_*`, `wt_rental_*`, `wt_reseved_rental_qty`, `rental_approval_mail`, `psae_scheduled_rental_list`, `psae_custom_lot_sequence`), sales/CRM (`mdl_sale_flow`, `psae_lost_so_crm`, `wt_lost_reason_open_text`, `wt_sale_*`, `wt_crm_approval`), misc (`wt_mail_oauth2`, `custom_smtp_routing`, `wt_maintenance_equipment_zpl_label`, `wt_worksheet_template`, `psae_helpdesk_website_form`, `wt_financial_report_customization`).

---

## 3. Impact on the v2 artifacts (deltas to apply at next regeneration)
1. **Spec §6 / Build Prompt directive 2:** `beast_proc_mof` re-scoped from "build fields + propagation" to "extend `multilevel_analytic_accounting`: +2 levels, registry, layer-1 rules, cost string, ZMOF01 surfacing of existing defaults." Effort materially reduced; Layer-2 is configuration of an existing engine.
2. **Spec §12.2 / Phase 6:** portal contract now known — same-DB controller extension of `custom_vendor_portal`; `PORTAL_CONTRACT.md` can be written from its controller signatures immediately.
3. **Spec §9 / Phases 4 & 9:** approvals run at PR level only; `hr.department.approver` seeds the PR-level matrix; the legacy PO `button_confirm` approval requirement is decommissioned behind `beast_po.disable_legacy_approval` with retirement at cutover.
4. **Spec §12 Juro / Phase 8:** adapter build replaced by consumption of `juro.contract` + webhook extension; gate = status mapping.
5. **Assumption D4q (SSO)** resolved: MS365. **Assumption D3q (Juro)** resolved: live, credentialed, webhook operational.
6. Build Prompt Phase 0 is hereby **complete**; Phases 1+ consume this register (field names: `analytic_account_ids_level_N`, models: `account.analytic.default`, `hr.department.approver`, `juro.contract`, `portal.vendor`).
