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
        'beast.proc.request.line', string='Request Line')
    request_id = fields.Many2one(
        'beast.proc.request', string='Request',
        help="Set when the wizard is opened from the PR itself (Browse "
             "Catalogue) rather than an existing line — the pick then ADDS a "
             "new line to this request.")
    query = fields.Char(
        string='Search',
        help="Type naturally — the keyword / synonym search finds items by "
             "name, code, description or alias.")
    item_ids = fields.Many2many(
        'beast.catalogue.item', 'beast_cat_search_wiz_item_rel',
        'wiz_id', 'item_id', string='Items to Add',
        domain="[('state', '=', 'published')]",
        help="Search the published catalogue and tick ONE OR MORE items — each "
             "becomes a line on the request. Use 'Add' to open the searchable "
             "catalogue list (by name, code, description or synonym).")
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
    new_uom_id = fields.Many2one(
        'uom.uom', string='Unit of Measure',
        default=lambda self: self.env.ref('uom.product_uom_unit',
                                          raise_if_not_found=False),
        help="Unit of measure for the new item — set on the item so the line "
             "and future PRs inherit it.")
    one_time = fields.Boolean(
        string='One-time only',
        help="Tick if this is a one-off, not something to reuse — the "
             "Category Manager can still change this.")

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        # opened from a line (per-line button) OR from the PR (Browse
        # Catalogue). A line takes precedence; otherwise stay request-bound.
        if not res.get('request_id') \
                and self.env.context.get('active_model') == \
                'beast.proc.request':
            res['request_id'] = self.env.context.get('active_id')
        line = self.env['beast.proc.request.line'].browse(
            res.get('line_id')
            or (self.env.context.get('active_model') ==
                'beast.proc.request.line'
                and self.env.context.get('active_id')))
        if line.exists():
            res['line_id'] = line.id
            if line.name and not res.get('query'):
                res['query'] = line.name
                res['new_name'] = line.name
        return res

    def _request(self):
        """The PR this wizard acts on — via the bound line or directly."""
        self.ensure_one()
        return self.line_id.request_id or self.request_id

    def _target_line(self, default_name=None):
        """Return the line to fill: the bound line, or a NEW line added to the
        request when the wizard was opened from the PR (Browse Catalogue)."""
        self.ensure_one()
        if self.line_id:
            return self.line_id
        request = self.request_id
        if not request:
            self.env['beast.error.code'].raise_error(
                'ATT-001', reason=_('No request to add the line to.'))
        line = self.env['beast.proc.request.line'].create({
            'request_id': request.id,
            'name': default_name or self.new_name or self.query or _('New line'),
        })
        self.line_id = line.id
        return line

    @api.onchange('query')
    def _onchange_query(self):
        self.new_name = self.query
        request = self._request()
        items = self.env['beast.catalogue.item'].search_catalogue(
            self.query or '', company=request.company_id,
            context_type=request.context_type, limit=8)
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

    def action_add_items(self):
        """Add EACH ticked catalogue item as a line on the request. The first
        pick fills the bound line when it is still empty (per-line 'add item'
        path); the rest are added as new lines."""
        self.ensure_one()
        request = self._request()
        if not request:
            self.env['beast.error.code'].raise_error(
                'ATT-001', reason=_('No request to add the lines to.'))
        if not self.item_ids:
            self.env['beast.error.code'].raise_error(
                'ATT-001',
                reason=_('Tick at least one catalogue item, or apply for a '
                         'new one below.'),
                required_action=_('Select items from the catalogue list.'))
        Line = self.env['beast.proc.request.line']
        target = self.line_id if self.line_id \
            and not self.line_id.catalogue_item_id else False
        for item in self.item_ids:
            if target:
                line = target
                line.write({
                    'catalogue_item_id': item.id,
                    'name': target.name or item.name,
                    'uom_id': target.uom_id.id or item.uom_id.id})
                target = False
            else:
                line = Line.create({
                    'request_id': request.id,
                    'catalogue_item_id': item.id,
                    'name': item.name,
                    'uom_id': item.uom_id.id})
            # onchanges don't fire on ORM create — auto-set GL + dimensions
            line._apply_catalogue_presets()
        return {'type': 'ir.actions.act_window_close'}

    def action_use_selected(self):
        self.ensure_one()
        if not self.selected_item_id:
            self.env['beast.error.code'].raise_error(
                'ATT-001',
                reason=_('Pick a matching item, or create a new one.'),
                required_action=_('Select an item or use Create New Item.'))
        line = self._target_line(default_name=self.selected_item_id.name)
        line.write({
            'catalogue_item_id': self.selected_item_id.id,
            'name': line.name or self.selected_item_id.name,
            'uom_id': line.uom_id.id or self.selected_item_id.uom_id.id,
        })
        return {'type': 'ir.actions.act_window_close'}

    def action_create_new(self):
        self.ensure_one()
        line = self._target_line()
        origin = '%s / %s' % (line.request_id.reference or '',
                              line.display_name or '')
        item = self.env['beast.catalogue.item'].create_provisional(
            name=self.new_name or self.query,
            description=self.new_description,
            category=self.new_category,
            spend_pool=self.new_spend_pool_id,
            company=line.request_id.company_id,
            one_time=self.one_time,
            origin=origin,
            uom=self.new_uom_id or None)
        line.write({
            'catalogue_item_id': item.id,
            'name': line.name or item.name,
            'uom_id': line.uom_id.id or item.uom_id.id,
        })
        line._apply_catalogue_presets()
        line.request_id.message_post(
            body=_('Item "%s" created inline and added to the request '
                   '(%s — pending Category-Manager classification).')
            % (item.name, dict(item._fields['item_class'].selection).get(
                item.item_class)))
        return {'type': 'ir.actions.act_window_close'}


class BeastProcRequest(models.Model):
    _inherit = 'beast.proc.request'

    def action_browse_catalogue(self):
        """Batch D1 — prominent catalogue-first entry point. Browse the
        published catalogue and add a line from it; 'Can't find it?' creates a
        usable provisional item inline. Opened from the PR (no line yet); the
        pick ADDS a new line to this request."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Browse Catalogue'),
            'res_model': 'beast.catalogue.search.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_request_id': self.id},
        }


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
