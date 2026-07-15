# -*- coding: utf-8 -*-
"""Governed semantic layer (Ticket §12.4, Spec v3 §10).

``beast.report.dataset`` is the ONLY data door for BEAST reports: every
ready report, builder definition and async execution resolves its rows
through :meth:`get_data`, which

* refuses restricted datasets to non-members (dataset-level security),
* strips non-exposed and group-restricted fields (field-level security),
* never widens access — the query runs as the calling user, so standard
  Odoo ACLs, record rules and multi-company rules still apply on top,
* audits every execution as ``REP-RUN`` (Ticket §12.7: "All executions
  ... and restricted-field access are logged").

The 11 approved domains of Ticket §12.4 are seeded in
``data/report_dataset_data.xml`` plus two build additions: ``submissions``
(late-bid reporting needs its own grain) and ``audit`` (ZREP-AUD-001,
restricted to Auditor/Admin).
"""
from odoo import api, fields, models, _
from odoo.fields import Datetime as ODatetime

#: numeric field types read_group can aggregate
AGGREGATABLE_TYPES = ('integer', 'float', 'monetary')


class BeastReportDataset(models.Model):
    _name = 'beast.report.dataset'
    _description = 'BEAST Report Semantic Dataset'
    _order = 'code'

    code = fields.Char(
        required=True, index=True,
        help="Approved domain code per Ticket §12.4, e.g. 'prs', 'tenders'.")
    name = fields.Char(required=True)
    model_name = fields.Char(
        required=True,
        help="Technical model the dataset fronts. Reports never touch any "
             "other model directly.")
    description = fields.Text()
    active = fields.Boolean(default=True)
    restricted_group_xmlid = fields.Char(
        string='Restricted To (group xmlid)',
        help="Dataset-level security: when set, only members of this group "
             "(or BEAST administrators) may query the dataset at all "
             "(e.g. the 'audit' dataset is Auditor/Admin only).")
    field_ids = fields.One2many(
        'beast.report.dataset.field', 'dataset_id', string='Approved Fields')

    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'Dataset code must be unique.'),
    ]

    # ------------------------------------------------------------------
    # Security helpers
    # ------------------------------------------------------------------
    def _user_in_group(self, group_xmlid):
        """True when the current user is a member of ``group_xmlid`` or a
        BEAST administrator (admins see the full semantic layer)."""
        user = self.env.user
        if user.has_group('beast_proc_core.group_beast_admin'):
            return True
        if not group_xmlid or '.' not in group_xmlid:
            return False
        try:
            return user.has_group(group_xmlid)
        except (ValueError, KeyError):
            return False

    def _check_access(self):
        """Dataset-level gate — refused with the standard error format."""
        self.ensure_one()
        if self.restricted_group_xmlid and not self._user_in_group(
                self.restricted_group_xmlid):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_("Dataset '%s' is restricted; you are not a member "
                         "of its authorized group (%s).")
                       % (self.code, self.restricted_group_xmlid),
                required_action=_('Request the report from an authorized '
                                  'user or ask the administrator for the '
                                  'required role.'),
                owner=_('System Administrator'),
                reference=self.code)

    def _allowed_field_names(self):
        """Exposed fields the current user may see (field-level security)."""
        self.ensure_one()
        model_fields = self.env[self.model_name]._fields
        names = []
        for fld in self.field_ids:
            if not fld.exposed:
                continue
            if fld.field_name not in model_fields:
                continue  # landscape drift — never crash a report on it
            if fld.restricted_group_xmlid and not self._user_in_group(
                    fld.restricted_group_xmlid):
                continue
            names.append(fld.field_name)
        return names

    # ------------------------------------------------------------------
    # THE data door
    # ------------------------------------------------------------------
    @api.model
    def get_data(self, dataset_code, domain=None, fields=None, groupby=None,
                 limit=None, order=None):
        """Run a governed query against a dataset.

        :param dataset_code: approved domain code (Ticket §12.4)
        :param domain: optional Odoo domain (list)
        :param fields: optional requested field names; silently filtered
            against the exposed + group-allowed set (restricted fields are
            STRIPPED, not errored — Ticket §12.4 sensitive-data masking)
        :param groupby: str (comma separated) or list of groupby specs
        :param limit/order: passed through to search_read (query limits)
        :return: dict with rows, row_count, fields, model, data_as_of
        """
        dataset = self.with_context(active_test=False).search(
            [('code', '=', dataset_code)], limit=1)
        if not dataset or not dataset.active:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_("'%s' is not an approved reporting dataset.")
                       % dataset_code,
                required_action=_('Use one of the governed semantic '
                                  'datasets (ZREP01 catalogue).'),
                owner=_('System Administrator'),
                reference=dataset_code)
        dataset._check_access()

        allowed = dataset._allowed_field_names()
        requested = [f for f in fields if f in allowed] if fields else allowed
        if not requested:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_("None of the requested fields of dataset '%s' are "
                         "exposed to you.") % dataset.code,
                required_action=_('Select approved fields from the field '
                                  'catalogue.'),
                owner=_('System Administrator'),
                reference=dataset.code)

        Model = self.env[dataset.model_name]
        domain = list(domain or [])

        if groupby:
            gb_list = (groupby if isinstance(groupby, (list, tuple))
                       else [g.strip() for g in groupby.split(',') if g.strip()])
            gb_list = [g for g in gb_list if g.split(':')[0] in allowed]
            measures = [f for f in requested
                        if Model._fields[f].type in AGGREGATABLE_TYPES]
            rows = Model.read_group(domain, measures, gb_list, lazy=False)
        else:
            rows = Model.search_read(domain, requested, limit=limit,
                                     order=order)

        self.env['beast.audit.event'].log(
            'beast.report.dataset', dataset.id, 'REP-RUN',
            stage_code=dataset.code,
            reason='dataset=%s domain=%s groupby=%s'
                   % (dataset.code, domain, groupby or ''),
            new_value='rows=%d' % len(rows))

        return {
            'dataset': dataset.code,
            'model': dataset.model_name,
            'rows': rows,
            'row_count': len(rows),
            'fields': requested,
            'data_as_of': ODatetime.to_string(ODatetime.now()),
        }


class BeastReportDatasetField(models.Model):
    _name = 'beast.report.dataset.field'
    _description = 'BEAST Report Dataset Approved Field'
    _order = 'dataset_id, id'
    _rec_name = 'label'

    dataset_id = fields.Many2one(
        'beast.report.dataset', required=True, ondelete='cascade',
        index=True)
    field_name = fields.Char(
        required=True, help="Technical field name on the dataset model.")
    label = fields.Char(
        required=True, help="Business label shown in the field catalogue.")
    exposed = fields.Boolean(
        default=True,
        help="Only exposed fields ever leave the semantic layer.")
    restricted_group_xmlid = fields.Char(
        string='Restricted To (group xmlid)',
        help="Field-level security: when set, the field renders only for "
             "members of this group (or BEAST administrators); it is "
             "silently stripped for everyone else.")

    _sql_constraints = [
        ('field_uniq', 'unique(dataset_id, field_name)',
         'Field already approved for this dataset.'),
    ]
