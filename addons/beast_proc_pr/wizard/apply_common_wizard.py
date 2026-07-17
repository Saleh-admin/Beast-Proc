# -*- coding: utf-8 -*-
"""Apply-Common-Details wizard (merge plan 2.4, Ticket 9.1): set the shared
financial coordinates ONCE and stamp them across the request's lines,
instead of re-keying the same GL/dimensions line by line.

Governance is untouched: the wizard writes through the ordinary line
``write()``, so the frozen-content and targeted-return scope guards apply
exactly as if the user edited each line by hand.
"""
import json

from lxml import etree

from odoo import api, fields, models, _


class BeastPrApplyCommonWizard(models.TransientModel):
    _name = 'beast.pr.apply.common.wizard'
    _description = 'BEAST PROC — Apply Common Details to Lines'
    # analytic.account.mixin: the same level-1..10 dimension fields the
    # lines carry, so the registry labels/domains apply unchanged
    _inherit = ['analytic.account.mixin']

    request_id = fields.Many2one(
        'beast.proc.request', required=True, readonly=True,
        default=lambda self: self.env.context.get('active_id'))
    context_type = fields.Selection(related='request_id.context_type')
    line_ids = fields.Many2many(
        'beast.proc.request.line', string='Apply To',
        domain="[('request_id', '=', request_id)]",
        help="The lines to stamp — leave empty to apply to EVERY line of "
             "the request.")
    gl_account_id = fields.Many2one('account.account', string='GL Account')
    only_empty = fields.Boolean(
        string='Fill Empty Values Only', default=True,
        help="On: lines keep any value they already carry (the common value "
             "fills only the gaps). Off: the common value OVERWRITES "
             "existing line values.")

    def _common_field_names(self):
        return ['gl_account_id'] + [
            'analytic_account_ids_level_%d' % i for i in range(1, 11)
            if 'analytic_account_ids_level_%d' % i in self._fields]

    def action_apply(self):
        self.ensure_one()
        lines = self.line_ids or self.request_id.line_ids
        touched = 0
        for line in lines:
            vals = {}
            for fname in self._common_field_names():
                value = self[fname]
                if not value or fname not in line._fields:
                    continue
                if self.only_empty and line[fname]:
                    continue
                if line[fname] != value:
                    vals[fname] = value.id
            if vals:
                line.write(vals)   # ordinary write — scope guards apply
                touched += 1
        self.request_id.message_post(
            body=_('Common details applied to %d line(s) by %s (%s).')
            % (touched, self.env.user.name,
               _('fill-gaps mode') if self.only_empty
               else _('overwrite mode')))
        return {'type': 'ir.actions.act_window_close'}

    @api.model
    def fields_view_get(self, view_id=None, view_type='form', toolbar=False,
                        submenu=False):
        """Registry-driven dimension presentation, same rules as the PR
        form: business label, value-group domain, hidden when disabled,
        context-scoped visibility."""
        res = super().fields_view_get(view_id=view_id, view_type=view_type,
                                      toolbar=toolbar, submenu=submenu)
        if view_type != 'form':
            return res
        dims = {d.level_index: d
                for d in self.env['beast.fd.dimension'].sudo().search([])}
        arch = etree.fromstring(res['arch'])
        for node in arch.xpath(
                "//field[starts-with(@name, 'analytic_account_ids_level_')]"):
            level = int(node.get('name').rsplit('_', 1)[1])
            dim = dims.get(level)
            modifiers = json.loads(node.get('modifiers') or '{}')
            if not (dim and dim.enabled and dim._is_effective()):
                modifiers['invisible'] = True
            else:
                node.set('string', dim.name)
                domain = dim.value_domain()
                if domain:
                    node.set('domain', str(domain))
                if dim.context_applicability != 'both':
                    modifiers['invisible'] = [
                        ('context_type',
                         '!=' if dim.context_applicability == 'event'
                         else '=', 'event')]
            node.set('modifiers', json.dumps(modifiers))
        res['arch'] = etree.tostring(arch, encoding='unicode')
        return res
