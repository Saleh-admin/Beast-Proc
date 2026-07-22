# -*- coding: utf-8 -*-
"""Category Package — configurable required-documents set (Track E4).

A named, reusable set of required document TYPES scoped by context
(corporate / event / both) and/or department. Resolved closest-match for an
RFP / PR, giving a first-class record for the policy's "category package = the
list of required documents" (§4.2.3) — the successor to the hard-coded PR
``SUBMISSION_DOC_SLOTS`` and the playbook's comma-separated ``required_doc_types``
string. An operational addendum references one via ``category_package_id``.
"""
from odoo import api, fields, models, _

CONTEXT_SCOPES = [
    ('corporate', 'Corporate'),
    ('event', 'Event'),
    ('both', 'Both / Any'),
]

#: Mirrors ``beast.document.doc_type`` (kept in step with beast_document.py).
DOC_TYPES = [
    ('general', 'General'),
    ('specification', 'Specification'),
    ('quotation', 'Quotation'),
    ('justification', 'Justification'),
    ('declaration', 'Declaration'),
    ('contract', 'Contract Document'),
    ('submission', 'Vendor Submission'),
    ('evidence', 'Evidence'),
    ('certificate', 'Certificate'),
    ('report', 'Report'),
    ('other', 'Other'),
]


class BeastCategoryPackage(models.Model):
    _name = 'beast.category.package'
    _description = 'BEAST PROC Category Package (Required Documents)'
    _order = 'name'

    name = fields.Char(required=True, index=True)
    code = fields.Char(
        index=True, copy=False,
        help="Stable code for soft-links (e.g. a department code like "
             "'I.2.4'); an operational addendum / PR can resolve by code.")
    context_type = fields.Selection(
        CONTEXT_SCOPES, default='both', required=True,
        help="Business-line scope this package applies to. 'Both / Any' "
             "applies regardless of context.")
    department_id = fields.Many2one(
        'hr.department', string='Department',
        help="Restrict this package to one requesting department; empty = "
             "any department.")
    active = fields.Boolean(default=True)
    company_ids = fields.Many2many('res.company', string='Companies')
    line_ids = fields.One2many(
        'beast.category.package.line', 'package_id',
        string='Required Documents', copy=True)
    line_count = fields.Integer(compute='_compute_line_count')
    notes = fields.Text()

    @api.depends('line_ids')
    def _compute_line_count(self):
        for rec in self:
            rec.line_count = len(rec.line_ids)

    def required_doc_type_codes(self, mandatory_only=False):
        self.ensure_one()
        lines = self.line_ids.filtered('mandatory') if mandatory_only \
            else self.line_ids
        return lines.mapped('doc_type')

    @api.model
    def resolve_for(self, context_type=None, department=None, company=None):
        """Closest-match: a package scoped to a department/context applies only
        when it matches; an unscoped ('both', no department) package always
        applies. Score: department +3, context-specific +2; highest wins, ties
        break to the lowest id. Empty recordset when nothing applies."""
        company = company or self.env.company
        dept_id = getattr(department, 'id', department) or False
        candidates = self.search(
            ['&', ('active', '=', True),
             '|', ('company_ids', '=', False),
             ('company_ids', 'in', company.ids)])
        best, best_score = self.browse(), -1
        for pkg in candidates:
            if pkg.department_id and pkg.department_id.id != dept_id:
                continue  # department-scoped, wrong department
            if pkg.context_type != 'both' and context_type \
                    and pkg.context_type != context_type:
                continue  # context-scoped, wrong context
            score = (3 if (pkg.department_id and pkg.department_id.id == dept_id)
                     else 0)
            score += (2 if (pkg.context_type != 'both'
                            and pkg.context_type == context_type) else 0)
            if score > best_score or (score == best_score
                                      and best and pkg.id < best.id):
                best, best_score = pkg, score
        return best


class BeastCategoryPackageLine(models.Model):
    _name = 'beast.category.package.line'
    _description = 'BEAST PROC Category Package Required Document'
    _order = 'sequence, id'

    package_id = fields.Many2one(
        'beast.category.package', required=True, ondelete='cascade',
        index=True)
    sequence = fields.Integer(default=10)
    doc_type = fields.Selection(
        DOC_TYPES, required=True, default='general',
        string='Document Type')
    name = fields.Char(
        string='Requirement',
        help="What the document is (e.g. 'Valid Commercial Registration').")
    mandatory = fields.Boolean(default=True)
