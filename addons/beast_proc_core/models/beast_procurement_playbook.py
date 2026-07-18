# -*- coding: utf-8 -*-
"""Procurement Playbook — the tender-EXECUTION strategy resolver.

The strategy bundle that used to hang off the Spend Pool (evaluation
template, response/survey template, committee requirement, minimum qualified
vendors, required documents, approval scope) lives here instead, keyed by
*matching conditions* — so a Spend Pool is one INPUT to strategy selection,
never its owner (``docs/REENGINEERING_FIT_ASSESSMENT.md``, item 1/4).

The playbook deliberately carries **no procurement route**. Route resolution
stays with the routing engine (``beast.sourcing.case`` + the governed
``SOURCING.ROUTES`` value-band policy), which evaluates the full context
(pool, catalogue item, category, amount, department, event, need-by,
framework, supplier status, emergency, financial dimensions). The playbook
only supplies execution parameters that engine and the evaluation
auto-generation read as inputs.

Soft links (``*_code`` Char) point at records that live in higher modules
(``beast.evaluation.template``, ``beast.response.template``) to keep this core
model free of upward dependencies; the consuming modules resolve them by code.
"""
from odoo import api, fields, models, _


class BeastProcurementPlaybook(models.Model):
    _name = 'beast.procurement.playbook'
    _description = 'BEAST PROC Procurement Playbook (strategy resolution)'
    _order = 'sequence, id'

    code = fields.Char(required=True, index=True, copy=False)
    name = fields.Char(required=True, translate=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    description = fields.Text()
    company_ids = fields.Many2many(
        'res.company', string='Companies',
        help="Empty = applies to every company.")

    # --- matching conditions (all optional; empty = 'any') ---
    spend_pool_ids = fields.Many2many(
        'beast.spend.pool', string='Spend Pools',
        help="Matches when the request's Spend Pool is one of these nodes "
             "(or a descendant). Empty = any classification.")
    category = fields.Char(
        string='Procurement Category',
        help="Matches the request line's procurement category code.")
    context_type = fields.Selection(
        [('corporate', 'Corporate'), ('event', 'Event')],
        string='Context', help="Empty = any context.")
    department_id = fields.Many2one('hr.department', string='Department')
    currency_id = fields.Many2one(
        'res.currency', default=lambda self: self.env.company.currency_id)
    value_from = fields.Monetary(currency_field='currency_id',
                                 string='Amount From (SAR)')
    value_to = fields.Monetary(
        currency_field='currency_id', string='Amount To (SAR)',
        help="0 = unbounded. The amount is a strategy-matching input only — "
             "it does NOT set the route (the sourcing engine owns that).")

    # --- resolved strategy outcomes ---
    evaluation_template_code = fields.Char(
        string='Evaluation Template Code',
        help="Soft link to a beast.evaluation.template resolved when the "
             "sourcing event auto-generates the evaluation.")
    response_template_code = fields.Char(
        string='Response / Survey Template Code',
        help="Soft link to a beast.response.template for the tender response.")
    committee_required = fields.Boolean(
        default=True,
        help="Whether an evaluation committee is mandatory for this strategy.")
    min_qualified_vendors = fields.Integer(
        string='Minimum Qualified Vendors',
        help="Optional floor the routing engine applies to competitive "
             "routes; 0 = use the global sourcing policy.")
    required_doc_types = fields.Char(
        string='Required Document Types',
        help="Comma-separated beast.document doc_type codes (feeds the "
             "dynamic checklist / scope package).")
    approval_scope_tag = fields.Char(
        string='Approval Scope Tag',
        help="Optional tag scoping which approval-matrix rows apply.")

    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'Playbook code must be unique.'),
    ]

    def name_get(self):
        return [(rec.id, '[%s] %s' % (rec.code, rec.name)) for rec in self]

    def required_doc_type_list(self):
        self.ensure_one()
        return [t.strip() for t in (self.required_doc_types or '').split(',')
                if t.strip()]

    @api.model
    def resolve_for(self, pr):
        """Closest-match strategy for a purchase request. Each SET condition
        that matches adds to the score; a set condition that does not match
        contributes nothing (it never disqualifies — 'closest rule wins').
        Returns the highest-scoring playbook, or empty when nothing matches.

        Scoring weights (most specific wins): department +3, spend pool +3,
        context +2, category +2, amount band +1.
        """
        if not pr:
            return self.browse()
        company = pr.company_id or self.env.company
        candidates = self.search(
            ['&', ('active', '=', True),
             '|', ('company_ids', '=', False),
             ('company_ids', 'in', company.ids)])
        pool = pr.spend_pool_id if 'spend_pool_id' in pr._fields else False
        pool_chain = set(pool.ancestor_and_self_ids()) if pool else set()
        amount = getattr(pr, 'amount_total', 0.0) or 0.0
        ctx = getattr(pr, 'context_type', False)
        dept = getattr(pr, 'department_id', False)
        categories = set()
        for line in getattr(pr, 'line_ids', self.browse()):
            item = getattr(line, 'catalogue_item_id', False)
            if item and item.category:
                categories.add(item.category)

        best, best_score = self.browse(), 0
        for pb in candidates:
            score = 0
            if pb.department_id and dept and pb.department_id.id == dept.id:
                score += 3
            if pb.spend_pool_ids and (set(pb.spend_pool_ids.ids) & pool_chain):
                score += 3
            if pb.context_type and pb.context_type == ctx:
                score += 2
            if pb.category and pb.category in categories:
                score += 2
            if (pb.value_from or pb.value_to) and \
                    (pb.value_from or 0.0) <= amount and \
                    (not pb.value_to or amount <= pb.value_to):
                score += 1
            if score > best_score:
                best, best_score = pb, score
        return best
