# -*- coding: utf-8 -*-
"""R3.3 — Event Profile × Spend Pool addendum applicability
(MSA/addendum spec §7/§8/§10/§11).

The addendum applies only when: an Event exists AND the spend pool is
set AND the versioned matrix row for (Event Profile × pool subtree)
requires one. THE SYSTEM — never the requester — resolves and freezes
the applicable addendum version (soft-linked by code, resolved through
the existing ``resolve_by_code``); the single Event-level addendum link
stays untouched for historic records (§11).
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
        default=True, tracking=True,
        help="Unticked = an explicit 'no addendum' ruling for this cell "
             "(e.g. Major Festival × Legal Services).")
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
    # THE resolution rule (spec §7; acceptance #8/#12)
    # ------------------------------------------------------------------
    @api.model
    def resolve(self, event, pool):
        """Returns the applicability snapshot dict:
        ``{required, template, template_version, profile, matched_row,
        reason}`` — every resolution records its event, pool, profile,
        template/version and reason (acceptance #12)."""
        base = {'required': False, 'template': self.env[
            'beast.operational.addendum'], 'template_version': 0,
            'profile': self.env['beast.event.profile'],
            'matched_row': self.browse(), 'reason': ''}
        if not event:
            base['reason'] = _('no Event — general business requirements '
                               'never carry an Event addendum')
            return base
        if not pool:
            base['reason'] = _('the line carries no spend classification')
            return base
        profile = event.event_profile_id
        base['profile'] = profile
        if not profile:
            base['reason'] = _('event %s has no Event Profile — configure '
                               'one to activate the applicability matrix'
                               ) % event.display_name
            return base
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
            base['reason'] = _('no matrix row for profile "%s" over the '
                               '"%s" classification tree') % (
                profile.name, pool.display_name)
            return base
        # the deepest (most specific) pool node wins: chain_ids runs
        # self → root, so the LOWEST index is the most specific
        depth = {pid: i for i, pid in enumerate(chain_ids)}
        row = rows.sorted(key=lambda r: depth.get(
            r.spend_pool_id.id, len(chain_ids)))[0]
        base['matched_row'] = row
        if not row.required:
            base['reason'] = _('matrix rules the "%s" × "%s" cell exempt'
                               ) % (profile.name,
                                    row.spend_pool_id.display_name)
            return base
        template = self.env['beast.operational.addendum'].resolve_by_code(
            row.addendum_code)
        base.update({
            'required': True,
            'template': template,
            'template_version': template.version if template else 0,
            'reason': _('profile "%s" × pool "%s" requires addendum '
                        'code "%s"%s') % (
                profile.name, row.spend_pool_id.display_name,
                row.addendum_code or '-',
                template and _(' (frozen at %s v%s)') % (
                    template.name, template.version)
                or _(' (NO published template resolves — publish one '
                     'before release)')),
        })
        return base
