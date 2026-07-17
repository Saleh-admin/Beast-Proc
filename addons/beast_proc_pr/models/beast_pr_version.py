# -*- coding: utf-8 -*-
"""PR version snapshots (merge plan 2.4, Ticket 9.1 version preservation).

Every submission freezes a full content snapshot as an immutable version
row: v1 is the original submission, v2+ are resubmissions after returns or
controlled amendments. The PR renders a field-by-field comparison of the
two latest versions, so approvers re-deciding an amended request see
EXACTLY what changed — not a prose promise.
"""
import json

from odoo import api, fields, models, _
from odoo.tools import html_escape


class BeastPrVersion(models.Model):
    _name = 'beast.pr.version'
    _description = 'BEAST PROC PR Version Snapshot'
    _order = 'version_no desc'

    request_id = fields.Many2one(
        'beast.proc.request', required=True, index=True, ondelete='cascade',
        readonly=True)
    version_no = fields.Integer(readonly=True, string='Version')
    snapshot_json = fields.Text(readonly=True)
    reason = fields.Text(readonly=True)
    created_by_id = fields.Many2one(
        'res.users', readonly=True, string='Submitted By',
        default=lambda self: self.env.uid)

    def name_get(self):
        return [(v.id, _('%s v%d') % (v.request_id.reference, v.version_no))
                for v in self]

    def write(self, vals):
        self.env['beast.error.code'].raise_error(
            'APR-001', reason=_('Version snapshots are append-only '
                                '(version preservation).'),
            required_action=_('History is corrected by a new submission, '
                              'never by editing a snapshot.'))

    def unlink(self):
        self.env['beast.error.code'].raise_error(
            'APR-001', reason=_('Version snapshots are evidence and are '
                                'never deleted.'),
            required_action=_('Archive the request instead.'))

    # ------------------------------------------------------------------
    # Comparison rendering
    # ------------------------------------------------------------------
    @api.model
    def render_diff(self, old_snapshot, new_snapshot, old_label, new_label):
        """Field-by-field HTML comparison of two snapshots (header changes
        + line adds/removes/changes)."""
        esc = html_escape
        rows = []
        old_header = old_snapshot.get('header', {})
        new_header = new_snapshot.get('header', {})
        for key in sorted(set(old_header) | set(new_header)):
            a, b = old_header.get(key), new_header.get(key)
            if a != b:
                rows.append(
                    '<tr><td>%s</td><td class="text-muted">%s</td>'
                    '<td class="text-danger">%s</td>'
                    '<td class="text-success">%s</td></tr>'
                    % (_('Header'), esc(str(key)),
                       esc('—' if a in (None, False) else str(a)),
                       esc('—' if b in (None, False) else str(b))))
        old_lines = {l['key']: l for l in old_snapshot.get('lines', [])}
        new_lines = {l['key']: l for l in new_snapshot.get('lines', [])}
        for key in sorted(set(old_lines) | set(new_lines), key=str):
            a, b = old_lines.get(key), new_lines.get(key)
            if a and not b:
                rows.append(
                    '<tr><td>%s</td><td>%s</td>'
                    '<td class="text-danger">%s</td><td>—</td></tr>'
                    % (_('Line removed'), esc(a.get('name') or ''),
                       esc(self._line_summary(a))))
            elif b and not a:
                rows.append(
                    '<tr><td>%s</td><td>%s</td><td>—</td>'
                    '<td class="text-success">%s</td></tr>'
                    % (_('Line added'), esc(b.get('name') or ''),
                       esc(self._line_summary(b))))
            elif a != b:
                rows.append(
                    '<tr><td>%s</td><td>%s</td>'
                    '<td class="text-danger">%s</td>'
                    '<td class="text-success">%s</td></tr>'
                    % (_('Line changed'), esc(b.get('name') or ''),
                       esc(self._line_summary(a)),
                       esc(self._line_summary(b))))
        if not rows:
            return '<p class="text-muted">%s</p>' % _(
                'No content difference between %s and %s.') % (
                esc(old_label), esc(new_label))
        return (
            '<table class="table table-sm o_main_table">'
            '<thead><tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr>'
            '</thead><tbody>%s</tbody></table>'
            % (_('What'), _('Where'), esc(old_label), esc(new_label),
               ''.join(rows)))

    @api.model
    def _line_summary(self, line):
        return _('%s × %s @ %s = %s') % (
            line.get('qty'), line.get('uom') or '',
            line.get('price'), line.get('subtotal'))


class BeastProcRequestVersions(models.Model):
    _inherit = 'beast.proc.request'

    version_ids = fields.One2many(
        'beast.pr.version', 'request_id', string='Versions')
    version_count = fields.Integer(compute='_compute_version_diff')
    version_diff_html = fields.Html(
        compute='_compute_version_diff', sanitize=False,
        string='Latest Changes',
        help="Field-by-field comparison of the two latest submitted "
             "versions — what the re-approval is actually deciding on.")

    @api.depends('version_ids')
    def _compute_version_diff(self):
        for rec in self:
            versions = rec.version_ids.sorted('version_no')
            rec.version_count = len(versions)
            if len(versions) < 2:
                rec.version_diff_html = False
                continue
            old, new = versions[-2], versions[-1]
            rec.version_diff_html = self.env['beast.pr.version'].render_diff(
                json.loads(old.snapshot_json), json.loads(new.snapshot_json),
                _('v%d') % old.version_no, _('v%d') % new.version_no)

    def _version_snapshot(self):
        """The submitted content, field by field — the diff's raw input."""
        self.ensure_one()
        header = {
            'Context': self.context_type,
            'Business Org': self.org_unit_ref or False,
            'Event': self.event_ref or False,
            'Need Date': str(self.need_date or ''),
            'Description': self.description or False,
            'Currency': self.currency_id.name,
            'Total': self.amount_total,
            'Cost String': self.cost_string or False,
        }
        for i in range(1, 11):
            field = 'analytic_account_ids_level_%d' % i
            if field in self._fields and self[field]:
                header['Dimension L%d' % i] = self[field].display_name
        lines = [{
            'key': line.id,
            'name': line.name or (line.catalogue_item_id.name or ''),
            'item': line.catalogue_item_id.code or False,
            'qty': line.quantity,
            'uom': line.uom_id.name,
            'price': line.price_estimate,
            'subtotal': line.subtotal,
            'cost_string': line.cost_string or False,
        } for line in self.line_ids]
        return {'header': header, 'lines': lines}

    def _record_submitted_version(self, reason):
        self.ensure_one()
        # sudo + context bypass: the row is engine-written evidence
        self.env['beast.pr.version'].sudo().create({
            'request_id': self.id,
            'version_no': len(self.version_ids) + 1,
            'snapshot_json': json.dumps(self._version_snapshot(),
                                        default=str),
            'reason': reason,
            'created_by_id': self.env.uid,
        })
