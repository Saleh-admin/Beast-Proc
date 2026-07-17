# -*- coding: utf-8 -*-
"""Master-data request family (merge plan Batch 3, Ticket SA.11-15 / F.3).

``beast.master.request`` — requesting a NEW Corporate BU, a new Event, a
new dimension value, or the reactivation of an archived one is itself a
governed flow: duplicate check at submission, business-owner endorsement,
FP&A review (assigns the value group), finance master-data publication —
audited end to end. PUBLISH is the only step that touches the master data.

``beast.access.request`` — access to a BU / Event is requested, granted
and revoked through a record, never through a hallway conversation. A
grant lists the user on the target's access list; a NON-EMPTY list makes
the BU/Event access-controlled at PR submission (empty = open, the
backward-compatible default).
"""
from odoo import api, fields, models, _


class BeastMasterRequest(models.Model):
    _name = 'beast.master.request'
    _description = 'BEAST PROC Master Data Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'id desc'

    reference = fields.Char(readonly=True, copy=False, default='/')
    name = fields.Char(
        string='Requested Value', required=True, tracking=True,
        help="The BU / Event / dimension value being requested.")
    request_type = fields.Selection([
        ('bu', 'New Corporate BU'),
        ('event', 'New Event'),
        ('dimension_value', 'New Dimension Value'),
        ('reactivation', 'Reactivate Value'),
    ], required=True, default='dimension_value', tracking=True)
    dimension_id = fields.Many2one(
        'beast.fd.dimension', string='Dimension',
        domain=[('enabled', '=', True)],
        help="The registry dimension the new value belongs to (events ARE "
             "dimension values — pick the Event dimension).")
    value_group_id = fields.Many2one(
        'account.analytic.group', string='Value Group',
        help="FP&A review assigns the value group the published value "
             "lands in (defaults from the dimension's registry row).")
    code = fields.Char(help="Proposed technical code of the value.")
    existing_value_id = fields.Many2one(
        'account.analytic.account', string='Value to Reactivate',
        context={'active_test': False})
    parent_department_id = fields.Many2one(
        'hr.department', string='Parent BU')
    justification = fields.Text(required=True)
    duplicate_override = fields.Boolean(
        string='Override Duplicate Check',
        help="Tick ONLY when the similar existing values listed at "
             "submission are genuinely different — the override is part "
             "of the audit record.")
    duplicate_note = fields.Text(readonly=True, copy=False)
    requester_id = fields.Many2one(
        'res.users', default=lambda self: self.env.uid, readonly=True)
    company_id = fields.Many2one(
        'res.company', default=lambda self: self.env.company)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('business_owner', 'Business Owner Review'),
        ('fpa_review', 'FP&A Review'),
        ('master_data', 'Master Data Publication'),
        ('published', 'Published'),
        ('rejected', 'Rejected'),
    ], default='draft', required=True, tracking=True, index=True)
    rejection_reason = fields.Text(readonly=True, copy=False)
    published_value_ref = fields.Char(readonly=True, copy=False)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('reference') or vals['reference'] == '/':
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'beast.master.request') or '/'
        return super().create(vals_list)

    def name_get(self):
        return [(r.id, '%s — %s' % (r.reference, r.name)) for r in self]

    # ------------------------------------------------------------------
    # Flow
    # ------------------------------------------------------------------
    def _assert_group(self, xmlid, label):
        if not (self.env.user.has_group(xmlid) or self.env.user.has_group(
                'beast_proc_core.group_beast_admin')):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('This step belongs to the %s role.') % label,
                required_action=_('Route the request to the %s.') % label,
                owner=label,
                reference=self.reference)

    def _find_duplicates(self):
        self.ensure_one()
        term = (self.name or '').strip()
        if not term:
            return []
        if self.request_type == 'bu':
            return self.env['hr.department'].sudo().with_context(
                active_test=False).search(
                [('name', 'ilike', term)], limit=5).mapped('display_name')
        Account = self.env['account.analytic.account'].sudo().with_context(
            active_test=False)
        domain = self.dimension_id.value_domain() \
            if self.dimension_id else []
        return Account.search(
            domain + [('name', 'ilike', term)], limit=5).mapped(
            'display_name')

    def action_submit(self):
        for rec in self:
            if rec.state != 'draft':
                continue
            if rec.request_type in ('event', 'dimension_value') \
                    and not rec.dimension_id:
                self.env['beast.error.code'].raise_error(
                    'MDM-001',
                    reason=_('The request names no dimension — the value '
                             'has nowhere to live.'),
                    required_action=_('Pick the registry dimension, then '
                                      'submit.'),
                    reference=rec.reference)
            if rec.request_type == 'reactivation' \
                    and not rec.existing_value_id:
                self.env['beast.error.code'].raise_error(
                    'MDM-001',
                    reason=_('No value was selected to reactivate.'),
                    required_action=_('Pick the archived value.'),
                    reference=rec.reference)
            duplicates = rec.request_type != 'reactivation' \
                and rec._find_duplicates() or []
            if duplicates and not rec.duplicate_override:
                self.env['beast.error.code'].raise_error(
                    'MDM-001',
                    reason=_('Similar value(s) already exist: %s.')
                    % ', '.join(duplicates),
                    required_action=_('Use the existing value, request its '
                                      'reactivation, or tick "Override '
                                      'Duplicate Check" with a '
                                      'justification naming why this one '
                                      'is different.'),
                    owner=_('Requester'),
                    reference=rec.reference)
            if duplicates:
                rec.duplicate_note = _(
                    'Duplicate check OVERRIDDEN — similar existing: %s'
                ) % ', '.join(duplicates)
            if not rec.value_group_id and rec.dimension_id \
                    and rec.dimension_id.analytic_group_ids:
                rec.value_group_id = rec.dimension_id.analytic_group_ids[:1]
            rec.state = 'business_owner'
            rec._audit('MDR-SUBMIT', _('Submitted: %s "%s" — %s')
                       % (rec.request_type, rec.name, rec.justification))
            self.env['beast.notification.rule'].sudo().fire(
                'MDR-SUBMITTED', rec,
                body=_('Master data request %s (%s "%s") awaits the '
                       'business owner.') % (rec.reference,
                                             rec.request_type, rec.name))
        return True

    def action_business_approve(self):
        for rec in self:
            rec._assert_state('business_owner')
            rec._assert_group('beast_proc_core.group_role_business_approver',
                              _('Business Approver'))
            rec.state = 'fpa_review'
            rec._audit('MDR-BUSINESS-OK',
                       _('Business owner endorsed by %s')
                       % self.env.user.name)
        return True

    def action_fpa_approve(self):
        for rec in self:
            rec._assert_state('fpa_review')
            rec._assert_group('beast_proc_core.group_role_budget_approver',
                              _('FP&A / Budget Approver'))
            if rec.request_type in ('event', 'dimension_value') \
                    and not rec.value_group_id:
                self.env['beast.error.code'].raise_error(
                    'MDM-001',
                    reason=_('FP&A review assigns the VALUE GROUP — none '
                             'is set.'),
                    required_action=_('Pick the value group the published '
                                      'value lands in.'),
                    owner=_('FP&A'),
                    reference=rec.reference)
            rec.state = 'master_data'
            rec._audit('MDR-FPA-OK', _('FP&A review completed by %s')
                       % self.env.user.name)
        return True

    def action_publish(self):
        """The ONLY step that touches master data (SA.13)."""
        for rec in self:
            rec._assert_state('master_data')
            rec._assert_group('beast_proc_core.group_role_budget_approver',
                              _('Finance Master Data'))
            if rec.request_type == 'bu':
                target = self.env['hr.department'].sudo().create({
                    'name': rec.name,
                    'parent_id': rec.parent_department_id.id or False,
                })
            elif rec.request_type == 'reactivation':
                target = rec.existing_value_id
                target.sudo().write({'active': True})
            else:
                target = self.env['account.analytic.account'].sudo().create({
                    'name': rec.name,
                    'code': rec.code or False,
                    'group_id': rec.value_group_id.id or False,
                    'company_id': rec.company_id.id or False,
                })
            rec.write({'state': 'published',
                       'published_value_ref': target.display_name})
            rec._audit('MDR-PUBLISH',
                       _('Published by %s → %s') % (self.env.user.name,
                                                    target.display_name))
            self.env['beast.notification.rule'].sudo().fire(
                'MDR-PUBLISHED', rec,
                body=_('Master data request %s published: "%s" is now '
                       'available.') % (rec.reference,
                                        target.display_name))
        return True

    def action_reject(self):
        for rec in self:
            if rec.state in ('published', 'rejected'):
                continue
            rec._assert_group('beast_proc_core.group_role_business_approver',
                              _('Business Approver / FP&A'))
            if not (rec.rejection_reason or '').strip():
                self.env['beast.error.code'].raise_error(
                    'MDM-001',
                    reason=_('Rejection requires a reason the requester '
                             'can act on.'),
                    required_action=_('Fill "Rejection Reason", then '
                                      'reject.'),
                    reference=rec.reference)
            rec.state = 'rejected'
            rec._audit('MDR-REJECT', rec.rejection_reason)
        return True

    def _assert_state(self, state):
        self.ensure_one()
        if self.state != state:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('The request is in state "%s" — this action '
                         'applies to "%s".') % (self.state, state),
                required_action=_('Refresh; another user may have acted '
                                  'already.'),
                reference=self.reference)

    def _audit(self, action_code, reason):
        self.ensure_one()
        self.env['beast.audit.event'].sudo().log(
            self._name, self.id, action_code, reason=reason)
        self.message_post(body=reason)


class BeastAccessRequest(models.Model):
    _name = 'beast.access.request'
    _description = 'BEAST PROC BU/Event Access Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'id desc'

    reference = fields.Char(readonly=True, copy=False, default='/')
    user_id = fields.Many2one(
        'res.users', string='Access For', required=True,
        default=lambda self: self.env.uid)
    target_kind = fields.Selection([
        ('bu', 'Corporate BU'),
        ('event', 'Event'),
    ], required=True, default='bu')
    department_id = fields.Many2one('hr.department', string='Business Org')
    event_value_id = fields.Many2one(
        'account.analytic.account', string='Event')
    justification = fields.Text(required=True)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('review', 'In Review'),
        ('granted', 'Granted'),
        ('revoked', 'Revoked'),
        ('rejected', 'Rejected'),
    ], default='draft', required=True, tracking=True, index=True)
    decided_by_id = fields.Many2one('res.users', readonly=True, copy=False)
    decided_at = fields.Datetime(readonly=True, copy=False)
    rejection_reason = fields.Text(readonly=False, copy=False)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('reference') or vals['reference'] == '/':
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'beast.access.request') or '/'
        return super().create(vals_list)

    def name_get(self):
        return [(r.id, '%s — %s / %s' % (
            r.reference, r.user_id.name, r._target().display_name
            if r._target() else '?')) for r in self]

    def _target(self):
        self.ensure_one()
        return self.department_id if self.target_kind == 'bu' \
            else self.event_value_id

    def _assert_authority(self):
        if not (self.env.user.has_group(
                'beast_proc_core.group_role_business_approver')
                or self.env.user.has_group(
                    'beast_proc_core.group_beast_admin')):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Access decisions belong to the Business Approver '
                         'role.'),
                required_action=_('Route the decision to a Business '
                                  'Approver / administrator.'),
                owner=_('Business Approver'),
                reference=self.reference)

    def action_submit(self):
        for rec in self:
            if rec.state != 'draft':
                continue
            if not rec._target():
                self.env['beast.error.code'].raise_error(
                    'MDM-001',
                    reason=_('The request names no BU / Event to access.'),
                    required_action=_('Pick the target, then submit.'),
                    reference=rec.reference)
            rec.state = 'review'
            rec._audit('ACC-SUBMIT', _('Access requested for %s to %s: %s')
                       % (rec.user_id.name, rec._target().display_name,
                          rec.justification))
        return True

    def action_grant(self):
        for rec in self:
            if rec.state != 'review':
                continue
            rec._assert_authority()
            target = rec._target()
            target.sudo().write(
                {'beast_allowed_user_ids': [(4, rec.user_id.id)]})
            rec.write({'state': 'granted',
                       'decided_by_id': self.env.uid,
                       'decided_at': fields.Datetime.now()})
            rec._audit('ACC-GRANT', _('Access GRANTED to %s for %s by %s')
                       % (rec.user_id.name, target.display_name,
                          self.env.user.name))
            self.env['beast.notification.rule'].sudo().fire(
                'ACC-GRANTED', rec,
                body=_('Access to %s granted for %s.')
                % (target.display_name, rec.user_id.name))
        return True

    def action_revoke(self):
        for rec in self:
            if rec.state != 'granted':
                continue
            rec._assert_authority()
            target = rec._target()
            target.sudo().write(
                {'beast_allowed_user_ids': [(3, rec.user_id.id)]})
            rec.write({'state': 'revoked',
                       'decided_by_id': self.env.uid,
                       'decided_at': fields.Datetime.now()})
            rec._audit('ACC-REVOKE', _('Access REVOKED from %s for %s by %s')
                       % (rec.user_id.name, target.display_name,
                          self.env.user.name))
        return True

    def action_reject(self):
        for rec in self:
            if rec.state != 'review':
                continue
            rec._assert_authority()
            if not (rec.rejection_reason or '').strip():
                self.env['beast.error.code'].raise_error(
                    'MDM-001',
                    reason=_('Rejection requires a reason.'),
                    required_action=_('Fill "Rejection Reason", then '
                                      'reject.'),
                    reference=rec.reference)
            rec.write({'state': 'rejected',
                       'decided_by_id': self.env.uid,
                       'decided_at': fields.Datetime.now()})
            rec._audit('ACC-REJECT', rec.rejection_reason)
        return True

    def _audit(self, action_code, reason):
        self.ensure_one()
        self.env['beast.audit.event'].sudo().log(
            self._name, self.id, action_code, reason=reason)
        self.message_post(body=reason)


class HrDepartmentAccess(models.Model):
    _inherit = 'hr.department'

    beast_allowed_user_ids = fields.Many2many(
        'res.users', 'beast_department_access_rel', 'department_id',
        'user_id', string='BEAST Access List',
        help="NON-EMPTY list = the BU is access-controlled: only listed "
             "users can submit purchase requests against it (grants come "
             "from beast.access.request). Empty = open to everyone "
             "(default).")


class AnalyticAccountAccess(models.Model):
    _inherit = 'account.analytic.account'

    beast_allowed_user_ids = fields.Many2many(
        'res.users', 'beast_analytic_access_rel', 'account_id', 'user_id',
        string='BEAST Access List',
        help="NON-EMPTY list = the value (e.g. an Event) is "
             "access-controlled at PR submission. Empty = open (default).")
