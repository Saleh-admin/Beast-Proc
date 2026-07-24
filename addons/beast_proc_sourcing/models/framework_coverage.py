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


class BeastFrameworkCoverageItem(models.Model):
    """R3.1 — the governed per-item coverage line (MSA spec §3): an MSA
    covers a catalogue item ONLY through one of these rows, carrying the
    contracted UoM/price schedule and quantity rules. 'Under MSA' is
    never a checkbox — it derives from a live line resolving here."""
    _name = 'beast.framework.coverage.item'
    _description = 'BEAST PROC Framework Coverage Item'

    coverage_id = fields.Many2one(
        'beast.framework.coverage', required=True, ondelete='cascade',
        index=True)
    catalogue_item_id = fields.Many2one(
        'beast.catalogue.item', required=True, ondelete='restrict',
        index=True, string='Catalogue Item')
    uom_id = fields.Many2one(
        'uom.uom', string='Contracted UoM',
        help="The unit the framework prices; empty = the item's own UoM.")
    unit_price = fields.Monetary(
        currency_field='currency_id', required=True,
        help="Contracted unit price — the call-off commitment is "
             "calculated from THIS, never from the requester's estimate.")
    currency_id = fields.Many2one(
        related='coverage_id.currency_id', store=True, readonly=True)
    min_qty = fields.Float(
        help="Smallest quantity callable per call-off. 0 = no minimum.")
    max_qty = fields.Float(
        help="Largest quantity callable per call-off. 0 = no maximum.")
    lead_time_days = fields.Integer(
        help="Contracted lead time — call-off need dates inside this "
             "window flag an expectation mismatch (never a block).")
    active = fields.Boolean(default=True)

    _sql_constraints = [
        ('qty_bounds_sane', 'CHECK (max_qty = 0 OR max_qty >= min_qty)',
         'The maximum callable quantity cannot undercut the minimum.'),
        ('unit_price_positive', 'CHECK (unit_price > 0)',
         'The contracted unit price must be positive.'),
    ]


class BeastFrameworkCoverageResolve(models.Model):
    _inherit = 'beast.framework.coverage'

    context_applicability = fields.Selection([
        ('any', 'Any context'),
        ('event', 'Event procurement only'),
        ('corporate', 'Corporate procurement only'),
    ], default='any', required=True, tracking=True,
        help="Whether call-offs under this framework may serve event "
             "requirements, corporate requirements, or both (MSA spec "
             "§3 event applicability).")
    item_line_ids = fields.One2many(
        'beast.framework.coverage.item', 'coverage_id',
        string='Covered Items')

    @api.model
    def resolve_item_coverage(self, item, company=None, qty=None,
                              event=None):
        """THE per-item coverage rule (MSA spec §3/§4): returns
        ``(coverage_item_line, reasons)`` — the first valid contracted
        line for this catalogue item (earliest-expiring framework first,
        natural consumption order), or an empty recordset plus the
        human-readable reasons every candidate failed. Every consumer —
        computed item status, buy-wizard preview, the call-off engine —
        judges through here, so a stale checkbox can never diverge."""
        Line = self.env['beast.framework.coverage.item']
        if not item:
            return Line, [_('no catalogue item — describe-what-I-need '
                            'lines take the normal route')]
        company = company or self.env.company
        today = fields.Date.context_today(self)
        lines = Line.search(
            [('catalogue_item_id', '=', item.id),
             ('coverage_id.state', '=', 'active')],
            order='coverage_id')
        lines = lines.sorted(key=lambda l: l.coverage_id.date_to)
        if not lines:
            return Line, [_('no active framework covers item %s')
                          % item.display_name]
        reasons = []
        for line in lines:
            cov = line.coverage_id
            label = cov.name
            if cov.company_id and cov.company_id != company:
                reasons.append(_('%s binds another company') % label)
                continue
            if cov.date_from and today < cov.date_from:
                reasons.append(_('%s is not yet effective') % label)
                continue
            if cov.date_to and today > cov.date_to:
                reasons.append(_('%s has expired') % label)
                continue
            if event is not None and cov.context_applicability == 'corporate' and event:
                reasons.append(_('%s excludes event procurement') % label)
                continue
            if event is not None and cov.context_applicability == 'event' and not event:
                reasons.append(_('%s serves event procurement only') % label)
                continue
            if qty is not None and line.min_qty and qty < line.min_qty:
                reasons.append(_('%s requires at least %s units per '
                                 'call-off') % (label, line.min_qty))
                continue
            if qty is not None and line.max_qty and qty > line.max_qty:
                reasons.append(_('%s caps call-offs at %s units')
                               % (label, line.max_qty))
                continue
            commitment = (qty or 0.0) * line.unit_price
            remaining = ((cov.ceiling_amount or 0.0)
                         - (cov.consumed_amount or 0.0))
            if cov.ceiling_amount and (remaining <= 0
                                       or remaining < commitment):
                reasons.append(_('%s has insufficient headroom (%s '
                                 'remaining, %s needed)')
                               % (label, remaining, commitment))
                continue
            return line, []
        return Line, reasons
