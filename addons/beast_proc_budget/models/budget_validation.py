# -*- coding: utf-8 -*-
"""Budget Validation Engine — a reusable platform service (flow 9.3++).

Replaces the point check "a cleared reservation exists" with a full
financial-context validation, reused UNCHANGED at every checkpoint:

* ``pr``    — completing the PR's ``budget_check`` stage,
* ``award`` — the buyer's award recommendation (flow 9.11),
* ``po``    — immediately before PO confirmation (flow 9.13).

The engine returns a STRUCTURED result — never a bare pass/fail::

    {'status': 'pass'|'warning'|'rebudget'|'fail',
     'checkpoint': ..., 'amount': ..., 'currency': ...,
     'reason_codes': ['BVE-RES', ...],
     'context': {...resolved financial context...},
     'checks': [{'code', 'name', 'status', 'message'}, ...]}

Every check, severity and tolerance is CONFIGURATION
(``beast.budget.policy`` rows — ZBUD02): a check's failure outcome is what
the policy says (info / warning / rebudget / fail), per checkpoint. The
seeded defaults reproduce the historical behavior exactly (the reservation
check blocks; the wider context checks surface as warnings until the
organisation hardens them), so activating stricter policies is a
configuration decision, never a deployment.

Reservation lifecycle owned by the engine:
* ``ensure_reservation``  — after Budget Approval (auto-reserve is itself a
  policy row, OFF by default: external mode keeps FP&A's attestation),
* ``adjust_after_award``  — re-size the live reservation to the awarded
  amount (audited, availability re-checked),
* ``commit_for_po``       — commit (consume) on PO confirmation,
* ``release_for``         — release on cancellation / rejection (closure
  already releases through the Phase-10 chain).
"""
from odoo import api, fields, models, _
from odoo.tools import float_compare

#: aggregation order — worst wins
STATUS_ORDER = {'pass': 0, 'info': 1, 'warning': 2, 'rebudget': 3, 'fail': 4}

CHECKS = [
    ('context_complete', 'Financial context complete'),
    ('mapping_legal', 'Dimension mappings legal'),
    ('odoo_budget_line', 'Odoo budget & budget line located'),
    ('availability', 'Available budget covers the amount'),
    ('period_fiscal', 'Budget period & fiscal year'),
    ('funding_source', 'Funding source identified'),
    ('capex_opex', 'CAPEX/OPEX classification'),
    ('duplicate_reservation', 'No duplicate/conflicting reservations'),
    ('reservation_status', 'Reservation cleared for the full amount'),
]

SEVERITIES = [
    ('info', 'Info (never blocks)'),
    ('warning', 'Warning (visible, does not block)'),
    ('rebudget', 'Rebudget Required (blocks, asks for budget action)'),
    ('fail', 'Fail (blocks)'),
]


class BeastBudgetPolicy(models.Model):
    _name = 'beast.budget.policy'
    _description = 'BEAST PROC Budget Validation Policy'
    _order = 'sequence, id'

    sequence = fields.Integer(default=10)
    check_code = fields.Selection(CHECKS, required=True)
    name = fields.Char(required=True)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one('res.company',
                                 help="Empty = every company.")
    applies_pr = fields.Boolean(string='At PR Budget Check', default=True)
    applies_award = fields.Boolean(string='At Award', default=True)
    applies_po = fields.Boolean(string='Before PO Confirmation', default=True)
    severity = fields.Selection(
        SEVERITIES, required=True, default='warning',
        help="Outcome when this check FAILS. Tolerance (below) can soften "
             "an availability overshoot to a warning first.")
    tolerance_pct = fields.Float(
        string='Tolerance %',
        help="Availability check only: an overshoot within this percentage "
             "of the located budget is reported as a WARNING instead of "
             "this row's severity.")
    auto_reserve_internal = fields.Boolean(
        help="reservation_status row only: in INTERNAL budget mode, create "
             "the official reservation automatically when the Budget "
             "Approval completes (external mode always keeps the human "
             "attestation, ZFUND01).")
    notes = fields.Text()

    _sql_constraints = [
        ('check_company_uniq', 'unique(check_code, company_id)',
         'One policy row per check per company scope.'),
    ]

    @api.model
    def rule_for(self, check_code, company=None):
        company = company or self.env.company
        rows = self.search([('check_code', '=', check_code),
                            ('active', '=', True)])
        return (rows.filtered(lambda r: r.company_id == company)
                or rows.filtered(lambda r: not r.company_id))[:1]


class BeastBudgetValidation(models.AbstractModel):
    _name = 'beast.budget.validation'
    _description = 'BEAST PROC Budget Validation Engine'

    # ------------------------------------------------------------------
    # Financial context resolution
    # ------------------------------------------------------------------
    @api.model
    def resolve_context(self, record):
        """The complete financial context of a transaction, in one dict."""
        company = getattr(record, 'company_id', False) or self.env.company
        currency = (getattr(record, 'currency_id', False)
                    or company.currency_id)
        amount = getattr(record, 'amount_total', 0.0) or 0.0
        lines = getattr(record, 'line_ids', self.env['ir.model'])  # duck
        Dimension = self.env['beast.fd.dimension']
        context_type = getattr(record, 'context_type', None)
        dims = []
        for dim in Dimension.get_enabled(company, context_type or None):
            value = (dim.field_name in record._fields
                     and record[dim.field_name]) or False
            line_values = []
            for line in lines:
                if dim.field_name in line._fields and line[dim.field_name]:
                    line_values.append(line[dim.field_name])
            dims.append({
                'level': dim.level_index,
                'label': dim.name,
                'field': dim.field_name,
                'value': value and value.sudo().display_name or False,
                'value_id': value and value.id or False,
                'line_value_ids': [v.id for v in line_values],
                'dimension': dim,
                'record_value': value,
            })
        gl_accounts = self.env['account.account']
        Reservation = self.env['beast.budget.reservation']
        for line in lines:
            if 'gl_account_id' not in line._fields:
                continue
            # the EFFECTIVE GL (handoff §1.2): a line whose GL is implied
            # by its catalogue item or L1 domain still contributes its
            # financial identity to the validation context
            gl = Reservation._line_effective_gl(line)
            if gl:
                gl_accounts |= gl
        cost_string = getattr(record, 'cost_string', False)
        if not cost_string:
            _full, cost_string, _ok = Dimension.compose_cost_string(
                record, company, context_type or None)
        capex = gl_accounts.filtered(
            lambda a: a.user_type_id.internal_group == 'asset')
        opex = gl_accounts - capex
        funding = self._funding_source_value(record, company)
        fiscal_year = str((getattr(record, 'need_date', False)
                           or fields.Date.context_today(self)).year)
        return {
            'company': company,
            'currency': currency,
            'amount': amount,
            'context_type': context_type,
            'org_unit_ref': getattr(record, 'org_unit_ref', False),
            'event_ref': getattr(record, 'event_ref', False),
            'dimensions': dims,
            'gl_accounts': gl_accounts,
            'budgetary_positions': self._budgetary_positions(gl_accounts),
            'cost_string': cost_string,
            'capex_accounts': capex,
            'opex_accounts': opex,
            'funding_source': funding,
            'fiscal_year': fiscal_year,
            'need_date': getattr(record, 'need_date', False),
        }

    @api.model
    def _funding_source_value(self, record, company):
        level = self.env['ir.config_parameter'].sudo().get_param(
            'beast_budget.funding_source_level', '6')
        dim = self.env['beast.fd.dimension'].search(
            [('level_index', '=', int(level)), ('enabled', '=', True)],
            limit=1)
        if not dim or dim.field_name not in record._fields:
            return None  # not configured — the check will skip
        value = record[dim.field_name]
        return {'label': dim.name,
                'value': value and value.sudo().display_name or False}

    @api.model
    def _budgetary_positions(self, gl_accounts):
        if 'account.budget.post' not in self.env or not gl_accounts:
            return self.env['account.budget.post'] \
                if 'account.budget.post' in self.env else []
        return self.env['account.budget.post'].search(
            [('account_ids', 'in', gl_accounts.ids)])

    # ------------------------------------------------------------------
    # Odoo budget location + availability math
    # ------------------------------------------------------------------
    @api.model
    def _locate_odoo_budget_line(self, ctx):
        """The crossovered.budget line keyed by the configured analytic
        level, covering the need date."""
        if 'crossovered.budget.lines' not in self.env:
            return None, None
        level = int(self.env['ir.config_parameter'].sudo().get_param(
            'beast_budget.odoo_budget_level', '1'))
        dim = next((d for d in ctx['dimensions'] if d['level'] == level),
                   None)
        account_id = dim and (dim['value_id'] or
                              (dim['line_value_ids'] or [None])[0])
        if not account_id:
            return None, None
        date = ctx['need_date'] or fields.Date.context_today(self)
        domain = [
            ('analytic_account_id', '=', account_id),
            ('crossovered_budget_id.state', 'not in', ('draft', 'cancel')),
            ('date_from', '<=', date), ('date_to', '>=', date),
        ]
        if ctx['budgetary_positions']:
            domain = ['|', ('general_budget_id', '=', False),
                      ('general_budget_id', 'in',
                       [p.id for p in ctx['budgetary_positions']])] + domain
        line = self.env['crossovered.budget.lines'].sudo().search(
            domain, limit=1)
        return (line or None), account_id

    @api.model
    def compute_available(self, record, ctx, budget_line):
        """Available = Planned − Actuals − Commitments − Other reservations.

        Odoo expense budgets carry NEGATIVE planned/practical amounts by
        convention — the engine reasons in absolute spend capacity."""
        planned = abs(budget_line.planned_amount or 0.0)
        actuals = abs(budget_line.practical_amount or 0.0)
        account_id = budget_line.analytic_account_id.id
        level = int(self.env['ir.config_parameter'].sudo().get_param(
            'beast_budget.odoo_budget_level', '1'))
        field = 'analytic_account_ids_level_%d' % level
        commitments = 0.0
        POL = self.env['purchase.order.line']
        if field in POL._fields:
            for pol in POL.sudo().search([
                    (field, '=', account_id),
                    ('order_id.state', 'in', ('purchase', 'done'))]):
                qty = pol.product_qty or 0.0
                open_ratio = (1.0 - (pol.qty_invoiced or 0.0) / qty) \
                    if qty else 0.0
                commitments += max(open_ratio, 0.0) * (pol.price_subtotal or 0.0)
        reservations = sum(r.amount for r in self.env[
            'beast.budget.reservation'].sudo().search([
                ('state', 'in', ('cleared', 'consumed'))])
            if not (r.model_name == record._name and r.res_id == record.id)
            and self._reservation_touches_account(r, account_id, field))
        return {
            'planned': planned,
            'actuals': actuals,
            'commitments': commitments,
            'reservations': reservations,
            'available': planned - actuals - commitments - reservations,
        }

    @api.model
    def _reservation_touches_account(self, reservation, account_id, field):
        if reservation.budget_line_id:
            line = reservation.budget_line_id
            for lvl_field in (field, 'analytic_account_ids_level_1'):
                if lvl_field in line._fields and line[lvl_field]:
                    return line[lvl_field].id == account_id
        source = (reservation.model_name
                  and reservation.model_name in self.env
                  and self.env[reservation.model_name].sudo().browse(
                      reservation.res_id).exists())
        return bool(source and field in source._fields
                    and source[field].id == account_id)

    # ------------------------------------------------------------------
    # THE validation service
    # ------------------------------------------------------------------
    @api.model
    def validate(self, record, checkpoint='pr', amount=None, persist=True):
        """Run every applicable policy check; return the structured result."""
        Policy = self.env['beast.budget.policy']
        ctx = self.resolve_context(record)
        amount = amount if amount is not None else ctx['amount']
        applies_field = 'applies_%s' % checkpoint
        checks = []

        def run(code, fn):
            rule = Policy.rule_for(code, ctx['company'])
            if not rule or not rule[applies_field]:
                return
            ok, message, soften = fn(rule)
            if ok is None:
                status = 'skipped'
            elif ok:
                status = 'pass'
            elif soften:
                status = 'warning'
            else:
                status = rule.severity
            checks.append({'code': code,
                           'name': dict(CHECKS)[code],
                           'status': status,
                           'message': message})

        run('context_complete', lambda r: self._check_context(ctx))
        run('mapping_legal', lambda r: self._check_mapping(ctx))
        located, account_id = self._locate_odoo_budget_line(ctx)
        run('odoo_budget_line',
            lambda r: self._check_located(ctx, located, account_id))
        run('availability',
            lambda r: self._check_availability(record, ctx, located,
                                               amount, r))
        run('period_fiscal', lambda r: self._check_period(ctx, located))
        run('funding_source', lambda r: self._check_funding(ctx))
        run('capex_opex', lambda r: self._check_capex(ctx))
        run('duplicate_reservation',
            lambda r: self._check_duplicates(record))
        run('reservation_status',
            lambda r: self._check_reservation(record, amount, ctx))

        real = [c for c in checks if c['status'] != 'skipped']
        status = 'pass'
        for c in real:
            if STATUS_ORDER.get(c['status'], 0) > STATUS_ORDER[status]:
                status = c['status'] if c['status'] != 'info' else status
        result = {
            'status': status,
            'checkpoint': checkpoint,
            'amount': amount,
            'currency': ctx['currency'].name,
            'reason_codes': ['BVE-%s' % c['code'].upper()
                             for c in real if c['status'] not in
                             ('pass', 'skipped')],
            'context': {
                'company': ctx['company'].name,
                'org_unit': ctx['org_unit_ref'],
                'event': ctx['event_ref'],
                'cost_string': ctx['cost_string'],
                'fiscal_year': ctx['fiscal_year'],
                'funding_source': ctx['funding_source'],
                'capex': [a.code for a in ctx['capex_accounts']],
                'opex': [a.code for a in ctx['opex_accounts']],
                'dimensions': [{k: d[k] for k in
                                ('level', 'label', 'value')}
                               for d in ctx['dimensions']],
            },
            'checks': [{k: c[k] for k in ('code', 'name', 'status',
                                          'message')} for c in checks],
        }
        if persist:
            self._persist(record, result)
        return result

    # ------------------------------------------------------------------
    # Individual checks: each returns (ok|None, message, soften_to_warning)
    # ------------------------------------------------------------------
    def _check_context(self, ctx):
        missing = []
        if not ctx['org_unit_ref'] and not ctx['event_ref']:
            missing.append(_('organizational assignment'))
        for d in ctx['dimensions']:
            if not d['value_id'] and not d['line_value_ids']:
                missing.append(_('dimension "%s"') % d['label'])
        if not ctx['gl_accounts']:
            missing.append(_('GL account (no line carries one)'))
        if missing:
            return (False,
                    _('Incomplete financial context: %s missing.')
                    % ', '.join(missing), False)
        return True, _('Company, organization, dimensions and GL account '
                       'are all resolved.'), False

    def _check_mapping(self, ctx):
        illegal = []
        for d in ctx['dimensions']:
            dim = d['dimension']
            domain = dim.value_domain()
            if not domain or not d['record_value']:
                continue
            if not d['record_value'].sudo().filtered_domain(domain):
                illegal.append(_('"%s" value %s is outside the dimension\'s '
                                 'configured value groups')
                               % (d['label'], d['value']))
        if illegal:
            return False, '; '.join(illegal), False
        return True, _('Every filled dimension value belongs to its '
                       'configured value set.'), False

    def _check_located(self, ctx, located, account_id):
        if 'crossovered.budget.lines' not in self.env:
            return None, _('Odoo budgets are not installed.'), False
        if not account_id:
            return (False, _('No analytic value on the configured budget '
                             'key level — no budget line can be located.'),
                    False)
        if not located:
            return (False,
                    _('No confirmed Odoo budget line covers analytic '
                      'account #%s on the need date.') % account_id, False)
        return True, _('Budget "%s" line located (%s → %s).') % (
            located.crossovered_budget_id.name,
            located.date_from, located.date_to), False

    def _check_availability(self, record, ctx, located, amount, rule):
        if not located:
            return None, _('Skipped — no Odoo budget line located.'), False
        parts = self.compute_available(record, ctx, located)
        cur = ctx['currency']
        detail = _('planned %(p).2f − actuals %(a).2f − commitments '
                   '%(c).2f − other reservations %(r).2f = available '
                   '%(av).2f %(cur)s vs required %(req).2f') % {
            'p': parts['planned'], 'a': parts['actuals'],
            'c': parts['commitments'], 'r': parts['reservations'],
            'av': parts['available'], 'cur': cur.name, 'req': amount}
        rounding = cur.rounding or 0.01
        if float_compare(parts['available'], amount,
                         precision_rounding=rounding) >= 0:
            return True, detail, False
        overshoot = amount - parts['available']
        tolerance = (rule.tolerance_pct or 0.0) / 100.0 * (
            parts['planned'] or 0.0)
        soften = tolerance and float_compare(
            overshoot, tolerance, precision_rounding=rounding) <= 0
        return (False, _('INSUFFICIENT: %s (overshoot %.2f%s).') % (
            detail, overshoot,
            soften and _(' — within the %.1f%% tolerance')
            % rule.tolerance_pct or ''), bool(soften))

    def _check_period(self, ctx, located):
        problems = []
        version = self.env['beast.budget.version'].search([
            ('company_id', '=', ctx['company'].id),
            ('state', '=', 'active')], limit=1)
        if version and version.fiscal_year != ctx['fiscal_year']:
            problems.append(_('active BEAST budget version is FY %s but the '
                              'request needs FY %s')
                            % (version.fiscal_year, ctx['fiscal_year']))
        if located and ctx['need_date'] and not (
                located.date_from <= ctx['need_date'] <= located.date_to):
            problems.append(_('need date %s falls outside the located '
                              'budget period') % ctx['need_date'])
        if problems:
            return False, '; '.join(problems), False
        return True, _('Budget period and fiscal year are consistent.'), False

    def _check_funding(self, ctx):
        funding = ctx['funding_source']
        if funding is None:
            return None, _('No funding-source dimension is configured.'), False
        if not funding['value']:
            return (False, _('The funding source ("%s") is not filled.')
                    % funding['label'], False)
        return True, _('Funding source: %s.') % funding['value'], False

    def _check_capex(self, ctx):
        if not ctx['gl_accounts']:
            return None, _('No GL accounts on the lines.'), False
        capex, opex = ctx['capex_accounts'], ctx['opex_accounts']
        if capex and opex:
            return (False,
                    _('Mixed CAPEX (%s) and OPEX (%s) on one request — '
                      'split the request or confirm deliberately.')
                    % (', '.join(capex.mapped('code')),
                       ', '.join(opex.mapped('code'))), False)
        kind = capex and 'CAPEX' or 'OPEX'
        return True, _('Classified %s (%s).') % (
            kind, ', '.join(ctx['gl_accounts'].mapped('code'))), False

    def _check_duplicates(self, record):
        """Rule 5: line-scoped reservations are legitimate SIBLINGS —
        one per line. A duplicate is >1 active reservation on the SAME
        line, >1 whole-record reservation, or a whole-record one mixed
        with line-scoped ones (double counting)."""
        active = self.env['beast.budget.reservation'].sudo().search([
            ('model_name', '=', record._name),
            ('res_id', '=', record.id),
            ('state', 'in', ('draft', 'cleared', 'consumed'))])
        whole = active.filtered(lambda r: not r.line_res_id)
        per_line = {}
        for r in active - whole:
            per_line.setdefault(r.line_res_id, []).append(r.reference)
        problems = []
        if len(whole) > 1:
            problems.append(_('%d whole-record reservations (%s)')
                            % (len(whole),
                               ', '.join(whole.mapped('reference'))))
        if whole and len(active) > len(whole):
            problems.append(_('whole-record reservation %s coexists '
                              'with per-line ones (double counting)')
                            % whole[0].reference)
        for line_id, refs in per_line.items():
            if len(refs) > 1:
                problems.append(_('line #%d carries %d reservations '
                                  '(%s)') % (line_id, len(refs),
                                             ', '.join(refs)))
        if problems:
            return (False, _('Duplicate/conflicting reservations: %s.')
                    % '; '.join(problems), False)
        return True, _('No duplicate or conflicting reservations.'), False

    def _check_reservation(self, record, amount, ctx):
        reservations = self.env['beast.budget.reservation'].sudo().search([
            ('model_name', '=', record._name),
            ('res_id', '=', record.id),
            ('state', 'in', ('cleared', 'consumed'))])
        if not reservations:
            return (False,
                    _('No cleared budget reservation exists (full amount '
                      'required: %s %.2f — all-or-nothing, no partial '
                      'clearance).') % (ctx['currency'].name, amount), False)
        expired = reservations.filtered(lambda r: r.is_expired())
        if expired:
            return (False,
                    _('Reservation %s EXPIRED on %s — re-clear the budget '
                      'before proceeding (validity window is '
                      'configuration: beast_budget.'
                      'reservation_validity_days).')
                    % (expired[0].reference, expired[0].expiry_date),
                    False)
        # rule 5: per-line reservations must cover EVERY signature line
        line_scoped = reservations.filtered('line_res_id')
        lines = getattr(record, 'line_ids', None)
        if line_scoped and lines is not None and lines \
                and 'subtotal' in lines._fields:
            covered = set(line_scoped.mapped('line_res_id'))
            uncovered = lines.filtered(
                lambda l: (l.subtotal or 0.0) > 0
                and l.id not in covered)
            if uncovered:
                return (False,
                        _('%d line(s) carry NO cleared reservation '
                          '(rule 5 — every line reserves against its '
                          'own budget): %s')
                        % (len(uncovered), ', '.join(
                            uncovered.mapped('display_name'))), False)
        rounding = ctx['currency'].rounding or 0.01
        total = sum(reservations.mapped('amount'))
        if amount and float_compare(total, amount,
                                    precision_rounding=rounding) < 0:
            return (False,
                    _('Reservation(s) %s cover %s %.2f but %s %.2f is '
                      'now required — adjust the reservation(s).')
                    % (', '.join(reservations.mapped('reference')),
                       ctx['currency'].name, total,
                       ctx['currency'].name, amount),
                    False)
        return True, _('Reservation(s) %s (%s) cover the amount.') % (
            ', '.join(reservations.mapped('reference')),
            ', '.join(set(reservations.mapped('state')))), False

    # ------------------------------------------------------------------
    # Blocking helper (checkpoint gates call this)
    # ------------------------------------------------------------------
    @api.model
    def assert_valid(self, record, checkpoint='pr', amount=None):
        result = self.validate(record, checkpoint=checkpoint, amount=amount)
        if result['status'] in ('rebudget', 'fail'):
            blockers = [c for c in result['checks']
                        if c['status'] in ('rebudget', 'fail')]
            self.env['beast.error.code'].raise_error(
                'BUD-001',
                reason=_('Budget validation %s at the %s checkpoint '
                         '[%s]: %s')
                % (result['status'].upper(), checkpoint,
                   ', '.join(result['reason_codes']),
                   ' | '.join('%s — %s' % (b['name'], b['message'])
                              for b in blockers)),
                required_action=_(
                    'Rebudget or correct the flagged items (the Budget '
                    'Validation panel on the request lists every check), '
                    'then retry.') if result['status'] == 'rebudget'
                else _('Resolve the failed checks — the Budget Validation '
                       'panel on the request explains each one.'),
                reference=getattr(record, 'reference', record.display_name))
        return result

    # ------------------------------------------------------------------
    # Reservation lifecycle (engine-managed)
    # ------------------------------------------------------------------
    @api.model
    def ensure_reservation(self, record, amount=None):
        """After Budget Approval: auto-create the official reservation in
        INTERNAL mode when the policy allows it. External mode always keeps
        the human attestation path (ZFUND01)."""
        rule = self.env['beast.budget.policy'].rule_for('reservation_status')
        if not (rule and rule.auto_reserve_internal):
            return False
        mode = self.env['ir.config_parameter'].sudo().get_param(
            'beast_budget.mode', 'external')
        if mode != 'internal':
            return False
        Reservation = self.env['beast.budget.reservation']
        existing = Reservation.search([
            ('model_name', '=', record._name), ('res_id', '=', record.id),
            ('state', 'in', ('cleared', 'consumed'))], limit=1)
        if existing:
            return existing
        ctx = self.resolve_context(record)
        level_values = {d['level']: d['value_id'] for d in ctx['dimensions']
                        if d['value_id']}
        return Reservation.clear_for(
            record, amount or ctx['amount'],
            gl_account=ctx['gl_accounts'][:1],
            org_unit_ref=ctx['org_unit_ref'],
            level_values=level_values)

    @api.model
    def adjust_after_award(self, record, awarded_amount):
        """Re-size the live reservation to the awarded amount (audited)."""
        if not awarded_amount:
            return False
        reservation = self.env['beast.budget.reservation'].sudo().search([
            ('model_name', '=', record._name), ('res_id', '=', record.id),
            ('state', '=', 'cleared')], limit=1)
        if not reservation:
            return False
        rounding = reservation.currency_id.rounding or 0.01
        if float_compare(reservation.amount, awarded_amount,
                         precision_rounding=rounding) == 0:
            return reservation
        old = reservation.amount
        line = reservation.budget_line_id
        if line and float_compare(
                line.available_amount + old, awarded_amount,
                precision_rounding=rounding) < 0:
            self.env['beast.error.code'].raise_error(
                'BUD-001',
                reason=_('The award (%.2f) exceeds what budget line "%s" '
                         'can cover (%.2f incl. the current reservation).')
                % (awarded_amount, line.name, line.available_amount + old),
                required_action=_('Rebudget or reduce the award.'),
                reference=reservation.reference)
        reservation.write({'amount': awarded_amount})
        reservation._audit(
            'BUD-ADJUST',
            _('Reservation re-sized after award: %.2f → %.2f %s.')
            % (old, awarded_amount, reservation.currency_id.name))
        return reservation

    @api.model
    def commit_for_po(self, record, po=None):
        """Commit (consume) the reservation on PO confirmation."""
        reservation = self.env['beast.budget.reservation'].sudo().search([
            ('model_name', '=', record._name), ('res_id', '=', record.id),
            ('state', '=', 'cleared')], limit=1)
        if reservation:
            reservation.action_consume()
            reservation._audit(
                'BUD-COMMIT',
                _('Reservation committed on PO confirmation%s.')
                % (po is not None and ' (%s)' % po.name or ''))
        return reservation

    @api.model
    def release_for(self, record, reason=None):
        """Release every live reservation of a cancelled/rejected record."""
        reservations = self.env['beast.budget.reservation'].sudo().search([
            ('model_name', '=', record._name), ('res_id', '=', record.id),
            ('state', 'in', ('cleared', 'consumed'))])
        if reservations:
            reservations.action_release()
        return reservations

    # ------------------------------------------------------------------
    # Persistence + procurement-friendly rendering
    # ------------------------------------------------------------------
    ICONS = {'pass': '✔', 'info': 'ℹ', 'warning': '⚠', 'rebudget': '↺',
             'fail': '✘', 'skipped': '·'}

    @api.model
    def _persist(self, record, result):
        if 'budget_validation_status' not in record._fields:
            return
        lines = [_('Budget validation — %s checkpoint: %s (amount %s %.2f)')
                 % (result['checkpoint'], result['status'].upper(),
                    result['currency'], result['amount'])]
        for c in result['checks']:
            lines.append(' %s %s — %s' % (
                self.ICONS.get(c['status'], '?'), c['name'], c['message']))
        record.sudo().write({
            'budget_validation_status': result['status'],
            'budget_validation_summary': '\n'.join(lines),
        })
