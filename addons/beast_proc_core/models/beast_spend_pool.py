# -*- coding: utf-8 -*-
"""Spend Pool — the configurable procurement-strategy classification.

A Spend Pool is a routing INPUT selected on the Purchase Request (and
suggested by the catalogue). It bundles the strategy decisions that would
otherwise be scattered across unrelated configuration records:

* the procurement **route** (hint or mandate),
* the **evaluation template** (methodology),
* the **response/survey template**,
* whether a **committee** is required,
* the **required documentation**,
* a matrix **approval scope** tag,
* a **minimum qualified-vendor** floor.

This is deliberately the *shape* a future ``beast.procurement.playbook`` will
take (fit report §B.3): routing references the pool, not dozens of loose
records, so the playbook engine can subsume it later without a redesign.
Values are configuration — the seeded Low/Medium/High pools are examples,
not a hardcoded enum.

Soft links (``*_code`` Char) point at records that live in higher modules
(``beast.evaluation.template`` in evaluation, ``beast.response.template`` in
tender) to keep this core model free of upward dependencies; the consuming
modules resolve them by code.
"""
from odoo import api, fields, models, _

#: the sourcing routes (kept in sync with beast_proc_sourcing ROUTES — this
#: core model cannot import the sourcing module, so the selection is declared
#: here as configuration values).
POOL_ROUTES = [
    ('framework_calloff', 'Framework Call-off'),
    ('direct_low', 'Direct Award — Low Value'),
    ('direct_urgent', 'Direct Award — Urgent'),
    ('rfq', 'RFQ — Request for Quotation'),
    ('rfp', 'RFP — Request for Proposal'),
    ('tender', 'Tender'),
]


class BeastSpendPool(models.Model):
    _name = 'beast.spend.pool'
    _description = 'BEAST PROC Spend Pool'
    _order = 'sequence, value_to, id'

    code = fields.Char(required=True, index=True, copy=False)
    name = fields.Char(required=True, translate=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    description = fields.Text()
    company_ids = fields.Many2many(
        'res.company', string='Companies',
        help="Empty = applies to every company.")

    # --- amount band (lets routing auto-suggest a pool when none is set) ---
    currency_id = fields.Many2one(
        'res.currency', default=lambda self: self.env.company.currency_id)
    value_from = fields.Monetary(currency_field='currency_id',
                                 string='Band From (SAR)')
    value_to = fields.Monetary(
        currency_field='currency_id', string='Band To (SAR)',
        help="0 = unbounded top band.")

    # --- the strategy bundle (playbook-ready) ---
    default_route = fields.Selection(
        POOL_ROUTES, string='Procurement Route',
        help="The route this pool drives. Empty = let the value-band engine "
             "decide.")
    route_is_mandatory = fields.Boolean(
        string='Route Mandatory',
        help="When set, the routing engine PINS this route (documented in "
             "the recommendation basis); otherwise the route is a hint that "
             "the value bands may override.")
    evaluation_template_code = fields.Char(
        string='Evaluation Template Code',
        help="Soft link to a beast.evaluation.template (resolved by the "
             "evaluation module when the sourcing event auto-generates the "
             "evaluation).")
    response_template_code = fields.Char(
        string='Response / Survey Template Code',
        help="Soft link to a beast.response.template used for the tender "
             "response / evaluation survey.")
    committee_required = fields.Boolean(
        default=True,
        help="Whether an evaluation committee is mandatory for this pool.")
    min_qualified_vendors = fields.Integer(
        string='Minimum Qualified Vendors',
        help="Optional floor overriding the global sourcing minimum for "
             "competitive routes; 0 = use the global policy.")
    required_doc_types = fields.Char(
        string='Required Document Types',
        help="Comma-separated beast.document doc_type codes required for "
             "this pool (feeds the dynamic checklist / scope package).")
    approval_scope_tag = fields.Char(
        string='Approval Scope Tag',
        help="Optional tag used to scope which approval-matrix rows apply "
             "(playbook-ready; the matrix stays the one approval engine).")

    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'Spend Pool code must be unique.'),
    ]

    def name_get(self):
        return [(rec.id, '[%s] %s' % (rec.code, rec.name)) for rec in self]

    @api.model
    def suggest_for(self, amount=0.0, company=None):
        """Best pool for an amount (band match), scoped to the company.
        Used by routing when the PR carries no explicit pool. Returns a
        single record or an empty recordset."""
        company = company or self.env.company
        domain = ['|', ('company_ids', '=', False),
                  ('company_ids', 'in', company.ids)]
        pools = self.search(domain)
        # the tightest covering band wins; an unbounded (value_to=0) pool is
        # the fallback top band
        covering = pools.filtered(
            lambda p: (p.value_from or 0.0) <= (amount or 0.0)
            and (not p.value_to or (amount or 0.0) <= p.value_to))
        if covering:
            return covering.sorted(
                key=lambda p: (p.value_to or float('inf')))[:1]
        return pools[:1] if pools else pools

    def required_doc_type_list(self):
        self.ensure_one()
        return [t.strip() for t in (self.required_doc_types or '').split(',')
                if t.strip()]
