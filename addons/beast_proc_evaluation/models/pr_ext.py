# -*- coding: utf-8 -*-
"""PR-as-hub: the Evaluation stage surfaces ON the request (phase 2A)."""
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class BeastProcRequest(models.Model):
    _inherit = 'beast.proc.request'

    # field-level groups: beast.evaluation is gated to eval roles, so the
    # One2many is only readable by them — other PR viewers (approvers /
    # requesters) never load it, so opening the PR never hits AccessError.
    # Counts still show for everyone via the sudo compute below.
    evaluation_ids = fields.One2many(
        'beast.evaluation', 'pr_id', string='Evaluations', readonly=True,
        groups='beast_proc_core.group_role_tender_admin,'
               'beast_proc_core.group_role_bid_opener,'
               'beast_proc_core.group_role_committee_chair,'
               'beast_proc_core.group_role_committee_secretary,'
               'beast_proc_core.group_role_technical_evaluator,'
               'beast_proc_core.group_role_commercial_evaluator,'
               'beast_proc_core.group_role_head_procurement,'
               'beast_proc_core.group_beast_admin')
    evaluation_count = fields.Integer(compute='_compute_evaluation_count')
    committee_count = fields.Integer(compute='_compute_committee_count')
    route_allowed_template_ids = fields.Many2many(
        'beast.evaluation.template',
        compute='_compute_route_allowed_template_ids',
        string='Route-Allowed Tender Templates',
        help="The tender-configuration templates the resolved workflow route "
             "permits — used to constrain the requester's suggestion. When "
             "the route pins no set, every template is allowed.")
    allow_requester_response_edit = fields.Boolean(
        string='Requester May Edit Surveys',
        tracking=True,
        help="Set by the buyer: when enabled, the requester may open the "
             "drag-drop builder to edit the tender's response / engagement "
             "surveys from the request. The buyer can always edit them.")
    suggested_evaluation_template_id = fields.Many2one(
        'beast.evaluation.template', string='Suggested Tender Template',
        help="The requester may SUGGEST a tender configuration template "
             "(committees, weights, surveys). The buyer confirms it during "
             "tendering. When set, auto-generation uses it instead of the "
             "spend pool's default.")

    def _allowed_evaluation_template_ids(self):
        """The tender templates this request's workflow route permits (may be
        empty = no restriction). Resolves the route live when it isn't stored
        yet — ``route_id`` is only set at submission (``beast_pr`` action_submit),
        so a draft PR still gets the correct set from context + department."""
        self.ensure_one()
        route = self.route_id or self._resolve_workflow_route()
        return route.allowed_template_ids if route \
            else self.env['beast.evaluation.template']

    @api.depends('route_id', 'context_type', 'department_id')
    def _compute_route_allowed_template_ids(self):
        all_templates = self.env['beast.evaluation.template'].search([])
        for rec in self:
            allowed = rec._allowed_evaluation_template_ids()
            rec.route_allowed_template_ids = allowed or all_templates

    def _requester_recommendation_allowed(self):
        """Extend the base gate (Batch E2): the suggested tender template's own
        toggle also unlocks requester vendor recommendation, so the permission
        can live on the template AND the PR (and the global config)."""
        if super()._requester_recommendation_allowed():
            return True
        tmpl = self.suggested_evaluation_template_id
        return bool(tmpl and tmpl.allow_requester_recommendation)

    @api.constrains('suggested_evaluation_template_id', 'route_id')
    def _check_suggested_template_allowed(self):
        for rec in self:
            tmpl = rec.suggested_evaluation_template_id
            if not tmpl:
                continue
            allowed = rec._allowed_evaluation_template_ids()
            if allowed and tmpl not in allowed:
                raise ValidationError(_(
                    "The suggested tender template '%s' is not permitted by "
                    "this request's workflow route. Allowed: %s.")
                    % (tmpl.display_name,
                       ', '.join(allowed.mapped('code')) or _('(none)')))

    # NB: beast.evaluation is NOT readable by group_beast_user (only eval
    # roles). These counts must resolve for ANY user opening the PR (e.g. a
    # Business/Budget Approver), so read the evaluations with sudo — the
    # counts leak nothing, and the Evaluation tab itself stays gated to eval
    # roles in the view.
    @api.depends('evaluation_ids')
    def _compute_evaluation_count(self):
        for rec in self:
            rec.evaluation_count = len(rec.sudo().evaluation_ids)

    @api.depends('evaluation_ids')
    def _compute_committee_count(self):
        Committee = self.env['beast.committee'].sudo()
        for rec in self:
            eids = rec.sudo().evaluation_ids.ids
            rec.committee_count = Committee.search_count(
                [('evaluation_id', 'in', eids)]) if eids else 0

    def action_view_committees(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window', 'name': 'Committee Reviews',
            'res_model': 'beast.committee', 'view_mode': 'tree,form',
            'domain': [('evaluation_id', 'in', self.sudo().evaluation_ids.ids)],
        }

    # ---- Action HQ contributions ----
    def _hq_actions(self):
        acts = super()._hq_actions()
        if self.sudo().evaluation_ids:
            # opening the evaluation workspace reads beast.evaluation, which is
            # gated to eval roles — only offer it to users who can read it
            can_read_eval = self.env['beast.evaluation'].check_access_rights(
                'read', raise_exception=False)
            if can_read_eval:
                acts.append({'key': 'evaluation_workspace',
                             'name': _('Open Evaluation Workspace'),
                             'group': _('Evaluation'), 'sequence': 50})
            if self.committee_count:
                acts.append({'key': 'committees',
                             'name': _('Committee Reviews (%d)')
                             % self.committee_count,
                             'group': _('Evaluation'), 'sequence': 51})
            is_buyer = (
                self.env.user.has_group('beast_proc_core.group_role_buyer')
                or self.env.user.has_group(
                    'beast_proc_core.group_role_head_procurement')
                or self.env.user.has_group(
                    'beast_proc_core.group_beast_admin'))
            is_requester = self.requester_id == self.env.user
            if is_buyer or (is_requester
                            and self.allow_requester_response_edit):
                acts.append({'key': 'design_surveys',
                             'name': _('Design Tender Surveys'),
                             'group': _('Evaluation'), 'sequence': 52})
        return acts

    def action_hq_run(self, key):
        if key == 'evaluation_workspace':
            ev = self.evaluation_ids[:1]
            return {
                'type': 'ir.actions.act_window',
                'name': _('Evaluation Workspace'),
                'res_model': 'beast.evaluation', 'res_id': ev.id,
                'view_mode': 'form', 'target': 'current'}
        if key == 'committees':
            return self.action_view_committees()
        if key == 'design_surveys':
            # per-committee surveys are designed from the committees (each
            # has a drag-drop "Design" button)
            return self.action_view_committees()
        return super().action_hq_run(key)
