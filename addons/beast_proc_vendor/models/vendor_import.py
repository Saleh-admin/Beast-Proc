# -*- coding: utf-8 -*-
"""Structured Excel catalogue import (TOTAL_AGREED §9.2 / P3.2).

Download current template → complete offline → upload → parse into
staging → validate EVERY row → create/update/error preview → confirm →
ATOMIC import → immutable receipt. Invalid rows never silently create
partial data; the importer rejects unsafe files (macros/formulas),
cross-vendor updates (batch scope is ONE vendor) and duplicate-key
ambiguity.
"""
import base64
import io
from datetime import datetime

from odoo import api, fields, models, _

#: schema identifier — bump when columns change; parse refuses mismatches
TEMPLATE_SCHEMA = 'BEAST-VCAT-1'
EXAMPLE_PREFIX = 'EXAMPLE-'

#: (key, header, required, max_len, kind)
TEMPLATE_COLUMNS = [
    ('external_key', 'Item Key *', True, 64, 'char'),
    ('name', 'Item Name *', True, 200, 'char'),
    ('description', 'Description / Specification', False, 2000, 'char'),
    ('sku', 'Vendor SKU', False, 64, 'char'),
    ('uom', 'UoM *', True, 32, 'char'),
    ('make_model', 'Make / Model', False, 128, 'char'),
    ('manufacturer', 'Manufacturer', False, 128, 'char'),
    ('country', 'Country of Origin', False, 64, 'country'),
    ('lead_time_days', 'Lead Time (days)', False, None, 'int'),
    ('min_order_qty', 'Minimum Order Qty', False, None, 'float'),
    ('pack_size', 'Pack Size', False, 64, 'char'),
    ('currency', 'Currency *', True, 8, 'currency'),
    ('unit_price', 'Unit Price *', True, None, 'float'),
    ('price_from', 'Price From (YYYY-MM-DD)', False, None, 'date'),
    ('price_to', 'Price To (YYYY-MM-DD)', False, None, 'date'),
    ('tax_treatment', 'Tax Treatment', False, 64, 'char'),
    ('status', 'Status *', True, None, 'status'),
]

BATCH_STATES = [
    ('uploaded', 'Uploaded'),
    ('validated', 'Validated — preview'),
    ('imported', 'Imported'),
    ('rejected', 'Rejected'),
]

ROW_STATES = [
    ('create', 'Create'),
    ('update', 'Update'),
    ('error', 'Error'),
]


class BeastVendorImportBatch(models.Model):
    _name = 'beast.vendor.import.batch'
    _description = 'BEAST PROC Vendor Catalogue Import Batch'
    _order = 'id desc'
    _rec_name = 'reference'

    reference = fields.Char(
        readonly=True, copy=False,
        default=lambda self: _('New'))
    vendor_profile_id = fields.Many2one(
        'beast.vendor.profile', required=True, ondelete='restrict',
        index=True, string='Vendor')
    portal_user_id = fields.Many2one(
        'res.users', compute='_compute_portal_user', store=True,
        string='Portal User')
    file = fields.Binary(string='Workbook (.xlsx)', attachment=True)
    file_name = fields.Char()
    template_schema = fields.Char(readonly=True, copy=False)
    state = fields.Selection(
        BATCH_STATES, default='uploaded', required=True, index=True,
        copy=False)
    row_ids = fields.One2many(
        'beast.vendor.import.row', 'batch_id', string='Staged Rows')
    create_count = fields.Integer(compute='_compute_counts')
    update_count = fields.Integer(compute='_compute_counts')
    error_count = fields.Integer(compute='_compute_counts')
    reject_reason = fields.Text(readonly=True, copy=False)
    receipt = fields.Text(
        readonly=True, copy=False,
        help="The IMMUTABLE import receipt — stamped at import, never "
             "edited.")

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

    @api.depends('row_ids.state')
    def _compute_counts(self):
        for rec in self:
            rec.create_count = len(rec.row_ids.filtered(
                lambda r: r.state == 'create'))
            rec.update_count = len(rec.row_ids.filtered(
                lambda r: r.state == 'update'))
            rec.error_count = len(rec.row_ids.filtered(
                lambda r: r.state == 'error'))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('reference') or vals['reference'] == _('New'):
                vals['reference'] = (
                    self.env['ir.sequence'].next_by_code(
                        'beast.vendor.import.batch')
                    or 'VIMP/%s' % fields.Datetime.now().strftime(
                        '%Y%m%d%H%M%S'))
        return super().create(vals_list)

    def write(self, vals):
        """The receipt (and the imported batch as a whole) is immutable
        evidence — §9.2 'immutable import receipt'."""
        if any(rec.state == 'imported' for rec in self):
            self.env['beast.error.code'].raise_error(
                'ATT-001',
                reason=_('An IMPORTED batch is immutable evidence — the '
                         'receipt never changes.'),
                required_action=_('Upload a new batch for further '
                                  'changes.'),
                reference=self[0].reference)
        return super().write(vals)

    # ------------------------------------------------------------------
    # Template generation (§9.2: versioned, protected, validated)
    # ------------------------------------------------------------------
    @api.model
    def generate_template(self):
        """The current workbook template as xlsx bytes: protected
        headers, an Instructions sheet, a Reference sheet feeding Excel
        data validation, a clearly marked example row (excluded from
        import) and the schema identifier."""
        import xlsxwriter
        output = io.BytesIO()
        book = xlsxwriter.Workbook(output, {'in_memory': True})
        head_fmt = book.add_format({
            'bold': True, 'bg_color': '#111827', 'font_color': 'white',
            'locked': True})
        unlocked = book.add_format({'locked': False})
        example_fmt = book.add_format({
            'italic': True, 'font_color': '#6b7280', 'locked': False})

        sheet = book.add_worksheet('Catalogue')
        for col, (_key, header, _req, _len, _kind) in enumerate(
                TEMPLATE_COLUMNS):
            sheet.write(0, col, header, head_fmt)
            sheet.set_column(col, col, 22, unlocked)
        # the example row — marked and EXCLUDED from import
        example = [EXAMPLE_PREFIX + '001', 'Two-way radio', 'UHF, 16ch',
                   'RAD-16', 'unit', 'Hytera BD505', 'Hytera', 'China',
                   14, 10, '10/box', 'SAR', 120.0, '2026-01-01', '',
                   'VAT 15%', 'active']
        for col, value in enumerate(example):
            sheet.write(1, col, value, example_fmt)
        sheet.protect('', {'format_cells': True, 'format_columns': True,
                           'insert_rows': True, 'sort': True})

        ref = book.add_worksheet('Reference')
        currencies = self.env['res.currency'].search(
            [('active', '=', True)]).mapped('name')
        countries = self.env['res.country'].search([]).mapped('name')
        statuses = ['active', 'discontinued']
        for i, name in enumerate(currencies):
            ref.write(i, 0, name)
        for i, name in enumerate(countries):
            ref.write(i, 1, name)
        for i, name in enumerate(statuses):
            ref.write(i, 2, name)
        ref.protect()
        ref.hide()
        col_index = {key: i for i, (key, *_rest)
                     in enumerate(TEMPLATE_COLUMNS)}
        sheet.data_validation(
            1, col_index['currency'], 5000, col_index['currency'],
            {'validate': 'list',
             'source': '=Reference!$A$1:$A$%d' % max(
                 len(currencies), 1)})
        sheet.data_validation(
            1, col_index['country'], 5000, col_index['country'],
            {'validate': 'list',
             'source': '=Reference!$B$1:$B$%d' % max(
                 len(countries), 1)})
        sheet.data_validation(
            1, col_index['status'], 5000, col_index['status'],
            {'validate': 'list', 'source': '=Reference!$C$1:$C$2'})

        info = book.add_worksheet('Instructions')
        info.write(0, 0, 'Template schema')
        info.write(0, 1, TEMPLATE_SCHEMA)
        rows = [
            'Complete the Catalogue sheet only — one row per item.',
            'Item Key is YOUR stable code: an existing key UPDATES the '
            'item, a new key CREATES it. Never reuse a key.',
            'Rows whose Item Key starts with "%s" are examples and are '
            'never imported.' % EXAMPLE_PREFIX,
            'Columns marked * are required. Dates use YYYY-MM-DD.',
            'No formulas or macros — the importer rejects them.',
        ]
        for i, text in enumerate(rows, start=2):
            info.write(i, 0, text)
        info.protect()
        book.close()
        return output.getvalue()

    def action_download_template(self):
        self.ensure_one()
        data = self.generate_template()
        attachment = self.env['ir.attachment'].create({
            'name': 'beast_vendor_catalogue_%s.xlsx' % TEMPLATE_SCHEMA,
            'datas': base64.b64encode(data),
            'res_model': self._name, 'res_id': self.id,
        })
        return {'type': 'ir.actions.act_url',
                'url': '/web/content/%d?download=true' % attachment.id,
                'target': 'self'}

    # ------------------------------------------------------------------
    # Parse + validate (§9.2: staging, every row, safety rejections)
    # ------------------------------------------------------------------
    def _reject(self, reason):
        self.write({'state': 'rejected', 'reject_reason': reason})
        return False

    def action_parse(self):
        """Parse the uploaded workbook into staged rows and validate
        every one — the create/update/error preview."""
        import openpyxl
        self.ensure_one()
        if self.state == 'imported':
            return False
        self.row_ids.unlink()
        if not self.file:
            return self._reject(_('No file uploaded.'))
        name = (self.file_name or '').lower()
        if not name.endswith('.xlsx'):
            return self._reject(_(
                'Only .xlsx workbooks are accepted — macro-enabled or '
                'foreign formats are rejected (unsafe files).'))
        try:
            book = openpyxl.load_workbook(
                io.BytesIO(base64.b64decode(self.file)),
                data_only=False, keep_vba=False)
        except Exception as exc:  # noqa: BLE001 — any unreadable file
            return self._reject(_('Unreadable workbook: %s') % exc)
        if getattr(book, 'vba_archive', None):
            return self._reject(_('Macro-enabled workbooks are '
                                  'rejected (unsafe files).'))
        if 'Instructions' not in book.sheetnames \
                or 'Catalogue' not in book.sheetnames:
            return self._reject(_('Not a BEAST catalogue template — '
                                  'download the current template.'))
        schema = book['Instructions'].cell(row=1, column=2).value
        if schema != TEMPLATE_SCHEMA:
            return self._reject(_(
                'Template schema "%s" does not match the current "%s" — '
                'download the current template.')
                % (schema or '?', TEMPLATE_SCHEMA))
        sheet = book['Catalogue']
        Row = self.env['beast.vendor.import.row']
        seen_keys = {}
        any_row = False
        for row_number, cells in enumerate(
                sheet.iter_rows(min_row=2), start=2):
            values = {}
            for col, (key, _h, _req, _len, _kind) in enumerate(
                    TEMPLATE_COLUMNS):
                cell = cells[col] if col < len(cells) else None
                if cell is not None and cell.data_type == 'f':
                    return self._reject(_(
                        'Formula found at row %d — formulas are '
                        'rejected (unsafe files).') % row_number)
                values[key] = cell.value if cell is not None else None
            if not any(v not in (None, '') for v in values.values()):
                continue
            key_value = str(values.get('external_key') or '').strip()
            if key_value.startswith(EXAMPLE_PREFIX):
                continue    # marked examples never import
            any_row = True
            staged = Row.create({
                'batch_id': self.id,
                'row_number': row_number,
                'external_key': key_value,
                'payload': repr(values),
            })
            staged._validate(values)
            if key_value:
                seen_keys.setdefault(key_value, Row.browse())
                seen_keys[key_value] |= staged
        # duplicate-key ambiguity: EVERY involved row errors
        for key_value, rows in seen_keys.items():
            if len(rows) > 1:
                rows.write({
                    'state': 'error',
                    'message': _('Item Key "%s" appears %d times in the '
                                 'file — duplicate-key ambiguity is '
                                 'rejected.') % (key_value, len(rows))})
        if not any_row:
            return self._reject(_('The workbook carries no data rows.'))
        self.write({'state': 'validated',
                    'template_schema': schema})
        return True

    # ------------------------------------------------------------------
    # Atomic import + immutable receipt
    # ------------------------------------------------------------------
    def action_import(self):
        self.ensure_one()
        if self.state != 'validated':
            self.env['beast.error.code'].raise_error(
                'ATT-001',
                reason=_('Import runs on a VALIDATED batch (state: '
                         '%s).') % self.state,
                required_action=_('Parse and review the preview first.'),
                reference=self.reference)
        errors = self.row_ids.filtered(lambda r: r.state == 'error')
        if errors:
            self.env['beast.error.code'].raise_error(
                'ATT-001',
                reason=_('%d row(s) carry errors — the import is '
                         'all-or-nothing; invalid rows never silently '
                         'create partial data.') % len(errors),
                required_action=_('Fix the workbook and upload again.'),
                reference=self.reference)
        lines = []
        for row in self.row_ids.sorted('row_number'):
            item = row._apply(self.reference)
            lines.append('row %d: %s %s (%s)' % (
                row.row_number, row.state.upper(), row.external_key,
                item.display_name))
        receipt = _(
            'IMPORT RECEIPT %s\nvendor: %s\nschema: %s\nby: %s\nat: %s\n'
            'created: %d, updated: %d\n%s') % (
            self.reference,
            self.vendor_profile_id.partner_id.display_name,
            self.template_schema, self.env.user.name,
            datetime.utcnow().isoformat(timespec='seconds'),
            self.create_count, self.update_count, '\n'.join(lines))
        super(BeastVendorImportBatch, self).write(
            {'state': 'imported', 'receipt': receipt})
        self.env['beast.audit.event'].log(
            self._name, self.id, 'VND-CAT-IMPORT',
            new_value='%d+%d' % (self.create_count, self.update_count),
            reason=_('Vendor catalogue batch %s imported atomically: '
                     '%d created, %d updated.')
            % (self.reference, self.create_count, self.update_count))
        return True


class BeastVendorImportRow(models.Model):
    _name = 'beast.vendor.import.row'
    _description = 'BEAST PROC Vendor Catalogue Import Row (staged)'
    _order = 'batch_id, row_number'

    batch_id = fields.Many2one(
        'beast.vendor.import.batch', required=True, ondelete='cascade',
        index=True)
    portal_user_id = fields.Many2one(
        related='batch_id.portal_user_id', store=True, readonly=True)
    row_number = fields.Integer(readonly=True)
    external_key = fields.Char(readonly=True)
    payload = fields.Text(readonly=True)
    state = fields.Selection(ROW_STATES, default='create', index=True)
    message = fields.Text()
    item_id = fields.Many2one(
        'beast.vendor.catalogue.item', readonly=True,
        string='Existing Item (update)')

    def _parsed(self):
        from odoo.tools import safe_eval
        self.ensure_one()
        return safe_eval.safe_eval(self.payload or '{}')

    def _validate(self, values):
        """Every §9.2 row rule: required fields, lengths, formats,
        reference values — and cross-vendor safety (keys resolve ONLY
        within the batch vendor's own items)."""
        self.ensure_one()
        problems = []
        for key, header, required, max_len, kind in TEMPLATE_COLUMNS:
            raw = values.get(key)
            text = ('' if raw is None else str(raw)).strip()
            if required and not text:
                problems.append(_('%s is required') % header)
                continue
            if not text:
                continue
            if max_len and len(text) > max_len:
                problems.append(_('%s exceeds %d characters')
                                % (header, max_len))
            if kind in ('int', 'float'):
                try:
                    float(text)
                except ValueError:
                    problems.append(_('%s is not a number') % header)
            elif kind == 'date':
                try:
                    fields.Date.to_date(text[:10])
                except ValueError:
                    problems.append(_('%s is not YYYY-MM-DD') % header)
            elif kind == 'currency':
                if not self.env['res.currency'].search_count(
                        [('name', '=', text.upper()),
                         ('active', '=', True)]):
                    problems.append(_('unknown/inactive currency "%s"')
                                    % text)
            elif kind == 'country':
                if not self.env['res.country'].search_count(
                        ['|', ('name', '=ilike', text),
                         ('code', '=', text.upper())]):
                    problems.append(_('unknown country "%s"') % text)
            elif kind == 'status':
                if text.lower() not in ('active', 'discontinued'):
                    problems.append(_('status must be active or '
                                      'discontinued'))
        if problems:
            self.write({'state': 'error',
                        'message': '; '.join(problems)})
            return
        # update vs create — scoped to THE BATCH VENDOR ONLY: an
        # identical key on another vendor is invisible here, so a
        # cross-vendor update is structurally impossible
        existing = self.env['beast.vendor.catalogue.item'].sudo().search(
            [('vendor_profile_id', '=',
              self.batch_id.vendor_profile_id.id),
             ('external_key', '=', self.external_key)], limit=1)
        self.write({
            'state': 'update' if existing else 'create',
            'item_id': existing.id or False,
            'message': existing and _('updates %s') % existing.name
            or _('creates a new item'),
        })

    def _item_vals(self, values):
        country = None
        text = str(values.get('country') or '').strip()
        if text:
            country = self.env['res.country'].search(
                ['|', ('name', '=ilike', text),
                 ('code', '=', text.upper())], limit=1)
        return {
            'vendor_profile_id': self.batch_id.vendor_profile_id.id,
            'external_key': self.external_key,
            'name': str(values.get('name') or '').strip(),
            'description': str(values.get('description') or '').strip()
            or False,
            'sku': str(values.get('sku') or '').strip() or False,
            'uom_name': str(values.get('uom') or '').strip(),
            'make_model': str(values.get('make_model') or '').strip()
            or False,
            'manufacturer': str(values.get('manufacturer')
                                or '').strip() or False,
            'country_id': country.id if country else False,
            'lead_time_days': int(float(values.get('lead_time_days')
                                        or 0)),
            'min_order_qty': float(values.get('min_order_qty') or 0.0),
            'pack_size': str(values.get('pack_size') or '').strip()
            or False,
            'tax_treatment': str(values.get('tax_treatment')
                                 or '').strip() or False,
            'status': str(values.get('status') or 'active').strip()
            .lower(),
        }

    def _apply(self, receipt_ref):
        """Materialize one staged row: create/update the vendor item and
        add its SUBMITTED price version (source lineage = this batch)."""
        self.ensure_one()
        values = self._parsed()
        vals = self._item_vals(values)
        if self.state == 'update' and self.item_id:
            item = self.item_id
            item.write({k: v for k, v in vals.items()
                        if k not in ('vendor_profile_id',
                                     'external_key')})
        else:
            item = self.env['beast.vendor.catalogue.item'].create(vals)
        currency = self.env['res.currency'].search(
            [('name', '=', str(values.get('currency') or '')
              .strip().upper())], limit=1)
        price = self.env['beast.vendor.item.price'].create({
            'item_id': item.id,
            'currency_id': currency.id,
            'uom_name': vals['uom_name'],
            'unit_price': float(values.get('unit_price') or 0.0),
            'date_from': values.get('price_from')
            and fields.Date.to_date(str(values['price_from'])[:10])
            or False,
            'date_to': values.get('price_to')
            and fields.Date.to_date(str(values['price_to'])[:10])
            or False,
            'source': 'excel_import',
            'source_ref': receipt_ref,
        })
        price.action_submit()
        return item
