# -*- coding: utf-8 -*-
"""Ready reports + governed report builder (Ticket §12.1/§12.5/§12.6).

``beast.report.definition`` IS the builder: Buyers (and admins) create
DRAFT definitions on top of a semantic dataset; publication is
maker-checker controlled — only a BEAST administrator who is NOT the
creator can publish (SoD via ``assert_different_user``), audited as
``REP-PUBLISH``. The Reporting Center (ZREP01) lists published
definitions; the Report Builder (ZRPTB01) lists everything.

Execution opens a native window action on the dataset's model
(drillable list/pivot — Ticket §12.3 grouping/subtotal/drill through
standard views), audited ``REP-RUN``. Exports register with the audit
trail (``REP-EXPORT``) and, defensively, with the existing
``wt_export_logger`` ``export.log`` when present (R-013). Heavy runs go
through :meth:`action_execute_async` (one-shot cron + activity with a
CSV attachment), audited ``REP-ASYNC``.
"""
import base64
import csv
import io
from datetime import timedelta

from odoo import api, fields, models, _
from odoo.tools.safe_eval import safe_eval

DEFINITION_STATES = [
    ('draft', 'Draft'),
    ('published', 'Published'),
    ('archived', 'Archived'),
]


class BeastReportDefinition(models.Model):
    _name = 'beast.report.definition'
    _description = 'BEAST Report Definition (Ready Report / Builder)'
    _inherit = ['mail.thread']
    _order = 'code'

    code = fields.Char(
        required=True, index=True, tracking=True,
        help="Catalogue code, e.g. ZREP-PR-001 (Ticket §12.6).")
    name = fields.Char(required=True, tracking=True)
    dataset_id = fields.Many2one(
        'beast.report.dataset', required=True, ondelete='restrict',
        index=True,
        help="The governed semantic dataset the report reads through — "
             "the only data door.")
    category = fields.Selection([
        ('requests', 'Requests'),
        ('budget', 'Budget'),
        ('sourcing', 'Sourcing'),
        ('tendering', 'Tendering'),
        ('evaluation', 'Evaluation'),
        ('award', 'Award'),
        ('contract', 'Contract'),
        ('po', 'Purchase Orders'),
        ('delivery', 'Delivery'),
        ('vendor', 'Vendor'),
        ('governance', 'Governance'),
        ('management', 'Management'),
        ('other', 'Other'),
    ], default='other', required=True, index=True,
        help="Catalogue taxonomy (merge plan 7.3) — the browse axis of "
             "the report catalogue.")
    description = fields.Text()
    selection_fields = fields.Text(
        string='Selection Screen (JSON)',
        help='JSON list describing the selection screen, e.g. '
             '[{"field": "state", "label": "Status", "type": "selection"}].')
    default_domain = fields.Char(
        default='[]',
        help="Default filter applied on execution (Odoo domain literal).")
    groupby_default = fields.Char(
        help="Comma-separated default grouping, e.g. 'state'.")
    measure_fields = fields.Char(
        help="Comma-separated numeric measures, e.g. 'amount_total'.")
    state = fields.Selection(
        DEFINITION_STATES, default='draft', required=True, index=True,
        tracking=True, copy=False)
    published_by_id = fields.Many2one(
        'res.users', readonly=True, copy=False, string='Published By')
    published_at = fields.Datetime(readonly=True, copy=False)
    variant_ids = fields.One2many(
        'beast.report.variant', 'definition_id', string='Variants')
    company_id = fields.Many2one(
        'res.company', default=lambda self: self.env.company)

    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'Report code must be unique.'),
    ]

    # ------------------------------------------------------------------
    # Maker-checker publication (Ticket §12.5 Publish)
    # ------------------------------------------------------------------
    def action_publish(self):
        Sod = self.env['beast.sod.rule']
        for rec in self:
            if rec.state != 'draft':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Only draft definitions can be published '
                             '(%s is %s).') % (rec.code, rec.state),
                    required_action=_('Create a new draft version for '
                                      'changes to a published report.'),
                    owner=_('System Administrator'),
                    reference=rec.code)
            if not self.env.user.has_group(
                    'beast_proc_core.group_beast_admin'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Publishing governed reports requires the '
                             'BEAST Administrator role.'),
                    required_action=_('Route the draft to a BEAST '
                                      'administrator for publication.'),
                    owner=_('System Administrator'),
                    reference=rec.code)
            # Maker-checker: the publisher must differ from the creator.
            Sod.assert_different_user(
                rec, rec.create_uid, 'SOD-REP-PUBLISH',
                _('Publishing report definition %s') % rec.code)
            rec.write({
                'state': 'published',
                'published_by_id': self.env.uid,
                'published_at': fields.Datetime.now(),
            })
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'REP-PUBLISH',
                reason=_('Report %s published (maker %s / checker %s).')
                       % (rec.code, rec.create_uid.login,
                          self.env.user.login),
                old_value='draft', new_value='published')
        return True

    def action_archive_definition(self):
        for rec in self:
            old = rec.state
            rec.write({'state': 'archived'})
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'REP-ARCHIVE',
                reason=_('Report %s archived.') % rec.code,
                old_value=old, new_value='archived')
        return True

    # ------------------------------------------------------------------
    # Execution (F8) — native drillable views on the dataset model
    # ------------------------------------------------------------------
    def _execution_domain(self):
        self.ensure_one()
        try:
            return safe_eval(self.default_domain or '[]') or []
        except Exception:
            return []

    def action_execute(self):
        self.ensure_one()
        dataset = self.dataset_id
        dataset._check_access()
        domain = self._execution_domain()
        context = {}
        if self.groupby_default:
            context['group_by'] = [
                g.strip() for g in self.groupby_default.split(',')
                if g.strip()]
        self.env['beast.audit.event'].log(
            self._name, self.id, 'REP-RUN',
            stage_code=dataset.code,
            reason='code=%s domain=%s groupby=%s'
                   % (self.code, domain, self.groupby_default or ''))
        self._log_execution('execute', 'domain=%s' % (domain,))
        return {
            'type': 'ir.actions.act_window',
            'name': '%s (%s)' % (self.name, self.code),
            'res_model': dataset.model_name,
            'view_mode': 'tree,form,pivot',
            'domain': domain,
            'context': context,
            'target': 'current',
        }

    # ------------------------------------------------------------------
    # Export hook (R-013)
    # ------------------------------------------------------------------
    def log_export(self, fmt='csv'):
        """Register an export of this report: REP-EXPORT audit event plus,
        defensively, an ``export.log`` row when ``wt_export_logger`` is
        installed (Reconciliation R-013)."""
        self.ensure_one()
        exported_fields = self.dataset_id._allowed_field_names()
        self.env['beast.audit.event'].log(
            self._name, self.id, 'REP-EXPORT',
            stage_code=self.dataset_id.code,
            reason=_('Report %s exported as %s.') % (self.code, fmt),
            new_value=fmt)
        self._log_execution('export', 'format=%s fields=%s'
                            % (fmt, ','.join(exported_fields)))
        if 'export.log' in self.env:
            self.env['export.log'].log_export(
                self.dataset_id.model_name, exported_fields)
        return True

    def action_log_export_csv(self):
        return self.log_export('csv')

    def action_log_export_xlsx(self):
        return self.log_export('xlsx')

    # ------------------------------------------------------------------
    # Async execution (Ticket §12.7 — user-friendly async for large runs)
    # ------------------------------------------------------------------
    def action_execute_async(self):
        self.ensure_one()
        self.dataset_id._check_access()
        self._log_execution('async')
        self.env['ir.cron'].sudo().create({
            'name': 'BEAST async report: %s' % self.code,
            'model_id': self.env['ir.model']._get_id(self._name),
            'state': 'code',
            'code': 'model.browse(%d)._run_async(%d)'
                    % (self.id, self.env.uid),
            'user_id': self.env.uid,
            'interval_number': 1,
            'interval_type': 'minutes',
            'numbercall': 1,
            'doall': False,
            'active': True,
            'nextcall': fields.Datetime.now() + timedelta(minutes=1),
        })
        self.env['beast.audit.event'].log(
            self._name, self.id, 'REP-ASYNC',
            stage_code=self.dataset_id.code,
            reason=_('Background execution of %s queued by %s.')
                   % (self.code, self.env.user.login))
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Report queued'),
                'message': _('%s will run in the background; you will '
                             'receive an activity with the result.')
                           % self.code,
                'type': 'info',
                'sticky': False,
            },
        }

    def _run_async(self, user_id):
        """One-shot cron body: run the report through the semantic layer AS
        the requesting user, attach the CSV and notify via activity."""
        self.ensure_one()
        user = self.env['res.users'].browse(user_id)
        if not user.exists():
            return False
        data = self.env['beast.report.dataset'].with_user(user).get_data(
            self.dataset_id.code, domain=self._execution_domain())
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(data['fields'])
        for row in data['rows']:
            writer.writerow([
                self._csv_cell(row.get(f)) for f in data['fields']])
        attachment = self.env['ir.attachment'].sudo().create({
            'name': '%s.csv' % self.code,
            'res_model': self._name,
            'res_id': self.id,
            'type': 'binary',
            'datas': base64.b64encode(buf.getvalue().encode('utf-8')),
            'mimetype': 'text/csv',
        })
        self.env['mail.activity'].sudo().create({
            'res_model_id': self.env['ir.model']._get_id(self._name),
            'res_id': self.id,
            'activity_type_id': self.env.ref(
                'mail.mail_activity_data_todo').id,
            'user_id': user.id,
            'summary': _('%s executed: %d rows')
                       % (self.code, data['row_count']),
            'note': _('Background run of %s finished with %d rows '
                      '(data as of %s). Download: '
                      '<a href="/web/content/%d?download=true">%s.csv</a>')
                    % (self.code, data['row_count'], data['data_as_of'],
                       attachment.id, self.code),
        })
        self.env['beast.audit.event'].log(
            self._name, self.id, 'REP-ASYNC',
            stage_code=self.dataset_id.code,
            reason=_('Background run of %s completed.') % self.code,
            new_value='rows=%d' % data['row_count'],
            user_id=user.id)
        return True

    @staticmethod
    def _csv_cell(value):
        if isinstance(value, tuple):        # many2one (id, display_name)
            return value[1] if len(value) > 1 else value[0]
        if value is False or value is None:
            return ''
        return value


    def _log_execution(self, kind, detail=None):
        """Merge plan 7.3: the execution/export LOG — one row per run,
        browsable by the Auditor viewer (the audit trail keeps the
        hash-chained twin)."""
        self.ensure_one()
        try:
            with self.env.cr.savepoint():
                self.env['beast.report.execution.log'].sudo().create({
                    'definition_id': self.id,
                    'dataset_code': self.dataset_id.code,
                    'user_id': self.env.uid,
                    'kind': kind,
                    'detail': detail or '',
                })
        except Exception:  # noqa: BLE001 — logging never blocks a report
            pass


class BeastReportVariant(models.Model):
    _name = 'beast.report.variant'
    _description = 'BEAST Report Variant (personal/shared selection set)'
    _order = 'definition_id, name'

    definition_id = fields.Many2one(
        'beast.report.definition', required=True, ondelete='cascade',
        index=True)
    name = fields.Char(required=True)
    user_id = fields.Many2one(
        'res.users', required=True, default=lambda self: self.env.user,
        string='Owner', index=True)
    domain_json = fields.Text(
        help="Saved filter (Odoo domain literal).")
    groupby = fields.Char(help="Saved grouping, comma separated.")
    is_shared = fields.Boolean(
        default=False,
        help="Shared variants are readable by every BEAST user; only the "
             "owner (or an administrator) may change them.")


class BeastReportExecutionLog(models.Model):
    _name = 'beast.report.execution.log'
    _description = 'BEAST Report Execution / Export Log'
    _order = 'id desc'

    definition_id = fields.Many2one(
        'beast.report.definition', required=True, ondelete='cascade',
        index=True)
    dataset_code = fields.Char(index=True)
    user_id = fields.Many2one('res.users', required=True, readonly=True)
    kind = fields.Selection([
        ('execute', 'Executed'),
        ('export', 'Exported'),
        ('async', 'Async Run'),
    ], required=True, readonly=True)
    detail = fields.Text(readonly=True)

    def write(self, vals):
        self.env['beast.error.code'].raise_error(
            'APR-001',
            reason=_('the execution log is append-only evidence.'),
            required_action=_('Nothing to correct — runs are immutable.'))

    def unlink(self):
        self.env['beast.error.code'].raise_error(
            'APR-001',
            reason=_('the execution log is never deleted.'),
            required_action=_('Archive-level cleanups are a DBA task.'))
