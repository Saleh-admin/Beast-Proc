# -*- coding: utf-8 -*-
"""Workflow route ⟶ allowed tender templates (task #38, config-first).

The WORKFLOW (route) specifies which tender-configuration templates
(``beast.evaluation.template`` = committees / weights / surveys) apply to a
request's flow — a department may have several to pick from. The buyer then
picks one on the tender space; the requester may only SUGGEST one within the
same set.

The route lives in ``beast_proc_pr`` and the template lives here in
``beast_proc_evaluation`` (higher module), so we extend the route from the
higher module — the ``*_ext`` dependency-correct pattern (a base module never
references a model it doesn't own).

Config-first: an EMPTY ``allowed_template_ids`` means NO restriction (all
templates allowed). The constraint only bites once a route actually lists a
set, so existing routes and the default BEAST.PR flow are never broken.
"""
from odoo import api, fields, models


class BeastWorkflowRouteEval(models.Model):
    _inherit = 'beast.workflow.route'

    allowed_template_ids = fields.Many2many(
        'beast.evaluation.template',
        relation='beast_route_allowed_eval_template_rel',
        column1='route_id', column2='template_id',
        string='Allowed Tender Templates',
        help="The tender-configuration templates (committees / weights / "
             "surveys) permitted for requests on this route. The buyer picks "
             "one of these on the tender space and the requester may only "
             "SUGGEST one from the same set. Empty = all templates allowed.")

    def restricts_templates(self):
        """True when this route pins the set of permitted tender templates."""
        self.ensure_one()
        return bool(self.allowed_template_ids)
