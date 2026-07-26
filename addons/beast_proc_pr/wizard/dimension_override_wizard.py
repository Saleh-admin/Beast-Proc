# -*- coding: utf-8 -*-
"""Governed financial-dimension override (re-engineering batch 5).

Financial dimensions auto-populate from the header → event → catalogue →
MoF-rule defaults (precedence: an explicit value on the line wins, then the
header value, then the catalogue item default, then the configured rule
default; frozen per line at submission in ``dimension_rules_snapshot``).

A derived value may be overridden ONLY when:
  * the acting user's role permits it (the Overrider role — enforced by
    ``beast.override.log.record``), AND
  * the route permits it (the workflow route's ``allow_dimension_override``,
    or the global ``beast_mof.dimension_override_allowed`` policy when the
    request carries no route), AND
  * a reason is recorded (mandatory) — the change is written to the
    append-only override log with a guardian-flagged audit event.
"""
from odoo import api, fields, models, _


class BeastFdOverrideWizard(models.TransientModel):
    _name = 'beast.fd.override.wizard'
    _description = 'Governed Financial-Dimension Override'

    line_id = fields.Many2one(
        'beast.proc.request.line', required=True, readonly=True)
    request_id = fields.Many2one(
        related='line_id.request_id', readonly=True)
    clear_wizard_id = fields.Many2one(
        'beast.budget.clear.wizard', ondelete='set null',
        help="Set when opened from the clearance workspace — applying "
             "the override returns there with the rows re-resolved.")
    dimension_id = fields.Many2one(
        'beast.fd.dimension', string='Dimension', required=True,
        domain=[('enabled', '=', True)])
    current_account_id = fields.Many2one(
        'account.analytic.account', string='Current Value',
        compute='_compute_current_account', readonly=True)
    new_account_id = fields.Many2one(
        'account.analytic.account', string='New Value', required=True)
    reason = fields.Text(required=True)

    @api.depends('dimension_id', 'line_id')
    def _compute_current_account(self):
        for wiz in self:
            acc = False
            if wiz.dimension_id and wiz.line_id:
                field = wiz.dimension_id.field_name
                if field in wiz.line_id._fields:
                    acc = wiz.line_id[field]
            wiz.current_account_id = acc

    def _assert_route_allows(self):
        self.ensure_one()
        pr = self.line_id.request_id
        route = getattr(pr, 'route_id', False)
        if route:
            if not route.allow_dimension_override:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_("The workflow route '%s' does not permit "
                             "financial-dimension overrides.") % route.name,
                    required_action=_('Enable it on the route, or route the '
                                      'change through an amendment.'),
                    owner=_('Head of Procurement'))
            return
        allowed = self.env['ir.config_parameter'].sudo().get_param(
            'beast_mof.dimension_override_allowed', 'True') == 'True'
        if not allowed:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Financial-dimension overrides are disabled by '
                         'policy (beast_mof.dimension_override_allowed).'),
                required_action=_('Enable the policy or use an amendment.'),
                owner=_('System Administrator'))

    def action_apply(self):
        self.ensure_one()
        self._assert_route_allows()
        line = self.line_id
        field = self.dimension_id.field_name
        old = line[field]
        # governed override: role gate + mandatory reason + append-only log +
        # guardian audit (reuse the platform override engine)
        self.env['beast.override.log'].record(
            line, 'FD-DIMENSION-OVERRIDE', self.reason,
            old_value=(old.display_name if old else _('(empty)')),
            new_value=self.new_account_id.display_name)
        # the SANCTIONED post-submission write (handoff §2.3 correction /
        # §4 the only manual mapping action): the beast_fd_override flag
        # is _check_editable's governed escape, the write runs as the
        # REAL user (audited PR-DIM-CORRECT with their name), and the
        # signature-change hook re-resolves dimensions, snapshot, cost
        # string and conflicts immediately — flagging any now-stale
        # reservation (never a silent stale clearance).
        line.with_context(
            beast_fd_override=True,
            beast_dim_correction_reason=self.reason,
        ).write({field: self.new_account_id.id})
        if self.clear_wizard_id:
            # straight back to the clearance workspace, rows re-resolved
            return self.clear_wizard_id._reopen()
        return {'type': 'ir.actions.act_window_close'}
