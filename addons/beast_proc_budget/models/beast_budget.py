# -*- coding: utf-8 -*-
"""Budget Clearance & Reservation (Ticket flow 9.3, Spec v3 D10, ZBUD01/ZFUND01).

Two operating modes producing the SAME "Cleared" outcome:

* **internal** — a matching ``beast.budget.line`` on the single active
  ``beast.budget.version`` covers the FULL amount → an *official* reservation.
* **external** (Day-1 default, D10) — FP&A records the external reference and
  attestation → a *provisional* reservation plus a
  ``beast.external.budget.confirmation`` row, reconciled to a real line later.

Hard controls (flow 9.3 blocking validations):

* Full-amount, all-or-nothing — **no partial clearance ever** (BUD-001).
* Duplicate/concurrent reservation check per cleared transaction (BUD-001).
* Version preservation — a reservation keeps the budget version in force at
  clearance even after a newer version is published.
* Reservations capture before/after balance and the exact confirmer (AC).

The mode and the dimension-subset key are configuration, never code:
``ir.config_parameter`` ``beast_budget.mode`` (external/internal) and
``beast_budget.key_levels`` (default ``'1,2,3'`` — which analytic levels key
the budget, D10/A9 registry-driven).
"""
from datetime import timedelta

from odoo import api, fields, models, _
from odoo.tools import float_compare

MODE_PARAM = 'beast_budget.mode'
KEY_LEVELS_PARAM = 'beast_budget.key_levels'

#: reservation states that hold (commit) budget on their line
RESERVING_STATES = ('cleared', 'consumed')

VERSION_STATES = [
    ('draft', 'Draft'),
    ('active', 'Active'),
    ('superseded', 'Superseded'),
    ('closed', 'Closed'),
]

RESERVATION_STATES = [
    ('draft', 'Draft'),
    ('cleared', 'Cleared'),
    ('released', 'Released'),
    ('consumed', 'Consumed'),
]


class BeastBudgetVersion(models.Model):
    _name = 'beast.budget.version'
    _description = 'BEAST PROC Budget Version'
    _order = 'fiscal_year desc, code'

    code = fields.Char(
        required=True, index=True,
        default=lambda self: 'FY%s' % fields.Date.context_today(self).year)
    name = fields.Char(
        required=True,
        default=lambda self: _('FY %s Budget')
        % fields.Date.context_today(self).year)
    fiscal_year = fields.Char(
        required=True, help="Fiscal year, e.g. '2026'.",
        default=lambda self: str(fields.Date.context_today(self).year))
    company_id = fields.Many2one(
        'res.company', required=True, default=lambda self: self.env.company)
    currency_id = fields.Many2one(
        related='company_id.currency_id', string='Currency', readonly=True)
    state = fields.Selection(VERSION_STATES, default='draft', required=True, index=True)
    line_ids = fields.One2many('beast.budget.line', 'version_id', string='Budget Lines')
    reservation_ids = fields.One2many(
        'beast.budget.reservation', 'budget_version_id', string='Reservations')
    reservation_count = fields.Integer(compute='_compute_reservation_count')
    notes = fields.Text()

    _sql_constraints = [
        ('code_company_uniq', 'unique(code, company_id)',
         'Budget version code must be unique per company.'),
    ]

    def _compute_reservation_count(self):
        for rec in self:
            rec.reservation_count = len(rec.reservation_ids)

    def action_activate(self):
        """Activate this version. Only ONE active version may exist per
        company + fiscal year: any other active version of the same key is
        superseded (its reservations keep pointing at it — version
        preservation)."""
        Audit = self.env['beast.audit.event']
        for rec in self:
            others = self.search([
                ('id', '!=', rec.id),
                ('company_id', '=', rec.company_id.id),
                ('fiscal_year', '=', rec.fiscal_year),
                ('state', '=', 'active'),
            ])
            others.write({'state': 'superseded'})
            rec.write({'state': 'active'})
            Audit.log(
                rec._name, rec.id, 'BUD-VERSION-ACTIVATE',
                reason=_('Budget version %s (%s / FY %s) activated.%s') % (
                    rec.code, rec.company_id.name, rec.fiscal_year,
                    others and _(' Superseded: %s.') % ', '.join(others.mapped('code')) or ''),
                new_value='active')
        return True

    def action_close(self):
        Audit = self.env['beast.audit.event']
        for rec in self:
            rec.write({'state': 'closed'})
            Audit.log(rec._name, rec.id, 'BUD-VERSION-CLOSE',
                      reason=_('Budget version %s closed.') % rec.code,
                      new_value='closed')
        return True

    def action_view_reservations(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Reservations — %s') % self.code,
            'res_model': 'beast.budget.reservation',
            'view_mode': 'tree,form',
            'domain': [('budget_version_id', '=', self.id)],
            'context': {'search_default_group_kind': 1},
        }


class BeastBudgetLine(models.Model):
    _name = 'beast.budget.line'
    _description = 'BEAST PROC Budget Line'
    _order = 'version_id, id'

    @api.model
    def fields_view_get(self, view_id=None, view_type='form', toolbar=False,
                        submenu=False):
        """Dynamic dimension labels + per-dimension value domains on budget
        lines too (the business names and each dimension's own value set)."""
        res = super().fields_view_get(
            view_id=view_id, view_type=view_type, toolbar=toolbar,
            submenu=submenu)
        if res.get('arch') and 'analytic_account_ids_level_' in res['arch']:
            res['arch'] = self.env['beast.fd.dimension']._beast_relabel_arch(
                res['arch'])
        return res

    version_id = fields.Many2one(
        'beast.budget.version', required=True, ondelete='cascade', index=True)
    company_id = fields.Many2one(related='version_id.company_id', store=True, readonly=True)
    currency_id = fields.Many2one(
        related='version_id.currency_id', string='Currency', readonly=True)
    name = fields.Char(
        compute='_compute_name', store=True, readonly=True,
        help="ALWAYS composed from the coordinates (naming convention: "
             "budgetary position or GL / analytic codes / org unit / FY) — "
             "fill the fields, the final string writes itself.")
    gl_account_id = fields.Many2one(
        'account.account', string='GL Account',
        help="Empty = wildcard: the line matches any GL account.")
    org_unit_ref = fields.Char(
        string='Org Unit',
        help="Organizational unit reference. Empty = wildcard.")
    # Configurable dimension-subset key (D10/A9): which of these levels key
    # the budget is registry-driven (ir.config_parameter beast_budget.key_levels).
    analytic_account_ids_level_1 = fields.Many2one(
        'account.analytic.account', string='Analytic Account Level 1',
        help="Empty = wildcard for this level.")
    analytic_account_ids_level_2 = fields.Many2one(
        'account.analytic.account', string='Analytic Account Level 2',
        help="Empty = wildcard for this level.")
    analytic_account_ids_level_3 = fields.Many2one(
        'account.analytic.account', string='Analytic Account Level 3',
        help="Empty = wildcard for this level.")
    # S1g: richer GL schemas (a destination GL may mandate more
    # dimensions than the source carried) — the full level range exists
    # on budget lines; the budget KEY stays beast_budget.key_levels.
    analytic_account_ids_level_4 = fields.Many2one(
        'account.analytic.account', string='Analytic Account Level 4',
        help="Empty = wildcard for this level.")
    analytic_account_ids_level_5 = fields.Many2one(
        'account.analytic.account', string='Analytic Account Level 5',
        help="Empty = wildcard for this level.")
    analytic_account_ids_level_6 = fields.Many2one(
        'account.analytic.account', string='Analytic Account Level 6',
        help="Empty = wildcard for this level.")
    analytic_account_ids_level_7 = fields.Many2one(
        'account.analytic.account', string='Analytic Account Level 7',
        help="Empty = wildcard for this level.")
    analytic_account_ids_level_8 = fields.Many2one(
        'account.analytic.account', string='Analytic Account Level 8',
        help="Empty = wildcard for this level.")
    analytic_account_ids_level_9 = fields.Many2one(
        'account.analytic.account', string='Analytic Account Level 9',
        help="Empty = wildcard for this level.")
    analytic_account_ids_level_10 = fields.Many2one(
        'account.analytic.account', string='Analytic Account Level 10',
        help="Empty = wildcard for this level.")
    amount = fields.Monetary(string='Budget Amount', currency_field='currency_id')
    reserved_amount = fields.Monetary(
        compute='_compute_amounts', store=True, currency_field='currency_id',
        help="Sum of active (cleared/consumed) reservations on this line.")
    available_amount = fields.Monetary(
        compute='_compute_amounts', store=True, currency_field='currency_id',
        help="Budget amount minus active reservations.")
    reservation_ids = fields.One2many(
        'beast.budget.reservation', 'budget_line_id', string='Reservations')

    @api.depends('version_id.fiscal_year', 'gl_account_id', 'org_unit_ref',
                 *['analytic_account_ids_level_%d' % level
                   for level in range(1, 11)])
    def _compute_name(self):
        """The naming convention is AUTOMATED — the visible string is always
        composed from the filled coordinate fields, never hand-typed:
        <budgetary position or GL code> / <AA codes L1..L3> / <org unit> /
        FY<year>."""
        for line in self:
            line.name = line._compose_name()

    def _compose_name(self):
        parts = []
        if self.gl_account_id:
            position = None
            if 'account.budget.post' in self.env:
                position = self.env['account.budget.post'].search(
                    [('account_ids', 'in', self.gl_account_id.ids)], limit=1)
            parts.append(position and position.name
                         or self.gl_account_id.code
                         or self.gl_account_id.display_name)
        for level in range(1, 11):
            aa = getattr(self, 'analytic_account_ids_level_%d' % level)
            if aa:
                parts.append(aa.code or aa.name)
        if self.org_unit_ref:
            parts.append(self.org_unit_ref)
        if not parts:
            parts.append(_('General'))
        if self.version_id.fiscal_year:
            parts.append('FY%s' % self.version_id.fiscal_year)
        return ' / '.join(parts)

    @api.depends('amount', 'reservation_ids', 'reservation_ids.state',
                 'reservation_ids.amount')
    def _compute_amounts(self):
        for line in self:
            reserved = sum(
                r.amount for r in line.reservation_ids if r.state in RESERVING_STATES)
            line.reserved_amount = reserved
            line.available_amount = (line.amount or 0.0) - reserved

    @api.model
    def rank_candidates(self, version, gl_account=None, org_unit_ref=None,
                        level_values=None, amount=0.0):
        """Transparent eligibility SCORES for the clearance (F.11/SA.30):
        exact GL +40, each matching key level +15, org unit +10, covering
        availability +35; wildcards earn half credit. Only lines that
        MATCH the coordinates rank. Returns [(line, score, note)] desc."""
        results = []
        level_values = level_values or {}
        gl_id = gl_account.id if hasattr(gl_account, 'id') else gl_account
        for line in version.line_ids:
            if not line.matches(gl_account=gl_account,
                                org_unit_ref=org_unit_ref,
                                level_values=level_values):
                continue
            score, notes = 0.0, []
            if line.gl_account_id and gl_id                     and line.gl_account_id.id == gl_id:
                score += 40; notes.append(_('GL exact'))
            elif not line.gl_account_id:
                score += 20; notes.append(_('GL wildcard'))
            for level in self._get_key_levels():
                lv = getattr(line, 'analytic_account_ids_level_%d' % level)
                given = level_values.get(level,
                                         level_values.get(str(level)))
                gid = given.id if hasattr(given, 'id') else given
                if lv and gid and lv.id == gid:
                    score += 15; notes.append(_('L%d exact') % level)
                elif not lv:
                    score += 7.5; notes.append(_('L%d wildcard') % level)
            if line.org_unit_ref and org_unit_ref                     and line.org_unit_ref == org_unit_ref:
                score += 10; notes.append(_('org exact'))
            elif not line.org_unit_ref:
                score += 5; notes.append(_('org wildcard'))
            if line.available_amount >= (amount or 0.0):
                score += 35; notes.append(_('covers amount'))
            results.append((line, score, ', '.join(notes)))
        # GL-first priority (hard tiering): a budget set at the GL level ALWAYS
        # wins. When a GL is supplied and any candidate matches it exactly,
        # only the GL-exact lines are eligible — AA levels / org / availability
        # merely break ties WITHIN that tier, never promote a GL-wildcard or
        # AA-only line above a GL-keyed one. With no GL-exact match, the full
        # weighted scoring stands.
        if gl_id:
            gl_exact = [r for r in results
                        if r[0].gl_account_id and r[0].gl_account_id.id == gl_id]
            if gl_exact:
                results = gl_exact
        return sorted(results, key=lambda r: (-r[1], r[0].id))

    @api.model
    def rank_with_partials(self, version, gl_account=None, org_unit_ref=None,
                           level_values=None, amount=0.0, limit_partial=5):
        """The finder the FP&A reviewer actually needs: the FULL matches
        (same scores as ``rank_candidates``) PLUS the near-misses — lines
        that mismatch on one or more coordinates but match at least one
        EXACTLY. A near-miss is never clearable, but it IS the natural
        source/target of a budget TRANSFER (move budget line-to-line when
        only some of the AAs line up).

        Returns a list of dicts sorted best-first:
        ``{'line', 'kind': 'full'|'partial', 'score', 'covers',
        'detail': [(label, 'exact'|'wildcard'|'mismatch'|'open')],
        'exact': n, 'mismatch': n}``
        """
        level_values = level_values or {}

        def _rid(value):
            return value.id if hasattr(value, 'id') else value

        full = {line.id: (score, note) for line, score, note
                in self.rank_candidates(
                    version, gl_account=gl_account,
                    org_unit_ref=org_unit_ref,
                    level_values=level_values, amount=amount)}
        out = []
        for line in version.line_ids:
            detail, exact, mismatch = [], 0, 0

            def _judge(label, line_value, given):
                nonlocal exact, mismatch
                if not line_value:
                    detail.append((label, 'wildcard'))
                elif given is None:
                    detail.append((label, 'open'))
                elif _rid(line_value) == _rid(given) or line_value == given:
                    detail.append((label, 'exact'))
                    exact += 1
                else:
                    detail.append((label, 'mismatch'))
                    mismatch += 1

            _judge(_('GL'), line.gl_account_id, gl_account or None)
            for level in self._get_key_levels():
                _judge(_('L%d') % level,
                       getattr(line, 'analytic_account_ids_level_%d' % level),
                       level_values.get(level, level_values.get(str(level))))
            _judge(_('Org'), line.org_unit_ref, org_unit_ref or None)

            covers = line.available_amount >= (amount or 0.0)
            if line.id in full:
                out.append({'line': line, 'kind': 'full',
                            'score': full[line.id][0], 'covers': covers,
                            'detail': detail, 'exact': exact,
                            'mismatch': mismatch})
            elif exact and mismatch:
                out.append({'line': line, 'kind': 'partial',
                            'score': exact * 10.0, 'covers': covers,
                            'detail': detail, 'exact': exact,
                            'mismatch': mismatch})
        fulls = sorted([e for e in out if e['kind'] == 'full'],
                       key=lambda e: (-e['score'], e['line'].id))
        partials = sorted([e for e in out if e['kind'] == 'partial'],
                          key=lambda e: (-e['exact'],
                                         -e['line'].available_amount,
                                         e['line'].id))[:limit_partial]
        return fulls + partials

    @api.model
    def _aa_gating(self):
        """Whether analytic accounts GATE budget matching (exclude a
        mismatching line). Default OFF — budgets are keyed by GL; AAs record
        actuals and only tiebreak WITHIN the same GL (rank scoring). Turn on
        via beast_budget.aa_gating for deployments that budget per analytic."""
        return self.env['ir.config_parameter'].sudo().get_param(
            'beast_budget.aa_gating', 'False') in ('True', 'true', '1')

    @api.model
    def _get_key_levels(self):
        """The configured dimension-subset key (D10/A9) — which analytic
        levels participate in budget matching. Registry-driven, never
        hardcoded; a token is a numeric level OR a stable dimension code
        (COST_CENTRE, EVENT, ...) resolved through the registry (§5.2)."""
        raw = self.env['ir.config_parameter'].sudo().get_param(
            KEY_LEVELS_PARAM, '1,2,3')
        Dimension = (self.env['beast.fd.dimension'].sudo()
                     if 'beast.fd.dimension' in self.env else None)
        levels = []
        for token in (raw or '').split(','):
            token = token.strip()
            if not token:
                continue
            if token.isdigit():
                level = int(token)
            elif Dimension is not None:
                level = Dimension.level_for_code(token)
            else:
                level = None
            if level and ('analytic_account_ids_level_%d' % level) \
                    in self._fields and level not in levels:
                levels.append(level)
        return levels or [1, 2, 3]

    @api.model
    def _gl_schema(self, gl_account):
        """The canonical schema for a GL (beast.fd.rule.resolve_schema) —
        None when the resolver service is unavailable."""
        if 'beast.fd.rule' not in self.env:
            return None
        gl_id = gl_account.id if hasattr(gl_account, 'id') else gl_account
        gl = self.env['account.account'].browse(gl_id) if gl_id else None
        return self.env['beast.fd.rule'].resolve_schema(gl_account=gl)

    @api.model
    def _gl_mandatory_levels(self, gl_account):
        """S1g: the dimension levels the GL's governed configuration
        MANDATES (a cross-GL transfer destination must carry them all) —
        now answered by the canonical resolver (handoff §3.1): applicable +
        mandatory under the GL's schema (L2 rows win; the L1 tree is the
        baseline). Returns {level_index: dimension name} for levels that
        exist on budget lines."""
        gl_id = gl_account.id if hasattr(gl_account, 'id') else gl_account
        schema = self._gl_schema(gl_id) if gl_id else None
        if schema is not None:
            return {lvl: spec['label']
                    for lvl, spec in schema['dimensions'].items()
                    if spec['applicable'] and spec['mandatory']
                    and 'analytic_account_ids_level_%d' % lvl in self._fields}
        # resolver unavailable (mof not installed): registry-only fallback
        result = {}
        if 'beast.fd.dimension' in self.env:
            for dim in self.env['beast.fd.dimension'].sudo().search([
                    ('enabled', '=', True),
                    ('mandatory_default', '=', True)]):
                result[dim.level_index] = dim.name
        return {lvl: name for lvl, name in result.items()
                if 'analytic_account_ids_level_%d' % lvl in self._fields}

    @api.model
    def _effective_key_levels(self, gl_account=None):
        """The budget-keyed dimension levels EFFECTIVE for a GL: the
        registry key (``beast_budget.key_levels``) minus any level the GL's
        governed L2 exception marks not-applicable — the exception layer
        governs budget-key participation per GL. Answered by the canonical
        resolver; only an EXPLICIT per-GL exclusion (source
        'gl_exception') removes a key level — a merely-uncovered level
        stays in the key (production semantics preserved)."""
        levels = self._get_key_levels()
        gl_id = (gl_account.id if hasattr(gl_account, 'id') else gl_account)
        if not gl_id:
            return levels
        schema = self._gl_schema(gl_id)
        if schema is not None:
            removed = {lvl for lvl, spec in schema['dimensions'].items()
                       if not spec['applicable']
                       and spec['source'] == 'gl_exception'}
            if removed:
                levels = [lvl for lvl in levels if lvl not in removed]
            return levels
        if 'beast.fd.gl.dimension' in self.env:
            removed = self.env['beast.fd.gl.dimension'].sudo().search([
                ('default_id.account_id', '=', gl_id),
                ('applicable', '=', False),
            ]).mapped('level_index')
            if removed:
                levels = [lvl for lvl in levels if lvl not in removed]
        return levels

    @api.model
    def resolve_exact(self, version, gl_account=None, org_unit_ref=None,
                      level_values=None):
        """Schema-driven budget IDENTITY: the transaction's financial
        signature — company (the version's), exact GL, every effective
        budget-keyed dimension value, fiscal period (the version's FY) —
        directly identifies its ONE budget line. Nobody scores or chooses
        among candidates; ranking exists only to suggest same-GL TRANSFER
        sources after a shortfall.

        Wildcards never carry a match here: a production clearance cannot
        rely on a GL-less or mismatching-dimension line. An EMPTY value
        matches only an EMPTY value (both sides unset = same signature).

        :returns: (line or None, reason string when None)
        """
        level_values = level_values or {}
        if not gl_account:
            return None, _('the request resolves no GL account — the '
                           'financial signature is incomplete')

        def _rid(value):
            return value.id if hasattr(value, 'id') else value

        gl_id = _rid(gl_account)
        candidates = version.line_ids.filtered(
            lambda l: l.gl_account_id.id == gl_id
            and (l.org_unit_ref or False) == (org_unit_ref or False))
        for level in self._effective_key_levels(gl_account):
            given = level_values.get(level, level_values.get(str(level)))
            given_id = _rid(given) if given else False
            candidates = candidates.filtered(
                lambda l, level=level, given_id=given_id:
                (getattr(l, 'analytic_account_ids_level_%d' % level).id
                 or False) == given_id)
        if not candidates:
            return None, _('no budget line of version %s carries this exact '
                           'financial signature') % version.code
        if len(candidates) > 1:
            # duplicate signatures are a data-governance defect, not a
            # requester choice: resolve deterministically and audit
            candidates = candidates.sorted('id')
            self.env['beast.audit.event'].log(
                version._name, version.id, 'BUD-DUP-SIGNATURE',
                reason=_('%d budget lines share one financial signature '
                         '(%s) — resolved to "%s" (lowest id). Merge the '
                         'duplicates.') % (len(candidates),
                                           candidates[0].name,
                                           candidates[0].name),
                new_value=','.join(str(i) for i in candidates.ids))
        return candidates[0], None

    # ------------------------------------------------------------------
    # FIND-OR-CREATE from clearance coordinates (no more hand-built lines)
    # ------------------------------------------------------------------
    @api.model
    def find_or_create_for(self, company=None, gl_account=None, aa1=None,
                           aa2=None, period_date=None, planned_amount=None,
                           aa3=None, level_values=None, version=None):
        """Materialize the budget line from the coordinates a clearance
        supplies (GL and/or analytic level values + period) — MATCH FIRST,
        create only when nothing matches.

        Corrective handoff §2.1: clearance NEVER mutates budget versions —
        no auto-create, no draft activation, no supersession. Either the
        caller supplies the (displayed, user-selected) ``version`` or the
        active fiscal-year version must already exist; otherwise BUD-001
        points at the governed version action (ZBUD01).

        §2.4 governance on the CREATE branch: Budget-Approver authority
        (config-first param key ``budget.line.materialize``), the selected
        active version, complete signature (all supplied level values are
        written — levels 1-10, never a 1-3 subset), no duplicate exact
        signature (the MATCH step), audited BUD-LINE-AUTOCREATE.

        The planned AMOUNT never comes from the calling transaction (no
        circular self-funding): it pulls from the governing Odoo budget —
        GL → budgetary position (account.budget.post) → crossovered budget
        line for the analytic + period — or from an EXPLICIT FP&A
        ``planned_amount``. Neither available → BUD-001 pointing at the
        external-attestation path.

        :param level_values: {level_index: analytic account record} — the
            FULL signature (supersedes the legacy aa1..aa3 kwargs, which
            stay accepted).
        :returns: (line, 'matched'|'created', notes[list of str])
        """
        Error = self.env['beast.error.code']
        company = company or self.env.company
        period_date = period_date or fields.Date.context_today(self)
        fiscal_year = str(period_date.year)
        notes = []

        # 1. the version is EXPLICIT or already active — clearance never
        #    creates/activates/supersedes one (§2.1: separate governed
        #    actions)
        Version = self.env['beast.budget.version']
        if version is None:
            version = Version.search([
                ('company_id', '=', company.id),
                ('fiscal_year', '=', fiscal_year),
                ('state', '=', 'active')], limit=1)
        if not version or version.state != 'active':
            Error.raise_error(
                'BUD-001',
                reason=_('No ACTIVE budget version exists for %s / FY %s — '
                         'clearance never creates or activates budget '
                         'versions (a separate governed action does).')
                % (company.name, fiscal_year),
                required_action=_('Activate the fiscal-year budget version '
                                  '(ZBUD01), then clear again.'),
                owner=_('FP&A Reviewer / Budget Approver'))

        # 2. MATCH first — by the EXACT financial signature (GL + effective
        #    budget-keyed dimensions): each distinct signature owns its own
        #    line, so a new signature under the same GL materializes a new
        #    destination line rather than borrowing a neighbour. Only when
        #    NO GL is supplied do we fall back to an explicit analytic match.
        level_values = dict(level_values or {})
        if aa1:
            level_values.setdefault(1, aa1)
        if aa2:
            level_values.setdefault(2, aa2)
        if aa3:
            level_values.setdefault(3, aa3)
        gl_id = gl_account.id if hasattr(gl_account, 'id') else gl_account
        if gl_id:
            line, _why = self.resolve_exact(
                version, gl_account=gl_account, level_values=level_values)
        else:
            def _aa_match(l):
                if l.gl_account_id:
                    return False
                fields_set = [
                    'analytic_account_ids_level_%d' % lvl
                    for lvl in range(1, 11)
                    if 'analytic_account_ids_level_%d' % lvl in l._fields
                    and l['analytic_account_ids_level_%d' % lvl]]
                if not fields_set:
                    return False
                for lvl, value in level_values.items():
                    if value and l['analytic_account_ids_level_%d'
                                   % int(lvl)] != value:
                        return False
                return True
            line = next(
                (l for l in version.line_ids if _aa_match(l)), None)
        if line is not None:
            return line, 'matched', notes

        # §2.4: MATERIALIZING a line on the (active/official) version is a
        # governed capability — matching above stays free. The gate is the
        # config-first authority OR the budget-line create ACL (the two
        # capability layers agree for real users; ACL alone lets the
        # sanctioned system paths through).
        if not self._beast_can_materialize():
            Error.raise_error(
                'BUD-001',
                reason=_('No budget line carries this financial signature, '
                         'and materializing one on version %s is an FP&A '
                         'capability (Budget Approver).') % version.code,
                required_action=_('Route the clearance to FP&A, or have '
                                  'the destination line materialized '
                                  'through the governed action.'),
                owner=_('FP&A Reviewer / Budget Approver'))

        # 3. independent amount source: Odoo budget via budgetary position
        positions = self.env['account.budget.post'].search(
            [('account_ids', 'in', gl_account.ids)]) \
            if gl_account and 'account.budget.post' in self.env \
            else (self.env['account.budget.post']
                  if 'account.budget.post' in self.env else None)
        if gl_account and positions is not None and not positions:
            notes.append(_('UNBUDGETED GL: no budgetary position contains '
                           'account %s — check the account or the budget '
                           'setup.') % gl_account.display_name)
        odoo_line = None
        if 'crossovered.budget.lines' in self.env:
            for _lvl, analytic in sorted(level_values.items(),
                                         key=lambda kv: int(kv[0])):
                if not analytic:
                    continue
                domain = [
                    ('analytic_account_id', '=', analytic.id),
                    ('crossovered_budget_id.state', 'not in',
                     ('draft', 'cancel')),
                    ('date_from', '<=', period_date),
                    ('date_to', '>=', period_date),
                ]
                if positions:
                    domain = ['|', ('general_budget_id', '=', False),
                              ('general_budget_id', 'in', positions.ids)
                              ] + domain
                odoo_line = self.env['crossovered.budget.lines'].sudo(
                    ).search(domain, limit=1)
                if odoo_line:
                    break
        if odoo_line:
            amount = abs(odoo_line.planned_amount or 0.0)
            source = _('Odoo budget "%s" (%s → %s)') % (
                odoo_line.crossovered_budget_id.name,
                odoo_line.date_from, odoo_line.date_to)
        elif planned_amount:
            amount = planned_amount
            source = _('explicit FP&A planned amount')
        else:
            Error.raise_error(
                'BUD-001',
                reason=_('The budget line cannot be materialized: no Odoo '
                         'budget line governs these coordinates (GL %s / '
                         'AA %s) and no explicit FP&A planned amount was '
                         'given — a reservation must never define its own '
                         'budget.')
                % (gl_account and gl_account.display_name or '-',
                   ', '.join(v.display_name
                             for _l, v in sorted(level_values.items(),
                                                 key=lambda kv: int(kv[0]))
                             if v) or '-'),
                required_action=_('Load/confirm the Odoo budget for these '
                                  'coordinates, provide an FP&A planned '
                                  'amount, or clear through the external '
                                  'attestation path (ZFUND01).'),
                owner=_('FP&A Reviewer / Budget Approver'))

        # 4. materialize — the name composes ITSELF from the coordinates
        #    (the automated naming convention on beast.budget.line); EVERY
        #    supplied level value is written (§3: never a 1-3 subset — a
        #    4th+ mandated dimension must not silently drop)
        vals = {
            'version_id': version.id,
            'gl_account_id': gl_account and gl_account.id or False,
            'amount': amount,
        }
        for lvl, value in level_values.items():
            field = 'analytic_account_ids_level_%d' % int(lvl)
            if value and field in self._fields:
                vals[field] = value.id if hasattr(value, 'id') else value
        line = self.create(vals)
        self.env['beast.audit.event'].log(
            line._name, line.id, 'BUD-LINE-AUTOCREATE',
            reason=_('Budget line "%s" materialized from clearance '
                     'coordinates; planned amount %s %.2f sourced from %s.%s')
            % (line.name, version.currency_id.name or '', amount, source,
               notes and ' ' + ' '.join(notes) or ''),
            new_value='%.2f' % amount)
        notes.append(_('Budget line "%s" auto-created (amount from %s).')
                     % (line.name, source))
        return line, 'created', notes

    @api.model
    def _beast_can_materialize(self):
        """§2.4 capability: the config-first Budget-Approver authority
        (param key ``budget.line.materialize``) OR the budget-line create
        ACL — generic unauthorized create stays blocked either way."""
        return (self.env['beast.budget.transfer']._beast_user_in_authority(
                    'beast_proc_core.group_role_budget_approver',
                    param_key='budget.line.materialize')
                or self.check_access_rights('create',
                                            raise_exception=False))

    @api.model
    def materialize_zero_destination(self, version, gl_account,
                                     level_values=None, org_unit_ref=None,
                                     context_ref=None):
        """§2.4: governed ZERO-balance destination materialization — an
        active/official version's TOTAL is untouchable, but a missing
        destination SIGNATURE may be added at zero balance from a linked
        clearance/transfer context; value then moves only through the
        governed transfer. Validates: Budget-Approver authority
        (config-first ``budget.line.materialize``), the SELECTED active
        version, GL + complete schema-mandated dimensions, no duplicate
        exact signature; audited BUD-LINE-AUTOCREATE with the context."""
        Error = self.env['beast.error.code']
        if not self._beast_can_materialize():
            Error.raise_error(
                'BUD-001',
                reason=_('Materializing a budget line is an FP&A '
                         'capability (Budget Approver).'),
                required_action=_('Route to FP&A.'),
                owner=_('FP&A Reviewer / Budget Approver'))
        if not version or version.state != 'active':
            Error.raise_error(
                'BUD-001',
                reason=_('The destination line needs an ACTIVE, explicitly '
                         'selected budget version — clearance never '
                         'creates or activates versions.'),
                required_action=_('Select/activate the version (ZBUD01).'))
        if not gl_account:
            Error.raise_error(
                'BUD-001',
                reason=_('The financial signature is incomplete (no GL) — '
                         'the destination budget line cannot be '
                         'materialized.'),
                required_action=_('Resolve/set the GL first.'))
        level_values = {int(k): v for k, v in (level_values or {}).items()
                        if v}
        if 'beast.fd.rule' in self.env:
            schema = self.env['beast.fd.rule'].resolve_schema(
                company=version.company_id, gl_account=gl_account)
            missing = self.env['beast.fd.rule'].schema_missing(
                schema, level_values)
            if missing:
                Error.raise_error(
                    'BUD-001',
                    reason=_('The destination signature is incomplete '
                             'under GL %s — its configuration mandates: '
                             '%s.') % (gl_account.display_name,
                                       ', '.join(s['label']
                                                 for s in missing)),
                    required_action=_('Supply the mandated dimension '
                                      'values, then materialize.'),
                    owner=_('FP&A Reviewer / Budget Approver'))
        existing, _why = self.resolve_exact(
            version, gl_account=gl_account, org_unit_ref=org_unit_ref,
            level_values=level_values)
        if existing is not None:
            return existing
        vals = {'version_id': version.id,
                'gl_account_id': gl_account.id,
                'org_unit_ref': org_unit_ref or False,
                'amount': 0.0}
        for lvl, value in level_values.items():
            field = 'analytic_account_ids_level_%d' % lvl
            if field in self._fields:
                vals[field] = value.id if hasattr(value, 'id') else value
        line = self.create(vals)
        self.env['beast.audit.event'].log(
            line._name, line.id, 'BUD-LINE-AUTOCREATE',
            reason=_('Zero-balance destination "%s" materialized on '
                     'version %s from the financial signature%s — value '
                     'moves only through a governed transfer.')
            % (line.name, version.code,
               context_ref and _(' (context: %s)') % context_ref or ''),
            new_value='0.00', evidence_ref=(context_ref or '')[:64])
        return line

    def matches(self, gl_account=None, org_unit_ref=None, level_values=None):
        """True iff this line matches the given coordinates.

        Matching is on GL account + org unit + the configured key levels.
        An EMPTY line value is a wildcard (matches anything); a SET line
        value must equal the provided value.

        :param gl_account: ``account.account`` record or id (or None)
        :param org_unit_ref: org unit reference string (or None)
        :param level_values: dict {level_index: analytic account record/id}
                             (int or str keys accepted)
        """
        self.ensure_one()
        level_values = level_values or {}

        def _rid(value):
            return value.id if hasattr(value, 'id') else value

        if self.gl_account_id and self.gl_account_id.id != _rid(gl_account):
            return False
        if self.org_unit_ref and self.org_unit_ref != org_unit_ref:
            return False
        # Budgets are keyed by GL; analytic accounts RECORD ACTUALS and do NOT
        # gate the match by default — they only tiebreak WITHIN the same GL
        # (rank_candidates scoring). Set beast_budget.aa_gating=True to make an
        # analytic account on the budget line exclusionary ("unless otherwise
        # specified").
        if self._aa_gating():
            for level in self._get_key_levels():
                line_value = getattr(
                    self, 'analytic_account_ids_level_%d' % level)
                if not line_value:
                    continue  # wildcard
                given = level_values.get(level, level_values.get(str(level)))
                if line_value.id != _rid(given):
                    return False
        return True


class BeastBudgetReservation(models.Model):
    _name = 'beast.budget.reservation'
    _description = 'BEAST PROC Budget Reservation'
    _order = 'id desc'
    _rec_name = 'reference'

    reference = fields.Char(
        readonly=True, copy=False, default=lambda self: _('New'), index=True)
    model_name = fields.Char(
        string='Source Model', index=True,
        help="Model of the cleared transaction (usually beast.proc.request).")
    res_id = fields.Integer(string='Source Record', index=True)
    amount = fields.Monetary(required=True, currency_field='currency_id')
    currency_id = fields.Many2one(
        'res.currency', required=True,
        default=lambda self: self.env.company.currency_id)
    company_id = fields.Many2one(
        'res.company', default=lambda self: self.env.company)
    budget_version_id = fields.Many2one(
        'beast.budget.version', string='Budget Version', readonly=True,
        help="The budget version in force at clearance. Version preservation: "
             "this stays even if a newer version supersedes it later.")
    budget_line_id = fields.Many2one(
        'beast.budget.line', string='Budget Line', index=True,
        help="Internal mode only (or set by reconciliation of a provisional "
             "reservation).")
    line_res_id = fields.Integer(
        string='Source Line', index=True, copy=False,
        help="Rule 5 (TOTAL_AGREED): budget is checked and reserved "
             "independently PER LINE — the id of the source requirement "
             "line this reservation covers. 0/unset = a whole-record "
             "reservation (external mode / line-less records).")
    line_display = fields.Char(
        readonly=True, copy=False, string='Source Line Name')
    kind = fields.Selection([
        ('official', 'Official (internal budget)'),
        ('provisional', 'Provisional (external budget)'),
    ], required=True, default='provisional', index=True)
    state = fields.Selection(
        RESERVATION_STATES, default='draft', required=True, index=True)
    cleared_by_id = fields.Many2one('res.users', string='Cleared By', readonly=True)
    cleared_at = fields.Datetime(readonly=True)
    before_balance = fields.Monetary(
        readonly=True, currency_field='currency_id',
        help="Line availability captured immediately before clearance (AC: "
             "reservation shows before/after balance).")
    after_balance = fields.Monetary(readonly=True, currency_field='currency_id')
    budget_line_available = fields.Monetary(
        related='budget_line_id.available_amount', readonly=True,
        currency_field='currency_id', string='Line Available Now',
        help="Live availability of the reserved budget line.")
    expiry_date = fields.Date(
        index=True, copy=False,
        help="Reservation validity (Ticket 9.4 blocking control): sourcing "
             "cannot proceed on an expired reservation — re-clear first. "
             "Set from beast_budget.reservation_validity_days at clearance "
             "(0/unset = no expiry).")
    external_reference = fields.Char(
        help="External mode: reference of the outside-BEAST budget confirmation.")
    external_confirmation_ids = fields.One2many(
        'beast.external.budget.confirmation', 'reservation_id',
        string='External Confirmations')
    notes = fields.Text()

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('reference') or vals['reference'] == _('New'):
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'beast.budget.reservation') or _('New')
        return super().create(vals_list)

    # ------------------------------------------------------------------
    # Audit helper — all state changes audited (BUD-*), on the CLEARED
    # TRANSACTION's trail (its timeline shows the budget events) with the
    # reservation reference as evidence.
    # ------------------------------------------------------------------
    def _audit(self, action_code, reason, new_value=None):
        self.ensure_one()
        self.env['beast.audit.event'].log(
            self.model_name or self._name, self.res_id or self.id, action_code,
            reason=reason, new_value=new_value, evidence_ref=self.reference)

    # ------------------------------------------------------------------
    # THE clearance API (Phase 4 wiring entry point)
    # ------------------------------------------------------------------
    @api.model
    def _pre_clear_checks(self, record, company, currency):
        """The blocking validations shared by every clearance entry point:
        duplicate whole-record reservation, SoD, currency."""
        Error = self.env['beast.error.code']
        reference = '%s,%s' % (record._name, record.id)
        # Duplicate/concurrent reservation check (blocking validation) —
        # whole-record reservations only: the per-line path guards each
        # LINE inside _clear_internal_per_line (rule 5).
        duplicate = self.search([
            ('model_name', '=', record._name),
            ('res_id', '=', record.id),
            ('line_res_id', 'in', (0, False)),
            ('state', 'in', ('draft',) + RESERVING_STATES),
        ], limit=1)
        if duplicate:
            Error.raise_error(
                'BUD-001',
                reason=_('Duplicate/concurrent reservation: %s already holds a '
                         'non-released reservation (%s, state %s). A transaction '
                         'may carry only one active budget clearance.')
                       % (reference, duplicate.reference, duplicate.state),
                required_action=_('Release the existing reservation before '
                                  'clearing again, or use it as-is.'),
                reference=duplicate.reference)
        # SoD (SOD-08): the submitter of the record never clears its
        # budget — engine-driven, audit-based (su = sanctioned system path)
        if not self.env.su:
            self.env['beast.sod.rule'].check_action(record, 'BUD-CLEAR')
        # currency guard (Ticket 9.3 blocking validation: same currency)
        record_currency = getattr(record, 'currency_id', False)
        if record_currency and record_currency != currency:
            Error.raise_error(
                'BUD-001',
                reason=_('Currency mismatch: the request is in %s but the '
                         'budget clears in %s — same-currency clearance '
                         'only.') % (record_currency.name, currency.name),
                required_action=_('Align the request currency with the '
                                  'company budget currency.'),
                reference=reference)

    @api.model
    def clear_for(self, record, amount, gl_account=None, org_unit_ref=None,
                  level_values=None, external_reference=None, attestation=None,
                  evidence_attachment_id=None, version=None):
        """Clear budget for ``record`` for the FULL ``amount`` — all-or-nothing,
        no partial clearance ever (flow 9.3 / BUD-001).

        Mode is configuration (``beast_budget.mode``): ``'external'`` (Day-1
        default, D10) or ``'internal'``. BOTH modes return a ``state='cleared'``
        reservation — the SAME outcome shape.

        ``version``: the user-selected budget version (§2.1 version-first —
        the wizard passes it explicitly; without it the active fiscal-year
        version must already exist).
        """
        company = getattr(record, 'company_id', False) or self.env.company
        currency = company.currency_id
        reference = '%s,%s' % (record._name, record.id)
        self._pre_clear_checks(record, company, currency)
        mode = self._resolve_mode(record, company)
        if mode == 'internal':
            reservation = self._clear_internal(
                record, amount, company, currency,
                gl_account=gl_account, org_unit_ref=org_unit_ref,
                level_values=level_values, version=version)
        else:
            reservation = self._clear_external(
                record, amount, company, currency,
                external_reference=external_reference,
                attestation=attestation,
                evidence_attachment_id=evidence_attachment_id)
        # the clearing happened: the FP&A "Clear budget" to-dos are done
        self._close_workspace_activities(record, _('Clear budget'))
        # SOD-08 keys on this event: BUD-CLEAR by the clearing user
        self.env['beast.audit.event'].log(
            record._name, record.id, 'BUD-CLEAR',
            reason=_('Budget cleared (%s mode) for %s by %s.')
            % (mode, reference, self.env.user.name))
        return reservation

    @api.model
    def _create_blocking_budget_task(self, record, description, name=None,
                                     evidence_required=False):
        """A block must leave a TASK behind (F.11 / 9.3 step 6) — created
        on a separate cursor so it survives the blocking raise. Skipped in
        test transactions (they assert the raise, not the side channel)."""
        import threading
        if getattr(threading.current_thread(), 'testing', False):
            return
        try:
            group = self.env.ref(
                'beast_proc_core.group_role_budget_approver',
                raise_if_not_found=False)
            with self.env.registry.cursor() as cr:
                env = self.env(cr=cr)
                env['beast.task'].sudo().create({
                    'name': (name or description)[:120],
                    'model_name': record._name,
                    'res_id': record.id,
                    'role_group_id': group.id if group else False,
                    'evidence_required': evidence_required,
                    'description': description,
                })
                cr.commit()
        except Exception:  # noqa: BLE001 — the block itself still raises
            pass

    def _stamp_expiry(self):
        days = int(self.env['ir.config_parameter'].sudo().get_param(
            'beast_budget.reservation_validity_days', '0') or 0)
        if days > 0:
            self.write({'expiry_date': fields.Date.context_today(self)
                        + timedelta(days=days)})
        return True

    def is_expired(self):
        self.ensure_one()
        return bool(self.expiry_date
                    and self.expiry_date < fields.Date.context_today(self))

    @api.model
    def _close_workspace_activities(self, record, summary_prefix):
        """Worklist truth: when the real action happens, the to-do
        activities that pointed at it close themselves."""
        model_id = self.env['ir.model']._get_id(record._name)
        self.env['mail.activity'].sudo().search([
            ('res_model_id', '=', model_id),
            ('res_id', '=', record.id),
            ('summary', '=like', summary_prefix + '%'),
        ]).unlink()

    @api.model
    def _resolve_mode(self, record, company):
        """Budget operating mode per entity/context/effective date
        (Ticket 9.3 step 1): the most specific active beast.budget.mode.rule
        wins; the global beast_budget.mode param stays the fallback."""
        if 'beast.budget.mode.rule' in self.env:
            Rule = self.env['beast.budget.mode.rule']
            today = fields.Date.context_today(self)
            context_type = getattr(record, 'context_type', False)
            rules = Rule.sudo().search([('active', '=', True)])
            best, best_score = None, -1
            for rule in rules:
                if rule.company_id and rule.company_id != company:
                    continue
                if rule.context_type and context_type                         and rule.context_type != context_type:
                    continue
                if rule.effective_from and rule.effective_from > today:
                    continue
                if rule.effective_to and rule.effective_to < today:
                    continue
                score = int(bool(rule.company_id)) + int(bool(rule.context_type))
                if score > best_score:
                    best, best_score = rule, score
            if best:
                return best.mode
        return self.env['ir.config_parameter'].sudo().get_param(
            MODE_PARAM, 'external')

    @api.model
    def _line_clearance_lines(self, record):
        """Rule 5 (TOTAL_AGREED): a record whose lines carry their own
        financial signatures clears PER LINE — never one signature for
        the whole request. Returns the clearable lines, or None for
        line-less records (the legacy whole-record path)."""
        lines = getattr(record, 'line_ids', None)
        if not lines:
            return None
        if 'gl_account_id' not in lines._fields \
                or 'subtotal' not in lines._fields:
            return None
        return lines.filtered(lambda l: (l.subtotal or 0.0) > 0)

    @api.model
    def _line_effective_gl(self, line):
        """The line's EFFECTIVE GL (corrective handoff §1.2/§1.3): the
        canonical mixin resolution — explicit GL, else catalogue item's,
        else the classification's L1 domain default — when the line model
        provides it; the raw stored field otherwise. Clearance consumers
        must NEVER read ``line.gl_account_id`` directly."""
        if hasattr(line, 'effective_line_gl'):
            return line.effective_line_gl()
        return (getattr(line, 'gl_account_id', False)
                or self.env['account.account'])

    @api.model
    def _clear_internal(self, record, amount, company, currency,
                        gl_account=None, org_unit_ref=None, level_values=None,
                        version=None):
        Error = self.env['beast.error.code']
        reference = '%s,%s' % (record._name, record.id)
        lines = self._line_clearance_lines(record)
        if lines:
            # rule 5 / P0.2.3: each line resolves ITS OWN budget line
            # and gets ITS OWN reservation — the caller's single
            # signature (wizard GL) never funds a multi-signature
            # request through one account
            return self._clear_internal_per_line(
                record, lines, company, currency, version=version)
        fiscal_year = str(fields.Date.context_today(self).year)
        if version is None:
            version = self.env['beast.budget.version'].search([
                ('company_id', '=', company.id),
                ('fiscal_year', '=', fiscal_year),
                ('state', '=', 'active'),
            ], limit=1)
        if not version:
            self._create_blocking_budget_task(
                record,
                _('Budget configuration required: no ACTIVE budget version '
                  'exists for %s / FY %s — activate one (ZBUD01), then '
                  'clear again.') % (company.name, fiscal_year))
            Error.raise_error(
                'BUD-001',
                reason=_('No active budget version exists for %s / FY %s. '
                         'Required %s %.2f, available %s 0.00.')
                       % (company.name, fiscal_year,
                          currency.name, amount, currency.name),
                required_action=_('Activate the fiscal-year budget version or '
                                  'switch to external confirmation mode.'),
                reference=reference)
        # Schema-driven budget IDENTITY: the financial signature (company +
        # exact GL + effective budget-keyed dimensions + period) IS the
        # budget line. No scoring, no candidate choice, no override — the
        # only remedies are dimension correction or a same-GL transfer.
        Line = self.env['beast.budget.line']
        line, why = Line.resolve_exact(
            version, gl_account=gl_account, org_unit_ref=org_unit_ref,
            level_values=level_values)
        if line is None:
            Error.raise_error(
                'BUD-001',
                reason=_('No exact budget line: %s. Required %s %.2f, '
                         'available %s 0.00.')
                       % (why, currency.name, amount, currency.name),
                required_action=_('Either correct the request\'s financial '
                                  'dimensions so they resolve to an existing '
                                  'same-GL budget line, or keep them and '
                                  'fund their budget line through a same-GL '
                                  'budget transfer.'),
                reference=reference)
        if float_compare(line.available_amount, amount,
                         precision_rounding=currency.rounding or 0.01) < 0:
            # Full-amount all-or-nothing — NO partial clearance ever. The
            # matched line stays the FIXED destination: fund it via the
            # governed same-GL transfer, never a different budget.
            Error.raise_error(
                'BUD-001',
                reason=_('Insufficient budget on line "%s" (version %s): '
                         'required %s %.2f vs available %s %.2f. Partial '
                         'clearance is not permitted (all-or-nothing).')
                       % (line.name, version.code,
                          currency.name, amount,
                          currency.name, line.available_amount),
                required_action=_('Fund line "%s" (the fixed destination) '
                                  'through a same-GL budget transfer — '
                                  'shortfall %s %.2f — or revise the request '
                                  'amount.') % (line.name, currency.name,
                                                amount - line.available_amount),
                reference=reference)
        before = line.available_amount
        reservation = self.create({
            'model_name': record._name,
            'res_id': record.id,
            'amount': amount,
            'currency_id': currency.id,
            'company_id': company.id,
            'budget_version_id': version.id,
            'budget_line_id': line.id,
            'kind': 'official',
            'state': 'cleared',
            'cleared_by_id': self.env.uid,
            'cleared_at': fields.Datetime.now(),
            'before_balance': before,
            'after_balance': before - amount,
        })
        reservation._stamp_expiry()
        reservation._audit(
            'BUD-CLEARED',
            _('Internal budget cleared for the full amount %s %.2f on line "%s" '
              '(version %s). Balance %.2f → %.2f.')
            % (currency.name, amount, line.name, version.code,
               before, before - amount),
            new_value='cleared')
        return reservation

    @api.model
    def line_clearance_preview(self, record, version=None):
        """The DRY-RUN of the per-line clearance (S1f — the wizard's
        visual truth): one row per signature line with its EFFECTIVE GL
        (+ source), its exact budget line, cumulative availability and
        the verdict — computed by the SAME resolver the clearance
        executes, against the SAME (explicit, §2.1) budget version."""
        lines = self._line_clearance_lines(record)
        if not lines:
            return []
        company = getattr(record, 'company_id', False) or self.env.company
        if version is None:
            version = self.env['beast.budget.version'].sudo().search([
                ('company_id', '=', company.id),
                ('fiscal_year', '=', str(
                    fields.Date.context_today(self).year)),
                ('state', '=', 'active')], limit=1)
        covered = set(self.sudo().search([
            ('model_name', '=', record._name),
            ('res_id', '=', record.id),
            ('state', 'in', ('draft',) + RESERVING_STATES),
            ('line_res_id', 'in', lines.ids)]).mapped('line_res_id'))
        Line = self.env['beast.budget.line'].sudo()
        rows, planned = [], {}
        for line in lines:
            need = line.subtotal or 0.0
            gl = self._line_effective_gl(line)
            gl_source = (line.effective_gl_source()
                         if hasattr(line, 'effective_gl_source')
                         else (gl and 'explicit' or 'none'))
            row = {'line': line, 'gl': gl, 'gl_source': gl_source,
                   'need': need, 'budget_line': None,
                   'available': 0.0, 'verdict': '', 'state': 'blocked'}
            if line.id in covered:
                row.update(verdict=_('already reserved'),
                           state='cleared')
            elif not gl:
                row.update(verdict=_('no GL — signature incomplete: no '
                                     'explicit GL, no catalogue-item GL, '
                                     'and the classification\'s L1 domain '
                                     'carries no default'))
            elif not version:
                row.update(verdict=_('no active budget version'))
            else:
                level_values = {}
                for level in Line._get_key_levels():
                    field = 'analytic_account_ids_level_%d' % level
                    if field in line._fields and line[field]:
                        level_values[level] = line[field]
                exact, why = Line.resolve_exact(
                    version, gl_account=gl,
                    level_values=level_values or None)
                if exact is None:
                    row.update(verdict=_('no exact budget line — '
                                         'correct dimensions or '
                                         'same-GL transfer'))
                else:
                    available = (exact.available_amount
                                 - planned.get(exact.id, 0.0))
                    row.update(budget_line=exact, available=available)
                    if available >= need:
                        row.update(verdict=_('covers'), state='ready')
                        planned[exact.id] = planned.get(exact.id,
                                                        0.0) + need
                    else:
                        row.update(verdict=_('SHORT %.2f — transfer '
                                             'into this line')
                                   % (need - available))
            rows.append(row)
        return rows

    @api.model
    def clear_lines_for(self, record, lines, version=None):
        """§2.3 per-line action: clear/reserve a SUBSET of the record's
        signature lines (each against its OWN exact budget line). Runs
        the same blocking validations as ``clear_for``; the configured
        all-or-nothing policy applies WITHIN the subset."""
        company = getattr(record, 'company_id', False) or self.env.company
        currency = company.currency_id
        self._pre_clear_checks(record, company, currency)
        return self._clear_internal_per_line(
            record, lines, company, currency, version=version)

    @api.model
    def _clear_internal_per_line(self, record, lines, company, currency,
                                 version=None):
        """Rule 5: EVERY line is checked and reserved independently
        against its OWN exact budget line — all-or-nothing across the
        request (any failing line aborts the whole clearance, naming
        it). Idempotent per line: a line already carrying an active
        reservation is skipped. Lines sharing one budget line consume
        its availability cumulatively."""
        Error = self.env['beast.error.code']
        reference = '%s,%s' % (record._name, record.id)
        fiscal_year = str(fields.Date.context_today(self).year)
        if version is None:
            version = self.env['beast.budget.version'].search([
                ('company_id', '=', company.id),
                ('fiscal_year', '=', fiscal_year),
                ('state', '=', 'active'),
            ], limit=1)
        if not version:
            self._create_blocking_budget_task(
                record,
                _('Budget configuration required: no ACTIVE budget '
                  'version exists for %s / FY %s — activate one '
                  '(ZBUD01), then clear again.')
                % (company.name, fiscal_year))
            Error.raise_error(
                'BUD-001',
                reason=_('No active budget version exists for %s / FY '
                         '%s.') % (company.name, fiscal_year),
                required_action=_('Activate the fiscal-year budget '
                                  'version or switch to external '
                                  'confirmation mode.'),
                reference=reference)
        Line = self.env['beast.budget.line']
        existing = self.search([
            ('model_name', '=', record._name),
            ('res_id', '=', record.id),
            ('state', 'in', ('draft',) + RESERVING_STATES),
            ('line_res_id', 'in', lines.ids)])
        covered_ids = set(existing.mapped('line_res_id'))
        plan = []
        planned = {}
        for line in lines:
            if line.id in covered_ids:
                continue    # idempotent — the line stays reserved
            lref = '%s / %s' % (getattr(record, 'reference', None)
                                or reference, line.display_name)
            gl = self._line_effective_gl(line)
            if not gl:
                Error.raise_error(
                    'BUD-001',
                    reason=_('line "%s" resolves NO GL account — no '
                             'explicit GL, no catalogue-item GL, and the '
                             'classification\'s L1 domain carries no '
                             'default: its financial signature is '
                             'incomplete (rule 5: every line clears '
                             'against its OWN budget).')
                    % line.display_name,
                    required_action=_('Classify the line (or complete '
                                      'the L1 domain\'s Financial '
                                      'Control / a governed line-GL '
                                      'correction), then clear again.'),
                    owner=_('FP&A Reviewer / Budget Approver'),
                    reference=lref)
            level_values = {}
            for level in Line._get_key_levels():
                field = 'analytic_account_ids_level_%d' % level
                if field in line._fields and line[field]:
                    level_values[level] = line[field]
            exact, why = Line.resolve_exact(
                version, gl_account=gl,
                level_values=level_values or None)
            if exact is None:
                Error.raise_error(
                    'BUD-001',
                    reason=_('line "%s": %s.')
                    % (line.display_name, why),
                    required_action=_('Either correct the line\'s '
                                      'financial dimensions so they '
                                      'resolve to an existing same-GL '
                                      'budget line, or keep them and '
                                      'fund their budget line through '
                                      'a same-GL transfer.'),
                    reference=lref)
            need = line.subtotal or 0.0
            available = exact.available_amount - planned.get(exact.id,
                                                             0.0)
            if float_compare(available, need,
                             precision_rounding=currency.rounding
                             or 0.01) < 0:
                Error.raise_error(
                    'BUD-001',
                    reason=_('line "%s": insufficient budget on its '
                             'exact line "%s" — required %s %.2f vs '
                             'available %s %.2f%s. Partial clearance '
                             'is not permitted (all-or-nothing per '
                             'line AND per request).')
                    % (line.display_name, exact.name, currency.name,
                       need, currency.name, available,
                       planned.get(exact.id)
                       and _(' (after %s %.2f planned for sibling '
                             'lines)') % (currency.name,
                                          planned[exact.id]) or ''),
                    required_action=_('Fund line "%s" (the fixed '
                                      'destination) through a same-GL '
                                      'budget transfer, or revise the '
                                      'request.') % exact.name,
                    reference=lref)
            plan.append((line, exact, need))
            planned[exact.id] = planned.get(exact.id, 0.0) + need
        created = self.browse()
        for line, budget_line, need in plan:
            before = budget_line.available_amount
            reservation = self.create({
                'model_name': record._name,
                'res_id': record.id,
                'line_res_id': line.id,
                'line_display': line.display_name,
                'amount': need,
                'currency_id': currency.id,
                'company_id': company.id,
                'budget_version_id': version.id,
                'budget_line_id': budget_line.id,
                'kind': 'official',
                'state': 'cleared',
                'cleared_by_id': self.env.uid,
                'cleared_at': fields.Datetime.now(),
                'before_balance': before,
                'after_balance': before - need,
            })
            reservation._stamp_expiry()
            reservation._audit(
                'BUD-CLEARED',
                _('Line "%s" cleared for its full %s %.2f on ITS budget '
                  'line "%s" (version %s, rule 5 — one line, one '
                  'budget, one reservation). Balance %.2f → %.2f.')
                % (line.display_name, currency.name, need,
                   budget_line.name, version.code, before,
                   before - need),
                new_value='cleared')
            created |= reservation
        return created or existing

    @api.model
    def _clear_external(self, record, amount, company, currency,
                        external_reference=None, attestation=None,
                        evidence_attachment_id=None):
        Error = self.env['beast.error.code']
        reference = '%s,%s' % (record._name, record.id)
        if not external_reference or not attestation:
            Error.raise_error(
                'ATT-001',
                reason=_('External confirmation requires reference and '
                         'attestation: the outside-BEAST budget reference and '
                         'the attestation statement are both mandatory.'),
                required_action=_('Record the external system/e-mail reference '
                                  'and the attestation statement (ZFUND01).'),
                reference=reference)
        # evidence mandate (configuration): document required + the
        # confirmation must be APPROVED by the configured approver before
        # the reservation counts as cleared
        mandate = self.env['ir.config_parameter'].sudo().get_param(
            'beast_budget.external_evidence_required', 'False') == 'True'
        if mandate and not evidence_attachment_id:
            Error.raise_error(
                'ATT-001',
                reason=_('The external-budget evidence document is '
                         'MANDATORY: upload the confirmation evidence '
                         '(e-mail, approval extract, budget sheet).'),
                required_action=_('Attach the evidence document in the '
                                  'clearance wizard (ZFUND01), then clear '
                                  'again.'),
                reference=reference)
        # indicative remaining balance: configured external budget base
        # minus prior ACTIVE provisional confirmations (Ticket 9.3 AC)
        base = float(self.env['ir.config_parameter'].sudo().get_param(
            'beast_budget.external_indicative_budget', '0') or 0)
        prior = sum(self.sudo().search([
            ('company_id', '=', company.id),
            ('kind', '=', 'provisional'),
            ('state', 'in', RESERVING_STATES),
        ]).mapped('amount'))
        before_balance = base - prior
        reservation = self.create({
            'model_name': record._name,
            'res_id': record.id,
            'amount': amount,
            'currency_id': currency.id,
            'company_id': company.id,
            'before_balance': before_balance,
            'after_balance': before_balance - amount,
            'kind': 'provisional',
            'state': 'draft' if mandate else 'cleared',
            'cleared_by_id': False if mandate else self.env.uid,
            'cleared_at': False if mandate else fields.Datetime.now(),
            'external_reference': external_reference,
        })
        confirmation = self.env['beast.external.budget.confirmation'].create({
            'reservation_id': reservation.id,
            'reference': external_reference,
            'attestation': attestation,
            'attachment_id': evidence_attachment_id or False,
            'state': 'pending' if mandate else 'approved',
        })
        reservation._stamp_expiry()
        if mandate:
            confirmation._notify_pending(record)
            reservation._audit(
                'BUD-EXTERNAL-PENDING',
                _('External budget confirmation recorded for %s %.2f '
                  '(reference: %s) WITH evidence — awaiting the configured '
                  'approver before the reservation clears.')
                % (currency.name, amount, external_reference),
                new_value='draft')
        else:
            reservation._audit(
                'BUD-CLEARED-EXTERNAL',
                _('External budget confirmed for the full amount %s %.2f '
                  '(reference: %s). Provisional reservation created; '
                  'reconciled once the internal budget exists.')
                % (currency.name, amount, external_reference),
                new_value='cleared')
        return reservation

    @api.model
    def reconcile_provisional(self, reservation, budget_line):
        """Attach a provisional (external-mode) reservation to a real budget
        line once the internal budget exists (flow 9.3 step 6). Full-amount
        exact cover required — no partial reconciliation."""
        Error = self.env['beast.error.code']
        if reservation.kind != 'provisional':
            Error.raise_error(
                'BUD-001',
                reason=_('Reservation %s is not provisional — only provisional '
                         '(external-mode) reservations can be reconciled.')
                       % reservation.reference,
                reference=reservation.reference)
        currency = budget_line.currency_id or reservation.currency_id
        if float_compare(budget_line.available_amount, reservation.amount,
                         precision_rounding=currency.rounding or 0.01) < 0:
            # flow 9.3 step 6: the shortfall becomes a BLOCKING
            # reconciliation task (evidence-required) — never a dead end
            self._create_blocking_budget_task(
                reservation,
                _('Budget line "%s" covers %s %.2f of the %s %.2f '
                  'provisional reservation — transfer budget or pick '
                  'another line, then reconcile again.')
                % (budget_line.name, currency.name,
                   budget_line.available_amount, currency.name,
                   reservation.amount),
                name=_('Reconcile provisional %s — short by %.2f')
                % (reservation.reference,
                   reservation.amount - budget_line.available_amount),
                evidence_required=True)
            reservation._audit(
                'BUD-RECONCILE-BLOCKED',
                _('Reconciliation blocked: line "%s" available %.2f < '
                  'required %.2f — blocking task created.')
                % (budget_line.name, budget_line.available_amount,
                   reservation.amount))
            Error.raise_error(
                'BUD-001',
                reason=_('Budget line "%s" cannot cover reservation %s in full: '
                         'required %s %.2f vs available %s %.2f. No partial '
                         'reconciliation.')
                       % (budget_line.name, reservation.reference,
                          currency.name, reservation.amount,
                          currency.name, budget_line.available_amount),
                required_action=_('Select a line with sufficient availability '
                                  'or create a blocking reconciliation task.'),
                reference=reservation.reference)
        before = budget_line.available_amount
        reservation.write({
            'kind': 'official',
            'budget_line_id': budget_line.id,
            'budget_version_id': budget_line.version_id.id,
            'before_balance': before,
            'after_balance': before - reservation.amount,
        })
        reservation._audit(
            'BUD-RECONCILE',
            _('Provisional reservation reconciled to budget line "%s" '
              '(version %s). Balance %.2f → %.2f.')
            % (budget_line.name, budget_line.version_id.code,
               before, before - reservation.amount),
            new_value='official')
        return reservation

    # ------------------------------------------------------------------
    # Lifecycle actions
    # ------------------------------------------------------------------
    def action_release(self):
        """Release the reservation (e.g. PR returned/rejected/closed) —
        frees the budget line availability."""
        Error = self.env['beast.error.code']
        for rec in self:
            if rec.state not in RESERVING_STATES:
                Error.raise_error(
                    'BUD-001',
                    reason=_('Only a cleared or consumed reservation can be '
                             'released (%s is %s).') % (rec.reference, rec.state),
                    reference=rec.reference)
            rec.write({'state': 'released'})
            rec._audit(
                'BUD-RELEASE',
                _('Reservation %s released — %s %.2f returned to availability.')
                % (rec.reference, rec.currency_id.name, rec.amount),
                new_value='released')
        return True

    def action_consume(self):
        """Mark consumption once the PO is issued later in the flow."""
        Error = self.env['beast.error.code']
        for rec in self:
            if rec.state != 'cleared':
                Error.raise_error(
                    'BUD-001',
                    reason=_('Only a cleared reservation can be consumed '
                             '(%s is %s).') % (rec.reference, rec.state),
                    reference=rec.reference)
            rec.write({'state': 'consumed'})
            rec._audit(
                'BUD-CONSUME',
                _('Reservation %s consumed (PO issued).') % rec.reference,
                new_value='consumed')
        return True


class BeastBudgetModeRule(models.Model):
    """Per-entity/context, effective-dated budget operating mode
    (Ticket 9.3 step 1). Most specific active rule wins; the global
    beast_budget.mode param remains the fallback."""
    _name = 'beast.budget.mode.rule'
    _description = 'BEAST PROC Budget Mode Rule'
    _order = 'company_id, context_type, id'

    company_id = fields.Many2one('res.company',
                                 help="Empty = all companies.")
    context_type = fields.Selection([
        ('corporate', 'Corporate'), ('event', 'Events')],
        help="Empty = both contexts.")
    mode = fields.Selection([
        ('internal', 'Internal (budget lines in BEAST)'),
        ('external', 'External (attestation, D10 Day-1)')],
        required=True, default='external')
    effective_from = fields.Date()
    effective_to = fields.Date()
    active = fields.Boolean(default=True)


class BeastExternalBudgetConfirmation(models.Model):
    """External-mode attestation record (flow 9.3 step 3, D10: budget confirmed
    OUTSIDE BEAST at go-live). Its creation completes an external clearance."""
    _name = 'beast.external.budget.confirmation'
    _description = 'BEAST PROC External Budget Confirmation'
    _order = 'id desc'
    _rec_name = 'reference'

    reservation_id = fields.Many2one(
        'beast.budget.reservation', required=True, ondelete='cascade', index=True)
    confirmed_by_id = fields.Many2one(
        'res.users', string='Confirmed By', required=True, readonly=True,
        default=lambda self: self.env.user)
    confirmed_at = fields.Datetime(
        required=True, readonly=True, default=fields.Datetime.now)
    reference = fields.Char(
        required=True,
        help="The external system / e-mail reference of the budget confirmation.")
    attestation = fields.Text(
        required=True, help="The attestation statement.")
    attachment_id = fields.Many2one(
        'ir.attachment', string='Evidence',
        help="Evidence document of the external confirmation. MANDATORY "
             "when beast_budget.external_evidence_required is on.")
    state = fields.Selection([
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ], default='approved', required=True, index=True, tracking=False,
        help="With the evidence mandate ON, external confirmations open "
             "PENDING and the reservation stays draft until the configured "
             "approver approves; mandate OFF keeps the historical direct "
             "clearance (created approved).")

    APPROVER_GROUP_PARAM = 'beast_budget.external_approver_group'

    def _approver_group(self):
        xmlid = self.env['ir.config_parameter'].sudo().get_param(
            self.APPROVER_GROUP_PARAM,
            'beast_proc_core.group_role_budget_approver')
        return self.env.ref(xmlid, raise_if_not_found=False)

    def _assert_external_approver(self):
        group = self._approver_group()
        if group and not (self.env.user in group.users
                          or self.env.user.has_group(
                              'beast_proc_core.group_beast_admin')):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Approving external budget confirmations requires '
                         'the "%s" role (configurable: %s).')
                % (group.full_name, self.APPROVER_GROUP_PARAM),
                required_action=_('Route the confirmation to the configured '
                                  'approver.'))

    def _notify_pending(self, record):
        """A confirmation opened PENDING: the configured approver group must
        know it waits on them (chatter ping + to-do activity per member)."""
        self.ensure_one()
        group = self._approver_group()
        users = group and group.users.filtered('active') \
            or self.env['res.users']
        body = _('External budget confirmation %s is PENDING APPROVAL for '
                 '%s %.2f — the reservation stays draft (Budget Check '
                 'blocked) until %s approves it.') % (
            self.reference, self.reservation_id.currency_id.name,
            self.reservation_id.amount,
            group and group.name or _('the configured approver'))
        # chatter ping + inbox rows through the live NTF catalogue
        self.env['beast.notification.rule'].sudo().fire(
            'BUD-EXTERNAL-PENDING', record, body=body)
        todo = self.env.ref('mail.mail_activity_data_todo',
                            raise_if_not_found=False)
        if todo:
            model_id = self.env['ir.model']._get_id(record._name)
            Activity = self.env['mail.activity'].sudo()
            for user in users:
                try:
                    with self.env.cr.savepoint():
                        Activity.create({
                            'res_model_id': model_id,
                            'res_id': record.id,
                            'activity_type_id': todo.id,
                            'user_id': user.id,
                            'summary': _('Approve external budget '
                                         'confirmation %s') % self.reference,
                            'note': body,
                        })
                except Exception:  # noqa: BLE001 — a to-do must never
                    # block the transaction
                    continue

    def _close_pending_activities(self):
        self.ensure_one()
        reservation = self.reservation_id
        record = self.env[reservation.model_name].browse(reservation.res_id)
        if record.exists():
            self.env['beast.budget.reservation']._close_workspace_activities(
                record, _('Approve external budget confirmation'))

    def action_approve(self):
        for rec in self:
            rec._assert_external_approver()
            if rec.state != 'pending':
                continue
            rec.write({'state': 'approved'})
            rec._close_pending_activities()
            reservation = rec.reservation_id
            if reservation.state == 'draft':
                reservation.write({'state': 'cleared',
                                   'cleared_by_id': self.env.uid,
                                   'cleared_at': fields.Datetime.now()})
                reservation._audit(
                    'BUD-CLEARED-EXTERNAL',
                    _('External confirmation %s APPROVED by %s — provisional '
                      'reservation cleared for %s %.2f (evidence: %s).')
                    % (rec.reference, self.env.user.name,
                       reservation.currency_id.name, reservation.amount,
                       rec.attachment_id.sudo().name or '-'),
                    new_value='cleared')
        return True

    def action_reject(self):
        for rec in self:
            rec._assert_external_approver()
            if rec.state != 'pending':
                continue
            rec.write({'state': 'rejected'})
            rec._close_pending_activities()
            reservation = rec.reservation_id
            if reservation.state == 'draft':
                reservation.write({'state': 'released'})
                reservation._audit(
                    'BUD-EXTERNAL-REJECTED',
                    _('External confirmation %s REJECTED by %s — the '
                      'provisional reservation is void.')
                    % (rec.reference, self.env.user.name),
                    new_value='released')
        return True
