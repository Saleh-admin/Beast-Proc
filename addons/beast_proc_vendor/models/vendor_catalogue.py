# -*- coding: utf-8 -*-
"""The COMPLETE vendor catalogue (TOTAL_AGREED §9.1/§9.3, P3.1/P3.3).

A vendor maintains its ENTIRE catalogue — items unrelated to any current
PR or tender included. The data is strictly vendor-scoped (portal record
rules key on the identity chain profile → portal.vendor → user) and is
NEVER internal master data: the proposed spend pool / internal-item
mapping is a suggestion only; adoption runs through category governance
(authority-gated), and vendor prices live as VERSIONED records under the
vendor item — immutable once submitted or used, never copied into Odoo
product cost or inventory valuation (AVCO stays a separate
Accounting-governed workstream).
"""
from odoo import api, fields, models, _

PRICE_SOURCES = [
    ('portal', 'Portal entry'),
    ('excel_import', 'Excel import'),
    ('tender_response', 'Tender response'),
    ('framework', 'Framework'),
    ('correction', 'Governed correction'),
]

PRICE_STATES = [
    ('draft', 'Draft'),
    ('submitted', 'Submitted (frozen)'),
    ('superseded', 'Superseded'),
]

ITEM_STATUSES = [
    ('active', 'Active'),
    ('discontinued', 'Discontinued'),
]


class BeastVendorCatalogueItem(models.Model):
    _name = 'beast.vendor.catalogue.item'
    _description = 'BEAST PROC Vendor Catalogue Item'
    _inherit = ['mail.thread']
    _order = 'vendor_profile_id, name, id'

    vendor_profile_id = fields.Many2one(
        'beast.vendor.profile', required=True, ondelete='restrict',
        index=True, string='Vendor')
    portal_user_id = fields.Many2one(
        'res.users', compute='_compute_portal_user', store=True,
        string='Portal User',
        help="Identity chain profile → portal.vendor → vendor_user_id "
             "(falling back to the partner's user). Stored: the "
             "vendor-scoped record rules key on it.")
    external_key = fields.Char(
        required=True, index=True,
        help="The vendor's STABLE key (SKU/code) — decides update vs "
             "create on Excel import; never reused across items.")
    sku = fields.Char(string='Vendor SKU')
    name = fields.Char(required=True)
    description = fields.Text(string='Description / Specification')
    uom_name = fields.Char(
        string='UoM',
        help="The vendor's own unit wording — deliberately NOT the "
             "internal uom.uom master (isolation).")
    make_model = fields.Char(string='Make / Model')
    manufacturer = fields.Char()
    country_id = fields.Many2one('res.country', string='Country of Origin')
    lead_time_days = fields.Integer(string='Lead Time (days)')
    min_order_qty = fields.Float(string='Minimum Order Qty')
    pack_size = fields.Char()
    tax_treatment = fields.Char(
        help="The vendor's stated tax treatment (e.g. 'VAT 15%%').")
    status = fields.Selection(
        ITEM_STATUSES, default='active', required=True, tracking=True)
    proposed_spend_pool_id = fields.Many2one(
        'beast.spend.pool', string='Proposed Spend Pool',
        help="The vendor's SUGGESTION only — it grants no authority over "
             "classification, GL, dimensions or sourcing policy.")
    proposed_item_id = fields.Many2one(
        'beast.catalogue.item', string='Proposed Internal Item',
        help="Suggested mapping to an internal catalogue item — a "
             "suggestion only.")
    mapped_item_id = fields.Many2one(
        'beast.catalogue.item', string='Governed Mapping', readonly=True,
        copy=False, tracking=True,
        help="Set ONLY through category governance "
             "(action_map_to_internal) — never by the vendor.")
    price_ids = fields.One2many(
        'beast.vendor.item.price', 'item_id', string='Price Versions')
    current_price_id = fields.Many2one(
        'beast.vendor.item.price', compute='_compute_current_price',
        string='Current Price')
    notes = fields.Text()

    _sql_constraints = [
        ('vendor_key_uniq', 'unique (vendor_profile_id, external_key)',
         'This vendor already carries an item with this external key — '
         'stable keys are never reused.'),
    ]

    @api.depends('vendor_profile_id',
                 'vendor_profile_id.portal_vendor_id',
                 'vendor_profile_id.portal_vendor_id.vendor_user_id',
                 'vendor_profile_id.partner_id.user_ids')
    def _compute_portal_user(self):
        for rec in self:
            profile = rec.vendor_profile_id
            rec.portal_user_id = (
                profile.portal_vendor_id.vendor_user_id
                or profile.partner_id.user_ids[:1])

    @api.depends('price_ids', 'price_ids.state', 'price_ids.date_from',
                 'price_ids.date_to')
    def _compute_current_price(self):
        today = fields.Date.context_today(self)
        for rec in self:
            live = rec.price_ids.filtered(
                lambda p: p.state == 'submitted'
                and (not p.date_from or p.date_from <= today)
                and (not p.date_to or p.date_to >= today))
            rec.current_price_id = live.sorted(
                key=lambda p: (p.date_from or fields.Date.to_date(
                    '1900-01-01'), p.id), reverse=True)[:1]

    def action_map_to_internal(self, catalogue_item):
        """Category governance adopts the mapping (§9.1/P3.1.4) — an
        authority-gated internal act; the vendor never publishes
        internal master data."""
        item = self.env['beast.catalogue.item'].browse(
            catalogue_item.id if hasattr(catalogue_item, 'id')
            else catalogue_item)
        for rec in self:
            if not self.env['beast.authority.mixin']._beast_user_in_authority(
                    'beast_proc_core.group_role_category_manager',
                    param_key='vendor_catalogue.map'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Mapping a vendor item onto the internal '
                             'catalogue is category governance — the '
                             'Category Manager role decides.'),
                    required_action=_('Route to the category manager.'),
                    owner=_('Category Manager'),
                    reference=rec.display_name)
            rec.write({'mapped_item_id': item.id})
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'VND-CAT-MAP',
                new_value=item.display_name,
                reason=_('Vendor item "%s" (%s) mapped onto internal '
                         'item %s through category governance by %s.')
                % (rec.name, rec.vendor_profile_id.partner_id.name,
                   item.display_name, self.env.user.name))
        return True


class BeastVendorItemPrice(models.Model):
    _name = 'beast.vendor.item.price'
    _description = 'BEAST PROC Vendor Item Price Version'
    _order = 'item_id, date_from desc, id desc'

    item_id = fields.Many2one(
        'beast.vendor.catalogue.item', required=True, ondelete='cascade',
        index=True, string='Vendor Item')
    vendor_profile_id = fields.Many2one(
        related='item_id.vendor_profile_id', store=True, readonly=True)
    portal_user_id = fields.Many2one(
        related='item_id.portal_user_id', store=True, readonly=True)
    currency_id = fields.Many2one(
        'res.currency', required=True,
        default=lambda self: self.env.company.currency_id)
    uom_name = fields.Char(string='UoM')
    unit_price = fields.Monetary(
        required=True, currency_field='currency_id')
    date_from = fields.Date(string='Effective From')
    date_to = fields.Date(string='Effective To')
    min_qty = fields.Float(
        string='Minimum Qty / Tier',
        help="Tiered pricing threshold where applicable.")
    source = fields.Selection(
        PRICE_SOURCES, required=True, default='portal')
    source_ref = fields.Char(
        help="The source transaction/reference (import receipt, tender, "
             "framework, correction act).")
    state = fields.Selection(
        PRICE_STATES, default='draft', required=True, index=True)
    confirmed_by_id = fields.Many2one('res.users', readonly=True,
                                      copy=False)
    confirmed_at = fields.Datetime(readonly=True, copy=False)
    superseded_by_id = fields.Many2one(
        'beast.vendor.item.price', readonly=True, copy=False,
        string='Superseded By')
    correction_reason = fields.Text(
        readonly=True, copy=False,
        help="Why this version replaced its predecessor (corrections "
             "always carry a reason).")

    #: fields a frozen version may still receive (the supersede stamp)
    _FROZEN_WRITABLE = {'state', 'superseded_by_id'}

    def action_submit(self):
        for rec in self:
            rec.write({'state': 'submitted',
                       'confirmed_by_id': self.env.uid,
                       'confirmed_at': fields.Datetime.now()})
        return True

    def write(self, vals):
        """§9.3: once submitted or used, a price version is IMMUTABLE —
        corrections create a NEW version with a reason."""
        frozen = self.filtered(lambda p: p.state != 'draft')
        if frozen and (set(vals) - self._FROZEN_WRITABLE):
            self.env['beast.error.code'].raise_error(
                'TND-001',
                reason=_('Price version(s) %s are frozen — a submitted '
                         'or used price never mutates.')
                % ', '.join(str(i) for i in frozen.ids),
                required_action=_('Create a correction version with a '
                                  'reason (supersede) instead.'),
                reference=frozen[0].item_id.display_name)
        return super().write(vals)

    def supersede(self, vals, reason):
        """The governed correction path: freeze this version as
        superseded and create its replacement carrying the reason and
        the lineage."""
        self.ensure_one()
        if not (reason or '').strip():
            self.env['beast.error.code'].raise_error(
                'THR-001',
                reason=_('A price correction requires a documented '
                         'reason.'),
                required_action=_('State why the price changes.'),
                reference=self.item_id.display_name)
        new_vals = {
            'item_id': self.item_id.id,
            'currency_id': self.currency_id.id,
            'uom_name': self.uom_name,
            'unit_price': self.unit_price,
            'date_from': self.date_from,
            'date_to': self.date_to,
            'min_qty': self.min_qty,
            'source': 'correction',
            'source_ref': _('supersedes #%d') % self.id,
            'correction_reason': reason,
        }
        new_vals.update(vals or {})
        replacement = self.create(new_vals)
        self.write({'state': 'superseded',
                    'superseded_by_id': replacement.id})
        self.env['beast.audit.event'].log(
            self.item_id._name, self.item_id.id, 'VND-PRICE-SUPERSEDE',
            old_value='%.4f %s' % (self.unit_price,
                                   self.currency_id.name),
            new_value='%.4f %s' % (replacement.unit_price,
                                   replacement.currency_id.name),
            reason=_('Price version #%d superseded by #%d: %s')
            % (self.id, replacement.id, reason))
        return replacement
