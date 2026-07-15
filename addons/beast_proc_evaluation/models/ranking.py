# -*- coding: utf-8 -*-
"""Combined ranking lines (flow 9.9) — no black-box scoring.

Every line carries ``calculation_basis``: the human-readable formula
trace (weights, normalization inputs, arithmetic) so the ranking always
reconciles by hand. Price normalization can be manually overridden by a
commercial evaluator, but ONLY with documented assumptions
(``price_notes`` mandatory — ATT-001); the engine then respects the
override and says so in the basis.
"""
from odoo import api, fields, models, _


class BeastRankingLine(models.Model):
    _name = 'beast.ranking.line'
    _description = 'BEAST PROC Combined Ranking Line'
    _order = 'evaluation_id, qualified desc, rank, id'

    evaluation_id = fields.Many2one(
        'beast.evaluation', required=True, ondelete='cascade', index=True)
    invitation_id = fields.Many2one(
        'beast.vendor.invitation', string='Bidder', required=True,
        ondelete='restrict', index=True)
    vendor_name = fields.Char(
        related='invitation_id.vendor_profile_id.partner_id.name',
        string='Vendor', readonly=True)
    technical_score = fields.Float(readonly=True)
    commercial_score = fields.Float(readonly=True)
    combined_score = fields.Float(readonly=True)
    rank = fields.Integer(
        readonly=True,
        help="1 = best combined score among technically qualified "
             "bidders; 0 = not ranked (not technically qualified).")
    qualified = fields.Boolean(
        readonly=True, string='Technically Qualified')
    calculation_basis = fields.Text(
        readonly=True,
        help="Human-readable formula trace: weights, normalization "
             "inputs and arithmetic — mandatory (AC: no black-box "
             "scoring).")
    currency_id = fields.Many2one(
        'res.currency', default=lambda self: self.env.company.currency_id)
    normalized_price = fields.Monetary(
        currency_field='currency_id',
        help="Normalized bid price. Defaults to the configured price "
             "field of the opened commercial response; a manual override "
             "requires documented assumptions in the price notes.")
    price_notes = fields.Text(
        help="Normalization assumptions (currency, taxes, optional items, "
             "exclusions, TCO adjustments) — mandatory when the "
             "normalized price is manually overridden.")
    price_override = fields.Boolean(
        readonly=True, copy=False,
        help="The normalized price was manually overridden (documented "
             "in the price notes); the ranking engine respects it.")

    _sql_constraints = [
        ('evaluation_invitation_uniq', 'unique(evaluation_id, invitation_id)',
         'One ranking line per bidder per evaluation.'),
    ]

    def name_get(self):
        return [(rec.id, '%s — %s (#%s)' % (
            rec.evaluation_id.tender_id.reference, rec.vendor_name,
            rec.rank or _('unranked'))) for rec in self]

    @api.constrains('calculation_basis')
    def _check_basis(self):
        for rec in self:
            if not (rec.calculation_basis or '').strip():
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('a ranking line without its calculation '
                             'basis is black-box scoring — forbidden.'),
                    required_action=_('Recompute the ranking through the '
                                      'evaluation action (the engine '
                                      'writes the full basis).'),
                    owner=_('Committee Chairperson'),
                    reference=rec.evaluation_id.tender_id.reference)

    def write(self, vals):
        if ('normalized_price' in vals
                and not self.env.context.get('beast_ranking_engine')):
            for rec in self:
                notes = vals.get('price_notes', rec.price_notes)
                if not (notes or '').strip():
                    self.env['beast.error.code'].raise_error(
                        'ATT-001',
                        reason=_('a manual normalization override requires '
                                 'documented assumptions — the price notes '
                                 'are empty.'),
                        required_action=_('Document the normalization '
                                          'assumptions in the price notes, '
                                          'then override.'),
                        owner=_('Commercial Evaluator'),
                        reference=rec.evaluation_id.tender_id.reference)
            vals = dict(vals, price_override=True)
            for rec in self:
                self.env['beast.audit.event'].log(
                    rec.evaluation_id._name, rec.evaluation_id.id,
                    'EVA-NORMALIZE',
                    old_value=str(rec.normalized_price),
                    new_value=str(vals['normalized_price']),
                    reason=_('Manual price normalization override for %s. '
                             'Assumptions: %s')
                           % (rec.vendor_name,
                              vals.get('price_notes', rec.price_notes)))
        return super().write(vals)
