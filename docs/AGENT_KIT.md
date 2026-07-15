# BEAST PROC — Implementation Kit for Build Agents

Read this FIRST. It is the binding convention set for every `beast_proc_*` module.
Authorities: `docs/handoff/BEAST_PROC_Odoo14_Technical_Specification_v3_FINAL.md` (build to this),
`docs/handoff/BEAST_PROC_Claude_Build_Prompt_v3_FINAL.md` (directives), `docs/RECONCILIATION.md`
(binding integration contract), `docs/handoff/TICKET_DIGEST.md` (flow index with line refs into
`docs/handoff/ticket_extracted.txt` for deep detail).

## Hard rules
1. Odoo **14** syntax only (attrs/states on views; no Odoo 15+ constructs; `qweb` key for templates).
2. Work ONLY inside your assigned module director(y/ies) under `addons/`. Never edit `docs/`,
   `beast_proc_core`, other modules, or `odoo-infra-staging-v2/` (the existing landscape is extended
   via `_inherit` from YOUR module when instructed). Never run git.
3. Transaction models NEVER write their own `state` — the workflow engine is the sole state mutator.
4. No hardcoded thresholds/roles/users/routes — seed them as data (`noupdate="1"`) or configuration.
5. Every model gets `security/ir.model.access.csv` rows. Every file you add goes into the manifest
   `data` list (read the scaffolded manifest first, then update it).
6. Validation errors ONLY via the error standard (below). Bare `raise UserError` is forbidden except
   inside protected-invariant guards already modeled in core.
7. Tests: `tests/` package, `TransactionCase`/`HttpCase`, `@tagged('post_install', '-at_install', 'beast_proc')`.
8. Before finishing: `python -m py_compile` every .py you wrote; parse every .xml (ElementTree); verify
   the manifest lists exactly the files that exist.

## Core APIs (already built — use, don't reinvent)

```python
# Errors (seeded codes: BUD-001 COST-001 AA-001 FD-001 DEPT-001 CTR-001 ATT-001 APR-001 TND-001 QUO-001 THR-001)
self.env['beast.error.code'].raise_error('FD-001', reason=..., required_action=..., owner=..., reference=..., **fmt)
from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError  # for tests

# Transaction mixin (inherit: ['beast.transaction.mixin', 'mail.thread', 'mail.activity.mixin'])
record.beast_start_workflow('WORKFLOW.CODE')      # after your submit validations pass
record.beast_advance(reason=...)                  # complete current stage → next
record.beast_return_to('stage_code', reason)      # targeted return (reason mandatory)
record.beast_reject(reason)                       # reason mandatory
record.beast_audit('FAM-ACTION', reason=..., new_value=..., evidence_ref=...)
record.beast_attach_document(attachment, doc_type='quotation', envelope='commercial')
record.action_view_beast_documents() / record.action_view_beast_audit()
# fields provided: beast_timeline_json (widget), beast_instance_id, beast_document_ids/_count, beast_audit_count

# Workflow definitions: seed as data XML (beast.workflow.definition + stage_ids).
# Stage.code MUST equal the transaction state value; state field selection must contain all stage codes
# + entry_state + exit_state + 'rejected'. protected=True stages cannot be skipped even by Fast Track.
# Stage.owner_group_xmlid = e.g. 'beast_proc_core.group_role_buyer' (creates the beast.task worklist entry).

# Approvals (only if your module depends on beast_proc_approvals)
self.env['beast.approval.matrix'].create_request_for(instance, 'stage_code', amount_sar,
    business_case='normal', context_applicability='corporate', org_unit_ref=..., category=...)

# Dimensions (beast_proc_mof)
dims = self.env['beast.fd.dimension'].get_enabled(company, 'corporate')   # enabled registry rows
resolved = self.env['beast.fd.rule'].resolve_line(company=..., context_applicability=...,
    gl_account=..., category=..., product=..., partner=..., dim0_account=...)
self.env['beast.fd.dimension'].check_line_dimensions(line, resolved, reference=...)  # PR submit ONLY
full, short, complete = self.env['beast.fd.dimension'].compose_cost_string(line)
# Level fields (from analytic.account.mixin — inherit it on line models carrying dimensions):
#   analytic_account_ids_level_1 .. _10 (Many2one account.analytic.account)
# Pass context {'hide_locked_analytic': True} on their view fields (R-005, wt_analytic_lock).

# SoD
self.env['beast.sod.rule'].check_action(record, 'ACTION-CODE')            # raises on block rules
self.env['beast.sod.rule'].assert_different_user(record, other_user, 'SOD-xx', 'What requires it')

# Tasks / SLA (Sun–Thu calendar)
self.env['beast.task'].create({'name': ..., 'model_name': ..., 'res_id': ..., 'role_group_id': ...,
    'sla_hours': 8, 'deadline': self.env['beast.task'].add_working_hours(fields.Datetime.now(), 8)})

# Config snapshot (version preservation — stamp at submit)
self.env['beast.config.version'].snapshot_refs()
```

## Role groups (xmlids in beast_proc_core)
`group_beast_user`, `group_beast_admin`, `group_role_requester`, `group_role_business_approver`,
`group_role_buyer`, `group_role_category_manager`, `group_role_head_procurement`,
`group_role_budget_approver`, `group_role_tender_admin`, `group_role_bid_opener`,
`group_role_technical_evaluator`, `group_role_commercial_evaluator`, `group_role_committee_chair`,
`group_role_committee_secretary`, `group_role_award_approver`, `group_role_legal_contract_manager`,
`group_role_po_issuer`, `group_role_goods_receiver`, `group_role_vendor_performance_owner`,
`group_role_fasttrack_user`, `group_role_overrider`, `group_role_guardian`, `group_role_auditor`.

## View conventions
- Form notebook pages on every transaction: "Timeline" (`<field name="beast_timeline_json" widget="beast_timeline" nolabel="1"/>`),
  your domain pages, plus header stat-buttons for Documents (`action_view_beast_documents`) and
  Audit (`action_view_beast_audit`).
- Menus under `beast_proc_core.menu_beast_root` (create your own submenu).
- T-code actions: define `ir.actions.act_window` records with EXACTLY the xmlids the core T-code seed
  expects (told per assignment) so the palette resolves.
- Statuses shown with `widget="statusbar"`.

## Audit action-code families (prefix your events)
CAT (catalogue) · PR · BUD · SRC · VND · TND · SUB · OPEN · EVA · COM · AWD · CTR · PO · EXEC · REC ·
NCR · PERF · CLOSE · FT · GDN · DOC · TASK · APR · WF · CFG · SEC · FD · NOT · REP · INT.

## Business-case values
`normal` / `soundstorm` / `artist_fees` (selection BUSINESS_CASES in core matrix).

## PR statuses (canonical, Ticket §18.2)
draft, submitted, business_review, budget_check, approved, sourcing, tendering, evaluation,
awarded, contracted, po_issued, delivered, closed, returned, rejected, cancelled.
