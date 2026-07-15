# -*- coding: utf-8 -*-
"""Framework / contract coverage register (flow 9.4 step 3, ZSRC01).

A coverage row states that an existing framework agreement with a qualified
vendor covers a set of procurement categories for a company within a validity
window and up to a monetary ceiling. The route engine checks coverage FIRST
(framework priority over value bands — Ticket 9.4): a covering framework
yields a ``framework_calloff`` recommendation.

``covers(category, company, amount)`` is the single coverage rule shared by
the route engine and any later mini-competition / call-off logic. Ceiling
consumption (``consumed_amount``) is updated by call-offs in later phases;
here it only reduces the remaining headroom the rule checks.

Master data, not an engine transaction: the draft → active → expired /
exhausted lifecycle moves through explicit actions and a daily cron, each
writing the immutable audit trail (SRC family).
"""
from odoo import api, fields, models, _


class BeastFrameworkCoverage(models.Model):
    _name = 'beast.framework.coverage'
    _description = 'BEAST PROC Framework Coverage'
    _inherit = ['mail.thread']
    _order = 'date_to, id'

    name = fields.Char(required=True, tracking=True,
                       help="Framework agreement title/reference.")
    vendor_profile_id = fields.Many2one(
        'beast.vendor.profile', string='Vendor', required=True,
        ondelete='restrict', index=True, tracking=True,
        help="The framework counterparty (BEAST vendor profile).")
    categories = fields.Char(
        help="Comma-separated procurement category codes covered by the "
             "framework. Empty = all categories.")
    company_id = fields.Many2one(
        'res.company', string='Company',
        help="Company the framework binds. Empty = any company.")
    date_from = fields.Date(required=True, tracking=True)
    date_to = fields.Date(required=True, tracking=True)
    ceiling_amount = fields.Monetary(
        currency_field='currency_id', tracking=True,
        help="Framework ceiling (SAR). Coverage requires "
             "ceiling - consumed >= requirement amount.")
    consumed_amount = fields.Monetary(
        currency_field='currency_id', readonly=True,
        help="Ceiling already consumed — updated by framework call-offs "
             "(later phases). Reduces the remaining headroom covers() checks.")
    currency_id = fields.Many2one(
        'res.currency', required=True,
        default=lambda self: self.env.ref(
            'base.SAR', raise_if_not_found=False) or self.env.company.currency_id)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('expired', 'Expired'),
        ('exhausted', 'Exhausted'),
    ], default='draft', required=True, index=True, tracking=True, copy=False)
    notes = fields.Text()

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------
    def _audit(self, action_code, **kw):
        for rec in self:
            self.env['beast.audit.event'].log(rec._name, rec.id, action_code, **kw)

    def action_activate(self):
        for rec in self:
            if rec.state != 'draft':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Only draft framework coverages can be activated '
                             '(current state: %s).') % rec.state,
                    required_action=_('Create a new coverage row for a new or '
                                      'renewed framework.'),
                    reference=rec.name)
            if rec.date_to < rec.date_from:
                self.env['beast.error.code'].raise_error(
                    'THR-001',
                    reason=_('The validity window is inverted (%s → %s).')
                           % (rec.date_from, rec.date_to),
                    required_action=_('Correct the framework validity dates.'),
                    reference=rec.name)
            rec.write({'state': 'active'})
            rec._audit('SRC-FWK-ACTIVATE', new_value='active',
                       reason=_('Framework coverage activated: %s (vendor %s, '
                                'ceiling %s %s, valid %s → %s)')
                              % (rec.name, rec.vendor_profile_id.display_name,
                                 rec.ceiling_amount, rec.currency_id.name,
                                 rec.date_from, rec.date_to))
        return True

    @api.model
    def _cron_expire_frameworks(self):
        """Daily sweep: active coverages past their date_to expire."""
        today = fields.Date.context_today(self)
        expired = self.search([
            ('state', '=', 'active'), ('date_to', '<', today)])
        for rec in expired:
            rec.write({'state': 'expired'})
            rec._audit('SRC-FWK-EXPIRE', old_value='active', new_value='expired',
                       reason=_('Framework validity elapsed on %s.') % rec.date_to)
        return expired

    def unlink(self):
        # Head of Procurement may delete DRAFT rows only; anything that was
        # ever active stays for the audit trail.
        for rec in self:
            if rec.state != 'draft':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Only draft framework coverages can be deleted.'),
                    required_action=_('Let the coverage expire (or mark it '
                                      'exhausted) — history is preserved.'),
                    reference=rec.name)
        return super().unlink()

    # ------------------------------------------------------------------
    # THE coverage rule (shared by the route engine — flow 9.4 step 3)
    # ------------------------------------------------------------------
    def covers(self, category, company, amount):
        """True iff this framework covers a requirement of ``amount`` SAR in
        ``category`` for ``company`` today: active, category listed (empty
        categories = all), company match (empty company = any), validity
        window contains today, and ceiling - consumed >= amount."""
        self.ensure_one()
        today = fields.Date.context_today(self)
        if self.state != 'active':
            return False
        cats = [c.strip() for c in (self.categories or '').split(',') if c.strip()]
        if cats and (not category or category not in cats):
            return False
        if self.company_id and company and self.company_id != company:
            return False
        if self.date_from and today < self.date_from:
            return False
        if self.date_to and today > self.date_to:
            return False
        remaining = (self.ceiling_amount or 0.0) - (self.consumed_amount or 0.0)
        if remaining < (amount or 0.0):
            return False
        return True
