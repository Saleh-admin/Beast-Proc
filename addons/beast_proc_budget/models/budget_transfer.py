# -*- coding: utf-8 -*-
"""Budget transfers — move budget LINE TO LINE inside a version.

The point of the partial-match finder: when a request's coordinates only
partially match the funded line, FP&A doesn't dead-end — they MOVE budget
between lines (governed, audited, availability-aware) and clear again.

Controls:
* Only the FP&A / Budget Approver role (or a BEAST administrator) executes.
* Same budget version only; a transfer never crosses fiscal years silently.
* Only FREE money moves: source availability (amount minus active
  reservations) must cover the transfer — committed funds never move.
* Reason mandatory; both lines and the transfer itself are audited
  (BUD-TRANSFER / BUD-TRANSFER-OUT / BUD-TRANSFER-IN).
"""
from odoo import api, fields, models, _
from odoo.tools import float_compare

TRANSFER_STATES = [
    ('draft', 'Draft'),
    ('done', 'Done'),
    ('cancelled', 'Cancelled'),
]


class BeastBudgetTransfer(models.Model):
    _name = 'beast.budget.transfer'
    _description = 'BEAST PROC Budget Transfer (line to line)'
    _order = 'id desc'
    _rec_name = 'reference'

    reference = fields.Char(
        readonly=True, copy=False, default=lambda self: _('New'), index=True)
    version_id = fields.Many2one(
        'beast.budget.version', required=True, string='Budget Version',
        default=lambda self: self.env['beast.budget.version'].search(
            [('company_id', '=', self.env.company.id),
             ('state', '=', 'active')], limit=1))
    company_id = fields.Many2one(
        related='version_id.company_id', store=True, readonly=True)
    currency_id = fields.Many2one(
        related='version_id.currency_id', string='Currency', readonly=True)
    source_line_id = fields.Many2one(
        'beast.budget.line', required=True, string='From Line',
        domain="[('version_id', '=', version_id)]")
    dest_line_id = fields.Many2one(
        'beast.budget.line', required=True, string='To Line',
        domain="[('version_id', '=', version_id)]")
    source_available = fields.Monetary(
        related='source_line_id.available_amount', readonly=True,
        currency_field='currency_id', string='Source Available')
    dest_available = fields.Monetary(
        related='dest_line_id.available_amount', readonly=True,
        currency_field='currency_id', string='Destination Available')
    amount = fields.Monetary(
        required=True, currency_field='currency_id',
        string='Transfer Amount')
    reason = fields.Text(
        help="Why the budget moves — mandatory at execution, audited.")
    state = fields.Selection(
        TRANSFER_STATES, default='draft', required=True, index=True)
    executed_by_id = fields.Many2one('res.users', readonly=True)
    executed_at = fields.Datetime(readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('reference') or vals['reference'] == _('New'):
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'beast.budget.transfer') or _('New')
        return super().create(vals_list)

    def _check_authority(self):
        if self.env.su:
            return
        user = self.env.user
        if not (user.has_group('beast_proc_core.group_role_budget_approver')
                or user.has_group('beast_proc_core.group_beast_admin')):
            self.env['beast.error.code'].raise_error(
                'BUD-001',
                reason=_('Budget transfers are an FP&A action: only the '
                         'Budget Approver role (or a BEAST administrator) '
                         'moves budget between lines.'),
                required_action=_('Route the transfer to FP&A.'),
                owner=_('FP&A Reviewer / Budget Approver'))

    def action_execute(self):
        Error = self.env['beast.error.code']
        Audit = self.env['beast.audit.event']
        for rec in self:
            rec._check_authority()
            if rec.state != 'draft':
                Error.raise_error(
                    'BUD-001',
                    reason=_('Transfer %s is already %s — transfers execute '
                             'exactly once.') % (rec.reference, rec.state),
                    reference=rec.reference)
            if rec.source_line_id == rec.dest_line_id:
                Error.raise_error(
                    'BUD-001',
                    reason=_('Source and destination are the same budget '
                             'line — nothing to move.'),
                    required_action=_('Pick two different lines.'),
                    reference=rec.reference)
            if (rec.source_line_id.version_id != rec.version_id
                    or rec.dest_line_id.version_id != rec.version_id):
                Error.raise_error(
                    'BUD-001',
                    reason=_('Both lines must belong to budget version %s — '
                             'a transfer never crosses versions.')
                    % rec.version_id.code,
                    reference=rec.reference)
            if rec.version_id.state != 'active':
                Error.raise_error(
                    'BUD-001',
                    reason=_('Budget version %s is %s: transfers only move '
                             'money inside the ACTIVE version.')
                    % (rec.version_id.code, rec.version_id.state),
                    required_action=_('Activate the version (ZBUD01) or '
                                      'work in the active one.'),
                    reference=rec.reference)
            rounding = rec.currency_id.rounding or 0.01
            if float_compare(rec.amount, 0.0,
                             precision_rounding=rounding) <= 0:
                Error.raise_error(
                    'BUD-001',
                    reason=_('The transfer amount must be positive.'),
                    reference=rec.reference)
            if not (rec.reason or '').strip():
                Error.raise_error(
                    'THR-001',
                    reason=_('Moving budget between lines requires a '
                             'documented reason.'),
                    required_action=_('State why the budget moves.'),
                    reference=rec.reference)
            if float_compare(rec.source_line_id.available_amount, rec.amount,
                             precision_rounding=rounding) < 0:
                Error.raise_error(
                    'BUD-001',
                    reason=_('Only FREE budget moves: line "%s" has %s %.2f '
                             'available (reservations never move) but the '
                             'transfer asks for %s %.2f.')
                    % (rec.source_line_id.name, rec.currency_id.name,
                       rec.source_line_id.available_amount,
                       rec.currency_id.name, rec.amount),
                    required_action=_('Lower the amount or release '
                                      'reservations first.'),
                    reference=rec.reference)
            src_before = rec.source_line_id.amount
            dst_before = rec.dest_line_id.amount
            rec.source_line_id.amount = src_before - rec.amount
            rec.dest_line_id.amount = dst_before + rec.amount
            rec.write({'state': 'done',
                       'executed_by_id': self.env.uid,
                       'executed_at': fields.Datetime.now()})
            note = _('%s %.2f moved from "%s" to "%s" by %s. Reason: %s') % (
                rec.currency_id.name, rec.amount, rec.source_line_id.name,
                rec.dest_line_id.name, self.env.user.name, rec.reason)
            Audit.log(rec._name, rec.id, 'BUD-TRANSFER',
                      reason=note, evidence_ref=rec.reference,
                      new_value='done')
            Audit.log(rec.source_line_id._name, rec.source_line_id.id,
                      'BUD-TRANSFER-OUT', reason=note,
                      old_value='%.2f' % src_before,
                      new_value='%.2f' % rec.source_line_id.amount,
                      evidence_ref=rec.reference)
            Audit.log(rec.dest_line_id._name, rec.dest_line_id.id,
                      'BUD-TRANSFER-IN', reason=note,
                      old_value='%.2f' % dst_before,
                      new_value='%.2f' % rec.dest_line_id.amount,
                      evidence_ref=rec.reference)
        return True

    def action_cancel(self):
        for rec in self:
            if rec.state == 'done':
                self.env['beast.error.code'].raise_error(
                    'BUD-001',
                    reason=_('Transfer %s is executed — an executed transfer '
                             'is reversed by a NEW transfer in the opposite '
                             'direction, never deleted.') % rec.reference,
                    required_action=_('Create the opposite transfer.'),
                    reference=rec.reference)
            rec.state = 'cancelled'
        return True
