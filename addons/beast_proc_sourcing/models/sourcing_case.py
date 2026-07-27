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
        help="The governing transaction. The requester keeps ONE PR; a "
             "case is an EXECUTION PACKAGE over a compatible subset of "
             "its lines (TOTAL_AGREED §6) — an un-scoped case covers the "
             "whole PR (legacy single-package behaviour).")
    line_ids = fields.One2many(
        'beast.proc.request.line', 'sourcing_case_id',
        string='Package Lines',
        help="The PR lines THIS package executes (line-to-execution-"
             "package lineage, §6). Empty = the whole PR (legacy "
             "single-package case).")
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
    # R-011: the PR total converted to SAR through the configured currency
    # rates; with no rates configured the conversion is 1:1 (historical
    # behavior — nothing breaks on rate-less databases).
    amount_sar = fields.Monetary(
        compute='_compute_amount_sar', store=True, readonly=True,
        string='Amount (SAR)', currency_field='currency_id',
        help="Assessment amount in SAR (R-011): converted from the PR "
             "currency when it differs from SAR and rates are configured.")

    def package_lines(self):
        """The lines this case EXECUTES: its own package scope, else the
        whole PR (legacy un-scoped case — pre-package behaviour, §6)."""
        self.ensure_one()
        return self.line_ids or self.pr_id.line_ids

    line_summary = fields.Char(
        compute='_compute_line_summary', string='Package Scope',
        help="Source-line lineage at a glance (§6): the requirement "
             "lines this package executes.")

    @api.depends('line_ids', 'line_ids.name', 'pr_id.line_ids')
    def _compute_line_summary(self):
        for case in self:
            lines = case.line_ids or case.pr_id.line_ids
            summary = '; '.join(
                l.name or l.display_name for l in lines)
            if len(summary) > 120:
                summary = summary[:117] + '...'
            case.line_summary = (summary if case.line_ids
                                 else _('(whole PR) ') + summary)

    @api.depends('pr_id.amount_total', 'pr_id.currency_id',
                 'pr_id.company_id', 'line_ids',
                 'line_ids.price_estimate', 'line_ids.quantity')
    def _compute_amount_sar(self):
        # conversion engages only once SAR is an ACTIVE currency (i.e. the
        # deployment consciously runs multi-currency with SAR rates);
        # otherwise the PR total is taken as SAR — historical behavior.
        # §6: a line-scoped PACKAGE assesses ITS lines' value, not the
        # PR total — route value-banding runs per package.
        sar = self.env.ref('base.SAR', raise_if_not_found=False)
        convert = bool(sar and sar.active)
        for case in self:
            if case.line_ids:
                total = sum((l.price_estimate or 0.0) * (l.quantity or 1.0)
                            for l in case.line_ids)
            else:
                total = case.pr_id.amount_total or 0.0
            currency = case.pr_id.currency_id
            if convert and currency and currency.active \
                    and currency != sar:
                case.amount_sar = currency._convert(
                    total, sar, case.pr_id.company_id or self.env.company,
                    fields.Date.context_today(case))
            else:
                case.amount_sar = total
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

    # §6: multiple LINE-SCOPED packages per PR are the model; the legacy
    # whole-PR case stays unique (the SQL pr_uniq constraint is dropped
    # by the 14.0.1.1.0 migration).
    @api.constrains('pr_id', 'line_ids')
    def _check_one_unscoped_case(self):
        for rec in self:
            if rec.line_ids:
                continue
            siblings = self.search_count([
                ('pr_id', '=', rec.pr_id.id), ('id', '!=', rec.id),
                ('line_ids', '=', False)])
            if siblings:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('An un-scoped sourcing case already covers '
                             'the WHOLE of %s — packages must own '
                             'explicit line sets (§6).')
                    % rec.pr_id.reference,
                    required_action=_('Assign the lines each package '
                                      'executes, or reuse the existing '
                                      'case.'),
                    reference=rec.reference or '')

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
            'buyer_id': self._pick_buyer(pr=pr),
        })
        case.beast_audit(
            'SRC-CASE-CREATE', new_value=pr.reference,
            reason=_('Sourcing case opened for %s at procurement intake '
                     '(buyer auto-assigned: %s).')
                   % (pr.reference, case.buyer_id.name or _('none available')))
        return case

    @api.model
    def _package_signature(self, pr, line):
        """The intake-known §6 compatibility key of one line: framework
        coverage resolution (the call-off group), spend-pool L1 domain,
        effective evaluation mode, line-specific need date. Company,
        event, currency and the addendum requirement are PR-header-level
        (post-S2) and never split within one PR; contracting constraints
        and financial readiness mature later and stay with their own
        downstream gates (documented subset — design doc)."""
        coverage_id = False
        if line.catalogue_item_id:
            cov_line, _reasons = self.env[
                'beast.framework.coverage'].resolve_item_coverage(
                line.catalogue_item_id, company=pr.company_id,
                qty=line.quantity, event=pr.event_id)
            coverage_id = cov_line.coverage_id.id if cov_line else False
        pool = line.spend_pool_id
        domain_id = pool and pool.ancestor_and_self_ids()[-1] or False
        eval_mode = False
        if pool:
            eval_mode = pool.resolve_evaluation_mode(
                catalogue_item=line.catalogue_item_id or None
            ).get('effective') or False
        need = getattr(line, 'line_need_date', False) or False
        return (coverage_id, domain_id, eval_mode, need)

    @api.model
    def create_packages_for_pr(self, pr):
        """§6 intake: group the PR's lines by their compatibility
        signature and open ONE EXECUTION PACKAGE per group — the
        requester keeps one PR; execution fans out per package.
        Idempotent (existing cases win); a single group — or grouping
        switched off (beast_sourcing.package_grouping) — keeps the
        classic whole-PR case."""
        pr.ensure_one()
        existing = self.search([('pr_id', '=', pr.id)])
        if existing:
            return existing
        grouping = self.env['ir.config_parameter'].sudo().get_param(
            'beast_sourcing.package_grouping', 'True') in (
            'True', 'true', '1')
        if not grouping or len(pr.line_ids) <= 1:
            return self.create_for_pr(pr)
        groups = {}
        for line in pr.line_ids:
            key = self._package_signature(pr, line)
            groups.setdefault(key,
                              self.env['beast.proc.request.line'])
            groups[key] |= line
        if len(groups) <= 1:
            return self.create_for_pr(pr)
        cases = self.browse()
        for key in sorted(groups, key=str):
            lines = groups[key]
            case = self.create({
                'pr_id': pr.id,
                'buyer_id': self._pick_buyer(pr=pr),
                'line_ids': [(6, 0, lines.ids)],
            })
            case.beast_audit(
                'SRC-PACKAGE-CREATE', new_value=pr.reference,
                reason=_('Execution package %s opened for %s over %d '
                         'compatible line(s): %s (buyer %s).')
                % (case.reference, pr.reference, len(lines),
                   '; '.join(lines.mapped('display_name'))[:200],
                   case.buyer_id.name or _('none available')))
            cases |= case
        pr.beast_audit(
            'SRC-PACKAGE-SPLIT', new_value=str(len(cases)),
            reason=_('%d execution packages opened at intake — the '
                     'requester keeps ONE PR; lines grouped by '
                     'coverage / spend domain / evaluation mode / '
                     'need date (§6).') % len(cases))
        return cases

    @api.model
    def _pick_buyer(self, pr=None):
        """Buyer assignment: CATEGORY AFFINITY first (the buyer who already
        handles cases in the PR's categories), then fewest open cases,
        deterministic tie-break by user id — still a role pool, never a
        named user in code."""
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
        affinity = {}
        categories = set(pr and self._categories_of(pr) or [])
        if categories:
            for case in self.search([('buyer_id', 'in', users.ids)],
                                    limit=200, order='id desc'):
                if categories & set(self._categories_of(case.pr_id)):
                    affinity[case.buyer_id.id] = \
                        affinity.get(case.buyer_id.id, 0) + 1
        return min(users, key=lambda u: (-affinity.get(u.id, 0),
                                         counts.get(u.id, 0), u.id)).id

    @api.model
    def _categories_of(self, pr):
        """Every distinct catalogue category on the PR's lines (order
        preserved) — multi-category PRs are assessed on ALL of them, not
        just line 1."""
        seen, result = set(), []
        for line in pr.line_ids:
            cat = line.catalogue_item_id.category or False
            if cat and cat not in seen:
                seen.add(cat)
                result.append(cat)
        return result

    def _pr_categories(self):
        """The assessment categories of THIS execution package (§6): a
        line-scoped case assesses its own lines' categories; a legacy
        un-scoped case keeps the whole PR."""
        self.ensure_one()
        seen, result = set(), []
        for line in self.package_lines():
            cat = line.catalogue_item_id.category or False
            if cat and cat not in seen:
                seen.add(cat)
                result.append(cat)
        return result

    def _pr_category(self):
        """First assessment category (legacy single-category callers)."""
        self.ensure_one()
        cats = self._pr_categories()
        return cats[0] if cats else False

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
        policy = {'bands': [], 'params': {}, 'conditions': [],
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
            elif rule.action_type == 'route_condition':
                # a configurable rule that constrains the route from the FULL
                # context (department / event / emergency / category / amount);
                # outcome JSON: {"match": {...}, "effect": {...}}
                try:
                    payload = json.loads(rule.outcome or '{}')
                except ValueError:
                    payload = {}
                payload.setdefault('name', rule.name)
                policy['conditions'].append(payload)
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

    @api.model
    def _route_condition_matches(self, cond, pr, amount, categories,
                                 emergency):
        """A route_condition matches when EVERY key it specifies matches the
        request context (AND). An empty match never applies (a blank rule
        must not pin every request)."""
        match = cond.get('match') or {}
        if not match:
            return False
        if 'context_type' in match and \
                match['context_type'] != pr.context_type:
            return False
        if 'department' in match:
            dep = (pr.department_id.name or '').strip().lower()
            if str(match['department']).strip().lower() != dep:
                return False
        if 'category' in match:
            cats = [c.lower() for c in categories]
            if str(match['category']).strip().lower() not in cats:
                return False
        if 'emergency' in match and bool(match['emergency']) != emergency:
            return False
        if 'event' in match and \
                bool(match['event']) != bool(getattr(pr, 'event_id', False)):
            return False
        if 'min_amount' in match and amount < float(match['min_amount']):
            return False
        if 'max_amount' in match and match['max_amount'] and \
                amount > float(match['max_amount']):
            return False
        return True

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

    def _worst_case_vendor_count(self, categories):
        """Market depth for a (possibly multi-category) PR: the WORST
        category decides — a competitive route needs vendors for every
        category it covers."""
        if not categories:
            return self._count_qualified_vendors(False)
        return min(self._count_qualified_vendors(c) for c in categories)

    def _package_has_item_coverage(self):
        """True when at least one of THIS package's lines resolves live
        item-level framework coverage (the §6 grouping signal)."""
        self.ensure_one()
        Coverage = self.env['beast.framework.coverage']
        pr = self.pr_id
        for line in self.package_lines():
            if not line.catalogue_item_id:
                continue
            cov_line, _reasons = Coverage.resolve_item_coverage(
                line.catalogue_item_id, company=pr.company_id,
                qty=line.quantity, event=pr.event_id)
            if cov_line:
                return True
        return False

    def _best_framework(self, categories, company, amount):
        """The BEST active coverage covering EVERY category of the PR (not
        the first match): ranked by remaining headroom, then latest expiry,
        then vendor rolling score. Returns (coverage, candidate_count)."""
        Coverage = self.env['beast.framework.coverage']
        candidates = Coverage.search([('state', '=', 'active')]).filtered(
            lambda c: all(c.covers(cat, company, amount)
                          for cat in (categories or [False])))
        if not candidates:
            return Coverage, 0
        best = candidates.sorted(
            key=lambda c: (
                (c.ceiling_amount or 0.0) - (c.consumed_amount or 0.0),
                c.date_to or fields.Date.today(),
                c.vendor_profile_id.rolling_score or 0.0),
            reverse=True)[:1]
        return best, len(candidates)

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
        categories = self._pr_categories()
        category = categories[0] if categories else False
        cats_label = ', '.join(categories) if categories else _('(none)')
        amount = self.amount_sar
        today = fields.Date.context_today(self)

        # multi-category PRs: the WORST category decides market depth
        vendor_count = self._worst_case_vendor_count(categories)
        threshold = policy['min_qualified_vendors']
        band, band_idx = self._band_for_amount(policy, amount)
        basis_lines = []

        # Spend Pool is a CLASSIFICATION only — it never determines the route
        # (docs/REENGINEERING_FIT_ASSESSMENT.md item 1). Execution strategy
        # (min-vendor floor, template, committee, docs) is resolved by the
        # procurement playbook, which treats the pool as ONE matching input
        # among many. The route below is decided independently by the engine:
        # framework > urgency > configured value bands.
        pool = pr.spend_pool_id
        playbook = self.env['beast.procurement.playbook'].resolve_for(pr)
        if playbook and playbook.min_qualified_vendors:
            threshold = playbook.min_qualified_vendors
        if pool:
            basis_lines.append(_("Spend classification: %s.")
                               % pool.display_name)
        elif pr.suggested_spend_pool_id:
            basis_lines.append(_(
                "Spend classification (system-suggested): %s.")
                % pr.suggested_spend_pool_id.display_name)
        if playbook:
            basis_lines.append(_("Strategy playbook applied: %s.")
                               % playbook.display_name)

        # Full-context routing: the engine evaluates ALL applicable context
        # (spec "Spend Pool, Catalogue and PR Hub Correction" item 1). Enumerate
        # the signals so the basis is auditable; a configured route_condition
        # (below) may act on any of them. The route stays resolved by the
        # engine — no single input owns it.
        emergency = bool(getattr(pr, 'business_continuity', False)
                         or getattr(pr, 'epa_recommended', False))
        fin_dims = [pr[f].display_name for f in (
            'analytic_account_ids_level_1', 'analytic_account_ids_level_2',
            'analytic_account_ids_level_3')
            if f in pr._fields and pr[f]]
        basis_lines.append(_(
            "Context evaluated — department: %s; event: %s; emergency: %s; "
            "category(ies): %s; amount: %s SAR; need-by: %s; financial "
            "dimensions: %s.") % (
            pr.department_id.display_name if pr.department_id else _('(none)'),
            pr.event_id.display_name if getattr(pr, 'event_id', False)
            else _('(none)'),
            _('yes') if emergency else _('no'),
            cats_label, amount, pr.need_date or _('(unset)'),
            ', '.join(fin_dims) or _('(none)')))

        if len(categories) > 1:
            basis_lines.append(_(
                'Multi-category requirement (%s): every category is '
                'assessed; the qualified-vendor count is the WORST category '
                'and a framework must cover ALL of them.') % cats_label)

        # a. Framework coverage first (framework priority, Ticket 9.4
        #    step 3) — the BEST covering framework, not the first match.
        #    Package-true (§6): with NO assessment categories the step
        #    engages only when THIS package's lines actually resolve
        #    item-level coverage — an open-ended framework never
        #    vacuously claims a package with nothing it covers.
        matched_fw, fw_candidates = self._best_framework(
            categories, pr.company_id, amount)
        if matched_fw and not categories \
                and not self._package_has_item_coverage():
            matched_fw, fw_candidates = (
                self.env['beast.framework.coverage'], 0)
        if matched_fw:
            recommended = 'framework_calloff'
            basis_lines.append(_(
                "Framework call-off recommended: active framework '%s' "
                "(vendor: %s) covers category(ies) '%s' for company %s "
                "within its validity window %s → %s, with remaining ceiling "
                "%s %s >= the requirement amount %s SAR. Framework coverage "
                "takes priority over the value bands.%s")
                % (matched_fw.name,
                   matched_fw.vendor_profile_id.partner_id.display_name,
                   cats_label,
                   matched_fw.company_id.name or _('(any)'),
                   matched_fw.date_from, matched_fw.date_to,
                   (matched_fw.ceiling_amount or 0.0)
                   - (matched_fw.consumed_amount or 0.0),
                   matched_fw.currency_id.name, amount,
                   fw_candidates > 1 and _(
                       ' Chosen over %d other covering framework(s) by '
                       'remaining headroom / expiry / vendor score.')
                   % (fw_candidates - 1) or ''))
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
                    "available for category(ies) '%s'. Value band that would "
                    "otherwise apply to the amount %s SAR: %s ('%s'). This "
                    "urgency-based departure from the value band is "
                    "documented here per Ticket 9.4.")
                    % (pr.need_date, days_to_need, policy['lead_days'],
                       vendor_count, cats_label, amount,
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

        # d. Configurable route conditions over the FULL context — the first
        #    matching condition may pin the route, raise the vendor floor, or
        #    force market validation. Documented like any other departure; a
        #    pin never overrides a framework call-off.
        force_mv = False
        for cond in policy['conditions']:
            if not self._route_condition_matches(
                    cond, pr, amount, categories, emergency):
                continue
            effect = cond.get('effect', {})
            if effect.get('pin_route') and not matched_fw:
                new_route = effect['pin_route']
                basis_lines.append(_(
                    "Route condition '%s' PINS route %s from context; "
                    "overrides the value-band recommendation %s.") % (
                    cond.get('name'),
                    dict(ROUTES).get(new_route, new_route),
                    dict(ROUTES).get(recommended, recommended)))
                recommended = new_route
            if effect.get('min_qualified_vendors'):
                floor = int(effect['min_qualified_vendors'])
                if floor > threshold:
                    threshold = floor
                    basis_lines.append(_(
                        "Route condition '%s' raises the qualified-vendor "
                        "floor to %s.") % (cond.get('name'), floor))
            if effect.get('force_market_validation'):
                force_mv = True
                basis_lines.append(_(
                    "Route condition '%s' forces market validation.")
                    % cond.get('name'))
            break  # first matching condition wins

        # Qualified-vendor threshold (flow 9.4 step 5): keep the
        # recommendation, flag market validation when below the minimum.
        needs_mv = force_mv or (recommended in COMPETITIVE_ROUTES
                                and vendor_count < threshold)
        if needs_mv:
            basis_lines.append(_(
                'MARKET VALIDATION REQUIRED: only %s qualified vendor(s) are '
                'available for category(ies) \'%s\' (worst category counts) '
                '— below the configured minimum of %s for competitive '
                'routes. Confirmation of this route requires documented '
                'market validation and approval.')
                % (vendor_count, cats_label, threshold))

        if needs_mv:
            self.env['beast.notification.rule'].sudo().fire(
                'THR-BELOW-MIN-VENDORS', pr,
                body=_('Competitive route recommended with only %s '
                       'qualified vendor(s) (minimum %s) — market '
                       'validation required.') % (vendor_count, threshold))
        basis_lines.append(_('Policy source: %s.') % policy['version_ref'])
        basis = '\n'.join(basis_lines)

        # Anti-splitting check — configurable warn (default) vs block via
        # the SOURCING.ROUTES param 'anti_splitting_policy'
        anti_note = self._check_anti_splitting(
            policy, categories, amount, band_idx)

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

    def _check_anti_splitting(self, policy, categories, amount, band_idx):
        """Ticket 9.4 anti-splitting validation: other requests of the same
        org unit sharing ANY category, submitted within the last 30 days,
        whose combined amount crosses into a HIGHER value band than this
        request alone. Returns the warning text (Guardian-flagged audit) or
        False; with SOURCING.ROUTES param ``anti_splitting_policy = block``
        it RAISES instead of warning."""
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
        my_cats = set(categories or [])
        others = others.filtered(
            lambda o: (set(self._categories_of(o)) & my_cats) if my_cats
            else not self._categories_of(o))
        if not others:
            return False
        combined = amount + sum(others.mapped('amount_total'))
        combined_band, combined_idx = self._band_for_amount(policy, combined)
        if combined_idx <= band_idx:
            return False
        cats_label = ', '.join(sorted(my_cats)) if my_cats else _('(none)')
        note = _(
            'ANTI-SPLITTING WARNING: %s other request(s) from org unit %s in '
            'category(ies) \'%s\' were submitted within the last %s days '
            '(%s). The combined amount %s SAR crosses into the higher value '
            'band \'%s\' (%s). Verify the requirement has not been split to '
            'avoid a more rigorous sourcing route.') % (
                len(others), pr.org_unit_ref, cats_label,
                ANTI_SPLITTING_WINDOW_DAYS,
                ', '.join(others.mapped('reference')), combined,
                combined_band['name'],
                dict(ROUTES).get(combined_band['route'], combined_band['route']))
        self.beast_audit('SRC-ANTISPLIT', reason=note, guardian_flag=True,
                         new_value='%s' % combined)
        mode = (policy['params'].get('anti_splitting_policy')
                or 'warn').strip().lower()
        if mode == 'block':
            self.env['beast.error.code'].raise_error(
                'THR-001', reason=note,
                required_action=_('Consolidate the split requirements into '
                                  'one sourcing case, or change the '
                                  'anti_splitting_policy param back to '
                                  '"warn" (SOURCING.ROUTES).'),
                reference=self.reference)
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
            allowed = self._deviation_approvers()
            if allowed:
                # matrix-resolved deviation authority (stage_code
                # 'route_deviation' in ZAPR01) — consistent with every
                # other approval on the platform
                if not (self.env.user in allowed or self.env.user.has_group(
                        'beast_proc_core.group_beast_admin')):
                    self.env['beast.error.code'].raise_error(
                        'APR-001',
                        reason=_('route deviation requires a matrix-'
                                 'resolved deviation approver: %s.')
                        % ', '.join(allowed.mapped('name')),
                        required_action=_('Route the confirmation to a '
                                          'resolved approver (ZAPR01 stage '
                                          '"route_deviation" governs this '
                                          'authority).'),
                        reference=self.reference)
            elif not self._beast_user_in_authority(
                    'beast_proc_core.group_role_head_procurement',
                    param_key='sourcing.route_deviation'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('route deviation requires the configured '
                             'deviation approver (Head of Procurement; '
                             'configure ZAPR01 stage "route_deviation" to '
                             'delegate).'),
                    required_action=_('Route the confirmation to the Head of '
                                      'Procurement (flow 9.4: approves '
                                      'deviation / fewer-than-minimum).'),
                    owner=_('Head of Procurement'),
                    reference=self.reference)
            self.write({'deviation_approved_by_id': self.env.uid})
            self.env['beast.notification.rule'].sudo().fire(
                'SRC-ROUTE-DEVIATION', self.pr_id,
                body=_('Route deviation approved on %s: %s -> %s. Reason: '
                       '%s') % (self.reference, self.recommended_route,
                                selected, self.deviation_reason or ''))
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

    def _deviation_approvers(self):
        """Matrix-resolved deviation authority (ZAPR01 rows with stage_code
        'route_deviation'); empty when unconfigured — the historical
        Head-of-Procurement fallback then applies."""
        self.ensure_one()
        Matrix = self.env['beast.approval.matrix'].sudo()
        rows = Matrix.resolve(
            'route_deviation', self.amount_sar, company=self.company_id,
            context_applicability=self.context_type or None,
            org_unit_ref=self.pr_id.org_unit_ref or None)
        users = self.env['res.users']
        for row in rows:
            try:
                users |= row.get_approver_users()
            except Exception:  # noqa: BLE001 — an unresolvable row falls
                # back to the other rows / the HoP fallback
                continue
        return users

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
        if not self._beast_user_in_authority(
                'beast_proc_core.group_role_buyer',
                param_key='sourcing.strategy_approve'):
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
        if self.selected_route == 'framework_calloff':
            # R3.2: covered lines execute as call-offs; exceptions and
            # uncovered lines continue the normal route (MSA spec §4/§5)
            self._execute_framework_calloff()
        self.write({'state': 'completed'})
        pr = self.pr_id
        # §6: the PR advances out of sourcing only when EVERY execution
        # package completed — sibling packages still open hold the stage
        open_siblings = self.search([
            ('pr_id', '=', pr.id), ('id', '!=', self.id),
            ('state', 'not in', ('completed', 'cancelled'))])
        instance = pr.beast_instance_id
        if open_siblings:
            self.beast_audit(
                'SRC-PACKAGE-DONE', new_value=self.selected_route,
                reason=_('Execution package %s completed; %d package(s) '
                         'of %s still open — the PR advances when all '
                         'complete.') % (self.reference, len(open_siblings),
                                         pr.reference))
            # live-caught 2026-07-27 (PR/26/00305): approving one package
            # while siblings stay open looked like "nothing happened" —
            # the hold must be VISIBLE where the user watches (PR chatter
            # + case chatter), not only in the audit trail.
            holdup = ', '.join(
                '%s (%s)' % (c.reference,
                             dict(c._fields['state'].selection).get(
                                 c.state, c.state))
                for c in open_siblings)
            pr.message_post(body=_(
                'Sourcing strategy approved on execution package %s (%s). '
                'The request STAYS in Sourcing: %s still open — it '
                'advances when every package\'s strategy is approved.')
                % (self.reference, route_label, holdup))
            self.message_post(body=_(
                'Package completed. The request %s stays in Sourcing '
                'until its other package(s) complete: %s.')
                % (pr.reference, holdup))
        elif (instance and instance.status == 'running'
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

    # ------------------------------------------------------------------
    # R3.2 — framework call-off execution (MSA spec §4/§5)
    # ------------------------------------------------------------------
    def _execute_framework_calloff(self):
        """Split the PR's lines by live coverage: resolvable lines group
        into ONE call-off per framework (consolidation §5); lines whose
        item has coverage rows that no longer resolve raise the spec's
        'MSA coverage exception — Procurement review required' and stay
        on the normal route; plain uncovered lines simply continue
        normal sourcing. The requester keeps one PR throughout."""
        self.ensure_one()
        pr = self.pr_id
        Coverage = self.env['beast.framework.coverage']
        CovItem = self.env['beast.framework.coverage.item']
        Calloff = self.env['beast.framework.calloff']
        by_coverage = {}
        exceptions = []
        for line in self.package_lines():
            item = line.catalogue_item_id
            if not item:
                continue  # describe-what-I-need: normal route
            cov_line, reasons = Coverage.resolve_item_coverage(
                item, company=pr.company_id, qty=line.quantity,
                event=pr.event_id)
            if cov_line:
                by_coverage.setdefault(cov_line.coverage_id, []).append(
                    (line, cov_line))
            elif CovItem.with_context(active_test=False).search_count(
                    [('catalogue_item_id', '=', item.id)]):
                # it LOOKS contracted but does not resolve — the spec's
                # named exception, then the normal route
                exceptions.append((line, reasons))
        calloffs = Calloff.browse()
        for coverage, pairs in by_coverage.items():
            calloff = Calloff.create({
                'pr_id': pr.id,
                'sourcing_case_id': self.id,
                'coverage_id': coverage.id,
                'line_ids': [(0, 0, {
                    'pr_line_id': line.id,
                    'coverage_item_line_id': cov_line.id,
                    'quantity': line.quantity or 1.0,
                    'unit_price': cov_line.unit_price,
                }) for line, cov_line in pairs],
            })
            calloffs |= calloff
            calloff._audit(
                'SRC-CALLOFF-CREATE',
                reason=_('Call-off %s created from %s against framework '
                         '%s: %d line(s), commitment %s %s.')
                % (calloff.reference, pr.reference, coverage.name,
                   len(pairs), calloff.total_commitment,
                   calloff.currency_id.name))
        Exc = self.env.get('beast.exception.register')
        for line, reasons in exceptions:
            description = _(
                'MSA coverage exception — Procurement review required: '
                'PR line "%s" (%s) has framework coverage that does not '
                'resolve: %s') % (
                line.name or line.catalogue_item_id.display_name,
                pr.reference, '; '.join(reasons))
            if Exc is not None:
                Exc.log_exception('other', pr._name, pr.id, description)
            else:  # register module absent: still never silent
                pr.beast_audit('SRC-CALLOFF-EXC', reason=description,
                               guardian_flag=True)
        return calloffs


class BeastProcRequestLinePackage(models.Model):
    """Line-to-execution-package lineage (TOTAL_AGREED §6): each PR line
    belongs to at most ONE execution package; the requester's single PR
    fans out to per-package sourcing without ever splitting the PR."""
    _inherit = 'beast.proc.request.line'

    sourcing_case_id = fields.Many2one(
        'beast.sourcing.case', string='Execution Package',
        index=True, copy=False, ondelete='set null',
        help="The sourcing/execution package this line executes under "
             "(§6). Empty on legacy single-package requests — the PR's "
             "one un-scoped case covers every line.")


class BeastProcRequestLineCartStatus(models.Model):
    """§4.4 cart truth (sourcing half): MSA coverage and the resolved
    route travel WITH the line."""
    _inherit = 'beast.proc.request.line'

    msa_status = fields.Selection([
        ('covered', 'MSA covered'),
        ('uncovered', 'No coverage'),
        ('na', 'Not applicable'),
    ], compute='_compute_msa_status', string='MSA',
        help="Live framework-coverage resolution for the line's "
             "catalogue item (§4.5): covered lines execute as call-offs.")
    line_route = fields.Selection(
        ROUTES, compute='_compute_line_route', string='Route',
        help="The route of this line's execution package — selected, "
             "else recommended (§4.4/§6).")

    @api.depends('catalogue_item_id', 'quantity',
                 'request_id.company_id', 'request_id.event_id')
    def _compute_msa_status(self):
        Coverage = self.env['beast.framework.coverage'].sudo()
        for line in self:
            if not line.catalogue_item_id:
                line.msa_status = 'na'
                continue
            pr = line.request_id
            cov_line, _reasons = Coverage.resolve_item_coverage(
                line.catalogue_item_id,
                company=pr.company_id or self.env.company,
                qty=line.quantity, event=pr.event_id)
            line.msa_status = 'covered' if cov_line else 'uncovered'

    @api.depends('sourcing_case_id.selected_route',
                 'sourcing_case_id.recommended_route')
    def _compute_line_route(self):
        Case = self.env['beast.sourcing.case'].sudo()
        for line in self:
            case = line.sourcing_case_id
            if not case and line.request_id.id:
                # legacy whole-PR case covers every line
                case = Case.search([
                    ('pr_id', '=', line.request_id.id),
                    ('line_ids', '=', False)], limit=1)
            line.line_route = case and (
                case.selected_route or case.recommended_route) or False
