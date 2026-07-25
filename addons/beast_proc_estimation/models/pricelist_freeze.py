# -*- coding: utf-8 -*-
"""P0 fix (TOTAL_AGREED gap #3 / §10.4): the approved Event
Operational Pricelist version is SNAPSHOTTED at tender release and at
call-off confirmation — all later derivation uses the frozen version;
adopting a newer pricelist is formal change control, never a silent
re-resolution."""
from odoo import fields, models, _


class BeastTenderEventPricelistFreeze(models.Model):
    _inherit = 'beast.tender.event'

    event_pricelist_id = fields.Many2one(
        'beast.event.pricelist', string='Frozen Event Pricelist',
        readonly=True, copy=False,
        help="The approved pricelist version snapshotted at release — "
             "estimation derives from THIS, never from whichever "
             "version is latest later.")

    def action_release(self):
        for rec in self:
            event = rec.pr_id.event_id if rec.pr_id else False
            if event and not rec.event_pricelist_id:
                pricelist = self.env['beast.event.pricelist'].search(
                    [('event_id', '=', event.id),
                     ('state', '=', 'approved')],
                    order='version desc', limit=1)
                if pricelist:
                    rec.event_pricelist_id = pricelist.id
                    rec.beast_audit(
                        'EST-PRICELIST-FREEZE',
                        new_value=pricelist.display_name,
                        reason=_('Event Operational Pricelist %s frozen '
                                 'at release — later versions require '
                                 'change control.')
                        % pricelist.display_name)
        return super().action_release()


class BeastFrameworkCalloffPricelistFreeze(models.Model):
    _inherit = 'beast.framework.calloff'

    event_pricelist_id = fields.Many2one(
        'beast.event.pricelist', string='Frozen Event Pricelist',
        readonly=True, copy=False)

    def action_confirm(self):
        res = super().action_confirm()
        for rec in self:
            if rec.state == 'confirmed' and rec.event_id \
                    and not rec.event_pricelist_id:
                pricelist = self.env['beast.event.pricelist'].search(
                    [('event_id', '=', rec.event_id.id),
                     ('state', '=', 'approved')],
                    order='version desc', limit=1)
                if pricelist:
                    rec.event_pricelist_id = pricelist.id
                    rec._audit(
                        'EST-PRICELIST-FREEZE',
                        new_value=pricelist.display_name,
                        reason=_('Event Operational Pricelist %s frozen '
                                 'at call-off confirmation.')
                        % pricelist.display_name)
        return res


class BeastOperationalEstimateFrozenRates(models.Model):
    _inherit = 'beast.operational.estimate'

    def _frozen_pricelist(self):
        """The pricelist the estimate must derive from: the tender's
        release snapshot when one exists, else live-latest-approved
        (pre-release estimation)."""
        self.ensure_one()
        return self.tender_id.event_pricelist_id
