# BEAST PROC — Reconciliation Register (living copy)

**Origin:** seeded from `docs/handoff/BEAST_PROC_Phase0_Reconciliation_Register.md` v1.1 (BINDING).
This copy grows during the build: any newly discovered collision with the existing codebase is logged here and stubbed behind a flag — never silently resolved.

## Binding resolutions (from Register v1.1 — see handoff doc for full text)

| # | Area | Resolution |
|---|---|---|
| R-001 | `multilevel_analytic_accounting` | **ADOPT + EXTEND**: existing levels 1–8 ARE dimensions 1–8; add levels 9–10 on the mixin; `beast.fd.dimension` registry as governance layer; L2 = existing `account.analytic.default` unchanged; mandatory enforcement at PR level ONLY; non-PO bills keep today's behavior untouched |
| R-002 | `custom_vendor_portal` | **INTEGRATE, DO NOT REBUILD**: BEAST pages inside the existing portal namespace; `beast.vendor.profile` links `portal.vendor`; sealing/hash/late-flag stays in BEAST models; see `PORTAL_CONTRACT.md` |
| R-003 | `purchase_approvals_flow` & satellites | **CONSOLIDATE APPROVALS AT PR LEVEL — PO approval DECOMMISSIONED** via `beast_po.disable_legacy_approval` (default OFF); `hr.department.approver` migrates as matrix seed; `purchase_order_revision` remains the amendment mechanism with beyond-tolerance → PR re-approval |
| R-004 | Juro pair | **EXTEND EXISTING INTEGRATION**: consume `juro.contract`; gate reads mapped `juro.contract.status`; webhook handler extended additively; simulator only where credentials absent |
| R-005 | `wt_analytic_lock` | Respect locks in dimension selection domains; surface lock state in ZMOF01 |
| R-006 | `psae_serial_assets` | Keep; BEAST Capex fields reference, not replace |
| R-007 | SSO/2FA stack | Consume as-is (MS365); no auth work in BEAST scope |
| R-008 | `mdl_vendor_merge_control` | BEAST vendor profile must survive partner merges — merge hook test required |
| R-009 | `odoo_sharepoint` / `documents_auto_allocate` | `beast.document` must not break auto-allocation; optional SharePoint metadata columns |
| R-010 | Invoice workflow + ZATCA | BEAST read-only on `account.move`; closure blockers read the *existing* invoice-approval states |
| R-011 | `purchase_multi_currency` / `xe_currency_rate_fix` | SAR threshold evaluation uses the same rate source; reuse their conversion helpers |
| R-012 | `custom_po_pdf_merge` / `custom_footer` | PO issuance uses the existing PDF report; no new PO PDF |
| R-013 | `wt_export_logger` etc. | Register report exports as audit events via its hook |
| R-014 | `dashboard_reminder_activity` | No double reminders — vendor-doc expiry stays on the existing reminder engine |
| R-015 | `wt_crash_manager` etc. | BEAST standard errors remain catchable (no bare exceptions) |

## Phase-0 verification notes (codebase scan, 15 Jul 2026)

Confirmed against source during build preparation:
- `analytic.account.mixin` fields are **Many2one** despite `_ids` plural naming: `analytic_account_ids_level_1..8` + `analytic_account_type_level_1..8` (Selection finance/procurement). Mixed into `account.move.line`, `purchase.order.line`, `account.analytic.default`, HR/payroll objects, `approval.request/product.line`, `res.company`, `res.partner`.
- PO→JE propagation = `purchase.order.line._prepare_account_move_line()` (multilevel `models/purchase_order.py:31-35`), loops `range(1, 9)`.
- Posting constraint `account.move._post → _analytical_tag_constrain()` (untouched — non-PO fallback).
- `purchase.order.button_confirm` overridden by 3 modules (order matters): `purchase_approvals_flow:509` (requires approval request — the one being decommissioned), `wt_create_contracts_juro:94` (creates Juro contract after confirm), `purchase_order_revision:126` (revision approval enforcement). `state` selection extended by `purchase_order_revision` (`revised`) and `wt_approval_and_closed_po` (`close`).
- `hr.department.approver`: sequence, department_id, user_id, alt_user_id (+ date_from/date_to window), business_case (`normal/soundstorm/artist_fees`), min/max_order_amount (company currency), add_self_and_alt; SQL constraints max>min and unique(department, user, business_case); `hr.department.get_approver_vals(business, amount)` builds sequential approver rows; absence checked via `employee_id.is_absent`; cron clears expired alternate windows.
- `juro.contract`: `contract_id` (Char, required, indexed), `status` (Char, raw webhook value), `state` (Selection draft/published/unpublished), `fetch_and_save_pdf()`; inbound `POST /juro/webhook` (json, public, csrf=False, **no signature verification** — hardening note, not a fork).
- Vendor identity chain: `res.users.is_vendor` → auto-created `portal.vendor` on user create → `res.partner.vendor_id` (computed first-of `vendor_ids`, stored).

## New collisions found during build (append below)

| # | Area | Finding | Resolution |
|---|---|---|---|
| R-016 | `psae_rental_base` (via `purchase_order_revision → rental_approval_mail → psae_rental_approval`) | Latent missing dependency: manifest declares only `base` but `views/custom_event_views.xml` references `sale_renting.rental_menu_root` — fresh installs fail (dependency graph loads it before `sale_renting`); production never noticed because modules were installed incrementally | **No module modification.** Two-pass install: pass 1 installs the subset incl. `multilevel_analytic_accounting` (which pulls `sale_renting`), pass 2 installs `purchase_order_revision` + its rental chain against the already-present menus. Encoded in the Part C install procedure and CUTOVER_RUNBOOK §1 note for any fresh environment. |
| R-017 | `psae_rental_approval` kanban + `wt_juro_contract_webhook` | Two more fresh-install landmines: (a) `product_kanban_views.xml` references **Odoo Studio fields** `x_studio_length/height/width_mtrs` that exist only in the production DB — recreated as `ir.model.fields` state='manual' float fields on `product.product` before install (exactly what Studio did); (b) `wt_juro_contract_webhook/models/crm_lead.py` inherits `crm.lead` without depending on `crm` — production has CRM installed; `crm` added to the local install set to match. | No module modification; both steps encoded in the Part C procedure. Flag to MDLBEAST for future manifest hygiene (add `crm` dep; ship Studio fields as code). |
| R-018 | `wt_create_contracts_juro` per-PO contract hooks vs D8/D9 | The legacy module creates a Juro contract on EVERY `button_confirm` (demanding auth + a per-PO template) and pushes a Juro update on EVERY linked `approval.request.write` (raising when the PO has no Juro contract id). That is the legacy per-PO contract model; BEAST POs are contracted at AWARD level with the signature gate satisfied BEFORE the PO exists. | Additive overrides in `beast_proc_po` (MRO guaranteed via the transitive `beast_proc_contract → wt_juro_contract_webhook → wt_create_contracts_juro` dependency): `create_juro_contract`/`action_update_juro_contract` skip (audited PO-JURO-SKIP / silent no-op) for BEAST-originated POs only; non-BEAST POs keep the legacy behavior byte-identical. |
