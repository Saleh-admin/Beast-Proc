# -*- coding: utf-8 -*-
"""R3.3 — the MSA call-off still carries the Event Operational Addendum
(spec §10): coverage never suppresses Event operational requirements.
The applicability resolution FREEZES at call-off creation; completion
is recorded as a governed, audited act (the vendor-facing completion
flow arrives with the R4 typed layer — this is the control point it
will discharge)."""
from odoo import api, fields, models, _


class BeastFrameworkCalloff(models.Model):
    _inherit = 'beast.framework.calloff'

    addendum_required = fields.Boolean(
        readonly=True, copy=False,
        help="Frozen at creation from the Event Profile × Spend Pool "
             "matrix — an MSA call-off can still require the Event "
             "Operational Addendum (spec §10).")
    addendum_template_id = fields.Many2one(
        'beast.operational.addendum', string='Addendum Template',
        readonly=True, copy=False,
        help="The PUBLISHED template version frozen at creation.")
    addendum_resolution_note = fields.Text(
        readonly=True, copy=False,
        help="Why the addendum applies / does not apply — every "
             "resolution records its reason (acceptance #12).")
    addendum_completed = fields.Boolean(
        readonly=True, copy=False, tracking=True,
        help="The supplier's completed Event Operational Addendum is on "
             "file — recorded through the audited action, gates PO "
             "issuance while missing.")

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._freeze_addendum_applicability()
        return records

    def _freeze_addendum_applicability(self):
        Matrix = self.env['beast.addendum.applicability']
        for rec in self:
            first_line = rec.line_ids[:1]
            pool = first_line.pr_line_id.spend_pool_id
            res = Matrix.resolve(rec.pr_id.event_id, pool)
            rec.write({
                'addendum_required': res['required'],
                'addendum_template_id': res['template'].id or False,
                'addendum_resolution_note': res['reason'],
            })
            if res['required']:
                rec._audit(
                    'TND-ADDENDUM-FREEZE',
                    new_value=res['template'].display_name or '-',
                    reason=_('Addendum applicability frozen on %s: %s')
                    % (rec.reference, res['reason']))

    def action_mark_addendum_complete(self):
        for rec in self:
            if not rec.addendum_required:
                continue
            if not rec._beast_user_in_authority(
                    'beast_proc_core.group_role_buyer',
                    param_key='tender.calloff_addendum_complete'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Recording addendum completion requires the '
                             'Procurement Buyer role.'),
                    required_action=_('Route to the assigned buyer with '
                                      'the supplier\'s completed '
                                      'addendum.'),
                    owner=_('Procurement Buyer'),
                    reference=rec.reference)
            rec.write({'addendum_completed': True})
            rec._audit(
                'TND-ADDENDUM-COMPLETE', new_value='completed',
                reason=_('Supplier\'s Event Operational Addendum recorded '
                         'complete on %s (template %s).')
                % (rec.reference,
                   rec.addendum_template_id.display_name or '-'))
        return True
