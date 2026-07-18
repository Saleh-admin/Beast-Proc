# -*- coding: utf-8 -*-
"""Catalogue search wizard — the simple requester flow.

Click "Find / Add Item" on a PR line → search (the tokenised keyword /
synonym search). Found it? Use it. Can't find it? "Create New Item"
auto-creates a usable provisional item inline (or one-time if flagged) and
attaches it to the line — the requester is never blocked. The Category
Manager reclassifies / adds / marks it one-time after the fact.
"""
from odoo import api, fields, models, _


class BeastCatalogueSearchWizard(models.TransientModel):
    _name = 'beast.catalogue.search.wizard'
    _description = 'BEAST PROC Catalogue Search Wizard'

    line_id = fields.Many2one(
        'beast.proc.request.line', string='Request Line', required=True)
    query = fields.Char(
        string='Search',
        help="Type naturally — the keyword / synonym search finds items by "
             "name, code, description or alias.")
    selected_item_id = fields.Many2one(
        'beast.catalogue.item', string='Matching Item',
        domain="[('state', '=', 'published')]",
        help="Pick a match. The field search is the tokenised keyword "
             "search — 'LED wall', 'forklift', etc.")
    match_html = fields.Html(readonly=True, sanitize=False,
                             string='Top Matches')
    # create-new path
    new_name = fields.Char(string='New Item Name')
    new_description = fields.Text(string='Description')
    new_category = fields.Char(string='Procurement Category')
    new_spend_pool_id = fields.Many2one(
        'beast.spend.pool', string='Spend Classification',
        domain="[('level','=','subcategory')]")
    one_time = fields.Boolean(
        string='One-time only',
        help="Tick if this is a one-off, not something to reuse — the "
             "Category Manager can still change this.")

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        line = self.env['beast.proc.request.line'].browse(
            self.env.context.get('active_id')
            or res.get('line_id'))
        if line.exists():
            res['line_id'] = line.id
            if line.name and not res.get('query'):
                res['query'] = line.name
                res['new_name'] = line.name
        return res

    @api.onchange('query')
    def _onchange_query(self):
        self.new_name = self.query
        items = self.env['beast.catalogue.item'].search_catalogue(
            self.query or '', company=self.line_id.request_id.company_id,
            context_type=self.line_id.request_id.context_type, limit=8)
        if not (self.query or '').strip():
            self.match_html = False
            return
        if not items:
            self.match_html = (
                '<div style="padding:8px;color:#856404;background:#fff3cd;'
                'border-radius:3px;">%s</div>'
                % _('No catalogue match — use "Create New Item" below; it '
                    'is created and usable immediately.'))
            return
        from odoo.tools import html_escape as esc
        rows = ''.join(
            '<tr><td style="padding:3px 8px;"><b>%s</b></td>'
            '<td style="padding:3px 8px;">%s</td>'
            '<td style="padding:3px 8px;color:#6b7280;">%s</td></tr>'
            % (esc(i.code or ''), esc(i.name or ''),
               esc((i.category or '')))
            for i in items)
        self.match_html = (
            '<div class="text-muted small mb-1">%s</div>'
            '<table class="table table-sm">%s</table>'
            % (_('Top matches — pick one in the field above, or create new:'),
               rows))
        # convenience: preselect the best match
        self.selected_item_id = items[0].id

    def action_use_selected(self):
        self.ensure_one()
        if not self.selected_item_id:
            self.env['beast.error.code'].raise_error(
                'ATT-001',
                reason=_('Pick a matching item, or create a new one.'),
                required_action=_('Select an item or use Create New Item.'))
        self.line_id.write({
            'catalogue_item_id': self.selected_item_id.id,
            'name': self.line_id.name or self.selected_item_id.name,
            'uom_id': self.line_id.uom_id.id
            or self.selected_item_id.uom_id.id,
        })
        return {'type': 'ir.actions.act_window_close'}

    def action_create_new(self):
        self.ensure_one()
        line = self.line_id
        origin = '%s / %s' % (line.request_id.reference or '',
                              line.display_name or '')
        item = self.env['beast.catalogue.item'].create_provisional(
            name=self.new_name or self.query,
            description=self.new_description,
            category=self.new_category,
            spend_pool=self.new_spend_pool_id,
            company=line.request_id.company_id,
            one_time=self.one_time,
            origin=origin)
        line.write({
            'catalogue_item_id': item.id,
            'name': line.name or item.name,
            'uom_id': line.uom_id.id or item.uom_id.id,
        })
        line.request_id.message_post(
            body=_('Item "%s" created inline and added to the request '
                   '(%s — pending Category-Manager classification).')
            % (item.name, dict(item._fields['item_class'].selection).get(
                item.item_class)))
        return {'type': 'ir.actions.act_window_close'}


class BeastProcRequestLine(models.Model):
    _inherit = 'beast.proc.request.line'

    def action_open_catalogue_search(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Find / Add Item'),
            'res_model': 'beast.catalogue.search.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'active_id': self.id, 'default_line_id': self.id},
        }
