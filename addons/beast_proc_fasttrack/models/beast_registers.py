# -*- coding: utf-8 -*-
"""Exception & Breach registers (Ticket §10.3, ZEXC01/ZBRE01).

Entries are created AUTOMATICALLY by the platform — Fast Track activation
feeds the exception register here; route deviations feed it from sourcing;
audit chain-verification failures feed the breach register. Registers are
append-only-ish: only BEAST administrators may delete a row.
"""
from odoo import api, fields, models, _

SEVERITIES = [('low', 'Low'), ('medium', 'Medium'), ('high', 'High')]
REGISTER_STATES = [('open', 'Open'), ('reviewed', 'Reviewed'), ('closed', 'Closed')]


class BeastRegisterMixin(models.AbstractModel):
    """Common shape of the oversight registers (identification, severity,
    review lifecycle, delete protection)."""
    _name = 'beast.register.mixin'
    _description = 'BEAST PROC Oversight Register Mixin'

    name = fields.Char(string='Description (short)', compute='_compute_name', store=True)
    model_name = fields.Char(string='Related Model', index=True)
    res_id = fields.Integer(string='Related Record', index=True)
    description = fields.Text(required=True)
    severity = fields.Selection(SEVERITIES, default='medium', required=True, index=True)
    state = fields.Selection(REGISTER_STATES, default='open', required=True, index=True)
    reviewed_by_id = fields.Many2one('res.users', readonly=True)
    reviewed_at = fields.Datetime(readonly=True)
    review_note = fields.Text()
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    @api.depends('description')
    def _compute_name(self):
        for rec in self:
            rec.name = (rec.description or '')[:80]

    def action_mark_reviewed(self):
        for rec in self:
            if rec.state != 'open':
                continue
            rec.write({
                'state': 'reviewed',
                'reviewed_by_id': self.env.uid,
                'reviewed_at': fields.Datetime.now(),
            })
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'GDN-REG-REVIEW',
                reason=rec.review_note or _('Register entry reviewed'),
                guardian_flag=True)
        return True

    def action_close_entry(self):
        for rec in self:
            if not rec.review_note:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Closing a register entry requires a review note.'),
                    required_action=_('Record the outcome / corrective action first.'),
                    owner=_('BEAST PROC Guardian'),
                    reference=rec.display_name)
            rec.write({
                'state': 'closed',
                'reviewed_by_id': rec.reviewed_by_id.id or self.env.uid,
                'reviewed_at': rec.reviewed_at or fields.Datetime.now(),
            })
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'GDN-REG-CLOSE',
                reason=rec.review_note, guardian_flag=True)
        return True

    def unlink(self):
        """Registers are evidence: only a BEAST administrator may delete."""
        if not self.env.su and not self.env.user.has_group('beast_proc_core.group_beast_admin'):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Register entries are oversight evidence and cannot be deleted.'),
                required_action=_('Review and close the entry instead. Deletion is '
                                  'restricted to BEAST administrators.'),
                owner=_('System Administrator'))
        return super().unlink()


class BeastExceptionRegister(models.Model):
    # merge plan 7.2: structured field groups appended below the kind
    _name = 'beast.exception.register'
    _description = 'BEAST PROC Exception Register (ZEXC01)'
    _inherit = 'beast.register.mixin'
    _order = 'id desc'

    category = fields.Selection([
        ('policy', 'Policy'),
        ('process', 'Process'),
        ('data', 'Data / Master Data'),
        ('integration', 'Integration'),
        ('authority', 'Authority / DoA'),
    ], help="Structured classification of the exception (merge plan 7.2).")
    root_cause = fields.Text(
        help="What actually caused the exception — filled at review.")
    remediation = fields.Text(
        help="The corrective/preventive action agreed at review.")
    remediation_target_date = fields.Date(
        help="When the remediation must be demonstrably done.")
    kind = fields.Selection([
        ('fast_track', 'Fast Track'),
        ('override', 'Override'),
        ('deviation', 'Route Deviation'),
        ('threshold_exception', 'Threshold Exception'),
        ('other', 'Other'),
    ], required=True, default='other', index=True)

    @api.model
    def log_exception(self, kind, model_name, res_id, description, severity='medium'):
        """Single entry point other modules call (route deviation, overrides...).
        Never silent: every entry also lands in the audit trail."""
        entry = self.sudo().create({
            'kind': kind,
            'model_name': model_name,
            'res_id': res_id,
            'description': description,
            'severity': severity,
        })
        self.env['beast.audit.event'].log(
            model_name, res_id, 'GDN-EXC-LOG',
            reason=description, new_value=kind, guardian_flag=True,
            fast_track=(kind == 'fast_track'))
        return entry


class BeastBreachRegister(models.Model):
    _name = 'beast.breach.register'
    _description = 'BEAST PROC Breach Register (ZBRE01)'
    _inherit = 'beast.register.mixin'
    _order = 'id desc'

    breach_type = fields.Selection([
        ('policy', 'Policy'),
        ('sod', 'Segregation of Duties'),
        ('envelope', 'Envelope Integrity'),
        ('other', 'Other'),
    ], required=True, default='other', index=True)

    @api.model
    def log_breach(self, breach_type, model_name, res_id, description, severity='high'):
        entry = self.sudo().create({
            'breach_type': breach_type,
            'model_name': model_name,
            'res_id': res_id,
            'description': description,
            'severity': severity,
        })
        self.env['beast.audit.event'].log(
            model_name, res_id, 'GDN-BREACH-LOG',
            reason=description, new_value=breach_type, guardian_flag=True)
        return entry
