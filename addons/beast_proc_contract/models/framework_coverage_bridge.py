# -*- coding: utf-8 -*-
"""Juro ↔ framework-coverage mapping (third-batch item 3).

The Juro integration already exists (webhook → ``juro.contract`` →
``beast.contract.index`` through the admin-editable status map). What was
missing is the bridge to sourcing: a SIGNED Juro contract marked as a
FRAMEWORK AGREEMENT now derives/refreshes its ``beast.framework.coverage``
row automatically, so the route engine's framework-priority recommendation
runs off signed contracts instead of hand-kept master data.

Mapping (index → coverage): vendor, company, validity window, ceiling,
currency; categories derive from the governed PR's catalogue lines (the
same derivation the route engine uses). Idempotent: the coverage row is
keyed by its source contract; every Juro re-sync updates it in place.
Derivation NEVER blocks the status sync — incomplete contracts get a
chatter note and retry on the next sync."""
from odoo import api, fields, models, _


class BeastFrameworkCoverage(models.Model):
    _inherit = 'beast.framework.coverage'

    contract_index_id = fields.Many2one(
        'beast.contract.index', string='Source Contract', readonly=True,
        index=True, copy=False,
        help="Signed Juro framework contract this coverage row was derived "
             "from — derived rows refresh on every Juro sync.")


class BeastContractIndex(models.Model):
    _inherit = 'beast.contract.index'

    agreement_type = fields.Selection([
        ('one_off', 'One-off Contract'),
        ('framework', 'Framework Agreement'),
    ], default='one_off', required=True, tracking=True,
        help="Framework agreements derive a beast.framework.coverage row "
             "the moment Juro reports them SIGNED — the sourcing route "
             "engine then recommends call-offs against them.")
    framework_coverage_id = fields.Many2one(
        'beast.framework.coverage', string='Framework Coverage',
        readonly=True, copy=False,
        help="The coverage row derived from this signed framework "
             "agreement.")

    @api.onchange('framework')
    def _onchange_framework_trigger(self):
        for rec in self:
            if rec.framework and rec.agreement_type == 'one_off':
                rec.agreement_type = 'framework'

    def _sync_from_juro(self):
        res = super()._sync_from_juro()
        for rec in self.sudo():
            if rec.agreement_type == 'framework' \
                    and rec.state in ('signed', 'active'):
                rec._upsert_framework_coverage()
        return res

    def _derived_categories(self):
        """Comma-separated distinct catalogue categories of the governed
        PR's lines — the exact key format the route engine and vendor
        profiles use."""
        self.ensure_one()
        seen, result = set(), []
        for line in self.pr_id.line_ids:
            cat = line.catalogue_item_id.category or False
            if cat and cat not in seen:
                seen.add(cat)
                result.append(cat)
        return ', '.join(result)

    def _upsert_framework_coverage(self):
        self.ensure_one()
        Coverage = self.env['beast.framework.coverage'].sudo()
        missing = []
        if not self.vendor_profile_id:
            missing.append(_('vendor'))
        if not (self.date_from and self.date_to):
            missing.append(_('validity dates'))
        if not self.ceiling_amount:
            missing.append(_('ceiling amount'))
        if missing:
            self.message_post(body=_(
                'Framework coverage NOT derived — the signed agreement is '
                'missing: %s. Complete the contract fields; the next Juro '
                'sync derives the coverage automatically.')
                % ', '.join(missing))
            return False
        vals = {
            'name': _('%s — %s') % (
                self.reference,
                self.juro_contract_id.name or _('Framework Agreement')),
            'vendor_profile_id': self.vendor_profile_id.id,
            'company_id': self.company_id.id,
            'date_from': self.date_from,
            'date_to': self.date_to,
            'ceiling_amount': self.ceiling_amount,
            'currency_id': self.currency_id.id,
            'categories': self._derived_categories(),
            'contract_index_id': self.id,
        }
        coverage = Coverage.search(
            [('contract_index_id', '=', self.id)], limit=1)
        if coverage:
            # refresh in place — consumption tracking stays untouched
            coverage.write({k: v for k, v in vals.items()
                            if k != 'contract_index_id'})
            self.beast_audit(
                'INT-JURO-COVERAGE', new_value=coverage.name,
                reason=_('Framework coverage %s refreshed from the signed '
                         'Juro agreement.') % coverage.name)
        else:
            coverage = Coverage.create(vals)
            coverage.action_activate()
            self.beast_audit(
                'INT-JURO-COVERAGE', new_value=coverage.name,
                reason=_('Framework coverage derived and ACTIVATED from '
                         'the signed Juro agreement (vendor %s, ceiling '
                         '%s, %s → %s).')
                % (self.vendor_profile_id.display_name,
                   self.ceiling_amount, self.date_from, self.date_to))
            self.message_post(body=_(
                'Framework coverage "%s" derived from this signed '
                'agreement — the sourcing route engine now recommends '
                'call-offs against it.') % coverage.name)
        if self.framework_coverage_id != coverage:
            self.write({'framework_coverage_id': coverage.id})
        return coverage
