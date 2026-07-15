# -*- coding: utf-8 -*-
"""Sourcing case & route engine (flow 9.4 — Procurement Intake and Sourcing
Route, ZSRC01).

CASE-MANAGEMENT OBJECT, NOT AN ENGINE TRANSACTION
-------------------------------------------------
``beast.sourcing.case`` is the buyer's working file for one PR's sourcing
stage. Its ``state`` is a PLAIN selection managed by this model's actions
(intake → route_assessment → strategy_approval → completed / cancelled);
the workflow ENGINE remains the sole state mutator of the governing
transaction — the PR (``beast.proc.request``) — which this case only moves
through the sanctioned ``beast_advance()`` API when the strategy is approved.

THE ROUTE ENGINE (``action_assess_route``)
------------------------------------------
Every threshold and route band is read from the PUBLISHED
``beast.config.version`` code ``SOURCING.ROUTES`` — never hardcoded in
Python (Ticket §2/§11.5). Precedence per Spec §7 / Ticket 9.4:

1. Framework coverage first (``beast.framework.coverage.covers``) →
   ``framework_calloff``;
2. else urgency: need date closer than the configured ``lead_days`` AND at
   least one qualified vendor → ``direct_urgent`` (the basis documents the
   value band that would otherwise apply — deviation documentation);
3. else the configured SAR value bands (seed: ≤100k direct_low, ≤500k rfq,
   ≤2M rfp, above tender).

No opaque automation: the recommendation always explains its rule basis
(``recommendation_basis``, AC 'recommendation explains rule basis') and the
engine never confirms a route by itself — a person does, and any deviation
from the recommendation (or a competitive route below the configured minimum
qualified-vendor count — AC '<3 route needs market validation + approval')
requires a documented reason plus Head of Procurement approval.
"""
import json
from datetime import timedelta

from odoo import api, fields, models, _

ROUTES = [
    ('framework_calloff', 'Framework Call-off'),
    ('direct_low', 'Direct Award — Low Value'),
    ('direct_urgent', 'Direct Award — Urgent'),
    ('rfq', 'RFQ — Request for Quotation'),
    ('rfp', 'RFP — Request for Proposal'),
    ('tender', 'Tender'),
]

#: Routes that require a competitive market — subject to the configured
#: minimum qualified-vendor threshold (market validation below it).
COMPETITIVE_ROUTES = ('rfq', 'rfp', 'tender')

CASE_STATES = [
    ('intake', 'Procurement Intake'),
    ('route_assessment', 'Route Assessment'),
    ('strategy_approval', 'Strategy Approval'),
    ('completed', 'Completed'),
    ('cancelled', 'Cancelled'),
]

ANTI_SPLITTING_WINDOW_DAYS = 30  # Ticket 9.4 blocking control window


class BeastSourcingCase(models.Model):
    _name = 'beast.sourcing.case'
    _description = 'BEAST PROC Sourcing Case'
    _inherit = ['beast.transaction.mixin', 'mail.thread', 'mail.activity.mixin']
    _order = 'id desc'
    _rec_name = 'reference'

    reference = fields.Char(readonly=True, copy=False, index=True,
                            help="Assigned from the SRC/ sequence at creation.")
    pr_id = fields.Many2one(
        'beast.proc.request', string='Purchase Request', required=True,
        ondelete='restrict', index=True,
        help="The governing transaction. One sourcing case per PR.")
    buyer_id = fields.Many2one(
        'res.users', string='Assigned Buyer', tracking=True, index=True,
        help="Auto-assigned at intake: round-robin over the Buyer role "
             "(fewest open cases) — a role pool, never a named user in code.")
    category_manager_id = fields.Many2one(
        'res.users', string='Category Manager', tracking=True)
    state = fields.Selection(
        CASE_STATES, default='intake', required=True, index=True,
        tracking=True, copy=False,
        help="Case-management status (plain selection — see class docstring; "
             "the PR's workflow engine governs the transaction itself).")
    company_id = fields.Many2one(
        related='pr_id.company_id', store=True, readonly=True)
    currency_id = fields.Many2one(
        related='pr_id.currency_id', store=True, readonly=True)
    # TODO (R-011): convert the PR total to SAR via the purchase_multi_currency
    # helpers once multi-currency PRs land; for now the PR total is taken as
    # the SAR assessment amount.
    amount_sar = fields.Monetary(
        related='pr_id.amount_total', string='Amount (SAR)', store=True,
        readonly=True, currency_field='currency_id')
    business_case = fields.Selection(related='pr_id.business_case', readonly=True)
    context_type = fields.Selection(related='pr_id.context_type', readonly=True)
    need_date = fields.Date(related='pr_id.need_date', readonly=True)

    recommended_route = fields.Selection(
        ROUTES, readonly=True, copy=False, tracking=True,
        help="Engine recommendation — never auto-confirmed.")
    recommendation_basis = fields.Text(
        readonly=True, copy=False,
        help="The rule basis of the recommendation (framework / urgency / "
             "value band + policy version) — no opaque automation.")
    selected_route = fields.Selection(
        ROUTES, copy=False, tracking=True,
        help="The route procurement confirms. Defaults to the recommendation; "
             "any difference is a documented, approved deviation.")
    route_deviation = fields.Boolean(
        compute='_compute_route_deviation', store=True,
        help="Selected route differs from the engine recommendation.")
    deviation_reason = fields.Text(
        copy=False,
        help="Mandatory documented reason for a route deviation or a "
             "below-threshold market validation (THR-001 otherwise).")
    deviation_approved_by_id = fields.Many2one(
        'res.users', string='Deviation Approved By', readonly=True, copy=False)
    needs_market_validation = fields.Boolean(
        readonly=True, copy=False,
        help="Competitive route recommended with fewer qualified vendors than "
             "the configured minimum — confirmation requires documented "
             "market validation + approval (Ticket 9.4 AC).")
    framework_coverage_id = fields.Many2one(
        'beast.framework.coverage', string='Framework Coverage', readonly=True,
        copy=False, help="The covering framework behind a call-off recommendation.")
    qualified_vendor_count = fields.Integer(
        readonly=True, copy=False,
        help="Invitable (qualified + unrestricted) vendors for the PR's "
             "category at assessment time.")
    min_vendor_threshold = fields.Integer(
        readonly=True, copy=False,
        help="Snapshot of the configured minimum qualified-vendor count "
             "(SOURCING.ROUTES param) at assessment time.")
    anti_splitting_note = fields.Text(
        readonly=True, copy=False,
        help="Non-blocking anti-splitting warning: recent same-org-unit, "
             "same-category requests whose combined amount crosses the next "
             "value band (audited with the Guardian flag).")

    _sql_constraints = [
        ('pr_uniq', 'unique(pr_id)',
         'A sourcing case already exists for this purchase request — one case '
         'per PR.'),
    ]

    # ------------------------------------------------------------------
    # ORM / intake
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('reference'):
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'beast.sourcing.case') or '/'
        return super().create(vals_list)

    @api.depends('recommended_route', 'selected_route')
    def _compute_route_deviation(self):
        for rec in self:
            rec.route_deviation = bool(
                rec.selected_route and rec.recommended_route
                and rec.selected_route != rec.recommended_route)

    @api.model
    def create_for_pr(self, pr):
        """Idempotent intake: ensure exactly one case exists for ``pr``,
        auto-assigning the buyer (round-robin over the Buyer role pool —
        workload-based, per flow 9.4 step 1)."""
        pr.ensure_one()
        existing = self.search([('pr_id', '=', pr.id)], limit=1)
        if existing:
            return existing
        case = self.create({
            'pr_id': pr.id,
            'buyer_id': self._pick_buyer(),
        })
        case.beast_audit(
            'SRC-CASE-CREATE', new_value=pr.reference,
            reason=_('Sourcing case opened for %s at procurement intake '
                     '(buyer auto-assigned: %s).')
                   % (pr.reference, case.buyer_id.name or _('none available')))
        return case

    @api.model
    def _pick_buyer(self):
        """Round-robin buyer assignment: the Buyer-role user with the fewest
        open sourcing cases (deterministic tie-break by user id)."""
        group = self.env.ref('beast_proc_core.group_role_buyer',
                             raise_if_not_found=False)
        users = group.users if group else self.env['res.users']
        if not users:
            return False
        data = self.read_group(
            [('buyer_id', 'in', users.ids),
             ('state', 'not in', ('completed', 'cancelled'))],
            ['buyer_id'], ['buyer_id'])
        counts = {d['buyer_id'][0]: d['buyer_id_count'] for d in data}
        return min(users, key=lambda u: (counts.get(u.id, 0), u.id)).id

    def _pr_category(self):
        """The assessment category: the first PR line's catalogue category."""
        self.ensure_one()
        return self.pr_id.line_ids[:1].catalogue_item_id.category or False

    # ------------------------------------------------------------------
    # Policy access — config-first, never hardcoded
    # ------------------------------------------------------------------
    @api.model
    def _get_route_policy(self):
        """Parse the PUBLISHED ``SOURCING.ROUTES`` configuration version into
        ``{'bands': [{'name', 'route', 'max_sar'}...] (sequence order,
        max_sar 0 = unbounded top band), 'lead_days': int,
        'min_qualified_vendors': int, 'version_ref': str}``.

        Raises APR-001 when no published version exists."""
        version = self.env['beast.config.version'].sudo().search([
            ('code', '=', 'SOURCING.ROUTES'), ('status', '=', 'published')],
            limit=1)
        if not version:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('no published SOURCING.ROUTES configuration — the '
                         'route engine has no policy to apply.'),
                required_action=_('Publish a SOURCING.ROUTES configuration '
                                  'version (ZCFG01, maker-checker).'),
                owner=_('System Administrator'),
                reference='SOURCING.ROUTES')
        policy = {'bands': [], 'params': {},
                  'version_ref': '%s v%s' % (version.code, version.version)}
        for rule in version.rule_ids.filtered('active').sorted('sequence'):
            if rule.action_type == 'route_band':
                try:
                    payload = json.loads(rule.outcome or '{}')
                except ValueError:
                    payload = {}
                if payload.get('route'):
                    policy['bands'].append({
                        'name': rule.name,
                        'route': payload['route'],
                        'max_sar': float(payload.get('max_sar') or 0.0),
                    })
            elif rule.action_type == 'param':
                policy['params'][rule.name] = rule.outcome
        policy['lead_days'] = int(policy['params'].get('lead_days') or 0)
        policy['min_qualified_vendors'] = int(
            policy['params'].get('min_qualified_vendors') or 0)
        if not policy['bands']:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('The published SOURCING.ROUTES configuration defines '
                         'no route_band rules.'),
                required_action=_('Publish a corrected SOURCING.ROUTES version '
                                  'with at least one route band.'),
                owner=_('System Administrator'),
                reference=policy['version_ref'])
        return policy

    @api.model
    def _band_for_amount(self, policy, amount):
        """Return ``(band, index)`` — the first configured band (sequence
        order) whose ceiling covers ``amount``; a band with max_sar 0 is the
        unbounded top band."""
        unbounded = None
        for idx, band in enumerate(policy['bands']):
            if not band['max_sar']:
                if unbounded is None:
                    unbounded = (band, idx)
                continue
            if amount <= band['max_sar']:
                return band, idx
        if unbounded:
            return unbounded
        return policy['bands'][-1], len(policy['bands']) - 1

    def _count_qualified_vendors(self, category):
        """Invitable (qualified + unrestricted) vendor profiles whose category
        list contains ``category`` (empty profile list = all categories)."""
        count = 0
        profiles = self.env['beast.vendor.profile'].get_invitable_profiles([])
        for profile in profiles:
            cats = [c.strip() for c in (profile.categories or '').split(',')
                    if c.strip()]
            if not cats or (category and category in cats):
                count += 1
        return count

    # ------------------------------------------------------------------
    # THE ROUTE ENGINE (flow 9.4 steps 3–5)
    # ------------------------------------------------------------------
    def action_assess_route(self):
        self.ensure_one()
        if self.state not in ('intake', 'route_assessment'):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Route assessment runs at intake (or re-runs during '
                         'route assessment, e.g. after a category correction); '
                         'the case is in state "%s".') % self.state,
                required_action=_('Open a case that is still at intake / route '
                                  'assessment.'),
                reference=self.reference)
        policy = self._get_route_policy()
        pr = self.pr_id
        category = self._pr_category()
        amount = self.amount_sar
        today = fields.Date.context_today(self)

        vendor_count = self._count_qualified_vendors(category)
        threshold = policy['min_qualified_vendors']
        band, band_idx = self._band_for_amount(policy, amount)
        basis_lines = []

        # a. Framework coverage first (framework priority, Ticket 9.4 step 3)
        matched_fw = self.env['beast.framework.coverage']
        for coverage in matched_fw.search([('state', '=', 'active')]):
            if coverage.covers(category, pr.company_id, amount):
                matched_fw = coverage
                break
        if matched_fw:
            recommended = 'framework_calloff'
            basis_lines.append(_(
                "Framework call-off recommended: active framework '%s' "
                "(vendor: %s) covers category '%s' for company %s within its "
                "validity window %s → %s, with remaining ceiling %s %s >= the "
                "requirement amount %s SAR. Framework coverage takes priority "
                "over the value bands.")
                % (matched_fw.name,
                   matched_fw.vendor_profile_id.partner_id.display_name,
                   category or _('(all)'),
                   matched_fw.company_id.name or _('(any)'),
                   matched_fw.date_from, matched_fw.date_to,
                   (matched_fw.ceiling_amount or 0.0)
                   - (matched_fw.consumed_amount or 0.0),
                   matched_fw.currency_id.name, amount))
        else:
            # b. Urgency: need date inside the configured lead time AND a
            #    qualified vendor available for the category
            days_to_need = (pr.need_date - today).days if pr.need_date else None
            if (days_to_need is not None and days_to_need < policy['lead_days']
                    and vendor_count >= 1):
                recommended = 'direct_urgent'
                basis_lines.append(_(
                    "Direct award (urgent) recommended: the need date %s is "
                    "%s day(s) away — below the configured lead-time "
                    "threshold of %s day(s) — and %s qualified vendor(s) are "
                    "available for category '%s'. Value band that would "
                    "otherwise apply to the amount %s SAR: %s ('%s'). This "
                    "urgency-based departure from the value band is "
                    "documented here per Ticket 9.4.")
                    % (pr.need_date, days_to_need, policy['lead_days'],
                       vendor_count, category or _('(none)'), amount,
                       dict(ROUTES).get(band['route'], band['route']),
                       band['name']))
            else:
                # c. Configured SAR value bands
                recommended = band['route']
                if band['max_sar']:
                    basis_lines.append(_(
                        "%s recommended: the requirement amount %s SAR falls "
                        "within the configured value band '%s' (up to %s SAR).")
                        % (dict(ROUTES).get(recommended, recommended), amount,
                           band['name'], band['max_sar']))
                else:
                    basis_lines.append(_(
                        "%s recommended: the requirement amount %s SAR exceeds "
                        "every bounded value band and falls in the unbounded "
                        "top band '%s'.")
                        % (dict(ROUTES).get(recommended, recommended), amount,
                           band['name']))

        # Qualified-vendor threshold (flow 9.4 step 5): keep the
        # recommendation, flag market validation when below the minimum.
        needs_mv = (recommended in COMPETITIVE_ROUTES
                    and vendor_count < threshold)
        if needs_mv:
            basis_lines.append(_(
                'MARKET VALIDATION REQUIRED: only %s qualified vendor(s) are '
                'available for category \'%s\' — below the configured minimum '
                'of %s for competitive routes. Confirmation of this route '
                'requires documented market validation and approval.')
                % (vendor_count, category or _('(none)'), threshold))

        basis_lines.append(_('Policy source: %s.') % policy['version_ref'])
        basis = '\n'.join(basis_lines)

        # Anti-splitting check (blocking-controls list — non-blocking warn)
        anti_note = self._check_anti_splitting(policy, category, amount, band_idx)

        self.write({
            'recommended_route': recommended,
            'recommendation_basis': basis,
            'framework_coverage_id': matched_fw.id or False,
            'qualified_vendor_count': vendor_count,
            'min_vendor_threshold': threshold,
            'needs_market_validation': needs_mv,
            'anti_splitting_note': anti_note or False,
            'state': 'route_assessment',
        })
        self.beast_audit(
            'SRC-ROUTE-ASSESS', new_value=recommended, reason=basis,
            config_version_ref=policy['version_ref'])
        return True

    def _check_anti_splitting(self, policy, category, amount, band_idx):
        """Ticket 9.4 anti-splitting validation (non-blocking warn): other
        requests of the same org unit and category submitted within the last
        30 days whose combined amount crosses into a HIGHER value band than
        this request alone. Returns the warning text (and logs a
        Guardian-flagged audit event) or False."""
        self.ensure_one()
        pr = self.pr_id
        if not pr.org_unit_ref:
            return False
        since = fields.Datetime.now() - timedelta(days=ANTI_SPLITTING_WINDOW_DAYS)
        others = self.env['beast.proc.request'].search([
            ('id', '!=', pr.id),
            ('org_unit_ref', '=', pr.org_unit_ref),
            ('submitted_at', '>=', since),
            ('state', 'not in', ('draft', 'cancelled', 'rejected')),
        ])
        others = others.filtered(
            lambda o: (o.line_ids[:1].catalogue_item_id.category or False)
            == category)
        if not others:
            return False
        combined = amount + sum(others.mapped('amount_total'))
        combined_band, combined_idx = self._band_for_amount(policy, combined)
        if combined_idx <= band_idx:
            return False
        note = _(
            'ANTI-SPLITTING WARNING: %s other request(s) from org unit %s in '
            'category \'%s\' were submitted within the last %s days (%s). The '
            'combined amount %s SAR crosses into the higher value band '
            '\'%s\' (%s). Verify the requirement has not been split to avoid '
            'a more rigorous sourcing route.') % (
                len(others), pr.org_unit_ref, category or _('(none)'),
                ANTI_SPLITTING_WINDOW_DAYS,
                ', '.join(others.mapped('reference')), combined,
                combined_band['name'],
                dict(ROUTES).get(combined_band['route'], combined_band['route']))
        self.beast_audit('SRC-ANTISPLIT', reason=note, guardian_flag=True,
                         new_value='%s' % combined)
        return note

    # ------------------------------------------------------------------
    # Route confirmation / deviation (flow 9.4 step 6)
    # ------------------------------------------------------------------
    def action_confirm_route(self, route=None):
        self.ensure_one()
        if self.state != 'route_assessment':
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('The route can only be confirmed during route '
                         'assessment (case state: %s).') % self.state,
                required_action=_('Run the route assessment first.'),
                reference=self.reference)
        selected = route or self.selected_route or self.recommended_route
        if selected != self.selected_route:
            self.write({'selected_route': selected})
        deviation = selected != self.recommended_route
        if deviation or self.needs_market_validation:
            if not (self.deviation_reason or '').strip():
                self.env['beast.error.code'].raise_error(
                    'THR-001',
                    reason=_('route override requires a documented reason — '
                             'the selected route "%s" %s.')
                           % (dict(ROUTES).get(selected, selected),
                              _('differs from the recommendation "%s"')
                              % dict(ROUTES).get(self.recommended_route,
                                                 self.recommended_route)
                              if deviation
                              else _('needs market validation (qualified '
                                     'vendors below the configured minimum)')),
                    required_action=_('Document the deviation / market '
                                      'validation reason on the case, then '
                                      'confirm again.'),
                    reference=self.reference)
            if not self.env.user.has_group(
                    'beast_proc_core.group_role_head_procurement'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('route deviation requires the configured '
                             'deviation approver (Head of Procurement).'),
                    required_action=_('Route the confirmation to the Head of '
                                      'Procurement (flow 9.4: approves '
                                      'deviation / fewer-than-minimum).'),
                    owner=_('Head of Procurement'),
                    reference=self.reference)
            self.write({'deviation_approved_by_id': self.env.uid})
            self.beast_audit(
                'SRC-ROUTE-DEVIATION',
                old_value=self.recommended_route, new_value=selected,
                reason=self.deviation_reason,
                guardian_flag=False, fast_track=False)
        # sourcing_route is a plain informational Char on the PR — NOT its
        # engine-owned state field, so a direct write is sanctioned.
        self.pr_id.write({'sourcing_route': selected})
        self.beast_audit(
            'SRC-ROUTE-CONFIRM', new_value=selected,
            reason=_('Sourcing route confirmed: %s (recommended: %s).')
                   % (dict(ROUTES).get(selected, selected),
                      dict(ROUTES).get(self.recommended_route,
                                       self.recommended_route)))
        self.pr_id.beast_audit(
            'SRC-ROUTE-SET', new_value=selected,
            reason=_('Sourcing route "%s" set by sourcing case %s.')
                   % (dict(ROUTES).get(selected, selected), self.reference))
        self.write({'state': 'strategy_approval'})
        return True

    def action_complete_strategy(self):
        """Strategy approval (exit criterion of flow 9.4): completes the case
        and advances the PR through the ENGINE (never a direct state write)."""
        self.ensure_one()
        if self.state != 'strategy_approval':
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Strategy completion follows route confirmation '
                         '(case state: %s).') % self.state,
                required_action=_('Confirm the sourcing route first.'),
                reference=self.reference)
        if not (self.env.user.has_group('beast_proc_core.group_role_buyer')
                or self.env.user.has_group('beast_proc_core.group_beast_admin')):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Approving the sourcing strategy requires the '
                         'Procurement Buyer role.'),
                required_action=_('Route the approval to the assigned buyer.'),
                owner=_('Procurement Buyer'),
                reference=self.reference)
        route_label = dict(ROUTES).get(self.selected_route, self.selected_route)
        self.beast_audit(
            'SRC-STRATEGY-APPROVE', new_value=self.selected_route,
            reason=_('Sourcing strategy approved: %s.') % route_label)
        self.write({'state': 'completed'})
        pr = self.pr_id
        instance = pr.beast_instance_id
        if (instance and instance.status == 'running'
                and instance.current_stage_id.code == 'sourcing'):
            pr.beast_advance(
                reason=_('Sourcing strategy approved: %s') % route_label)
        return True

    def action_cancel_case(self):
        for rec in self:
            if rec.state in ('completed', 'cancelled'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('A %s sourcing case cannot be cancelled.') % rec.state,
                    required_action=_('No action — the case is already closed.'),
                    reference=rec.reference)
            rec.beast_audit('SRC-CASE-CANCEL',
                            reason=_('Sourcing case cancelled by %s.')
                                   % self.env.user.name)
            rec.write({'state': 'cancelled'})
        return True
