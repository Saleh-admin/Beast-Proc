# -*- coding: utf-8 -*-
"""Event Profile × Spend Pool addendum CONTENT resolution
(TOTAL_AGREED §10 / P2.1 — the S2 inversion, superseding the R3.3
optionality).

The EVENT mandates the operational addendum: every request with an
event requires one; a corporate request never carries one. The matrix
resolves specialized CONTENT only — which template — never whether the
addendum applies. Missing or incomplete configuration (no pool, no
profile, no row, an unticked cell, an unpublished code) falls back to
the governed DEFAULT event addendum (config
``beast_tender.default_addendum_code``, shipped ``OA-STD``) instead of
exempting or blocking. THE SYSTEM — never the requester — resolves and
freezes the applicable version (soft-linked by code through
``resolve_by_code``); the single Event-level addendum link stays
untouched for historic records.
"""
from odoo import api, fields, models, _


class BeastEventProfile(models.Model):
    _name = 'beast.event.profile'
    _description = 'BEAST PROC Event Profile'
    _order = 'name'

    name = fields.Char(required=True)
    code = fields.Char(required=True, index=True)
    active = fields.Boolean(default=True)
    notes = fields.Text()

    _sql_constraints = [
        ('code_unique', 'unique (code)',
         'Event profile codes must be unique.'),
    ]


class BeastEvent(models.Model):
    _inherit = 'beast.event'

    event_profile_id = fields.Many2one(
        'beast.event.profile', string='Event Profile', tracking=True,
        help="Drives Operational-Addendum applicability: the matrix maps "
             "Event Profile × Spend Pool to a required addendum template "
             "(spec §8). Changing it is tracked — an authorized override "
             "is a governed act.")


class BeastAddendumApplicability(models.Model):
    _name = 'beast.addendum.applicability'
    _description = 'BEAST PROC Addendum Applicability (Event Profile × Spend Pool)'
    _inherit = ['mail.thread']
    _order = 'profile_id, spend_pool_id'

    profile_id = fields.Many2one(
        'beast.event.profile', string='Event Profile', required=True,
        ondelete='restrict', index=True, tracking=True)
    spend_pool_id = fields.Many2one(
        'beast.spend.pool', string='Spend Pool', required=True,
        ondelete='restrict', index=True, tracking=True,
        help="Applies to this node AND its descendants; the deepest "
             "matching row wins.")
    required = fields.Boolean(
        default=True, tracking=True, string='Specialized Content',
        help="Unticked = no SPECIALIZED content ruling for this cell — "
             "the governed default event addendum applies instead. The "
             "event addendum itself is never optional: every request "
             "with an event carries one.")
    addendum_code = fields.Char(
        tracking=True,
        help="Soft-link to the addendum template by CODE — the freeze "
             "resolves the latest PUBLISHED version at call-off/"
             "invitation time (resolve_by_code), so matrix rows never "
             "pin stale versions.")
    active = fields.Boolean(default=True)
    company_id = fields.Many2one('res.company')
    notes = fields.Text()

    _sql_constraints = [
        ('cell_unique',
         'unique (profile_id, spend_pool_id, company_id)',
         'One applicability ruling per Event Profile × Spend Pool cell.'),
    ]

    # ------------------------------------------------------------------
    # THE resolution rule (S2: event mandates, matrix shapes content)
    # ------------------------------------------------------------------
    @api.model
    def resolve(self, event, pool):
        """Returns the resolution snapshot dict:
        ``{required, template, template_version, profile, matched_row,
        reason}`` — every resolution records its event, pool, profile,
        template/version and reason.

        With an event, ``required`` is ALWAYS True — the matrix only
        decides WHICH content: a specialized template when a cell rules
        one, else the governed default. ``template`` is empty only when
        even the default is unpublished (a configuration emergency the
        caller must surface — the requirement itself never drops)."""
        base = {'required': False, 'template': self.env[
            'beast.operational.addendum'], 'template_version': 0,
            'profile': self.env['beast.event.profile'],
            'matched_row': self.browse(), 'reason': ''}
        if not event:
            base['reason'] = _('no Event — general business requirements '
                               'never carry an Event addendum')
            return base

        def _fallback(why):
            template = self.env[
                'beast.operational.addendum'].resolve_default()
            base.update({
                'required': True,
                'template': template,
                'template_version': template.version if template else 0,
                'reason': why + (
                    _(' — the governed default addendum applies '
                      '(%s v%s)') % (template.name, template.version)
                    if template else
                    _(' — and the governed DEFAULT addendum is not '
                      'published; publish it: the event requirement '
                      'never drops')),
            })
            return base

        if not pool:
            return _fallback(_('the line carries no spend '
                               'classification'))
        profile = event.event_profile_id
        base['profile'] = profile
        if not profile:
            return _fallback(_('event %s has no Event Profile')
                             % event.display_name)
        chain_ids = pool.ancestor_and_self_ids()  # [self, ..., root]
        rows = self.search([
            ('profile_id', '=', profile.id),
            ('spend_pool_id', 'in', chain_ids),
            '|', ('company_id', '=', False),
            ('company_id', '=', (event.company_id.id
                                 if 'company_id' in event._fields
                                 and event.company_id
                                 else self.env.company.id))])
        if not rows:
            return _fallback(_('no matrix row for profile "%s" over the '
                               '"%s" classification tree')
                             % (profile.name, pool.display_name))
        # the deepest (most specific) pool node wins: chain_ids runs
        # self → root, so the LOWEST index is the most specific
        depth = {pid: i for i, pid in enumerate(chain_ids)}
        row = rows.sorted(key=lambda r: depth.get(
            r.spend_pool_id.id, len(chain_ids)))[0]
        base['matched_row'] = row
        if not row.required or not row.addendum_code:
            return _fallback(_('the "%s" × "%s" cell rules no specialized '
                               'content') % (profile.name,
                                             row.spend_pool_id.display_name))
        template = self.env['beast.operational.addendum'].resolve_by_code(
            row.addendum_code)
        if not template:
            return _fallback(_('cell code "%s" resolves no PUBLISHED '
                               'template') % row.addendum_code)
        base.update({
            'required': True,
            'template': template,
            'template_version': template.version,
            'reason': _('profile "%s" × pool "%s" resolves specialized '
                        'addendum code "%s" (frozen at %s v%s)') % (
                profile.name, row.spend_pool_id.display_name,
                row.addendum_code, template.name, template.version),
        })
        return base
