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
        # Guardians get an SLA-tracked worklist task (beast.task is a
        # mail.thread; activities cannot target res.users — not a thread).
        rules = self.env['beast.guardian.rule'].sudo().search([('active', '=', True)])
        for user in rules.mapped('guardian_user_ids'):
            self.env['beast.task'].sudo().create({
                'name': _('AUDIT CHAIN VERIFICATION FAILED'),
                'assignee_id': user.id,
                'model_name': 'beast.audit.event',
                'res_id': 0,
                'description': _('Hash-chain verification failed for: %s. A breach '
                                 'register entry has been created (ZBRE01).') % detail,
            })
        return res
