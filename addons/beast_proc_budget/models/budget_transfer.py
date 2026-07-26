# -*- coding: utf-8 -*-
"""Budget transfers — move budget authority between dimension signatures
WITHIN one GL (TOTAL_AGREED §7.6 / P0.3).

The in-context shortfall remedy: the blocked clearance's exact line is the
FIXED destination; FP&A picks a same-GL SOURCE, the transfer posts, and
the same transaction is automatically re-checked and reserved.

Controls:
* Only the FP&A / Budget Approver role (or a BEAST administrator) executes.
* Same budget version only; a transfer never crosses fiscal years silently.
* Source and destination must carry the SAME GL — different-GL movement is
  a separate Finance process, never this flow.
* Only FREE money moves: source availability (amount minus active
  reservations) must cover the transfer — committed funds never move.
* Row-locked posting; immutable before/after balances; executed transfers
  are frozen (reversal = a new opposite transfer).
* Reason mandatory; both lines and the transfer itself are audited
  (BUD-TRANSFER / BUD-TRANSFER-OUT / BUD-TRANSFER-IN); the automatic
  re-check audits BUD-RECHECK.
"""
from odoo import api, fields, models, _
from odoo.tools import float_compare

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError

TRANSFER_STATES = [
    ('draft', 'Draft'),
    ('done', 'Done'),
    ('cancelled', 'Cancelled'),
]


class BeastBudgetTransfer(models.Model):
    _name = 'beast.budget.transfer'
    _description = 'BEAST PROC Budget Transfer (line to line)'
    _inherit = ['beast.authority.mixin']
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
    # immutable posting evidence (§7.6): line budget amounts around the move
    source_before = fields.Monetary(
        readonly=True, currency_field='currency_id',
        string='Source Before')
    source_after = fields.Monetary(
        readonly=True, currency_field='currency_id', string='Source After')
    dest_before = fields.Monetary(
        readonly=True, currency_field='currency_id',
        string='Destination Before')
    dest_after = fields.Monetary(
        readonly=True, currency_field='currency_id',
        string='Destination After')
    # in-context re-check (§7.6): the blocked clearance this transfer funds —
    # after posting, the SAME transaction re-clears automatically against
    # the destination's signature
    recheck_model = fields.Char(
        string='Re-check Model', readonly=True,
        help="Model of the blocked transaction to re-clear after posting.")
    recheck_res_id = fields.Integer(
        string='Re-check Record', readonly=True)
    recheck_amount = fields.Monetary(
        currency_field='currency_id', string='Re-check Amount',
        help="The full clearance amount re-checked after posting "
             "(all-or-nothing, as always).")

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('reference') or vals['reference'] == _('New'):
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'beast.budget.transfer') or _('New')
        return super().create(vals_list)

    def _check_authority(self):
        if not self._beast_user_in_authority(
                'beast_proc_core.group_role_budget_approver',
                param_key='budget.transfer'):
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
            cross_gl = (rec.source_line_id.gl_account_id
                        != rec.dest_line_id.gl_account_id)
            if cross_gl:
                # S1g (user ruling 2026-07-26, supersedes the same-GL-
                # only block): budget MAY move across GLs, but the
                # destination budget RE-FORMS under the destination
                # GL's dimension rules — every dimension that GL's
                # governed configuration mandates must be set on the
                # destination line before the posting.
                dest = rec.dest_line_id
                if not dest.gl_account_id:
                    Error.raise_error(
                        'BUD-001',
                        reason=_('A cross-GL transfer needs a GL-keyed '
                                 'destination line — the destination '
                                 'carries none.'),
                        required_action=_('Pick/create the destination '
                                          'under its GL.'),
                        reference=rec.reference)
                mandated = self.env[
                    'beast.budget.line']._gl_mandatory_levels(
                    dest.gl_account_id)
                missing = [
                    name for level, name in sorted(mandated.items())
                    if not dest['analytic_account_ids_level_%d' % level]]
                if missing:
                    Error.raise_error(
                        'BUD-001',
                        reason=_('CROSS-GL transfer: the destination '
                                 'budget re-forms under GL %s, whose '
                                 'configuration mandates %d '
                                 'dimension(s) the destination line '
                                 'does not carry: %s.')
                        % (dest.gl_account_id.display_name,
                           len(missing), ', '.join(missing)),
                        required_action=_('Set the mandated dimension '
                                          'values on the destination '
                                          'budget line per the GL\'s '
                                          'configuration, then '
                                          'execute.'),
                        owner=_('FP&A Reviewer / Budget Approver'),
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
            # row-lock BOTH lines before reading balances — genuinely
            # parallel transfers/reservations serialize onto this
            # arithmetic (§7.6 atomic, row-locked posting)
            self.env.cr.execute(
                'SELECT id FROM beast_budget_line WHERE id IN %s FOR UPDATE',
                (tuple({rec.source_line_id.id, rec.dest_line_id.id}),))
            rec.source_line_id.invalidate_cache(
                ['amount', 'reserved_amount', 'available_amount'],
                (rec.source_line_id + rec.dest_line_id).ids)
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
                       'executed_at': fields.Datetime.now(),
                       'source_before': src_before,
                       'source_after': src_before - rec.amount,
                       'dest_before': dst_before,
                       'dest_after': dst_before + rec.amount})
            note = _('%s %.2f moved from "%s" to "%s" by %s. Reason: %s') % (
                rec.currency_id.name, rec.amount, rec.source_line_id.name,
                rec.dest_line_id.name, self.env.user.name, rec.reason)
            if cross_gl:
                note += _(' CROSS-GL: %s -> %s — the destination budget '
                          're-formed under the destination GL\'s '
                          'mandated dimensions.') % (
                    rec.source_line_id.gl_account_id.code,
                    rec.dest_line_id.gl_account_id.code)
            Audit.log(rec._name, rec.id,
                      'BUD-TRANSFER-XGL' if cross_gl else 'BUD-TRANSFER',
                      reason=note, evidence_ref=rec.reference,
                      guardian_flag=cross_gl or None,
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
            rec._recheck_clearance()
        return True

    def _recheck_clearance(self):
        """§7.6: after posting, the SAME blocked transaction re-checks
        automatically and creates its single reservation. The clearance
        coordinates derive from the DESTINATION line — it carries the
        financial signature, so the recheck can never drift to another
        budget. Runs in the posting transaction (atomic); a still-blocked
        recheck audits BUD-RECHECK without voiding the posted transfer."""
        self.ensure_one()
        if not (self.recheck_model and self.recheck_res_id
                and self.recheck_model in self.env):
            return False
        record = self.env[self.recheck_model].browse(self.recheck_res_id)
        if not record.exists():
            return False
        dest = self.dest_line_id
        level_values = {}
        for level in self.env['beast.budget.line']._get_key_levels():
            value = getattr(
                dest, 'analytic_account_ids_level_%d' % level, False)
            if value:
                level_values[level] = value
        amount = self.recheck_amount or 0.0
        Audit = self.env['beast.audit.event']
        try:
            with self.env.cr.savepoint():
                reservation = self.env['beast.budget.reservation'].clear_for(
                    record, amount,
                    gl_account=dest.gl_account_id or None,
                    org_unit_ref=dest.org_unit_ref or None,
                    level_values=level_values or None)
        except BeastProcError as exc:
            Audit.log(
                self.recheck_model, self.recheck_res_id, 'BUD-RECHECK',
                reason=_('Automatic re-check after transfer %s did NOT '
                         'clear: %s') % (self.reference, exc),
                new_value='blocked', evidence_ref=self.reference)
            return False
        # rule 5: the recheck may clear PER LINE — one reservation each
        Audit.log(
            self.recheck_model, self.recheck_res_id, 'BUD-RECHECK',
            reason=_('Automatic re-check after transfer %s cleared '
                     '%d reservation(s) [%s] totalling %s %.2f.')
            % (self.reference, len(reservation),
               ', '.join(reservation.mapped('reference')),
               self.currency_id.name,
               sum(reservation.mapped('amount'))),
            new_value='cleared',
            evidence_ref=', '.join(reservation.mapped('reference'))[:64])
        return reservation

    def write(self, vals):
        """Executed transfers are FROZEN posting evidence (§7.6): the
        immutable before/after balances and coordinates never change; a
        reversal is a NEW transfer in the opposite direction."""
        for rec in self:
            if rec.state == 'done':
                self.env['beast.error.code'].raise_error(
                    'BUD-001',
                    reason=_('Transfer %s is executed — posted transfers '
                             'are immutable evidence.') % rec.reference,
                    required_action=_('Create the opposite transfer to '
                                      'reverse it.'),
                    reference=rec.reference)
        return super().write(vals)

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
