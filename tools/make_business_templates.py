# -*- coding: utf-8 -*-
"""Generate the BEAST PROC BUSINESS TEMPLATES PACK (.xlsx).

One workbook the business fills in to stand the platform up on day one:
a sheet per configuration area, each with a plain-language explanation of
what the module does, who owns it, worked examples, and real data
validation (dropdowns are read LIVE from this database, so they can never
drift from the system's actual options).

Run:
    venv\\Scripts\\python.exe odoo\\odoo-bin shell -c odoo.conf -d beast_dev \\
        --no-http < tools\\make_business_templates.py

Writes: BEAST_PROC_Business_Templates.xlsx (project root by default;
override with the BEAST_TEMPLATES_PATH environment variable).
"""
import os

import xlsxwriter
from xlsxwriter.utility import xl_col_to_name, xl_rowcol_to_cell

env = env  # noqa: F821 — provided by odoo shell

OUT = os.environ.get(
    'BEAST_TEMPLATES_PATH',
    os.path.join(os.getcwd(), 'BEAST_PROC_Business_Templates.xlsx'))
DATA_ROWS = 300          # validated blank rows per sheet


# ----------------------------------------------------------------------
# Live option lists (labels for humans; the Reference sheet keeps codes)
# ----------------------------------------------------------------------
def labels(model, field):
    sel = env[model]._fields[field].selection
    sel = sel(env[model]) if callable(sel) else sel
    return [(code, label) for code, label in sel]


def sel_map(model, field):
    return dict(labels(model, field))


LISTS = {}
CODEMAP = []            # (list name, label, technical code)


def register(key, pairs):
    LISTS[key] = [label for _c, label in pairs]
    for code, label in pairs:
        CODEMAP.append((key, label, code))


register('Pool level', labels('beast.spend.pool', 'level'))
register('Item type', labels('beast.catalogue.item', 'item_type'))
register('Business context', labels('beast.catalogue.item',
                                    'context_applicability'))
register('Evaluation mode', labels('beast.catalogue.item',
                                   'evaluation_mode'))
register('Committee role', labels('beast.committee.member', 'role'))
register('Member kind', labels('beast.committee.member', 'member_kind'))
register('Criterion kind', labels('beast.tender.criterion', 'kind'))
register('Document type', labels('beast.category.package.line', 'doc_type'))
register('Envelope', labels('beast.response.template.field', 'envelope'))
register('Answer type', labels('beast.response.template.field',
                               'field_type'))
register('Qualification', labels('beast.vendor.profile',
                                 'qualification_status'))
register('Restriction', labels('beast.vendor.profile', 'restriction'))
register('Quantity basis', labels('beast.operational.resource',
                                  'qty_basis'))
register('Owner team', labels('beast.operational.resource', 'owner_team'))
register('Sourcing route', labels('beast.sourcing.case', 'selected_route'))
register('Approval mode', labels('beast.approval.matrix', 'mode'))

LISTS['Yes / No'] = ['Yes', 'No']


# ----------------------------------------------------------------------
# Linked tables — existing records with their permanent system IDs.
# Dropdowns on the sheets come from these, and a companion "System ID"
# column resolves whatever is picked to its external ID, so the returned
# file UPDATES existing records instead of duplicating them.
# ----------------------------------------------------------------------
LINKS = {}              # list name -> [(display label, external id)]


def _ensure_xids(records):
    """External IDs, creating stable __export__ ids where missing."""
    if not records:
        return []
    return [row[0] for row in records.sudo().export_data(['id'])['datas']]


def xmap(records):
    return dict(zip(records.ids, _ensure_xids(records)))


def register_link(key, records, display):
    pairs = []
    for rec, xid in zip(records, _ensure_xids(records)):
        label = display(rec)
        if label:
            pairs.append((str(label), xid))
    seen = set()
    LINKS[key] = [p for p in sorted(pairs)
                  if not (p[0] in seen or seen.add(p[0]))]


def disp(rec):
    return '%s — %s' % (rec.code, rec.name) if rec else ''


def S(model):
    return env[model].sudo()


pools = S('beast.spend.pool').search([], order='parent_path')
gls = S('account.account').search([], limit=400)
depts = S('hr.department').search([])
groups = S('res.groups').search([('category_id.name', 'ilike', 'BEAST')])
users = S('res.users').search([('share', '=', False),
                               ('active', '=', True)])
uoms = S('uom.uom').search([])
currencies = S('res.currency').search([('active', '=', True)])
events = S('beast.event').search([])
vendors = S('beast.vendor.profile').search([])
committees = S('beast.committee.template').search([])
members = S('beast.committee.template.member').search([])
stages = S('beast.workflow.stage').search([])
items = S('beast.catalogue.item').search([])
matrix = S('beast.approval.matrix').search([])
resources = S('beast.operational.resource').search([])
budget_lines = S('beast.budget.line').search([])

register_link('Spend pool', pools, disp)
register_link('GL account', gls, disp)
register_link('Department', depts, lambda d: d.name)
register_link('BEAST role', groups, lambda g: g.name)
register_link('User', users, lambda u: u.name)
register_link('Unit of measure', uoms, lambda u: u.name)
register_link('Currency', currencies, lambda c: c.name)
register_link('Event', events, disp)
register_link('Vendor', vendors, lambda v: v.partner_id.name)
register_link('Committee', committees, lambda t: t.name)
register_link('Approval stage', stages, lambda s: s.code)


# ----------------------------------------------------------------------
# Existing records, pre-filled per sheet: [(external id, row values)]
# ----------------------------------------------------------------------
def d(value):
    return str(value) if value else ''


LVL = sel_map('beast.spend.pool', 'level')
EVM = sel_map('beast.spend.pool', 'evaluation_mode')
ITY = sel_map('beast.catalogue.item', 'item_type')
CTX = sel_map('beast.catalogue.item', 'context_applicability')
QUAL = sel_map('beast.vendor.profile', 'qualification_status')
RESTR = sel_map('beast.vendor.profile', 'restriction')
AMODE = sel_map('beast.approval.matrix', 'mode')
ACTX = sel_map('beast.approval.matrix', 'context_applicability')
QB = sel_map('beast.operational.resource', 'qty_basis')
OT = sel_map('beast.operational.resource', 'owner_team')
MROLE = sel_map('beast.committee.template.member', 'role')
MKIND = sel_map('beast.committee.template.member', 'member_kind')

EXISTING = {}

_xm = xmap(users)
_rows = []
for _g in groups:
    for _u in _g.users:
        if _u.share or not _u.active:
            continue
        _emp = S('hr.employee').search([('user_id', '=', _u.id)], limit=1)
        _rows.append((_xm[_u.id], [
            _u.name, _u.login, _emp.department_id.name or '', _g.name,
            _emp.job_title or '', '']))
EXISTING['01'] = sorted(_rows, key=lambda r: (r[1][0], r[1][3]))

_xm = xmap(events)
EXISTING['02'] = [(_xm[e.id], [
    e.code, e.name, d(e.preprod_date_start), d(e.preprod_date_end),
    d(e.live_date_start), d(e.live_date_end), d(e.loadout_date_end),
    e.venue or '', e.festival_contact_id.name or '']) for e in events]

_xm = xmap(pools)
EXISTING['03'] = [(_xm[p.id], [
    p.code, p.name, LVL.get(p.level, ''), disp(p.parent_id),
    p.category_manager_id.name or '', '', EVM.get(p.evaluation_mode, ''),
    '', p.description or '']) for p in pools]

_coding = []
try:
    for _p in pools.filtered(
            lambda p: p.level == 'domain' and p.default_gl_account_id):
        _gl = _p.default_gl_account_id
        _rule = S('account.analytic.default').search(
            [('account_id', '=', _gl.id)], limit=1)
        _dims = S('beast.fd.gl.dimension').search(
            [('default_id', '=', _rule.id), ('applicable', '=', True)],
            order='level_index', limit=3) if _rule else \
            S('beast.fd.gl.dimension').browse()
        _cells = []
        for _ln in _dims:
            _cells += [_ln.dimension_id.name or '',
                       _ln.default_account_id.name or '',
                       'Yes' if _ln.mandatory_effective else 'No']
        _cells += [''] * (9 - len(_cells))
        _coding.append((_xm[_p.id],
                        [disp(_p), disp(_gl), _gl.name] + _cells + ['']))
except Exception:
    _coding = []
EXISTING['04'] = _coding

_xm = xmap(items)
EXISTING['05'] = [(_xm[i.id], [
    i.name, ITY.get(i.item_type, ''), disp(i.suggested_spend_pool_id),
    i.uom_id.name or '', CTX.get(i.context_applicability, ''),
    i.description or '', i.synonym_text or '', disp(i.gl_account_id),
    '']) for i in items]

_xm = xmap(vendors)
EXISTING['06'] = [(_xm[v.id], [
    v.partner_id.name, '', v.partner_id.vat or '',
    v.partner_id.country_id.name or '', v.partner_id.name,
    v.partner_id.email or '', QUAL.get(v.qualification_status, ''),
    d(v.qualification_expiry), RESTR.get(v.restriction, ''),
    v.categories or '']) for v in vendors]

_xm = xmap(matrix)
EXISTING['07'] = [(_xm[m.id], [
    m.stage_code, ACTX.get(m.context_applicability, ''),
    m.org_unit_ref or '', m.value_from, m.value_to,
    m.currency_id.name or '', AMODE.get(m.mode, ''),
    m.approver_user_id.name or '', m.approver_group_id.name or '',
    m.sequence, m.alt_user_id.name or '']) for m in matrix]

_xm = xmap(committees)
EXISTING['08'] = [(_xm[t.id], [
    t.name, t.committee_type or '', t.quorum_count,
    'Yes' if t.is_approving else 'No', int(t.default_weight or 0),
    t.description or '']) for t in committees]

_xm = xmap(members)
EXISTING['09'] = [(_xm[m.id], [
    m.template_id.name, m.user_id.name, m.user_id.login,
    MROLE.get(m.role, ''), MKIND.get(m.member_kind, ''), ''])
    for m in members]

_rate_rows = []
_xm = xmap(resources)
for _res in resources:
    _lines = S('beast.event.pricelist.line').search(
        [('resource_id', '=', _res.id)])
    _head = [_res.name, _res.code, OT.get(_res.owner_team, ''),
             _res.uom_name or '', QB.get(_res.qty_basis, '')]
    if _lines:
        _lx = xmap(_lines)
        for _ln in _lines:
            _rate_rows.append((_lx[_ln.id], _head + [
                _ln.rate, _ln.currency_id.name or '',
                disp(_ln.pricelist_id.event_id), _ln.source or '']))
    else:
        _rate_rows.append((_xm[_res.id], _head + ['', '', '', '']))
EXISTING['14'] = _rate_rows

_xm = xmap(budget_lines)
EXISTING['15'] = [(_xm[l.id], [
    '%s — %s' % (l.version_id.code or '', l.version_id.name or ''),
    disp(l.gl_account_id), l.analytic_account_ids_level_1.name or '',
    l.analytic_account_ids_level_2.name or '',
    l.analytic_account_ids_level_3.name or '', l.amount,
    l.currency_id.name or '', '', '', '']) for l in budget_lines]

# The __export__ external ids created above must outlive this shell run,
# otherwise re-importing the workbook would duplicate every record.
env.cr.commit()

wb = xlsxwriter.Workbook(OUT, {'default_date_format': 'yyyy-mm-dd'})

# ----------------------------------------------------------------------
# Styles
# ----------------------------------------------------------------------
f_title = wb.add_format({
    'bold': True, 'font_size': 20, 'font_color': '#FFFFFF',
    'bg_color': '#14141A', 'align': 'left', 'valign': 'vcenter',
    'indent': 1})
f_sub = wb.add_format({
    'font_size': 10, 'font_color': '#B06BFF', 'bg_color': '#14141A',
    'italic': True, 'indent': 1, 'valign': 'vcenter'})
f_expl = wb.add_format({
    'text_wrap': True, 'valign': 'top', 'font_size': 10,
    'bg_color': '#F6F2FC', 'border': 1, 'border_color': '#D9CCF2',
    'indent': 1})
f_hdr = wb.add_format({
    'bold': True, 'font_color': '#FFFFFF', 'bg_color': '#5E1D96',
    'text_wrap': True, 'valign': 'vcenter', 'border': 1,
    'border_color': '#3A1160'})
f_hdr_req = wb.add_format({
    'bold': True, 'font_color': '#FFFFFF', 'bg_color': '#952DEA',
    'text_wrap': True, 'valign': 'vcenter', 'border': 1,
    'border_color': '#3A1160'})
f_example = wb.add_format({
    'italic': True, 'font_color': '#6B6B7A', 'bg_color': '#F4F4F6',
    'border': 1, 'border_color': '#DDDDE3', 'text_wrap': True,
    'valign': 'top'})
f_cell = wb.add_format({'border': 1, 'border_color': '#DDDDE3',
                        'valign': 'top'})
f_num = wb.add_format({'border': 1, 'border_color': '#DDDDE3',
                       'num_format': '#,##0.00'})
f_int = wb.add_format({'border': 1, 'border_color': '#DDDDE3',
                       'num_format': '0'})
f_date = wb.add_format({'border': 1, 'border_color': '#DDDDE3',
                        'num_format': 'yyyy-mm-dd'})
f_note = wb.add_format({'font_size': 9, 'font_color': '#6B6B7A',
                        'italic': True})
f_h2 = wb.add_format({'bold': True, 'font_size': 13,
                      'font_color': '#3A1160'})
f_body = wb.add_format({'text_wrap': True, 'valign': 'top',
                        'font_size': 11})
f_step = wb.add_format({'bold': True, 'font_size': 11,
                        'font_color': '#952DEA'})
f_hdr_auto = wb.add_format({
    'bold': True, 'font_color': '#FFFFFF', 'bg_color': '#6B6B7A',
    'text_wrap': True, 'valign': 'vcenter', 'border': 1,
    'border_color': '#4A4A55'})
f_auto = wb.add_format({
    'italic': True, 'font_size': 9, 'font_color': '#6B6B7A',
    'bg_color': '#F4F4F6', 'border': 1, 'border_color': '#DDDDE3',
    'valign': 'top'})
f_exist = wb.add_format({
    'bg_color': '#EAF7EE', 'border': 1, 'border_color': '#BFE3C8',
    'valign': 'top', 'text_wrap': True})

# ----------------------------------------------------------------------
# Config sheet (validation sources) + Reference (label -> code)
# ----------------------------------------------------------------------
cfg = wb.add_worksheet('Config')
cfg.hide()
RANGES = {}
for col, (key, values) in enumerate(sorted(LISTS.items())):
    cfg.write(0, col, key)
    for row, value in enumerate(values, start=1):
        cfg.write(row, col, value)
    letter = xl_col_to_name(col)
    RANGES[key] = '=Config!$%s$2:$%s$%d' % (
        letter, letter, max(len(values) + 1, 2))

# Links sheet: per linked table, three columns — (label, system id) for
# the VLOOKUP that resolves a pick to its external id, plus a "choices"
# column the dropdowns actually read. The choices column carries the
# system labels AND a reserved block of formulas fed by this workbook's
# own sheets, so a person added on sheet 01, a pool on sheet 03 or a
# committee on sheet 08 becomes selectable on every later sheet.
lnk = wb.add_worksheet('Links')
lnk.hide()
LINK_SRC = {}           # dropdown source (choices column)
LINK_TABLE = {}         # VLOOKUP table (label -> system id)
LINK_CHOICE_SLOT = {}   # key -> (choices col, first reserved 0-based row)
for i, (key, pairs) in enumerate(sorted(LINKS.items())):
    c0, c1, c2 = 3 * i, 3 * i + 1, 3 * i + 2
    lnk.write(0, c0, key)
    lnk.write(0, c1, 'system id')
    lnk.write(0, c2, 'choices (system + this workbook)')
    if not pairs:
        pairs = [('(none in the system yet)', '')]
    for row, (label, xid) in enumerate(pairs, start=1):
        lnk.write(row, c0, label)
        lnk.write(row, c1, xid)
        lnk.write(row, c2, label)
    a, b, c = (xl_col_to_name(c0), xl_col_to_name(c1),
               xl_col_to_name(c2))
    last_row = len(pairs) + 1
    LINK_SRC[key] = '=Links!$%s$2:$%s$%d' % (
        c, c, last_row + DATA_ROWS)
    LINK_TABLE[key] = 'Links!$%s$2:$%s$%d' % (a, b, last_row)
    LINK_CHOICE_SLOT[key] = (c2, len(pairs) + 1)

SHEET_SPANS = {}        # sheet name -> (first, last) 1-based blank rows


AUTO_HELP = ('AUTO — fills itself when you pick a value from the dropdown '
             '(or is pre-filled for green existing rows). It is the '
             'permanent system identity: rows carrying one UPDATE the '
             'existing record on load instead of creating a duplicate. '
             'Never type in this column.')


def sheet(name, title, subtitle, explanation, columns, examples,
          existing=None):
    """columns: list of dicts {h, w, req, kind, list, link, help}

    ``link`` columns validate (softly) against the Links sheet of
    existing records, and each one gets a companion "System ID" column
    that resolves the picked label to its external id. ``existing`` is
    [(external id, row values)] — records already in the system, shown
    in green so the business edits them instead of re-creating them.
    """
    existing = existing or []
    linked = [i for i, c in enumerate(columns) if c.get('link')]
    base = len(columns)
    auto = [('System ID — this row', None)] + [
        ('System ID — %s' % columns[i]['h'], i) for i in linked]
    ws = wb.add_worksheet(name)
    ws.set_row(0, 34)
    last = base + len(auto) - 1
    ws.merge_range(0, 0, 0, last, title, f_title)
    ws.merge_range(1, 0, 1, last, subtitle, f_sub)
    ws.merge_range(2, 0, 5, last, explanation, f_expl)
    ws.write(6, 0, 'Purple headers marked * are mandatory. Grey rows are '
                   'EXAMPLES — delete them before sending the file back. '
                   'GREEN rows already exist in the system: edit one to '
                   'change that record, leave it to keep it. Grey "System '
                   'ID" columns fill in by themselves — never type there.',
             f_note)
    hrow = 7
    for idx, col in enumerate(columns):
        ws.write(hrow, idx,
                 ('%s *' % col['h']) if col.get('req') else col['h'],
                 f_hdr_req if col.get('req') else f_hdr)
        ws.set_column(idx, idx, col.get('w', 18))
        if col.get('help'):
            ws.write_comment(hrow, idx, col['help'],
                             {'width': 260, 'height': 110})
    for j, (header, _src) in enumerate(auto):
        idx = base + j
        ws.write(hrow, idx, header, f_hdr_auto)
        ws.set_column(idx, idx, 30)
        ws.write_comment(hrow, idx, AUTO_HELP,
                         {'width': 260, 'height': 110})
    for r, row in enumerate(examples):
        for c, value in enumerate(row):
            ws.write(hrow + 1 + r, c, value, f_example)
    first = hrow + 1 + len(examples)      # first existing (green) row
    for r, (xid, values) in enumerate(existing):
        for c in range(base):
            value = values[c] if c < len(values) else ''
            if value in (None, '', False):
                ws.write_blank(first + r, c, None, f_exist)
            else:
                ws.write(first + r, c, value, f_exist)
        ws.write(first + r, base, xid, f_auto)
    blank = first + len(existing)         # first empty data row
    end = blank + DATA_ROWS - 1           # last validated row
    fmt_by_kind = {'num': f_num, 'int': f_int, 'date': f_date}
    for idx, col in enumerate(columns):
        fmt = fmt_by_kind.get(col.get('kind'), f_cell)
        for r in range(blank, end + 1):
            ws.write_blank(r, idx, None, fmt)
        if col.get('list'):
            ws.data_validation(first, idx, end, idx, {
                'validate': 'list', 'source': RANGES[col['list']],
                'input_title': col['h'][:32],
                'input_message': (col.get('help') or '')[:255],
                'error_title': 'Pick from the list',
                'error_message': 'Use the dropdown — free text is not '
                                 'accepted for this column.'})
        elif col.get('link'):
            ws.data_validation(first, idx, end, idx, {
                'validate': 'list', 'source': LINK_SRC[col['link']],
                'error_type': 'warning',
                'input_title': col['h'][:32],
                'input_message': (col.get('help') or '')[:255],
                'error_title': 'Not a known entry',
                'error_message': 'Pick from the dropdown — it lists the '
                                 'system\'s records AND what this workbook '
                                 'adds (a person on sheet 01, a pool on '
                                 '03, a committee on 08 appear here once '
                                 'typed there). Free text stays possible '
                                 'as a last resort, with this warning.'})
        elif col.get('kind') in ('num', 'int'):
            ws.data_validation(first, idx, end, idx, {
                'validate': 'decimal', 'criteria': '>=', 'value': 0,
                'error_title': 'Numbers only',
                'error_message': 'Enter a number of 0 or more.'})
        elif col.get('kind') == 'date':
            ws.data_validation(first, idx, end, idx, {
                'validate': 'date', 'criteria': '>=',
                'value': __import__('datetime').date(2000, 1, 1),
                'error_title': 'Date format',
                'error_message': 'Use a real date, e.g. 2026-11-01.'})
    for j, (_header, src) in enumerate(auto):
        idx = base + j
        for r in range(first, end + 1):
            if src is None:
                if r >= blank:
                    ws.write_blank(r, idx, None, f_auto)
                continue
            cell = xl_rowcol_to_cell(r, src)
            table = LINK_TABLE[columns[src]['link']]
            ws.write_formula(
                r, idx,
                '=IF(%s="","",IFERROR(VLOOKUP(%s,%s,2,FALSE),'
                '"(new — not in the system yet)"))' % (cell, cell, table),
                f_auto)
    ws.freeze_panes(hrow + 1, 0)
    ws.set_default_row(18)
    SHEET_SPANS[name] = (blank + 1, end + 1)   # 1-based, for formulas
    return ws


# ======================================================================
# START HERE
# ======================================================================
start = wb.add_worksheet('START HERE')
start.set_column(0, 0, 4)
start.set_column(1, 1, 104)
start.set_row(0, 40)
start.merge_range(0, 0, 0, 1,
                  '  BEAST PROC — Business Templates Pack', f_title)
start.merge_range(1, 0, 1, 1,
                  '  Everything the business needs to decide before '
                  'day one. Fill in, send back, we load it.', f_sub)
rows = [
    ('h2', 'What this workbook is'),
    ('p', 'BEAST PROC runs procurement as one governed journey: a person '
          'requests something, it is approved, funded, competed, '
          'evaluated, awarded and turned into a purchase order — with the '
          'rules enforced by the system rather than by memory. Those rules '
          'are CONFIGURATION, and configuration is a business decision. '
          'This workbook collects those decisions in plain language.'),
    ('p', 'Each sheet covers one area, explains what it controls and who '
          'owns it, shows worked examples, and validates what you type so '
          'the answers are usable straight away.'),
    ('h2', 'How to use it'),
    ('s', '1.  Work top to bottom — the sheets are in dependency order. '
          'Later sheets refer to codes you create in earlier ones.'),
    ('s', '2.  Delete the grey EXAMPLE rows on each sheet before sending '
          'the file back. They are there to show the shape of an answer.'),
    ('s', '3.  Columns with * are mandatory. Dropdowns list the live '
          'system\'s records PLUS what you add in this workbook — a '
          'person added on sheet 01 becomes selectable for committees '
          'and approvals, a pool from sheet 03 for coding and catalogue.'),
    ('s', '4.  Hover a column header for a short note on what it means.'),
    ('s', '5.  If you cannot answer something, leave it blank and add a '
          'comment — do not invent a value. Blanks are safer than guesses.'),
    ('s', '6.  GREEN rows are what already exists in the system today, '
          'shown so you never re-create it: edit a green row to change '
          'that record, leave it alone to keep it. The grey "System ID" '
          'columns are the permanent link back to the system — they fill '
          'in by themselves (including when you pick a value from a '
          'dropdown) and must never be typed into.'),
    ('h2', 'The sheets, in order'),
    ('p', '01 People & Roles — who may do what.\n'
          '02 Events — the festival calendar procurement plans against.\n'
          '03 Spend Pools — the classification tree that governs routing, '
          'budget and ownership. THE most important sheet.\n'
          '04 Financial Coding — the GL account and dimensions each '
          'classification posts to.\n'
          '05 Catalogue Items — what people can order without describing '
          'it from scratch.\n'
          '06 Vendors — the approved vendor list and its qualification '
          'state.\n'
          '07 Approval Matrix — who approves what, at which value.\n'
          '08 Committees + 09 Committee Members — the standing bodies that '
          'evaluate tenders.\n'
          '10 Scorecards — evaluation criteria and their weights.\n'
          '11 Bid Response Forms — what vendors must answer, split '
          'technical vs commercial.\n'
          '12 Required Documents — the document set per category.\n'
          '13 Framework Agreements — pre-competed contracts that allow '
          'direct call-off.\n'
          '14 Internal Rates — MDLBEAST\'s own operational cost rates '
          '(confidential).\n'
          '15 Budgets — the budget lines requests will be checked against.'),
    ('h2', 'The five decisions that matter most on day one'),
    ('s', 'A.  The spend pool tree (sheet 03) — everything hangs off it.'),
    ('s', 'B.  The approval matrix (sheet 07) — nothing moves without it.'),
    ('s', 'C.  Financial coding (sheet 04) — no coding, no budget check.'),
    ('s', 'D.  Committees (08/09) — no committee, no tender evaluation.'),
    ('s', 'E.  Vendors (06) — only qualified vendors can be invited.'),
    ('h2', 'What happens after you send it back'),
    ('p', 'Your answers are loaded as system configuration (versioned and '
          'audited), then replayed on a test environment so you can see '
          'your own rules working end to end before go-live. Anything '
          'that conflicts with policy is raised with you rather than '
          'silently adjusted.'),
]
r = 3
for kind, text in rows:
    if kind == 'h2':
        start.write(r, 1, text, f_h2)
        r += 1
    elif kind == 's':
        start.write(r, 1, text, f_step)
        r += 1
    else:
        lines = text.count('\n') + 1
        start.merge_range(r, 1, r + max(lines, 2) - 1, 1, text, f_body)
        start.set_row(r, 15 * max(lines, 2) if lines > 1 else 30)
        r += max(lines, 2)
    r += 1

# ======================================================================
# 01 People & Roles
# ======================================================================
sheet(
    '01 People & Roles',
    '  01 · People & Roles',
    '  Owner: HR + Head of Procurement   ·   Needed: before anything else',
    'WHAT THIS CONTROLS\n'
    'BEAST PROC gives every person a role, and every role a boundary. A '
    'requester may raise requests but never approve their own. A technical '
    'evaluator scores quality but can never see prices. A bid opener runs '
    'the sealed-envelope ceremony but can never be the person who prepared '
    'the tender. Those separations are the backbone of the control '
    'environment — list the people here and the system enforces the rest.\n'
    'TIP: one person may hold several roles; add one row per person per '
    'role. Anyone who approves spend needs their approval limit captured on '
    'sheet 07.',
    [
        {'h': 'Full name', 'w': 26, 'req': True, 'link': 'User',
         'help': 'As it should appear on approvals and audit trails. Pick '
                 'an existing user to change their access, or type a new '
                 'name to create one.'},
        {'h': 'Work email', 'w': 30, 'req': True,
         'help': 'Becomes the login. Must be unique.'},
        {'h': 'Department', 'w': 24, 'req': True, 'link': 'Department',
         'help': 'Drives routing and approval scoping.'},
        {'h': 'BEAST role', 'w': 30, 'req': True, 'link': 'BEAST role',
         'help': 'One row per role. See the Reference sheet for what each '
                 'role may do.'},
        {'h': 'Job title', 'w': 24},
        {'h': 'Notes', 'w': 34,
         'help': 'e.g. "acts for the Head of Procurement during leave".'},
    ],
    [
        ['Layla Al-Harbi', 'layla.alharbi@mdlbeast.com', 'Events Production',
         'Requester', 'Production Manager', 'Raises event requirements'],
        ['Omar Nasser', 'omar.nasser@mdlbeast.com', 'Administration',
         'Bid Opener', 'Procurement Officer',
         'Second opener for the ceremony — never prepares tenders'],
    ],
    existing=EXISTING.get('01'))

# ======================================================================
# 02 Events
# ======================================================================
sheet(
    '02 Events',
    '  02 · Events',
    '  Owner: Event Production   ·   Needed: before event-context requests',
    'WHAT THIS CONTROLS\n'
    'Event procurement behaves differently from corporate procurement: it '
    'is dated, it surges, and its costs must be attributable to the show. '
    'Registering an event here gives every request a home — the dates drive '
    'lead-time checks and the operational window used to price equipment '
    'and crew (e.g. "34 equipment days"), and the event becomes a financial '
    'dimension so spend can be reported per show.\n'
    'TIP: build/pre-production, show and load-out dates are what the '
    'estimation engine multiplies by. Approximate dates are fine at first; '
    'they can be refined later.',
    [
        {'h': 'Event code', 'w': 14, 'req': True,
         'help': 'Short stable code, e.g. SS26.'},
        {'h': 'Event name', 'w': 32, 'req': True},
        {'h': 'Pre-production starts', 'w': 20, 'kind': 'date', 'req': True},
        {'h': 'Pre-production ends', 'w': 20, 'kind': 'date'},
        {'h': 'Show starts', 'w': 16, 'kind': 'date', 'req': True},
        {'h': 'Show ends', 'w': 16, 'kind': 'date', 'req': True},
        {'h': 'Load-out ends', 'w': 16, 'kind': 'date'},
        {'h': 'Venue / site', 'w': 26},
        {'h': 'Production contact', 'w': 24, 'link': 'User',
         'help': 'Person vendors and procurement chase on site. Pick an '
                 'existing user or name someone from sheet 01.'},
    ],
    [
        ['SS26', 'Soundstorm 2026', '2026-11-01', '2026-12-01',
         '2026-12-02', '2026-12-04', '2026-12-06', 'Banban, Riyadh',
         'Layla Al-Harbi'],
    ],
    existing=EXISTING.get('02'))

# ======================================================================
# 03 Spend Pools
# ======================================================================
sheet(
    '03 Spend Pools',
    '  03 · Spend Pools  (the classification tree)',
    '  Owner: Head of Procurement + Category Managers   ·   THE critical '
    'sheet',
    'WHAT THIS CONTROLS\n'
    'Every riyal of spend is classified into one tree: DOMAIN (business '
    'area) → CATEGORY → SUBCATEGORY. The classification is not a label — it '
    'is the switchboard. It decides how the need must be competed (the '
    'route floor), which budget it consumes, which GL it posts to, and '
    'which Category Manager owns the master data.\n'
    'HOW TO FILL IT: start with 8–12 domains covering your world, then '
    'categories under each, then the subcategories people actually buy '
    'against. Items are classified at SUBCATEGORY level.\n'
    'ROUTE FLOOR: the minimum competition allowed. Configuration may make '
    'a category stricter than policy, never weaker.',
    [
        {'h': 'Code', 'w': 16, 'req': True,
         'help': 'Stable, e.g. D07 / D07-C3 / D07-C3-S1.'},
        {'h': 'Name', 'w': 34, 'req': True},
        {'h': 'Level', 'w': 16, 'req': True, 'list': 'Pool level',
         'help': 'Domain → Category → Subcategory.'},
        {'h': 'Parent code', 'w': 26, 'link': 'Spend pool',
         'help': 'Blank for a domain; otherwise pick the existing parent '
                 'from the dropdown, or type the code of a row above.'},
        {'h': 'Category Manager', 'w': 24, 'link': 'User',
         'help': 'Owns catalogue items and new-item requests here. Pick '
                 'an existing user or name someone from sheet 01.'},
        {'h': 'Minimum sourcing route', 'w': 24, 'list': 'Sourcing route',
         'help': 'The weakest competition allowed for this branch.'},
        {'h': 'Evaluation strength', 'w': 22, 'list': 'Evaluation mode',
         'help': 'Leave "Inherit" unless this branch genuinely differs.'},
        {'h': 'Applies to', 'w': 18, 'list': 'Business context'},
        {'h': 'Typical examples', 'w': 40,
         'help': 'Plain examples of what belongs here — helps requesters '
                 'self-classify.'},
    ],
    [
        ['D07', 'Event Services', 'Domain', '', 'Head of Procurement',
         'Request for Quotation', 'Inherit', 'Events',
         'Everything bought to deliver a show on site'],
        ['D07-C3', 'Cleaning', 'Category', 'D07', 'Nora Faisal',
         'Request for Quotation', 'Inherit', 'Events',
         'Site cleaning, waste, washrooms'],
        ['D07-C3-S1', 'General Cleaning', 'Subcategory', 'D07-C3',
         'Nora Faisal', 'Request for Quotation', 'Inherit', 'Events',
         'Day/night cleaning crews, consumables'],
    ],
    existing=EXISTING.get('03'))

# ======================================================================
# 04 Financial Coding
# ======================================================================
sheet(
    '04 Financial Coding',
    '  04 · Financial Coding  (GL + dimensions)',
    '  Owner: FP&A / Finance   ·   Needed: before any budget check',
    'WHAT THIS CONTROLS\n'
    'Requesters never see accounting jargon — they pick what they need, and '
    'the system derives the financial identity behind it. That derivation '
    'starts from the GL account: each classification (or catalogue item) '
    'implies a GL, and the GL decides which analytic dimensions apply '
    '(department, event, cost centre, and so on).\n'
    'WHY IT MATTERS: this identity — GL plus dimensions — is the exact '
    'signature the budget check matches against, and the same signature '
    'carried to the purchase order and the ledger. No coding means no '
    'budget clearance, which means the request cannot move.\n'
    'Mark a dimension MANDATORY only when spend genuinely cannot post '
    'without it — mandatory blanks stop requests.',
    [
        {'h': 'Spend pool code', 'w': 26, 'req': True, 'link': 'Spend pool',
         'help': 'Pick an existing pool (its System ID fills itself) or '
                 'type a code you are defining on sheet 03.'},
        {'h': 'GL account code', 'w': 26, 'req': True, 'link': 'GL account',
         'help': 'The expense account this spend posts to. Pick from the '
                 'live chart of accounts.'},
        {'h': 'GL account name', 'w': 30},
        {'h': 'Dimension 1 — name', 'w': 20,
         'help': 'e.g. Department. Leave blank if not used.'},
        {'h': 'Dim 1 default value', 'w': 22},
        {'h': 'Dim 1 mandatory?', 'w': 16, 'list': 'Yes / No'},
        {'h': 'Dimension 2 — name', 'w': 20, 'help': 'e.g. Event.'},
        {'h': 'Dim 2 default value', 'w': 22},
        {'h': 'Dim 2 mandatory?', 'w': 16, 'list': 'Yes / No'},
        {'h': 'Dimension 3 — name', 'w': 20},
        {'h': 'Dim 3 default value', 'w': 22},
        {'h': 'Dim 3 mandatory?', 'w': 16, 'list': 'Yes / No'},
        {'h': 'Notes', 'w': 30},
    ],
    [
        ['D07-C3-S1', '610240', 'Site services', 'Department',
         'Events Production', 'Yes', 'Event', '(the request\'s event)',
         'Yes', 'Cost Centre', '', 'No',
         'Event is mandatory so show costs are always attributable'],
    ],
    existing=EXISTING.get('04'))

# ======================================================================
# 05 Catalogue Items
# ======================================================================
sheet(
    '05 Catalogue Items',
    '  05 · Catalogue Items',
    '  Owner: Category Managers   ·   Needed: for a shopping-style intake',
    'WHAT THIS CONTROLS\n'
    'Requesting starts like shopping: people browse a catalogue and add to '
    'a cart instead of writing free text. Every catalogued item carries its '
    'classification and financial coding with it, so a requester picking '
    '"Handheld radio" silently produces correct routing, budget identity '
    'and ownership.\n'
    'START SMALL: catalogue the 100–200 things that are ordered again and '
    'again. Anything missing can still be requested in plain words — the '
    'request proceeds while the Category Manager catalogues the item in '
    'parallel, so nobody waits.',
    [
        {'h': 'Item name', 'w': 34, 'req': True,
         'help': 'What a requester would search for.'},
        {'h': 'Type', 'w': 16, 'req': True, 'list': 'Item type'},
        {'h': 'Spend pool code', 'w': 26, 'req': True, 'link': 'Spend pool',
         'help': 'Subcategory from sheet 03 — pick an existing pool or '
                 'type a code you are defining there.'},
        {'h': 'Unit of measure', 'w': 18, 'link': 'Unit of measure'},
        {'h': 'Applies to', 'w': 16, 'list': 'Business context'},
        {'h': 'Description', 'w': 44,
         'help': 'Plain description a requester understands.'},
        {'h': 'Also known as', 'w': 30,
         'help': 'Synonyms people search by — improves findability.'},
        {'h': 'GL account code', 'w': 26, 'link': 'GL account',
         'help': 'Only if it differs from the classification default.'},
        {'h': 'Indicative price', 'w': 16, 'kind': 'num',
         'help': 'Guide price only — never a commitment.'},
    ],
    [
        ['Handheld two-way radio', 'Rental', 'D07-C5-S2', 'Units', 'Events',
         'UHF handheld radio with charger, per event', 'walkie talkie, VHF',
         '', 21.44],
        ['Site cleaning crew (day shift)', 'Service', 'D07-C3-S1', 'Days',
         'Events', 'Cleaning operative, 12-hour day shift',
         'cleaner, housekeeping', '610240', 350.0],
    ],
    existing=EXISTING.get('05'))

# ======================================================================
# 06 Vendors
# ======================================================================
sheet(
    '06 Vendors',
    '  06 · Vendors  (approved vendor list)',
    '  Owner: Procurement + Vendor Management   ·   Needed: before any '
    'invitation',
    'WHAT THIS CONTROLS\n'
    'Only QUALIFIED vendors can be invited to compete — the system refuses '
    'to invite anyone else, and records the refusal. This sheet is the '
    'starting vendor list and its state: qualified, in progress, expired, '
    'or restricted/suspended (a deliberate block that only the Head of '
    'Procurement can lift).\n'
    'A vendor also needs a portal contact: that is who receives invitations '
    'and submits bids. Qualification expiry is real — an expired vendor '
    'drops out of competitions until re-qualified.',
    [
        {'h': 'Vendor legal name', 'w': 34, 'req': True},
        {'h': 'Trading name', 'w': 26},
        {'h': 'VAT / CR number', 'w': 22, 'req': True},
        {'h': 'Country', 'w': 16},
        {'h': 'Portal contact name', 'w': 24, 'req': True},
        {'h': 'Portal contact email', 'w': 30, 'req': True,
         'help': 'Receives invitations and submits bids.'},
        {'h': 'Qualification status', 'w': 20, 'req': True,
         'list': 'Qualification'},
        {'h': 'Qualified until', 'w': 16, 'kind': 'date',
         'help': 'After this date the vendor cannot be invited.'},
        {'h': 'Restriction', 'w': 16, 'list': 'Restriction'},
        {'h': 'Categories they serve', 'w': 34,
         'help': 'Spend pool codes from sheet 03, comma separated.'},
    ],
    [
        ['Arkaz Saudi Contracting Co.', 'Arkaz', '311111111111199',
         'Saudi Arabia', 'Sara Idris', 'sara@arkaz.example', 'Qualified',
         '2027-06-30', 'None', 'D07-C3-S1, D07-C3-S2'],
    ],
    existing=EXISTING.get('06'))

# ======================================================================
# 07 Approval Matrix
# ======================================================================
sheet(
    '07 Approval Matrix',
    '  07 · Approval Matrix  (delegation of authority)',
    '  Owner: Head of Procurement + Finance   ·   Needed: nothing moves '
    'without it',
    'WHAT THIS CONTROLS\n'
    'Who must approve a request, at which value, in which department. The '
    'system resolves the chain from these rows — nothing is hard-coded, so '
    'this sheet IS your delegation of authority.\n'
    'HOW BANDS WORK: give each approval stage a set of value bands with no '
    'gaps (e.g. 0–100k, 100k–500k, 500k and above). A request takes the row '
    'whose band contains its value.\n'
    'MODES: "Single" = any one listed approver may decide. "Sequential" = '
    'they approve in order. "Parallel" = all must approve.\n'
    'ALWAYS TRUE, regardless of what you write: a person can never approve '
    'their own request. If a band resolves to only the requester, the '
    'approval escalates rather than stalling.',
    [
        {'h': 'Approval stage', 'w': 20, 'req': True,
         'link': 'Approval stage',
         'help': 'business_review = the business case; budget_check = '
                 'funding; doa_approval = the value authority.'},
        {'h': 'Applies to', 'w': 16, 'list': 'Business context'},
        {'h': 'Department', 'w': 24, 'link': 'Department',
         'help': 'Blank = every department.'},
        {'h': 'Value from', 'w': 16, 'kind': 'num', 'req': True},
        {'h': 'Value to', 'w': 16, 'kind': 'num', 'req': True,
         'help': 'Use a very large number for the top band.'},
        {'h': 'Currency', 'w': 12, 'link': 'Currency'},
        {'h': 'Mode', 'w': 16, 'req': True, 'list': 'Approval mode'},
        {'h': 'Approver — person', 'w': 26, 'link': 'User',
         'help': 'Name a person OR a role, not usually both. Pick an '
                 'existing user or someone from sheet 01.'},
        {'h': 'Approver — role', 'w': 26, 'link': 'BEAST role'},
        {'h': 'Order', 'w': 10, 'kind': 'int',
         'help': 'Only for Sequential mode: 1, 2, 3…'},
        {'h': 'Deputy (holiday cover)', 'w': 24, 'link': 'User'},
    ],
    [
        ['business_review', 'Both', 'Events Production', 0, 100000, 'SAR',
         'Single — any listed approver', 'Layla Al-Harbi', '', 1, 'Omar Nasser'],
        ['doa_approval', 'Both', '', 500000, 999999999, 'SAR',
         'Sequential', '', 'Head of Procurement', 1, ''],
    ],
    existing=EXISTING.get('07'))

# ======================================================================
# 08 Committees
# ======================================================================
sheet(
    '08 Committees',
    '  08 · Committees  (standing bodies)',
    '  Owner: Head of Procurement   ·   Needed: before any tender '
    'evaluation',
    'WHAT THIS CONTROLS\n'
    'Tenders are judged by committees, not individuals. Define each '
    'standing committee once here (its people go on sheet 09) and it can be '
    'attached to any tender in one click.\n'
    'TECHNICAL committees score quality and can never see prices. '
    'COMMERCIAL committees score price and terms, and only after the '
    'technical result is locked.\n'
    'QUORUM is the minimum number of voting members (chair included) — '
    'policy usually says 3, 5 or 7. An APPROVING committee is one whose '
    'chair formally approves or rejects the outcome.\n'
    'Every member declares any conflict of interest per tender; a '
    'conflicted member is replaced by a declared alternate before the '
    'committee can start.',
    [
        {'h': 'Committee name', 'w': 36, 'req': True},
        {'h': 'Type', 'w': 18, 'req': True, 'list': 'Criterion kind',
         'help': 'Technical (quality) or Commercial (price and terms).'},
        {'h': 'Quorum', 'w': 12, 'kind': 'int', 'req': True,
         'help': 'Minimum voting members: 3, 5 or 7.'},
        {'h': 'Approves the outcome?', 'w': 20, 'list': 'Yes / No'},
        {'h': 'Weight %', 'w': 12, 'kind': 'int',
         'help': 'Only when several committees share one decision.'},
        {'h': 'Scope / when used', 'w': 44,
         'help': 'e.g. "all event services tenders above SAR 1M".'},
    ],
    [
        ['Technical Evaluation Committee — Event Services', 'Technical', 3,
         'Yes', 100, 'All event-services RFPs and open tenders'],
        ['Commercial Evaluation Committee', 'Commercial', 3, 'No', 100,
         'Opens only after the technical stage is locked'],
    ],
    existing=EXISTING.get('08'))

# ======================================================================
# 09 Committee Members
# ======================================================================
sheet(
    '09 Committee Members',
    '  09 · Committee Members',
    '  Owner: Head of Procurement   ·   Fill together with sheet 08',
    'WHAT THIS CONTROLS\n'
    'Who sits on each committee and in what capacity. Exactly ONE chair and '
    'at most ONE secretary per committee; the secretary organises but does '
    'not vote; observers see but never score.\n'
    'EXTERNAL members are outside experts who get portal access to score '
    'the technical side only — they never reach commercial data.\n'
    'The same person may sit on several committees. Members are reusable; '
    'the conflict-of-interest declaration is not — it is made fresh for '
    'every tender.',
    [
        {'h': 'Committee name', 'w': 36, 'req': True, 'link': 'Committee',
         'help': 'Pick an existing committee or match a name on sheet 08 '
                 'exactly.'},
        {'h': 'Member name', 'w': 26, 'req': True, 'link': 'User',
         'help': 'Pick an existing user (the member must have a login), '
                 'or name someone you are adding on sheet 01.'},
        {'h': 'Member email', 'w': 30, 'req': True},
        {'h': 'Capacity', 'w': 18, 'req': True, 'list': 'Committee role',
         'help': 'One chair; secretary does not vote.'},
        {'h': 'Internal or external', 'w': 20, 'list': 'Member kind'},
        {'h': 'Area of expertise', 'w': 34},
    ],
    [
        ['Technical Evaluation Committee — Event Services', 'Nora Faisal',
         'nora.faisal@mdlbeast.com', 'Chairperson', 'Internal',
         'Site operations'],
        ['Technical Evaluation Committee — Event Services', 'Yousef Amin',
         'yousef.amin@mdlbeast.com', 'Voting Member', 'Internal', 'HSE'],
        ['Technical Evaluation Committee — Event Services', 'Dana Rahal',
         'dana@safety-consult.example', 'Voting Member', 'External',
         'Independent safety assessor'],
    ],
    existing=EXISTING.get('09'))

# ======================================================================
# 10 Scorecards
# ======================================================================
sheet(
    '10 Scorecards',
    '  10 · Scorecards  (evaluation criteria and weights)',
    '  Owner: Head of Procurement   ·   Policy-anchored — change with care',
    'WHAT THIS CONTROLS\n'
    'How bids are scored. Criteria are split TECHNICAL (quality, capability, '
    'safety) and COMMERCIAL (price and terms). Each side\'s weights must '
    'total 100.\n'
    'THE MATH: every reviewer scores each criterion 0–100; the reviewers\' '
    'scores are averaged, multiplied by the criterion weight, and summed. '
    'A vendor must reach the technical pass mark (policy: 70 out of 100) to '
    'have its price opened at all. The final ranking combines technical and '
    'commercial (policy: 60% / 40%).\n'
    'PRICE IS AUTOMATIC: mark the price criterion "Yes" in the auto-score '
    'column and the system scores it from the offers (lowest = 100) instead '
    'of asking a person.',
    [
        {'h': 'Scorecard name', 'w': 30, 'req': True,
         'help': 'e.g. Standard Tender Scorecard.'},
        {'h': 'Side', 'w': 16, 'req': True, 'list': 'Criterion kind'},
        {'h': 'Criterion code', 'w': 14, 'req': True,
         'help': 'T1…T9 / C1…C5.'},
        {'h': 'Criterion name', 'w': 40, 'req': True},
        {'h': 'Weight %', 'w': 12, 'kind': 'int', 'req': True,
         'help': 'Must total 100 per side.'},
        {'h': 'Auto-scored price?', 'w': 18, 'list': 'Yes / No'},
        {'h': 'What good looks like', 'w': 48,
         'help': 'Guidance reviewers see while scoring.'},
    ],
    [
        ['Standard Tender Scorecard', 'Technical', 'T1',
         'Relevant experience & track record', 20, 'No',
         'Comparable festival-scale contracts with references'],
        ['Standard Tender Scorecard', 'Technical', 'T4',
         'Safety record & HSE capability', 15, 'No',
         'Incident statistics, HSE plan, certifications'],
        ['Standard Tender Scorecard', 'Commercial', 'C1',
         'Price competitiveness', 60, 'Yes',
         'Scored automatically from the submitted prices'],
    ])

# ======================================================================
# 11 Bid Response Forms
# ======================================================================
sheet(
    '11 Bid Response Forms',
    '  11 · Bid Response Forms  (what vendors must answer)',
    '  Owner: Tender Administrator + Category Managers',
    'WHAT THIS CONTROLS\n'
    'The questions a vendor answers when bidding, and — critically — which '
    'ENVELOPE each answer belongs to.\n'
    'TECHNICAL envelope: method, team, safety, references. Opened and '
    'scored first, with prices invisible.\n'
    'COMMERCIAL envelope: prices, payment terms, validity. Sealed until the '
    'technical result is locked, and never opened at all for a vendor that '
    'failed the technical pass mark.\n'
    'ADMINISTRATIVE: licences, registration documents.\n'
    'Putting a price question in the technical envelope would break the '
    'blind evaluation — when in doubt, ask procurement.',
    [
        {'h': 'Form name', 'w': 30, 'req': True,
         'help': 'e.g. Event Services — Standard Bid Form.'},
        {'h': 'Envelope', 'w': 18, 'req': True, 'list': 'Envelope'},
        {'h': 'Question / field', 'w': 44, 'req': True},
        {'h': 'Answer type', 'w': 16, 'req': True, 'list': 'Answer type'},
        {'h': 'Mandatory?', 'w': 14, 'list': 'Yes / No'},
        {'h': 'Choices (if a list)', 'w': 34,
         'help': 'Separate with a semicolon.'},
        {'h': 'Guidance to the vendor', 'w': 44},
    ],
    [
        ['Event Services — Standard Bid Form', 'Technical',
         'Describe your crew deployment plan per shift', 'Text', 'Yes', '',
         'Include supervisor ratios and shift rotation'],
        ['Event Services — Standard Bid Form', 'Technical',
         'Attach your HSE plan', 'File upload', 'Yes', '', 'PDF preferred'],
        ['Event Services — Standard Bid Form', 'Commercial',
         'Payment terms offered', 'Selection', 'Yes',
         '30 days; 45 days; 60 days', ''],
    ])

# ======================================================================
# 12 Required Documents
# ======================================================================
sheet(
    '12 Required Documents',
    '  12 · Required Documents  (per category)',
    '  Owner: Procurement + Legal   ·   Also known as the category package',
    'WHAT THIS CONTROLS\n'
    'The document set a request or a bid must carry for a given category — '
    'the checklist the system holds people to instead of relying on memory. '
    'Examples: a scope of work for services, a safety file for site work, '
    'insurance certificates, a signed declaration.\n'
    'MANDATORY documents block progress until provided. Mark something '
    'mandatory only when it truly must exist at that point — everything '
    'else can be recommended.',
    [
        {'h': 'Package name', 'w': 32, 'req': True,
         'help': 'e.g. Event site services — document set.'},
        {'h': 'Applies to', 'w': 16, 'list': 'Business context'},
        {'h': 'Department', 'w': 22, 'link': 'Department',
         'help': 'Blank = every department.'},
        {'h': 'Document', 'w': 34, 'req': True},
        {'h': 'Document type', 'w': 20, 'req': True, 'list': 'Document type'},
        {'h': 'Mandatory?', 'w': 14, 'list': 'Yes / No'},
        {'h': 'Who provides it', 'w': 22,
         'help': 'Requester, vendor, legal…'},
        {'h': 'Notes', 'w': 34},
    ],
    [
        ['Event site services — document set', 'Events', 'Events Production',
         'Scope of work', 'Specification', 'Yes', 'Requester',
         'Must state shifts, areas and standards'],
        ['Event site services — document set', 'Events', 'Events Production',
         'Public liability insurance', 'Certificate', 'Yes', 'Vendor',
         'Valid through the event window'],
    ])

# ======================================================================
# 13 Framework Agreements
# ======================================================================
sheet(
    '13 Framework Agreements',
    '  13 · Framework Agreements  (pre-competed contracts)',
    '  Owner: Procurement + Legal   ·   Optional but high value',
    'WHAT THIS CONTROLS\n'
    'A framework (or MSA) is a contract that was already competed properly. '
    'Because the competition happened once, covered items can be called off '
    'directly — no new tender — as long as every condition still holds: the '
    'agreement is live, the vendor is eligible, the item is in scope, the '
    'ceiling is not exhausted and the price version is valid.\n'
    'If any condition fails the system will NOT quietly call off; it says '
    'why and routes the need competitively instead.\n'
    'This is the single biggest lever for speed on repeat spend.',
    [
        {'h': 'Agreement reference', 'w': 20, 'req': True,
         'help': 'e.g. MSA-014.'},
        {'h': 'Vendor', 'w': 30, 'req': True, 'link': 'Vendor',
         'help': 'Pick an existing vendor or one you are adding on '
                 'sheet 06.'},
        {'h': 'Title / scope', 'w': 40, 'req': True},
        {'h': 'Spend pools covered', 'w': 30, 'req': True,
         'help': 'Codes from sheet 03, comma separated.'},
        {'h': 'Valid from', 'w': 14, 'kind': 'date', 'req': True},
        {'h': 'Valid to', 'w': 14, 'kind': 'date', 'req': True},
        {'h': 'Ceiling value', 'w': 18, 'kind': 'num',
         'help': 'Maximum spend across the life of the agreement.'},
        {'h': 'Currency', 'w': 12, 'link': 'Currency'},
        {'h': 'Call-off needs approval?', 'w': 20, 'list': 'Yes / No'},
        {'h': 'Notes', 'w': 34},
    ],
    [
        ['MSA-014', 'Arkaz Saudi Contracting Co.',
         'Site cleaning services across all 2026 events',
         'D07-C3-S1, D07-C3-S2', '2026-01-01', '2026-12-31', 4000000, 'SAR',
         'Yes', 'Rates fixed per the 2026 price list'],
    ])

# ======================================================================
# 14 Internal Rates
# ======================================================================
sheet(
    '14 Internal Rates',
    '  14 · Internal Rates  (MDLBEAST own costs — CONFIDENTIAL)',
    '  Owner: FP&A + Event Operations   ·   Never shared with vendors',
    'WHAT THIS CONTROLS\n'
    'What it costs MDLBEAST to support an event itself — crew meals, radios, '
    'buggies, accommodation, plant. When a vendor states facts in its bid '
    '("70 radios for the full build"), the system turns those facts into an '
    'internal cost estimate using these rates, so the true cost of an offer '
    'is visible, not just the invoice price.\n'
    'CONFIDENTIAL: these rates are invisible to vendors and to technical '
    'evaluators by design.\n'
    'HOW QUANTITY IS DERIVED: pick the basis — e.g. "Count × Days" for '
    'radios, "People × Service Days" for meals — and the engine multiplies '
    'the vendor\'s stated facts accordingly. It never guesses: an unclear '
    'fact becomes a clarification, not an invented number.',
    [
        {'h': 'Resource name', 'w': 34, 'req': True},
        {'h': 'Code', 'w': 18, 'req': True},
        {'h': 'Cost area', 'w': 20, 'req': True, 'list': 'Owner team',
         'help': 'Which team owns and confirms this cost.'},
        {'h': 'Priced per (unit)', 'w': 20, 'req': True,
         'help': 'e.g. radio-day, meal, room-night.'},
        {'h': 'Quantity basis', 'w': 24, 'req': True,
         'list': 'Quantity basis'},
        {'h': 'Rate', 'w': 14, 'kind': 'num', 'req': True},
        {'h': 'Currency', 'w': 12, 'link': 'Currency'},
        {'h': 'Applies to event', 'w': 26, 'link': 'Event',
         'help': 'Blank = a standing rate for every event.'},
        {'h': 'Source of the rate', 'w': 34,
         'help': 'Contract, quote, travel policy year…'},
    ],
    [
        ['Radio', 'OPS-RADIO', 'Event Operations', 'radio-day',
         'Count × Days', 21.44, 'SAR', 'SS26', '2026 rate card'],
        ['Lunch', 'OPS-LUNCH', 'Catering', 'meal',
         'People × Service Days', 45.50, 'SAR', 'SS26',
         'Catering contract 2026'],
    ],
    existing=EXISTING.get('14'))

# ======================================================================
# 15 Budgets
# ======================================================================
sheet(
    '15 Budgets',
    '  15 · Budgets',
    '  Owner: FP&A   ·   Needed: before any request can clear funding',
    'WHAT THIS CONTROLS\n'
    'The money requests are checked against. Every line of a request '
    'produces a financial signature (GL account plus dimensions, see sheet '
    '04) and must find a budget line with exactly that signature and enough '
    'available amount. Clearance then RESERVES the money, so two requests '
    'cannot spend it twice.\n'
    'If a budget line is short, the shortfall is handled by a governed '
    'transfer — approved, evidenced and audited — not by quietly '
    'overspending.\n'
    'Give each line the same dimensions you defined on sheet 04, or the '
    'match will fail.',
    [
        {'h': 'Budget name / version', 'w': 28, 'req': True,
         'help': 'e.g. FY2026 Event Operations.'},
        {'h': 'GL account code', 'w': 26, 'req': True,
         'link': 'GL account'},
        {'h': 'Dimension 1 value', 'w': 24,
         'help': 'e.g. the department.'},
        {'h': 'Dimension 2 value', 'w': 24, 'help': 'e.g. the event.'},
        {'h': 'Dimension 3 value', 'w': 24},
        {'h': 'Planned amount', 'w': 18, 'kind': 'num', 'req': True},
        {'h': 'Currency', 'w': 12, 'link': 'Currency'},
        {'h': 'Period from', 'w': 14, 'kind': 'date'},
        {'h': 'Period to', 'w': 14, 'kind': 'date'},
        {'h': 'Owner', 'w': 22, 'link': 'User',
         'help': 'Who defends this budget.'},
    ],
    [
        ['FY2026 Event Operations', '610240', 'Events Production', 'SS26',
         '', 3500000, 'SAR', '2026-01-01', '2026-12-31', 'Layla Al-Harbi'],
    ],
    existing=EXISTING.get('15'))

# ======================================================================
# Workbook-aware choices: what you type on one sheet becomes selectable
# on the others (people -> committees & approvers, pools -> coding &
# catalogue, committees -> members, events, vendors, GL codes).
# ======================================================================
def feed_choices(key, sheet_name, code_col, name_col=None):
    """Mirror the sheet's NEW (blank-section) rows into the reserved part
    of the Links choices column. code+name pairs render "CODE — Name"
    exactly like the system entries, so one dropdown carries both."""
    col, row0 = LINK_CHOICE_SLOT[key]
    first, last = SHEET_SPANS[sheet_name]
    code_l = xl_col_to_name(code_col)
    for i in range(min(DATA_ROWS, last - first + 1)):
        src = "'%s'!%s%d" % (sheet_name, code_l, first + i)
        if name_col is None:
            formula = '=IF(%s="","",%s)' % (src, src)
        else:
            nm = "'%s'!%s%d" % (sheet_name, xl_col_to_name(name_col),
                                first + i)
            formula = ('=IF(%s="","",IF(%s="",%s,%s&" — "&%s))'
                       % (src, nm, src, src, nm))
        lnk.write_formula(row0 + i, col, formula)


feed_choices('User', '01 People & Roles', 0)
feed_choices('Event', '02 Events', 0, 1)
feed_choices('Spend pool', '03 Spend Pools', 0, 1)
feed_choices('GL account', '04 Financial Coding', 1)
feed_choices('Vendor', '06 Vendors', 0)
feed_choices('Committee', '08 Committees', 0)

# ======================================================================
# Reference sheet — label → technical code
# ======================================================================
ref = wb.add_worksheet('Reference')
ref.set_column(0, 0, 26)
ref.set_column(1, 1, 40)
ref.set_column(2, 2, 26)
ref.set_row(0, 30)
ref.merge_range(0, 0, 0, 2, '  Reference — what the dropdown values mean',
                f_title)
ref.write(1, 0, 'List', f_hdr)
ref.write(1, 1, 'What you pick', f_hdr)
ref.write(1, 2, 'System code', f_hdr)
row = 2
for key, label, code in CODEMAP:
    ref.write(row, 0, key, f_cell)
    ref.write(row, 1, label, f_cell)
    ref.write(row, 2, code, f_cell)
    row += 1
ref.freeze_panes(2, 0)

wb.close()
print('WROTE', OUT)
