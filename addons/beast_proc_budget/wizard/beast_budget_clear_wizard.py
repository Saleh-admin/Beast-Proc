# -*- coding: utf-8 -*-
"""Funding clearance wizard (ZFUND01, flow 9.3).

The wizard is a thin UI shell over the transactional API
``beast.budget.reservation.clear_for()`` — it collects the external
reference + attestation (external mode) and delegates everything else
(mode resolution, matching, all-or-nothing check, duplicate guard, audit)
to the engine, so both entry points behave identically.
"""
from odoo import api, fields, models, _

# coordinate-chip styling shared by the HTML summary and the selectable cards
_CHIP_STYLE = {
    'exact': ('#d4edda', '#155724'), 'wildcard': ('#e2e3e5', '#41464b'),
    'mismatch': ('#f8d7da', '#721c24'), 'open': ('#eef2f7', '#6b7280')}
_CHIP_TEXT = {'exact': '%s ✓', 'wildcard': '%s *',
              'mismatch': '%s ✗', 'open': '%s ·'}


def _chips_html(detail):
    from odoo.tools import html_escape as esc
    out = []
    for label, status in detail:
        bg, fg = _CHIP_STYLE[status]
        out.append(
            '<span style="display:inline-block;margin:1px 3px 1px 0;'
            'padding:0 7px;border-radius:9px;font-size:11px;background:%s;'
            'color:%s;white-space:nowrap;">%s</span>'
            % (bg, fg, esc(_CHIP_TEXT[status] % label)))
    return ''.join(out)


class BeastBudgetClearWizard(models.TransientModel):
    _name = 'beast.budget.clear.wizard'
    _description = 'BEAST PROC Budget Clearance Wizard'

    @api.model
    def fields_view_get(self, view_id=None, view_type='form', toolbar=False,
                        submenu=False):
        """Dynamic dimension labels + per-dimension value domains on the
        wizard's coordinate fields too (business names, group-scoped values)."""
        res = super().fields_view_get(
            view_id=view_id, view_type=view_type, toolbar=toolbar,
            submenu=submenu)
        if res.get('arch') and 'analytic_account_ids_level_' in res['arch']:
            res['arch'] = self.env['beast.fd.dimension']._beast_relabel_arch(
                res['arch'])
        return res


    model_name = fields.Char(
        string='Source Model', required=True,
        default=lambda self: self.env.context.get('active_model'))
    res_id = fields.Integer(
        string='Source Record', required=True,
        default=lambda self: self.env.context.get('active_id'))
    amount = fields.Monetary(required=True, currency_field='currency_id')
    currency_id = fields.Many2one(
        'res.currency', required=True,
        default=lambda self: self.env.company.currency_id)
    # ---- §2.1 VERSION-FIRST: the budget version is DISPLAYED and
    #      user-selectable among the eligible ones — never a silent
    #      first-active pick, and clearance never creates/activates one
    company_id = fields.Many2one(
        'res.company', string='Company', readonly=True,
        default=lambda self: self.env.company)
    budget_version_id = fields.Many2one(
        'beast.budget.version', string='Budget Version',
        domain="[('company_id', '=', company_id), ('state', '=', 'active')]",
        help="The version this clearance runs against (§2.1): defaulted to "
             "the applicable ACTIVE fiscal-year version, shown and "
             "selectable among eligible versions. Opening the clearance "
             "never creates, activates or supersedes a version.")

    def _selected_version(self):
        """The explicit version (or the applicable FY-active fallback for
        engine compatibility) — every wizard consumer resolves through
        THIS, never its own limit=1 search."""
        self.ensure_one()
        if self.budget_version_id:
            return self.budget_version_id
        return self.env['beast.budget.version'].search([
            ('company_id', '=', (self.company_id or self.env.company).id),
            ('fiscal_year', '=', str((self.period_date
                                      or fields.Date.context_today(self)
                                      ).year)),
            ('state', '=', 'active')], limit=1)
    mode = fields.Char(
        string='Operating Mode', compute='_compute_mode',
        help="Resolved from configuration (beast_budget.mode) — never chosen "
             "per transaction.")
    external_reference = fields.Char(
        string='External Reference',
        help="External mode: the outside-BEAST system / e-mail reference.")
    attestation = fields.Text(
        help="External mode: the attestation statement of the confirmer.")
    evidence_file = fields.Binary(
        string='Evidence Document', attachment=True,
        help="External mode: the confirmation evidence (e-mail, approval "
             "extract, budget sheet). Mandatory when the evidence mandate "
             "is on — the confirmation then routes to the configured "
             "approver before the reservation clears.")
    evidence_filename = fields.Char()
    evidence_required = fields.Boolean(compute='_compute_mode')
    # ---- internal mode: clearance coordinates → find-or-create the line
    gl_account_id = fields.Many2one(
        'account.account', string='GL Account',
        help="Resolves the budgetary position → the governing Odoo budget.")
    analytic_account_ids_level_1 = fields.Many2one(
        'account.analytic.account', string='Analytic Account 1')
    analytic_account_ids_level_2 = fields.Many2one(
        'account.analytic.account', string='Analytic Account 2')
    analytic_account_ids_level_3 = fields.Many2one(
        'account.analytic.account', string='Analytic Account 3')
    period_date = fields.Date(
        string='Budget Period Date',
        default=fields.Date.context_today,
        help="A date inside the budget period (keys the fiscal year and "
             "the Odoo budget line window).")
    auto_create_line = fields.Boolean(
        string='Find/Create Budget Line', default=True,
        help="Internal mode: match an existing budget line on these "
             "coordinates, or materialize it — named from the budgetary "
             "position + analytics, planned amount pulled from the Odoo "
             "budget (never from this reservation).")
    fpa_planned_amount = fields.Monetary(
        string='FP&A Planned Amount', currency_field='currency_id',
        help="Fallback amount source when no Odoo budget governs the "
             "coordinates — an explicit FP&A entry, never the request "
             "amount by default.")
    line_notes = fields.Text(readonly=True)
    has_signature_lines = fields.Boolean(
        compute='_compute_has_signature_lines',
        help="The record's lines carry their own financial signatures "
             "(rule 5): the clearance runs PER LINE and the single-"
             "coordinate tools below only serve line-less records.")
    line_row_ids = fields.One2many(
        'beast.budget.clear.wizard.line', 'wizard_id',
        string='Per-line Clearance Workspace',
        help="§2.2: one ACTIONABLE row per requirement line — its "
             "effective GL (+ source), classification path, dimensions, "
             "exact destination budget line, availability, shortfall and "
             "the direct per-line remedies (§2.3). Multiple lines and GLs "
             "coexist; nothing here is read-only-blocked without an "
             "action.")

    def _compute_has_signature_lines(self):
        Reservation = self.env['beast.budget.reservation']
        for wizard in self:
            record = (self.env[wizard.model_name].browse(wizard.res_id)
                      if wizard.model_name in self.env and wizard.res_id
                      else None)
            wizard.has_signature_lines = bool(
                wizard.mode == 'internal' and record and record.exists()
                and Reservation._line_clearance_lines(record))

    def _row_vals(self):
        """Build the workspace rows from the SAME resolver the clearance
        executes (line_clearance_preview) against the SELECTED version,
        enriched with classification/dimension provenance (§2.2)."""
        self.ensure_one()
        if self.mode != 'internal' or self.model_name not in self.env \
                or not self.res_id:
            return []
        record = self.env[self.model_name].browse(self.res_id)
        if not record.exists():
            return []
        version = self._selected_version()
        Reservation = self.env['beast.budget.reservation']
        Rule = (self.env['beast.fd.rule']
                if 'beast.fd.rule' in self.env else None)
        Line = self.env['beast.budget.line']
        rows = Reservation.line_clearance_preview(
            record, version=version or None)
        vals_list = []
        for row in rows:
            line = row['line']
            gl = row['gl']
            item = getattr(line, 'catalogue_item_id', False)
            pool = getattr(line, 'spend_pool_id', False)
            dims_parts = []
            if Rule is not None and gl:
                schema = Rule.resolve_schema(
                    company=version.company_id if version
                    else self.env.company, gl_account=gl)
                own = (line.effective_level_values()
                       if hasattr(line, 'effective_level_values') else {})
                for lvl in sorted(schema['dimensions']):
                    spec = schema['dimensions'][lvl]
                    if not spec['applicable']:
                        continue
                    value = own.get(lvl)
                    if value:
                        dims_parts.append('%s: %s ✓' % (
                            spec['label'],
                            value.sudo().code or value.sudo().name))
                    elif spec['mandatory']:
                        dims_parts.append('%s: — ✗ %s' % (
                            spec['label'], _('(mandatory)')))
                    else:
                        dims_parts.append('%s: — ·' % spec['label'])
            budget_line = row['budget_line']
            need = row['need']
            available = row['available']
            vals_list.append({
                'wizard_id': self.id,
                'line_res_id': line.id,
                'name': line.name or line.display_name,
                'item_name': item and item.display_name or False,
                'pool_path': pool and pool.display_name or False,
                'gl_account_id': gl.id if gl else False,
                'gl_source': row.get('gl_source') or 'none',
                'dims_summary': ' · '.join(dims_parts) or False,
                'need': need,
                'budget_line_id': budget_line.id if budget_line else False,
                'available': available,
                'shortfall': (max(0.0, need - available)
                              if row['state'] != 'cleared' else 0.0),
                'state': row['state'],
                'verdict': row['verdict'],
            })
        return vals_list

    def _refresh_rows(self):
        self.ensure_one()
        self.line_row_ids.unlink()
        Row = self.env['beast.budget.clear.wizard.line']
        for vals in self._row_vals():
            Row.create(vals)
        return True

    @api.model
    def open_for(self, record):
        """THE entry point for a record-bound clearance (user feedback
        2026-07-26): the workspace opens as a SAVED record, FULL-SCREEN —
        per-row actions execute directly instead of forcing the unsaved
        dialog through a save/validation round that kept closing it."""
        wizard = self.with_context(
            active_model=record._name, active_id=record.id).create({
                'model_name': record._name,
                'res_id': record.id,
            })
        return wizard._reopen(
            name=_('Clear Budget — %s')
            % (getattr(record, 'reference', False) or record.display_name))

    def action_refresh_rows(self):
        """Header button: re-resolve every workspace row. First re-derive
        the anchor lines' dimensions from the (possibly changed) GL
        Account Defaults — a derived value still equal to the old default
        follows the new one; user-set values are never touched (live
        finding: 'change the default, click refresh, it should apply')."""
        self.ensure_one()
        record = (self.env[self.model_name].browse(self.res_id).exists()
                  if self.model_name in self.env else None)
        if record and record._name == 'beast.proc.request':
            for line in record.line_ids:
                line.with_context(
                    beast_budget_gl_writeback=True,
                    beast_sig_revalidate=True)._resolve_and_apply_dimensions(
                    record.context_type or 'corporate',
                    record.department_id, refresh_defaults=True)
        return self._reopen()

    def _reopen(self, name=None):
        """Re-open the workspace after a per-row action, rows rebuilt."""
        self.ensure_one()
        self._refresh_rows()
        return {
            'type': 'ir.actions.act_window',
            'name': name or _('Clear Budget'),
            'res_model': self._name,
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'current',
        }

    @api.model_create_multi
    def create(self, vals_list):
        wizards = super().create(vals_list)
        for wizard in wizards:
            wizard._refresh_rows()
        return wizards

    @api.onchange('budget_version_id')
    def _onchange_budget_version(self):
        for wizard in self:
            commands = [(5, 0, 0)]
            for vals in wizard._row_vals():
                vals.pop('wizard_id', None)
                commands.append((0, 0, vals))
            wizard.line_row_ids = commands
    exact_summary = fields.Html(
        readonly=True, sanitize=False, string='Budget Identity',
        help="The ONE budget line identified by the financial signature "
             "(exact GL + effective budget-keyed dimensions + period) — or "
             "why none exists. The signature IS the budget: nobody scores "
             "or chooses among candidates.")
    candidate_ids = fields.One2many(
        'beast.budget.clear.candidate', 'wizard_id',
        string='Transfer Sources',
        help="Same-GL lines with free budget — shown ONLY when the exact "
             "line is short or missing, as governed transfer SOURCES. "
             "Selecting one funds the fixed destination; it never becomes "
             "the destination itself.")
    exact_line_id = fields.Many2one(
        'beast.budget.line', readonly=True, string='Exact Budget Line',
        help="The fixed destination: the line resolved from the signature. "
             "A shortfall is funded INTO this line via a same-GL transfer, "
             "never by borrowing another budget.")
    # The former "Apply GL & Derive Dimensions" bulk write-back is GONE
    # (corrective handoff §1.3): ONE wizard GL must never stamp a
    # heterogeneous request — every line resolves its own EFFECTIVE GL
    # (explicit → catalogue item → L1 domain default) automatically, and
    # the only manual mapping action is the governed PER-LINE correction.

    @api.onchange('gl_account_id', 'analytic_account_ids_level_1',
                  'analytic_account_ids_level_2',
                  'analytic_account_ids_level_3', 'amount')
    def _onchange_resolve_identity(self):
        """Schema-driven identity: the signature resolves THE budget line.
        Ranking survives only to suggest same-GL transfer SOURCES when the
        exact line is short or missing."""
        for wizard in self:
            wizard.exact_summary = False
            wizard.exact_line_id = False
            wizard.candidate_ids = [(5, 0, 0)]
            if wizard.mode != 'internal':
                continue
            # §2.1: the SELECTED version — never a silent first-active pick
            version = wizard._selected_version()
            if not version:
                wizard.exact_summary = (
                    '<div style="padding:10px 12px;background:#fff3cd;'
                    'color:#856404;border-radius:4px;">%s</div>'
                    % _('No ACTIVE budget version selected/available — '
                        'activate one (ZBUD01), a separate governed '
                        'action.'))
                continue
            Line = self.env['beast.budget.line']
            line, why = Line.resolve_exact(
                version, gl_account=wizard.gl_account_id or None,
                level_values=wizard._level_values() or None)
            wizard.exact_line_id = line or False
            amount = wizard.amount or 0.0
            covers = bool(line) and line.available_amount >= amount
            wizard.exact_summary = wizard._render_identity(
                line, why, amount, version.currency_id)
            if not wizard.gl_account_id or covers:
                continue
            # shortfall/missing → same-GL transfer-source suggestions only
            entries = [
                e for e in Line.rank_with_partials(
                    version, gl_account=wizard.gl_account_id,
                    level_values=wizard._level_values() or None,
                    amount=amount)
                if e['line'] != line
                and e['line'].gl_account_id == wizard.gl_account_id
                and e['line'].available_amount > 0]
            entries.sort(key=lambda e: -e['line'].available_amount)
            wizard.candidate_ids = [(5, 0, 0)] + [
                (0, 0, {
                    'sequence': i,
                    'line_id': entry['line'].id,
                    'kind': 'source',
                    'covers': (entry['line'].available_amount
                               >= max(0.0, amount - (line.available_amount
                                                     if line else 0.0))),
                    'detail_html': _chips_html(entry['detail']),
                })
                for i, entry in enumerate(entries)]

    def _level_values(self):
        level_values = {}
        if self.analytic_account_ids_level_1:
            level_values[1] = self.analytic_account_ids_level_1
        if self.analytic_account_ids_level_2:
            level_values[2] = self.analytic_account_ids_level_2
        if self.analytic_account_ids_level_3:
            level_values[3] = self.analytic_account_ids_level_3
        return level_values

    @api.model
    def _render_identity(self, line, why, amount, currency):
        """The identity verdict: THE exact line (green — covers; amber —
        short, with the transfer hint) or why none exists (red, with the
        two governed remedies). No scores, no ranking."""
        from odoo.tools import html_escape as esc
        if line is None:
            return (
                '<div style="padding:10px 12px;background:#f8d7da;'
                'color:#721c24;border-radius:4px;"><b>%s</b><br/>%s</div>'
                % (esc(_('No exact budget line: %s.') % (why or '')),
                   esc(_('Either correct the financial dimensions so they '
                         'resolve to an existing same-GL budget line, or '
                         'keep them — the missing destination line is then '
                         'materialized and funded through a same-GL '
                         'transfer.'))))
        avail = line.available_amount
        if avail >= amount:
            return (
                '<div style="padding:10px 12px;background:#d4edda;'
                'color:#155724;border-radius:4px;"><b>%s</b><br/>%s</div>'
                % (esc(line.name),
                   esc(_('Exact budget line — available %s %s covers the '
                         'requested %s %s.')
                       % (currency.name or '', '{:,.2f}'.format(avail),
                          currency.name or '', '{:,.2f}'.format(amount)))))
        return (
            '<div style="padding:10px 12px;background:#fff3cd;'
            'color:#856404;border-radius:4px;"><b>%s</b><br/>%s</div>'
            % (esc(line.name),
               esc(_('Exact budget line — the FIXED destination — is short: '
                     'available %s %s vs requested %s %s (shortfall %s %s). '
                     'Fund it from a same-GL source below.')
                   % (currency.name or '', '{:,.2f}'.format(avail),
                      currency.name or '', '{:,.2f}'.format(amount),
                      currency.name or '',
                      '{:,.2f}'.format(amount - avail)))))

    def _materialize_destination(self):
        """§7.3/§7.6/§2.4: the dimensions are confirmed correct but no
        line carries the signature → the GOVERNED zero-balance
        materialization (engine-side checklist: authority, selected
        active version, complete schema, no duplicate, audit); it is then
        funded through the governed transfer. The requester never
        configures or selects it."""
        self.ensure_one()
        line = self.env['beast.budget.line'].materialize_zero_destination(
            self._selected_version(), self.gl_account_id,
            level_values=self._level_values(),
            context_ref='%s,%s' % (self.model_name, self.res_id))
        self.exact_line_id = line
        return line

    def action_open_transfer(self, source_line=None, dest=None, amount=None):
        """Fund the destination line via the governed transfer; the same
        transaction then re-checks and reserves automatically. The
        destination is never a choice — only the source is. A missing
        destination is materialized with zero balance (§2.4)."""
        self.ensure_one()
        dest = dest or self.exact_line_id or self._materialize_destination()
        amount = amount if amount is not None else (self.amount or 0.0)
        shortfall = max(0.0, amount - dest.available_amount)
        return {
            'type': 'ir.actions.act_window',
            'name': _('Transfer Budget'),
            'res_model': 'beast.budget.transfer',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_version_id': dest.version_id.id,
                'default_dest_line_id': dest.id,
                'default_source_line_id': source_line and source_line.id
                or False,
                'default_amount': shortfall or amount,
                'default_recheck_model': self.model_name,
                'default_recheck_res_id': self.res_id,
                'default_recheck_amount': self.amount or 0.0,
                'default_reason': _('Fund the exact budget line for '
                                    'clearance of %s %.2f (%s,%s).')
                % (self.currency_id.name, amount,
                   self.model_name, self.res_id),
            },
        }

    @api.model
    def default_get(self, fields_list):
        """Pre-fill the coordinates from the source record (PR header
        dimensions + first line's GL)."""
        res = super().default_get(fields_list)
        model = res.get('model_name') or self.env.context.get('active_model')
        res_id = res.get('res_id') or self.env.context.get('active_id')
        if not (model and res_id and model in self.env):
            return res
        record = self.env[model].browse(res_id)
        if not record.exists():
            return res
        if 'amount' in fields_list and not res.get('amount'):
            res['amount'] = getattr(record, 'amount_total', 0.0) or 0.0
        for field, wf in (('analytic_account_ids_level_1',
                           'analytic_account_ids_level_1'),
                          ('analytic_account_ids_level_2',
                           'analytic_account_ids_level_2'),
                          ('analytic_account_ids_level_3',
                           'analytic_account_ids_level_3')):
            if wf in fields_list and field in record._fields and record[field]:
                res[wf] = record[field].id
        # NOTE (handoff §1.3): the wizard header GL is NOT seeded from the
        # record's lines any more — the first line's GL stamping a
        # heterogeneous request was exactly the PR/26/00291 failure. The
        # single-coordinate fields serve LINE-LESS records only.
        company = getattr(record, 'company_id', False) or self.env.company
        if 'company_id' in fields_list and not res.get('company_id'):
            res['company_id'] = company.id
        if 'budget_version_id' in fields_list \
                and not res.get('budget_version_id'):
            # §2.1: DEFAULT the applicable active FY version — displayed
            # and selectable, never silently consumed
            version = self.env['beast.budget.version'].search([
                ('company_id', '=', company.id),
                ('fiscal_year', '=', str(fields.Date.context_today(
                    self).year)),
                ('state', '=', 'active')], limit=1)
            res['budget_version_id'] = version.id or False
        return res

    def _compute_mode(self):
        icp = self.env['ir.config_parameter'].sudo()
        mode = icp.get_param('beast_budget.mode', 'external')
        mandate = icp.get_param(
            'beast_budget.external_evidence_required', 'False') == 'True'
        for rec in self:
            rec.mode = mode
            rec.evidence_required = mode == 'external' and mandate

    def action_clear(self):
        self.ensure_one()
        record = self.env[self.model_name].browse(self.res_id)
        notes = []
        level_values = self._level_values()
        version = self._selected_version()
        if self.mode == 'internal' and self.auto_create_line \
                and not self.has_signature_lines:
            # line-less records only — signature lines resolve their own
            # budget lines per line (rule 5)
            line, how, notes = self.env['beast.budget.line'].find_or_create_for(
                company=getattr(record, 'company_id', False)
                or self.env.company,
                gl_account=self.gl_account_id,
                level_values=level_values or None,
                period_date=self.period_date,
                planned_amount=self.fpa_planned_amount or None,
                version=version or None)
        evidence_id = None
        if self.evidence_file:
            evidence_id = self.env['ir.attachment'].create({
                'name': self.evidence_filename or _('External budget evidence'),
                'datas': self.evidence_file,
                'res_model': self.model_name,
                'res_id': self.res_id,
            }).id
        Reservation = self.env['beast.budget.reservation']
        reservation = Reservation.clear_for(
            record, self.amount,
            gl_account=self.gl_account_id or None,
            level_values=level_values or None,
            external_reference=self.external_reference or None,
            attestation=self.attestation or None,
            evidence_attachment_id=evidence_id,
            version=version or None)
        if notes:
            reservation.write({'notes': '\n'.join(notes)})
        if len(reservation) > 1:
            # rule 5: one reservation PER LINE — show them all
            return {
                'type': 'ir.actions.act_window',
                'name': _('Budget Reservations (per line)'),
                'res_model': 'beast.budget.reservation',
                'domain': [('id', 'in', reservation.ids)],
                'view_mode': 'tree,form',
            }
        return {
            'type': 'ir.actions.act_window',
            'name': _('Budget Reservation'),
            'res_model': 'beast.budget.reservation',
            'res_id': reservation.id,
            'view_mode': 'form',
        }


class BeastBudgetClearCandidate(models.TransientModel):
    """A same-GL transfer-SOURCE suggestion card in the clearance wizard —
    shown only when the exact line is short or missing. The destination is
    fixed by the financial signature; clicking a card only picks where the
    funds come FROM."""
    _name = 'beast.budget.clear.candidate'
    _description = 'BEAST PROC Budget Transfer-Source Suggestion'
    _order = 'sequence, id'

    wizard_id = fields.Many2one(
        'beast.budget.clear.wizard', required=True, ondelete='cascade',
        index=True)
    sequence = fields.Integer(default=10)
    line_id = fields.Many2one('beast.budget.line', required=True)
    currency_id = fields.Many2one(related='wizard_id.currency_id')
    kind = fields.Selection(
        [('source', 'Same-GL transfer source')], default='source')
    covers = fields.Boolean(
        string='Covers shortfall',
        help="This source's free budget covers the destination shortfall.")
    available_amount = fields.Monetary(
        related='line_id.available_amount', currency_field='currency_id')
    needed_amount = fields.Monetary(
        related='wizard_id.amount', currency_field='currency_id')
    detail_html = fields.Html(sanitize=False, string='Dimension differences')

    def action_transfer_from(self):
        """Open the governed transfer prefilled: THIS line as source, the
        wizard's exact line as the fixed destination."""
        self.ensure_one()
        return self.wizard_id.action_open_transfer(
            source_line=self.line_id)


class BeastBudgetClearWizardLine(models.TransientModel):
    """§2.2/§2.3: ONE actionable row per requirement line in the
    clearance workspace — the direct per-line remedies live here. A
    blocked line is never shown without its action; a different budget
    line is only ever a transfer SOURCE, never an alternative
    destination; the PR amount never manufactures budget."""
    _name = 'beast.budget.clear.wizard.line'
    _description = 'BEAST PROC Clearance Workspace Row'
    _order = 'id'

    wizard_id = fields.Many2one(
        'beast.budget.clear.wizard', required=True, ondelete='cascade',
        index=True)
    currency_id = fields.Many2one(related='wizard_id.currency_id')
    line_res_id = fields.Integer(string='Source Line ID', readonly=True)
    name = fields.Char(string='Line', readonly=True)
    item_name = fields.Char(string='Catalogue Item', readonly=True)
    pool_path = fields.Char(string='Classification', readonly=True)
    gl_account_id = fields.Many2one(
        'account.account', string='Effective GL', readonly=True)
    gl_source = fields.Selection(
        [('explicit', 'Explicit (governed)'),
         ('catalogue', 'Catalogue item'),
         ('inherited_l1', 'Inherited L1 domain'),
         ('none', 'Unresolved')],
        string='GL Source', readonly=True)
    dims_summary = fields.Char(string='Dimensions', readonly=True)
    need = fields.Monetary(
        string='Required', currency_field='currency_id', readonly=True)
    budget_line_id = fields.Many2one(
        'beast.budget.line', string='Exact Budget Line', readonly=True)
    available = fields.Monetary(
        string='Available', currency_field='currency_id', readonly=True)
    shortfall = fields.Monetary(
        currency_field='currency_id', readonly=True)
    state = fields.Selection(
        [('ready', 'Ready'), ('blocked', 'Blocked'),
         ('cleared', 'Reserved')], readonly=True)
    verdict = fields.Char(readonly=True)

    def _record(self):
        wizard = self.wizard_id
        return self.env[wizard.model_name].browse(wizard.res_id)

    def _source_line(self):
        self.ensure_one()
        record = self._record()
        lines = getattr(record, 'line_ids', None)
        if lines is None:
            return None
        return self.env[lines._name].browse(self.line_res_id)

    # ---- §2.3 action 1/5: use the exact line — clear/reserve THIS line
    def action_reserve_line(self):
        self.ensure_one()
        line = self._source_line()
        self.env['beast.budget.reservation'].clear_lines_for(
            self._record(), line,
            version=self.wizard_id._selected_version() or None)
        return self.wizard_id._reopen()

    # ---- §2.3 action 2a: governed per-line GL correction
    def action_correct_gl(self):
        self.ensure_one()
        line = self._source_line()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Correct Line GL (governed)'),
            'res_model': 'beast.budget.gl.correct.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_clear_wizard_id': self.wizard_id.id,
                'default_line_model': line._name,
                'default_line_res_id': line.id,
                'default_line_label': self.name,
                'default_current_gl_id': self.gl_account_id.id,
            },
        }

    # ---- §2.3 action 2b: governed RECLASSIFICATION — pick an existing
    #      funded signature under the GL, or edit every dimension on one
    #      screen (user ask 2026-07-27)
    def action_correct_dimensions(self):
        self.ensure_one()
        return self.env['beast.budget.reclassify.wizard'].open_for_line(
            self._source_line(),
            self.wizard_id._selected_version(),
            self.gl_account_id,
            need=self.need,
            clear_wizard=self.wizard_id)

    # ---- §2.3 action 3: governed zero-balance destination (§2.4)
    def action_create_destination(self):
        self.ensure_one()
        line = self._source_line()
        level_values = (line.effective_level_values()
                        if hasattr(line, 'effective_level_values') else {})
        dest = self.env['beast.budget.line'].materialize_zero_destination(
            self.wizard_id._selected_version(), self.gl_account_id,
            level_values=level_values,
            context_ref='%s,%s / %s' % (self.wizard_id.model_name,
                                        self.wizard_id.res_id, self.name))
        return self.wizard_id.action_open_transfer(
            dest=dest, amount=self.need)

    # ---- §2.3 action 4: fund the FIXED destination via transfer
    def action_transfer_line(self):
        self.ensure_one()
        if self.budget_line_id:
            return self.wizard_id.action_open_transfer(
                dest=self.budget_line_id, amount=self.need)
        return self.action_create_destination()


class BeastBudgetGlCorrectWizard(models.TransientModel):
    """The governed PER-LINE GL correction dialog (§1.3): mandatory
    reason; only THIS line changes; old/inherited/new/user/time audited;
    dimensions + exact budget identity re-resolve immediately (all via
    the line model's governed_set_gl)."""
    _name = 'beast.budget.gl.correct.wizard'
    _description = 'BEAST PROC Governed Line-GL Correction'

    clear_wizard_id = fields.Many2one(
        'beast.budget.clear.wizard', ondelete='cascade')
    line_model = fields.Char(required=True, readonly=True)
    line_res_id = fields.Integer(required=True, readonly=True)
    line_label = fields.Char(string='Line', readonly=True)
    current_gl_id = fields.Many2one(
        'account.account', string='Current Effective GL', readonly=True)
    new_gl_account_id = fields.Many2one(
        'account.account', string='Corrected GL', required=True)
    reason = fields.Text(
        required=True,
        help="Why this line's GL changes — audited with old, "
             "inherited/resolved and new values, user and timestamp.")

    def action_apply(self):
        self.ensure_one()
        line = self.env[self.line_model].browse(self.line_res_id)
        if not hasattr(line, 'governed_set_gl'):
            self.env['beast.error.code'].raise_error(
                'FD-001',
                reason=_('%s lines do not support the governed GL '
                         'correction.') % self.line_model,
                required_action=_('Correct the source record directly.'))
        line.governed_set_gl(self.new_gl_account_id, self.reason)
        if self.clear_wizard_id:
            return self.clear_wizard_id._reopen()
        return {'type': 'ir.actions.act_window_close'}
