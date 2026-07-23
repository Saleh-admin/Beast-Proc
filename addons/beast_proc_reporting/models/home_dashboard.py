# -*- coding: utf-8 -*-
"""ZHOME Command Center (Ticket §15.1).

A TransientModel computed on open: every KPI is a live count over the
real underlying models and every tile drills through to a window action
on those records (directive: no dead numbers). Delivery-phase models
(``beast.receipt`` / ``beast.nonconformance``) are referenced
defensively even though the manifest guarantees install order.
"""
from odoo import fields, models, _
from odoo.addons.beast_proc_po.models.po_control import OPEN_PO_STATES

#: PR states considered "open" (canonical set, Ticket §18.2)
PR_CLOSED_STATES = ('closed', 'rejected', 'cancelled')
APPROVAL_PENDING_STATES = ('new', 'pending', 'under_approval')
TASK_OPEN_STATES = ('open', 'in_progress', 'overdue')
TENDER_ACTIVE_STATES = ('approved_release', 'released', 'clarification',
                        'submission_closed', 'evaluation')
CONTRACT_DONE_STATES = ('signed', 'active', 'expired', 'cancelled')
FT_ACTIVE_STATES = ('approved', 'active')
NCR_CLOSED_STATES = ('accepted', 'closed', 'cancelled')


class BeastHomeDashboard(models.TransientModel):
    _name = 'beast.home.dashboard'
    _description = 'BEAST ZHOME Command Center'

    name = fields.Char(default='Command Center', readonly=True)
    my_pr_count = fields.Integer(
        string='My Open PRs', compute='_compute_kpis')
    all_pr_count = fields.Integer(
        string='All Open PRs', compute='_compute_kpis')
    approval_pending_count = fields.Integer(
        string='Pending My Approval', compute='_compute_kpis')
    task_open_count = fields.Integer(
        string='My Open Tasks', compute='_compute_kpis')
    tender_active_count = fields.Integer(
        string='Active Tenders', compute='_compute_kpis')
    contract_blocked_count = fields.Integer(
        string='Gate-Blocked Contracts', compute='_compute_kpis')
    ncr_open_count = fields.Integer(
        string='Open NCRs', compute='_compute_kpis')
    late_bid_count = fields.Integer(
        string='Late Bids', compute='_compute_kpis')
    ft_active_count = fields.Integer(
        string='Active Fast Tracks', compute='_compute_kpis')
    audit_today_count = fields.Integer(
        string='Audit Events Today', compute='_compute_kpis')
    # merge plan 7.4 additions
    budget_pending_count = fields.Integer(
        string='Pending Budget Resolution', compute='_compute_kpis')
    open_po_count = fields.Integer(
        string='Open POs', compute='_compute_kpis')
    open_po_max_age = fields.Integer(
        string='Oldest Open PO (days)', compute='_compute_kpis')
    committed_spend = fields.Monetary(
        string='Committed Spend', compute='_compute_kpis',
        currency_field='currency_id',
        help="Issued/acknowledged/closed PO value (never draft or "
             "cancelled) — the monetary rollup of executed commitments.")
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id)
    sla_compliance_pct = fields.Float(
        string='SLA Compliance %', compute='_compute_kpis',
        help="Deadline-carrying worklist tasks that never breached "
             "(escalation level 0) over all deadline-carrying tasks.")
    active_contract_count = fields.Integer(
        string='Active Contracts', compute='_compute_kpis')
    refreshed_at = fields.Datetime(
        compute='_compute_kpis', string='Refreshed At')
    search_term = fields.Char(
        string='Global Search',
        help="Reference or name across PR / PO / vendor / contract / "
             "tender / award.")

    # ------------------------------------------------------------------
    # KPI domains (single source for count AND drill — no dead numbers)
    # ------------------------------------------------------------------
    def _domain_my_prs(self):
        return [('requester_id', '=', self.env.uid),
                ('state', 'not in', PR_CLOSED_STATES)]

    def _domain_all_prs(self):
        return [('state', 'not in', PR_CLOSED_STATES)]

    def _domain_pending_approvals(self):
        return [('beast_stage_code', '!=', False),
                ('request_status', 'in', APPROVAL_PENDING_STATES),
                ('approver_ids.user_id', '=', self.env.uid),
                ('approver_ids.status', '=', 'pending')]

    def _domain_open_tasks(self):
        group_ids = self.env.user.groups_id.ids
        return ['&', ('status', 'in', TASK_OPEN_STATES),
                '|', ('assignee_id', '=', self.env.uid),
                '&', ('assignee_id', '=', False),
                ('role_group_id', 'in', group_ids)]

    def _domain_active_tenders(self):
        return [('state', 'in', TENDER_ACTIVE_STATES)]

    def _domain_blocked_contracts(self):
        return [('requires_formal_contract', '=', True),
                ('state', 'not in', CONTRACT_DONE_STATES)]

    def _domain_open_ncrs(self):
        return [('state', 'not in', NCR_CLOSED_STATES)]

    def _domain_late_bids(self):
        return [('is_late', '=', True)]

    def _domain_active_fasttracks(self):
        return [('state', 'in', FT_ACTIVE_STATES)]

    def _domain_budget_pending(self):
        return [('state', '=', 'budget_check')]

    def _domain_open_pos(self):
        # the shared "open PO" definition (beast.po.control.OPEN_PO_STATES)
        return [('state', 'in', OPEN_PO_STATES)]

    def _domain_active_contracts(self):
        return [('state', 'in', ('signed', 'active'))]

    def _domain_audit_today(self):
        today = fields.Date.context_today(self)
        start = fields.Datetime.to_datetime(fields.Date.to_string(today))
        return [('event_at', '>=', fields.Datetime.to_string(start))]

    # ------------------------------------------------------------------
    # Compute
    # ------------------------------------------------------------------
    def _safe_count(self, model_name, domain):
        if model_name not in self.env:
            return 0
        try:
            return self.env[model_name].search_count(domain)
        except Exception:
            return 0  # a KPI must never break the command center

    def _compute_kpis(self):
        for rec in self:
            rec.my_pr_count = rec._safe_count(
                'beast.proc.request', rec._domain_my_prs())
            rec.all_pr_count = rec._safe_count(
                'beast.proc.request', rec._domain_all_prs())
            rec.approval_pending_count = rec._safe_count(
                'approval.request', rec._domain_pending_approvals())
            rec.task_open_count = rec._safe_count(
                'beast.task', rec._domain_open_tasks())
            rec.tender_active_count = rec._safe_count(
                'beast.tender.event', rec._domain_active_tenders())
            rec.contract_blocked_count = rec._safe_count(
                'beast.contract.index', rec._domain_blocked_contracts())
            rec.ncr_open_count = rec._safe_count(
                'beast.nonconformance', rec._domain_open_ncrs())
            rec.late_bid_count = rec._safe_count(
                'beast.bid.submission', rec._domain_late_bids())
            rec.ft_active_count = rec._safe_count(
                'beast.fasttrack', rec._domain_active_fasttracks())
            rec.audit_today_count = rec._safe_count(
                'beast.audit.event', rec._domain_audit_today())
            # merge plan 7.4
            rec.budget_pending_count = rec._safe_count(
                'beast.proc.request', rec._domain_budget_pending())
            rec.open_po_count = rec._safe_count(
                'beast.po.control', rec._domain_open_pos())
            rec.active_contract_count = rec._safe_count(
                'beast.contract.index', rec._domain_active_contracts())
            rec.refreshed_at = fields.Datetime.now()
            age, spend = 0, 0.0
            if 'beast.po.control' in self.env:
                try:
                    controls = self.env['beast.po.control'].search(
                        rec._domain_open_pos())
                    now = fields.Datetime.now()
                    for control in controls:
                        days = (now - control.create_date).days
                        age = max(age, days)
                    # the ONE shared committed-spend definition (issued/
                    # acknowledged/closed) on beast.po.control
                    spend = self.env['beast.po.control'].committed_spend()
                except Exception:
                    pass
            rec.open_po_max_age = age
            rec.committed_spend = spend
            compliant = total = 0
            if 'beast.task' in self.env:
                try:
                    tasks = self.env['beast.task'].sudo().search(
                        [('deadline', '!=', False)])
                    total = len(tasks)
                    compliant = len(tasks.filtered(
                        lambda t: t.escalation_level == 0
                        and t.status != 'overdue'))
                except Exception:
                    pass
            rec.sla_compliance_pct = (compliant / total * 100.0
                                      if total else 100.0)

    # ------------------------------------------------------------------
    # Drill-through actions
    # ------------------------------------------------------------------
    def _drill(self, model_name, domain, name, groupby=None):
        if model_name not in self.env:  # defensive (delivery models)
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {'title': name,
                           'message': _('The underlying model is not '
                                        'installed on this database.'),
                           'type': 'warning', 'sticky': False},
            }
        context = {}
        if groupby:
            context['group_by'] = groupby
        return {
            'type': 'ir.actions.act_window',
            'name': name,
            'res_model': model_name,
            'view_mode': 'tree,form',
            'domain': domain,
            'context': context,
            'target': 'current',
        }

    def action_drill_my_prs(self):
        return self._drill('beast.proc.request', self._domain_my_prs(),
                           _('My Open PRs'), groupby=['state'])

    def action_drill_all_prs(self):
        return self._drill('beast.proc.request', self._domain_all_prs(),
                           _('Open PRs by State'), groupby=['state'])

    def action_drill_pending_approvals(self):
        return self._drill('approval.request',
                           self._domain_pending_approvals(),
                           _('Pending My Approval'))

    def action_drill_open_tasks(self):
        return self._drill('beast.task', self._domain_open_tasks(),
                           _('My Open Tasks'))

    def action_drill_active_tenders(self):
        return self._drill('beast.tender.event',
                           self._domain_active_tenders(),
                           _('Active Tenders'), groupby=['state'])

    def action_drill_blocked_contracts(self):
        return self._drill('beast.contract.index',
                           self._domain_blocked_contracts(),
                           _('Gate-Blocked Contracts'))

    def action_drill_budget_pending(self):
        return self._drill('beast.proc.request',
                           self._domain_budget_pending(),
                           _('Pending Budget Resolution'))

    def action_drill_open_pos(self):
        return self._drill('beast.po.control', self._domain_open_pos(),
                           _('Open POs (by state)'), groupby=['state'])

    def action_drill_active_contracts(self):
        return self._drill('beast.contract.index',
                           self._domain_active_contracts(),
                           _('Active Contracts'))

    def action_global_search(self):
        """Merge plan 7.4: one search box across PR / PO / vendor /
        contract / tender / award — opens the model with hits (a single
        hit opens the record itself)."""
        self.ensure_one()
        term = (self.search_term or '').strip()
        if not term:
            return False
        targets = [
            ('beast.proc.request', ['reference', 'description']),
            ('beast.po.control', ['reference']),
            ('beast.vendor.profile', ['partner_id.name']),
            ('beast.contract.index', ['reference', 'juro_external_ref']),
            ('beast.tender.event', ['reference', 'name']),
            ('beast.award', ['reference']),
        ]
        hits = []
        for model_name, fields_ in targets:
            if model_name not in self.env:
                continue
            domain = ['|'] * (len(fields_) - 1) + [
                (f, 'ilike', term) for f in fields_]
            try:
                records = self.env[model_name].search(domain, limit=80)
            except Exception:
                continue
            if records:
                hits.append((model_name, records))
        if not hits:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {'title': _('Global search'),
                           'message': _('Nothing matches "%s" across '
                                        'PR/PO/vendor/contract/tender/'
                                        'award.') % term,
                           'type': 'warning', 'sticky': False},
            }
        model_name, records = max(hits, key=lambda h: len(h[1]))
        if len(hits) == 1 and len(records) == 1:
            return {
                'type': 'ir.actions.act_window',
                'name': records.display_name,
                'res_model': model_name,
                'res_id': records.id,
                'view_mode': 'form',
            }
        return {
            'type': 'ir.actions.act_window',
            'name': _('Search "%s" (%d model(s) matched)') % (
                term, len(hits)),
            'res_model': model_name,
            'view_mode': 'tree,form',
            'domain': [('id', 'in', records.ids)],
        }

    def action_drill_open_ncrs(self):
        return self._drill('beast.nonconformance', self._domain_open_ncrs(),
                           _('Open Non-Conformances'))

    def action_drill_late_bids(self):
        return self._drill('beast.bid.submission', self._domain_late_bids(),
                           _('Late Bids'))

    def action_drill_active_fasttracks(self):
        return self._drill('beast.fasttrack',
                           self._domain_active_fasttracks(),
                           _('Active Fast Tracks'))

    def action_drill_audit_today(self):
        return self._drill('beast.audit.event', self._domain_audit_today(),
                           _('Audit Events Today'))
