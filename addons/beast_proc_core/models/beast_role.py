# -*- coding: utf-8 -*-
"""Role assignments and SoD engine (Ticket §5, Spec v3 §4).

One ``res.groups`` per canonical role (declared in security XML). A
``beast.role.assignment`` grants a role to a user with scope (entity,
BU/Event, category, amount band, method, stage) and effective dates;
delegations are time-bound, reasoned and audited. A cron keeps actual group
membership in sync with effective assignments.

The SoD engine evaluates guarded action pairs with block/warn semantics
against the audit trail (who actually performed the conflicting action).
Seed rules per Ticket §5.2 ship as data; the invariant that SoD cannot be
switched off is structural: rules can be added, their enforcement level
tuned, but the engine always runs.
"""
from odoo import api, fields, models, _

#: Canonical xmlid of the FP&A / Budget Approver role group (declared in the
#: security XML). Named once here — budget and catalogue previously each
#: carried their own copy of the literal.
FPA_GROUP_XMLID = 'beast_proc_core.group_role_budget_approver'


class BeastRoleAssignment(models.Model):
    _name = 'beast.role.assignment'
    _description = 'BEAST PROC Role Assignment'
    _inherit = ['mail.thread']
    _order = 'user_id, role_group_id'

    user_id = fields.Many2one('res.users', required=True, index=True, tracking=True)
    role_group_id = fields.Many2one(
        'res.groups', required=True, tracking=True,
        domain=lambda self: [('category_id', '=',
                              self.env.ref('beast_proc_core.module_category_beast_proc').id)])
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)
    context_applicability = fields.Selection([
        ('corporate', 'Corporate'),
        ('event', 'Events'),
        ('both', 'Both'),
    ], default='both', required=True)
    org_unit_ref = fields.Char(string='BU / Event',
                               help="Scope to a business unit or event reference; empty = all.")
    category = fields.Char(help="Procurement category scope; empty = all.")
    amount_band_min = fields.Monetary(currency_field='currency_id')
    amount_band_max = fields.Monetary(currency_field='currency_id')
    currency_id = fields.Many2one('res.currency',
                                  default=lambda self: self.env.company.currency_id)
    method = fields.Char(help="Sourcing method scope (framework/direct/rfq/rfp/tender); empty = all.")
    stage_code = fields.Char(help="Workflow stage scope; empty = all.")
    effective_from = fields.Date(required=True, default=fields.Date.context_today, tracking=True)
    effective_to = fields.Date(tracking=True)
    # Delegation
    delegated_from_id = fields.Many2one('beast.role.assignment', string='Delegated From')
    delegation_reason = fields.Text()
    approved_by_id = fields.Many2one('res.users', readonly=True)
    active = fields.Boolean(default=True)

    def is_effective(self, on_date=None):
        self.ensure_one()
        on_date = on_date or fields.Date.context_today(self)
        return (self.active
                and self.effective_from <= on_date
                and (not self.effective_to or on_date <= self.effective_to))

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        for rec in records:
            if rec.delegated_from_id and not rec.delegation_reason:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Delegations must be time-bound and reasoned.'),
                    required_action=_('Provide the delegation reason (and an end date).'))
            rec._audit('SEC-ROLE-GRANT')
        records._sync_membership()
        return records

    def write(self, vals):
        res = super().write(vals)
        if {'active', 'effective_from', 'effective_to', 'user_id', 'role_group_id'} & set(vals):
            for rec in self:
                rec._audit('SEC-ROLE-CHANGE')
            self._sync_membership()
        return res

    def _audit(self, code):
        self.ensure_one()
        self.env['beast.audit.event'].log(
            self._name, self.id, code,
            new_value='%s → %s' % (self.user_id.login, self.role_group_id.full_name),
            reason=self.delegation_reason or False)

    def _sync_membership(self):
        """Grant/revoke actual group membership from effective assignments."""
        for rec in self:
            other_effective = self.search([
                ('user_id', '=', rec.user_id.id),
                ('role_group_id', '=', rec.role_group_id.id),
                ('id', '!=', rec.id),
            ]).filtered(lambda a: a.is_effective())
            if rec.is_effective():
                rec.user_id.sudo().write({'groups_id': [(4, rec.role_group_id.id)]})
            elif not other_effective:
                rec.user_id.sudo().write({'groups_id': [(3, rec.role_group_id.id)]})

    @api.model
    def _cron_sync_assignments(self):
        """Daily: apply effective-date windows (grants starting/ending today)."""
        self.search([]).sudo()._sync_membership()


class BeastSodRule(models.Model):
    _name = 'beast.sod.rule'
    _description = 'BEAST PROC Segregation-of-Duties Rule'
    _order = 'code'

    code = fields.Char(required=True, index=True)
    name = fields.Char(required=True)
    action_a = fields.Char(
        required=True,
        help="Audit action code of the first guarded action (e.g. PR-SUBMIT).")
    action_b = fields.Char(
        required=True,
        help="Audit action code of the conflicting action (e.g. PR-APPROVE).")
    severity = fields.Selection([
        ('low', 'Low'), ('medium', 'Medium'), ('high', 'High')], default='high', required=True)
    enforcement = fields.Selection([
        ('block', 'Block'), ('warn', 'Warn')], default='block', required=True)
    exception_authority = fields.Char(
        help="Role that may approve a documented SoD exception (never disables the rule).")
    active = fields.Boolean(default=True)

    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'SoD rule code must be unique.'),
    ]

    @api.model
    def check_action(self, record, action_code, user=None, raise_on_block=True):
        """Evaluate SoD before ``user`` performs ``action_code`` on ``record``.

        Consults the audit trail for who performed each rule's ``action_a``
        on the same record. Returns a list of warning strings (warn-level
        hits); raises on block-level hits.
        """
        user = user or self.env.user
        warnings = []
        rules = self.search([('action_b', '=', action_code), ('active', '=', True)])
        for rule in rules:
            prior = self.env['beast.audit.event'].sudo().search([
                ('model_name', '=', record._name),
                ('res_id', '=', record.id),
                ('action_code', '=', rule.action_a),
                ('user_id', '=', user.id),
            ], limit=1)
            if not prior:
                continue
            msg = _('SoD rule %s (%s): the user who performed %s cannot perform %s '
                    'on the same record.') % (rule.code, rule.name, rule.action_a, action_code)
            self.env['beast.audit.event'].log(
                record._name, record.id, 'SEC-SOD-HIT',
                reason=msg, new_value=rule.enforcement, guardian_flag=rule.severity == 'high')
            if rule.enforcement == 'block' and raise_on_block:
                self.env['beast.error.code'].raise_error(
                    'APR-001', reason=msg,
                    required_action=_('Route the action to an independent user '
                                      '(or obtain a documented SoD exception from: %s).')
                                    % (rule.exception_authority or _('System Administrator')),
                    owner=rule.exception_authority or _('System Administrator'),
                    reference=record.display_name)
            warnings.append(msg)
        return warnings

    @api.model
    def assert_different_user(self, record, other_user, code, what):
        """Direct guard for same-transaction dual-control checks
        (e.g. receiver ≠ certifier, maker ≠ checker)."""
        if other_user and other_user.id == self.env.uid and not self.env.su:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('%s requires a different user (SoD %s).') % (what, code),
                required_action=_('Have an independent authorized user perform this step.'),
                reference=record.display_name)
