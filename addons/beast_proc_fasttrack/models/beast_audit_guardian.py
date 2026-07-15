# -*- coding: utf-8 -*-
"""Guardian integration with the core audit chain verification (additive).

Core's daily cron re-verifies every hash chain and calls
``_raise_guardian_alert`` on mismatch (until now: administrators only).
This override keeps the core behaviour (``super()`` first) and ADDS:

* a breach register entry (ZBRE01) — chain corruption is a breach, and
* a warning activity to every user of every ACTIVE Guardian rule —
  chain integrity is everyone's emergency.
"""
from odoo import models, _


class BeastAuditEvent(models.Model):
    _inherit = 'beast.audit.event'

    def _raise_guardian_alert(self, failures):
        res = super()._raise_guardian_alert(failures)
        detail = ', '.join('%s#%s' % f for f in failures[:20])
        self.env['beast.breach.register'].sudo().log_breach(
            'other', 'beast.audit.event', 0,
            _('Audit hash-chain verification failed for: %s. Possible tampering — '
              'investigate immediately.') % detail,
            severity='high')
        warning_type = self.env.ref('mail.mail_activity_data_warning')
        user_model_id = self.env['ir.model']._get_id('res.users')
        rules = self.env['beast.guardian.rule'].sudo().search([('active', '=', True)])
        for user in rules.mapped('guardian_user_ids'):
            self.env['mail.activity'].sudo().create({
                'res_model_id': user_model_id,
                'res_id': user.id,
                'activity_type_id': warning_type.id,
                'user_id': user.id,
                'summary': _('AUDIT CHAIN VERIFICATION FAILED'),
                'note': _('Hash-chain verification failed for: %s. A breach register '
                          'entry has been created (ZBRE01).') % detail,
            })
        return res
