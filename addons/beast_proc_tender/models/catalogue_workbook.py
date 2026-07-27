# -*- coding: utf-8 -*-
"""Vendor catalogue workbook — the Excel round-trip that replaces the
retired web pricing grid.

EXPORT: one worksheet per spend pool carrying (a) the tender's sealed
RFP lines awaiting an explicit answer and (b) proposal rows for items
the vendor offers beyond the requested scope. Every input cell is
data-validated against OUR OWN product configuration (pricing statuses,
catalogue item types, business contexts, the live UoM list); sealed
cells are locked.

IMPORT: all-or-nothing. Validated answers upsert the vendor's sub-item
cost lines; proposal rows become vendor-defined lines AND structured
``beast.catalogue.request`` records (proposed item type / UoM / context
/ spend pool / reference price prefilled) so they land ALMOST READY on
the Category Manager's desk. Row-addressed errors abort the whole
import — nothing half-applies.
"""
import io
import re

from odoo import fields, models, _

#: proposal rows offered per pool sheet
PROPOSAL_ROWS = 15

INSTRUCTIONS = [
    'How to fill this workbook',
    '',
    '1. Each worksheet is one spend classification of the tender.',
    '2. REQUESTED LINES: pick an Answer for EVERY line — blank is never '
    'zero. "Priced" needs Qty, Days and Unit Price; "Included in another '
    'line" and "Excluded from scope" are explicit statements.',
    '3. YOUR PROPOSED ITEMS: items you offer beyond the requested lines. '
    'They are routed through MDLBEAST catalogue governance after close — '
    'they never change the sealed requested lines.',
    '4. Grey cells are sealed and locked; dropdowns are mandatory where '
    'provided.',
    '5. Re-upload the file on the tender pricing page. The import is '
    'all-or-nothing: any invalid row aborts it with the row reference.',
]


class BeastVendorInvitationWorkbook(models.Model):
    _inherit = 'beast.vendor.invitation'

    # ------------------------------------------------------------------
    # Shared config — the validation lists come from the LIVE product
    # configuration, never hard-coded copies.
    # ------------------------------------------------------------------
    def _workbook_config(self):
        CostLine = self.env['beast.cost.line']
        statuses = [
            label for code, label
            in CostLine._fields['pricing_status'].selection
            if code != 'not_answered']
        item_types, contexts = [], []
        if 'beast.catalogue.item' in self.env:
            Item = self.env['beast.catalogue.item']
            item_types = [l for _c, l
                          in Item._fields['item_type'].selection]
            contexts = [l for _c, l
                        in Item._fields['context_applicability'].selection]
        uoms = self.env['uom.uom'].sudo().search([]).mapped('name')
        return {'statuses': statuses, 'item_types': item_types,
                'contexts': contexts, 'uoms': uoms}

    def _pool_groups(self):
        """[(pool_or_False, parents)] — the sealed lines grouped by
        spend classification; pools stable-ordered, unclassified last."""
        self.ensure_one()
        groups = []
        for parent in self.tender_id.rfp_parent_line_ids.sorted('sequence'):
            pool = parent.spend_pool_id or False
            slot = next((g for g in groups if g[0] == pool), None)
            if slot is None:
                groups.append((pool, [parent]))
            else:
                slot[1].append(parent)
        return sorted(groups, key=lambda g: (g[0] is False,
                                             g[0].display_name if g[0]
                                             else ''))

    @staticmethod
    def _sheet_name(pool, index):
        raw = pool.display_name if pool else _('Unclassified')
        clean = re.sub(r'[\[\]:*?/\\]', ' ', raw).strip()
        return ('%d. %s' % (index, clean))[:31]

    # ------------------------------------------------------------------
    # Export
    # ------------------------------------------------------------------
    def build_catalogue_workbook(self):
        """The vendor's workbook as xlsx bytes."""
        self.ensure_one()
        import xlsxwriter
        config = self._workbook_config()
        buf = io.BytesIO()
        book = xlsxwriter.Workbook(buf, {'in_memory': True})
        f_title = book.add_format({'bold': True, 'font_size': 14})
        f_section = book.add_format(
            {'bold': True, 'bg_color': '#2f2f2f', 'font_color': 'white'})
        f_header = book.add_format(
            {'bold': True, 'bg_color': '#dddddd', 'text_wrap': True})
        f_sealed = book.add_format({'bg_color': '#f2f2f2'})
        f_input = book.add_format(
            {'locked': False, 'bg_color': '#fff9e6', 'border': 1})

        sheet = book.add_worksheet(_('Instructions'))
        for row, text in enumerate(INSTRUCTIONS):
            sheet.write(row, 0, text, f_title if row == 0 else None)
        sheet.set_column(0, 0, 110)

        cfg = book.add_worksheet('Config')
        for col, values in enumerate((config['uoms'],
                                      config['item_types'],
                                      config['contexts'],
                                      config['statuses'])):
            for row, value in enumerate(values):
                cfg.write(row, col, value)
        cfg.hide()

        def validate_list(sheet, first, last, col, source, config_col=None):
            if config_col is not None:
                source = {'validate': 'list',
                          'source': "='Config'!$%s$1:$%s$%d"
                          % (config_col, config_col,
                             max(len(source), 1))}
            else:
                source = {'validate': 'list', 'source': source}
            sheet.data_validation(first, col, last, col, source)

        def validate_number(sheet, first, last, col):
            sheet.data_validation(first, col, last, col, {
                'validate': 'decimal', 'criteria': '>=', 'value': 0,
                'error_message': _('Enter a non-negative number.')})

        for index, (pool, parents) in enumerate(self._pool_groups(),
                                                start=1):
            name = self._sheet_name(pool, index)
            sheet = book.add_worksheet(name)
            sheet.write(0, 0, '%s — %s' % (self.tender_id.reference,
                                           pool.display_name if pool
                                           else _('Unclassified')), f_title)
            sheet.set_column(0, 0, 12, None, {'hidden': True})
            sheet.set_column(1, 1, 45)
            sheet.set_column(2, 2, 32)
            sheet.set_column(3, 9, 16)
            row = 2
            sheet.write(row, 0, _('REQUESTED'), f_section)
            sheet.merge_range(row, 1, row, 9, _(
                'REQUESTED LINES (sealed) — answer every line; blank is '
                'never zero'), f_section)
            row += 1
            for col, header in enumerate((
                    'Key', _('Requested Item (sealed)'),
                    _('Catalogue Item (sealed)'),
                    _('Requested Qty'), _('UoM'), _('Answer'),
                    _('Qty'), _('Days'), _('Unit Price (SAR)'),
                    _('Notes'))):
                sheet.write(row, col, header, f_header)
            first = row + 1
            for parent in parents:
                row += 1
                item = parent.catalogue_item_id
                sheet.write(row, 0, 'P:%d' % parent.id)
                sheet.write(row, 1, parent.name, f_sealed)
                sheet.write(row, 2,
                            '%s — %s' % (item.code, item.name) if item
                            else _('(free text — provisional)'), f_sealed)
                sheet.write(row, 3, parent.quantity, f_sealed)
                sheet.write(row, 4, parent.uom_id.name
                            or (item.uom_id.name if item else '') or '',
                            f_sealed)
                for col in range(5, 10):
                    sheet.write_blank(row, col, None, f_input)
            if parents:
                validate_list(sheet, first, row, 5, config['statuses'])
                for col in (6, 7, 8):
                    validate_number(sheet, first, row, col)
            row += 2
            sheet.write(row, 0, _('PROPOSED'), f_section)
            sheet.merge_range(row, 1, row, 9, _(
                'YOUR PROPOSED ITEMS — beyond the requested lines; routed '
                'through catalogue governance after close'), f_section)
            row += 1
            for col, header in enumerate((
                    'Key', _('Item Name'), _('Description'),
                    _('Item Type'), _('UoM'), _('Business Context'),
                    _('Qty'), _('Days'), _('Unit Price (SAR)'),
                    _('Notes'))):
                sheet.write(row, col, header, f_header)
            first = row + 1
            for _i in range(PROPOSAL_ROWS):
                row += 1
                sheet.write(row, 0, 'NEW')
                for col in range(1, 10):
                    sheet.write_blank(row, col, None, f_input)
            validate_list(sheet, first, row, 3, config['item_types'])
            validate_list(sheet, first, row, 4, config['uoms'],
                          config_col='A')
            validate_list(sheet, first, row, 5, config['contexts'])
            for col in (6, 7, 8):
                validate_number(sheet, first, row, col)
            sheet.protect('', {'format_cells': True,
                               'select_locked_cells': True,
                               'select_unlocked_cells': True})
        book.close()
        return buf.getvalue()

    # ------------------------------------------------------------------
    # Import
    # ------------------------------------------------------------------
    def import_catalogue_workbook(self, file_bytes, portal_identity=None):
        """Parse + validate + apply, all-or-nothing.

        Returns {'errors': [row-addressed messages], 'answers': n,
        'proposals': n} — nothing is applied when errors is non-empty.
        """
        self.ensure_one()
        import openpyxl
        config = self._workbook_config()
        rev_status = {
            label.strip().lower(): code for code, label
            in self.env['beast.cost.line']
            ._fields['pricing_status'].selection}
        rev_types, rev_ctx = {}, {}
        if 'beast.catalogue.item' in self.env:
            Item = self.env['beast.catalogue.item']
            rev_types = {l.strip().lower(): c for c, l
                         in Item._fields['item_type'].selection}
            rev_ctx = {l.strip().lower(): c for c, l
                       in Item._fields['context_applicability'].selection}
        uom_by_name = {u.name.strip().lower(): u
                       for u in self.env['uom.uom'].sudo().search([])}
        parents_by_id = {p.id: p
                         for p in self.tender_id.rfp_parent_line_ids}

        try:
            book = openpyxl.load_workbook(
                io.BytesIO(file_bytes), data_only=True)
        except Exception:
            return {'errors': [_('The uploaded file is not a readable '
                                 '.xlsx workbook — download the template '
                                 'and fill it.')],
                    'answers': 0, 'proposals': 0}

        def cell(row, idx):
            value = row[idx] if idx < len(row) else None
            return value if value is not None else ''

        def number(value, default=0.0):
            if value in ('', None):
                return default, True
            try:
                parsed = float(value)
            except (TypeError, ValueError):
                return None, False
            return parsed, parsed >= 0

        errors, answers, proposals = [], [], []
        for sheet in book.worksheets:
            if sheet.title in (_('Instructions'), 'Config'):
                continue
            for row_no, row in enumerate(
                    sheet.iter_rows(values_only=True), start=1):
                key = str(cell(row, 0) or '').strip()
                where = _("sheet '%s' row %d") % (sheet.title, row_no)
                if key.startswith('P:'):
                    parent = parents_by_id.get(
                        int(key[2:]) if key[2:].isdigit() else 0)
                    if not parent:
                        stray = self.env['beast.rfp.parent.line'].sudo() \
                            .browse(int(key[2:])
                                    if key[2:].isdigit() else 0).exists()
                        if stray:
                            errors.append(_(
                                '%s: this workbook was downloaded for '
                                'tender %s — this page imports for '
                                'tender %s. Download THIS tender\'s '
                                'workbook and fill that one.')
                                % (where, stray.tender_id.reference,
                                   self.tender_id.reference))
                        else:
                            errors.append(_(
                                '%s: unknown requested line key %s — '
                                'download a fresh workbook (the tender '
                                'may have been re-released).')
                                % (where, key))
                        continue
                    label = str(cell(row, 5) or '').strip()
                    if not label:
                        continue  # unanswered — surfaced as required action
                    status = rev_status.get(label.lower())
                    if not status or status == 'not_answered':
                        errors.append(_(
                            '%s: "%s" is not a valid Answer — use the '
                            'dropdown (%s).') % (where, label,
                                                 ', '.join(
                                                     config['statuses'])))
                        continue
                    qty, qty_ok = number(cell(row, 6),
                                         parent.quantity or 0.0)
                    days, days_ok = number(cell(row, 7), 1.0)
                    unit, unit_ok = number(cell(row, 8))
                    if not (qty_ok and days_ok and unit_ok):
                        errors.append(_('%s: Qty, Days and Unit Price '
                                        'must be non-negative numbers.')
                                      % where)
                        continue
                    if status == 'priced' and not unit:
                        errors.append(_('%s: a Priced answer needs a '
                                        'Unit Price.') % where)
                        continue
                    answers.append({'parent': parent, 'status': status,
                                    'qty': qty, 'days': days or 1.0,
                                    'unit': unit})
                elif key == 'NEW':
                    name = str(cell(row, 1) or '').strip()
                    if not name:
                        continue
                    type_label = str(cell(row, 3) or '').strip()
                    uom_label = str(cell(row, 4) or '').strip()
                    ctx_label = str(cell(row, 5) or '').strip()
                    item_type = rev_types.get(type_label.lower()) \
                        if type_label else None
                    uom = uom_by_name.get(uom_label.lower()) \
                        if uom_label else None
                    context = rev_ctx.get(ctx_label.lower()) \
                        if ctx_label else None
                    if type_label and item_type is None:
                        errors.append(_('%s: "%s" is not a configured '
                                        'Item Type.') % (where, type_label))
                        continue
                    if uom_label and uom is None:
                        errors.append(_('%s: "%s" is not a configured '
                                        'UoM.') % (where, uom_label))
                        continue
                    if ctx_label and context is None:
                        errors.append(_('%s: "%s" is not a valid Business '
                                        'Context.') % (where, ctx_label))
                        continue
                    qty, qty_ok = number(cell(row, 6), 1.0)
                    days, days_ok = number(cell(row, 7), 1.0)
                    unit, unit_ok = number(cell(row, 8))
                    if not (qty_ok and days_ok and unit_ok):
                        errors.append(_('%s: Qty, Days and Unit Price '
                                        'must be non-negative numbers.')
                                      % where)
                        continue
                    proposals.append({
                        'name': name,
                        'description': str(cell(row, 2) or '').strip(),
                        'item_type': item_type, 'uom': uom,
                        'context': context,
                        'pool': self._sheet_pool(sheet.title),
                        'qty': qty or 1.0, 'days': days or 1.0,
                        'unit': unit,
                        'notes': str(cell(row, 9) or '').strip()})
        if errors:
            return {'errors': errors, 'answers': 0, 'proposals': 0}
        self._apply_workbook(answers, proposals, portal_identity)
        return {'errors': [], 'answers': len(answers),
                'proposals': len(proposals)}

    def _sheet_pool(self, sheet_title):
        for index, (pool, _parents) in enumerate(self._pool_groups(),
                                                 start=1):
            if self._sheet_name(pool, index) == sheet_title:
                return pool
        return False

    def _apply_workbook(self, answers, proposals, portal_identity=None):
        self.ensure_one()
        self._assert_costsheet_open()
        Line = self.env['beast.cost.line'].sudo().with_context(
            beast_costsheet_submit=True)
        for entry in answers:
            priced = entry['status'] == 'priced'
            vals = {
                'invitation_id': self.id, 'line_kind': 'direct',
                'parent_line_id': entry['parent'].id,
                'name': entry['parent'].name,
                'pricing_status': entry['status'],
                'qty_needed': entry['qty'] if priced else 0.0,
                'duration_days': entry['days'] if priced else 1.0,
                'unit_cost': entry['unit'] if priced else 0.0,
            }
            existing = self.cost_line_ids.filtered(
                lambda l, p=entry['parent']: l.parent_line_id == p)[:1]
            if existing:
                existing.sudo().with_context(
                    beast_costsheet_submit=True).write(vals)
            else:
                Line.create(vals)
        Request = (self.env['beast.catalogue.request'].sudo()
                   if 'beast.catalogue.request' in self.env else None)
        for entry in proposals:
            vals = {
                'invitation_id': self.id, 'line_kind': 'direct',
                'name': entry['name'], 'vendor_defined': True,
                'pricing_status': 'priced',
                'qty_needed': entry['qty'],
                'duration_days': entry['days'],
                'unit_cost': entry['unit'],
            }
            existing = self.cost_line_ids.filtered(
                lambda l, n=entry['name']: l.vendor_defined
                and l.name == n)[:1]
            line = existing or Line.create(vals)
            if existing:
                existing.sudo().with_context(
                    beast_costsheet_submit=True).write(vals)
            if Request is not None and not line.catalogue_request_id:
                request = Request.create({
                    'name': entry['name'],
                    'description': '\n'.join(filter(None, (
                        entry['description'], entry['notes']))) or False,
                    'requester_id': self.env.uid,
                    'context_applicability': entry['context'] or 'both',
                    'suggested_spend_pool_id': entry['pool'].id
                    if entry['pool'] else False,
                    'proposed_item_type': entry['item_type'] or False,
                    'proposed_uom_id': entry['uom'].id
                    if entry['uom'] else False,
                    'reference_unit_price': entry['unit'],
                    'justification': _(
                        'Vendor catalogue workbook (tender %s, vendor '
                        '%s): proposed beyond the sealed RFP lines at '
                        '%s SAR per %s — sealed wording never mutates; '
                        'this routes through catalogue governance.')
                    % (self.tender_id.reference,
                       self.vendor_profile_id.partner_id.name,
                       entry['unit'],
                       entry['uom'].name if entry['uom'] else _('unit')),
                })
                line.sudo().with_context(
                    beast_costsheet_submit=True).write(
                    {'catalogue_request_id': request.id})
        self.beast_audit(
            'TND-CAT-WORKBOOK',
            new_value='%d answers / %d proposals'
            % (len(answers), len(proposals)),
            portal_identity=portal_identity or self._portal_identity(),
            reason=_('Catalogue workbook imported: %d requested-line '
                     'answer(s), %d proposed item(s) routed to catalogue '
                     'governance.') % (len(answers), len(proposals)))
        # §9.9: a COMPLETE workbook (every sealed line explicitly
        # answered) IS the vendor's catalogue response — auto-confirm so
        # the close gate doesn't demand a second, invisible step.
        tender = self.tender_id
        if tender.require_catalogue_response \
                and self.catalogue_response_state == 'pending':
            parents = tender.rfp_parent_line_ids
            answered = self.cost_line_ids.filtered(
                lambda l: l.parent_line_id
                and l.pricing_status != 'not_answered'
            ).mapped('parent_line_id')
            if not (parents - answered):
                self.action_confirm_catalogue_response()
