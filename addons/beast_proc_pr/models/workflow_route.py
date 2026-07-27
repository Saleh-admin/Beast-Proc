# -*- coding: utf-8 -*-
"""Workflow routes — preconditions that compute a request's path (phase 2D).

A route is the precondition config the workflow builder needs: given the
requester's CONTEXT and DEPARTMENT, resolve which workflow (stages/path)
the request takes, the sourcing paths available for that flow, and the
required scope-package documents.

Closest-rule match: a rule matching BOTH context and department beats a
context-only rule, which beats a fully-general default. When only context
is set, it defaults on the requester's context input. No route configured
→ the platform default (BEAST.PR) — so routes are opt-in and never break
the existing flow.
"""
from odoo import api, fields, models, _


class BeastWorkflowRoute(models.Model):
    _name = 'beast.workflow.route'
    _description = 'BEAST PROC Workflow Route (precondition)'
    _order = 'sequence, id'

    name = fields.Char(required=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one('res.company')
    # preconditions
    context_type = fields.Selection(
        [('corporate', 'Corporate'), ('event', 'Event')],
        string='Context', help="Empty = any context.")
    department_id = fields.Many2one(
        'hr.department', string='Department', help="Empty = any department.")
    # resolved path + governance
    workflow_code = fields.Char(
        string='Workflow', default='BEAST.PR', required=True,
        help="Code of the beast.workflow.definition this route runs.")
    required_doc_types = fields.Char(
        string='Required Scope-Package Docs',
        help="Comma-separated beast.document doc_type codes required for "
             "this flow's scope package.")
    allow_dimension_override = fields.Boolean(
        string='Allow Financial-Dimension Override',
        help="When set, an authorised Overrider may override a derived "
             "financial dimension on a line of a request on this route "
             "(with a recorded reason + audit). Empty routes fall back to the "
             "global policy parameter.")
    notes = fields.Text()

    def name_get(self):
        out = []
        for r in self:
            bits = [r.context_type or _('any ctx')]
            if r.department_id:
                bits.append(r.department_id.name)
            out.append((r.id, '%s (%s)' % (r.name, ' / '.join(bits))))
        return out

    @api.model
    def resolve_for(self, context_type=None, department=None, company=None):
        """Closest-matching route: department+context beats context-only
        beats the general default. Returns a single route or empty.

        CONFIG-FIRST (user-caught 2026-07-27): a route whose workflow
        code has NO ACTIVE definition is SKIPPED (logged) instead of
        winning the match and hard-failing submission — retiring a
        workflow definition then falls through to the next applicable
        route (e.g. an any-context BEAST.PR route), exactly as the
        configuration reads."""
        import logging
        logger = logging.getLogger(__name__)
        company = company or self.env.company
        domain = ['|', ('company_id', '=', False),
                  ('company_id', '=', company.id)]
        active_codes = set(
            self.env['beast.workflow.definition'].sudo().search(
                [('active', '=', True)]).mapped('code'))
        best, best_score = self.browse(), -1
        for route in self.search(domain):
            if route.department_id and route.department_id != department:
                continue
            if route.context_type and route.context_type != context_type:
                continue
            if route.workflow_code \
                    and route.workflow_code not in active_codes:
                logger.warning(
                    'beast.workflow.route %r skipped: its workflow '
                    'definition %r is not active (retired?) — the next '
                    'applicable route/default applies.',
                    route.name, route.workflow_code)
                continue
            score = (2 if route.department_id else 0) \
                + (1 if route.context_type else 0)
            if score > best_score:
                best, best_score = route, score
        return best

    def required_doc_type_list(self):
        self.ensure_one()
        return [c.strip() for c in (self.required_doc_types or '').split(',')
                if c.strip()]


class BeastProcRequestRoute(models.Model):
    _inherit = 'beast.proc.request'

    route_id = fields.Many2one(
        'beast.workflow.route', string='Workflow Route', readonly=True,
        copy=False,
        help="The precondition route resolved from context + department at "
             "submission — it computes the workflow/path, allowed sourcing "
             "routes and required scope-package documents.")

    def _resolve_workflow_route(self):
        """The route for this request's context + department (or empty)."""
        self.ensure_one()
        return self.env['beast.workflow.route'].resolve_for(
            context_type=self.context_type,
            department=self.department_id,
            company=self.company_id)

    def _resolved_workflow_code(self):
        """Which workflow definition to run — the route's, else BEAST.PR."""
        self.ensure_one()
        route = self._resolve_workflow_route()
        return route, (route.workflow_code if route else False) or 'BEAST.PR'
