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
    candidate_summary = fields.Html(
        readonly=True, sanitize=False, string='Eligible Lines (scored)',
        help="Transparent match ranking (F.11): full matches scored best "
             "first, then PARTIAL matches (some AAs matched) — those are "
             "the budget-transfer targets, never directly clearable.")
    candidate_ids = fields.One2many(
        'beast.budget.clear.candidate', 'wizard_id',
        string='Eligible Lines',
        help="The scored budget-line candidates as SELECTABLE cards — click a "
             "card to clear/transfer against that line.")
    recommended_line_id = fields.Many2one(
        'beast.budget.line', readonly=True,
        help="The top-ranked full match — the transfer helper prefills "
             "from it.")
    override_line_id = fields.Many2one(
        'beast.budget.line', string='Select Another Line',
        help="Overrides the recommended line — requires a reason; the "
             "override is audited (BUD-LINE-OVERRIDE).")
    override_reason = fields.Text(string='Override Reason')
    # ---- late-GL write-back: FP&A usually supplies the GL here (the
    #      requester rarely knows it), which re-derives the line dimensions
    apply_gl_to_lines = fields.Boolean(
        string='Write GL to PR line(s) & derive dimensions', default=True,
        help="Write the chosen GL onto the request's line(s) that have no GL "
             "yet, then re-derive their financial dimensions from the GL "
             "Account Defaults. The requester rarely knows the GL up front — "
             "FP&A completes it here at budgeting.")
    derivation_summary = fields.Html(
        readonly=True, sanitize=False, string='GL Derivation',
        help="What the GL write-back set on each line, and any dimension "
             "conflicts flagged for an Overrider to resolve.")

    @api.onchange('gl_account_id', 'analytic_account_ids_level_1',
                  'analytic_account_ids_level_2', 'amount')
    def _onchange_rank_candidates(self):
        for wizard in self:
            wizard.candidate_summary = False
            wizard.recommended_line_id = False
            wizard.candidate_ids = [(5, 0, 0)]
            if wizard.mode != 'internal':
                continue
            company = self.env.company
            version = self.env['beast.budget.version'].search([
                ('company_id', '=', company.id),
                ('state', '=', 'active')], limit=1)
            if not version:
                wizard.candidate_summary = (
                    '<div style="padding:10px 12px;background:#fff3cd;'
                    'color:#856404;border-radius:4px;">%s</div>'
                    % _('No ACTIVE budget version — activate one (ZBUD01).'))
                continue
            entries = self.env['beast.budget.line'].rank_with_partials(
                version, gl_account=wizard.gl_account_id or None,
                level_values=wizard._level_values() or None,
                amount=wizard.amount or 0.0)
            fulls = [e for e in entries if e['kind'] == 'full']
            wizard.recommended_line_id = fulls and fulls[0]['line'] or False
            wizard.candidate_summary = wizard._render_candidates(
                entries, wizard.amount or 0.0,
                version.currency_id)
            # selectable cards (same ranking) — click one to pick the line
            wizard.candidate_ids = [(5, 0, 0)] + [
                (0, 0, {
                    'sequence': i,
                    'line_id': entry['line'].id,
                    'kind': entry['kind'],
                    'score': entry['score'],
                    'covers': entry['covers'],
                    'detail_html': _chips_html(entry['detail']),
                })
                for i, entry in enumerate(entries)]

    def _level_values(self):
        level_values = {}
        if self.analytic_account_ids_level_1:
            level_values[1] = self.analytic_account_ids_level_1
        if self.analytic_account_ids_level_2:
            level_values[2] = self.analytic_account_ids_level_2
        return level_values

    @api.model
    def _render_candidates(self, entries, amount, currency):
        """Readable suggester: one row per candidate line — coordinate
        chips (exact / wildcard / MISMATCH / open), live availability
        color-coded against the requested amount, score, and the verdict.
        Partial matches render greyed with the transfer hint."""
        from odoo.tools import html_escape as esc
        if not entries:
            return ('<div style="padding:10px 12px;background:#f8d7da;'
                    'color:#721c24;border-radius:4px;">%s</div>'
                    % esc(_('No budget line matches these coordinates — '
                            'not even partially. Correct the coordinates '
                            'or add a budget line.')))
        chip_style = {
            'exact': ('#d4edda', '#155724'),
            'wildcard': ('#e2e3e5', '#41464b'),
            'mismatch': ('#f8d7da', '#721c24'),
            'open': ('#eef2f7', '#6b7280'),
        }
        chip_text = {
            'exact': '%s ✓', 'wildcard': '%s *',
            'mismatch': '%s ✗', 'open': '%s ·',
        }
        rows = []
        for index, entry in enumerate(entries):
            line = entry['line']
            chips = []
            for label, status in entry['detail']:
                bg, fg = chip_style[status]
                chips.append(
                    '<span style="display:inline-block;margin:1px 3px 1px 0;'
                    'padding:0 7px;border-radius:9px;font-size:11px;'
                    'background:%s;color:%s;white-space:nowrap;">%s</span>'
                    % (bg, fg, esc(chip_text[status] % label)))
            avail = line.available_amount
            avail_color = ('#155724' if entry['covers']
                           else '#856404' if avail > 0 else '#721c24')
            if entry['kind'] == 'partial':
                shortfall = max(0.0, amount - avail)
                verdict = (
                    '<span style="color:#6b7280;">%s</span>'
                    % esc(_('PARTIAL — %d matched, %d mismatched; '
                            'transfer target')
                          % (entry['exact'], entry['mismatch'])))
            elif index == 0:
                verdict = ('<span style="color:#155724;font-weight:700;">%s'
                           '</span>' % esc(_('RECOMMENDED')))
            elif entry['covers']:
                verdict = esc(_('eligible'))
            else:
                verdict = ('<span style="color:#856404;">%s</span>'
                           % esc(_('eligible — short by %s')
                                 % '{:,.2f}'.format(amount - avail)))
            row_bg = ('#f9fafb' if entry['kind'] == 'partial'
                      else index == 0 and '#f3fbf5' or '#fff')
            rows.append(
                '<tr style="background:%s;border-top:1px solid #e5e7eb;">'
                '<td style="padding:7px 10px;vertical-align:top;">'
                '<div style="font-weight:600;color:#111827;">%s</div>'
                '<div style="margin-top:2px;">%s</div></td>'
                '<td style="padding:7px 10px;text-align:right;'
                'vertical-align:top;white-space:nowrap;color:%s;'
                'font-weight:600;">%s %s</td>'
                '<td style="padding:7px 10px;text-align:right;'
                'vertical-align:top;color:#6b7280;">%s</td>'
                '<td style="padding:7px 10px;vertical-align:top;">%s</td>'
                '</tr>'
                % (row_bg, esc(line.name), ''.join(chips), avail_color,
                   esc(currency.name or ''), '{:,.2f}'.format(avail),
                   '%.0f' % entry['score'], verdict))
        legend = esc(_('✓ exact · * wildcard · ✗ mismatch · '
                       '· not on the request'))
        header = (
            '<tr style="color:#6b7280;font-size:11px;'
            'text-transform:uppercase;letter-spacing:.4px;">'
            '<th style="padding:4px 10px;text-align:left;">%s</th>'
            '<th style="padding:4px 10px;text-align:right;">%s</th>'
            '<th style="padding:4px 10px;text-align:right;">%s</th>'
            '<th style="padding:4px 10px;text-align:left;">%s</th></tr>'
            % (esc(_('Budget line / coordinates')), esc(_('Available')),
               esc(_('Score')), esc(_('Verdict'))))
        return (
            '<table style="width:100%%;border-collapse:collapse;'
            'background:#fff;border:1px solid #e5e7eb;border-radius:4px;">'
            '<thead>%s</thead><tbody>%s</tbody></table>'
            '<div style="margin-top:4px;color:#9ca3af;font-size:11px;">%s'
            '</div>' % (header, ''.join(rows), legend))

    def action_open_transfer(self):
        """Move budget INTO the recommended line (or the override) when it
        cannot cover the amount — prefilled governed transfer, then clear
        again. This is the partial-match escape hatch."""
        self.ensure_one()
        dest = self.override_line_id or self.recommended_line_id
        shortfall = 0.0
        if dest:
            shortfall = max(0.0, (self.amount or 0.0)
                            - dest.available_amount)
        return {
            'type': 'ir.actions.act_window',
            'name': _('Transfer Budget'),
            'res_model': 'beast.budget.transfer',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_version_id': dest and dest.version_id.id or False,
                'default_dest_line_id': dest and dest.id or False,
                'default_amount': shortfall or (self.amount or 0.0),
                'default_reason': _('Cover clearance of %s %.2f for %s,%s '
                                    '(coordinates partially funded).')
                % (self.currency_id.name, self.amount or 0.0,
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
                           'analytic_account_ids_level_2')):
            if wf in fields_list and field in record._fields and record[field]:
                res[wf] = record[field].id
        if 'gl_account_id' in fields_list:
            lines = getattr(record, 'line_ids', None)
            if lines:
                gls = lines.filtered(
                    lambda l: 'gl_account_id' in l._fields
                    and l.gl_account_id)
                if gls:
                    res['gl_account_id'] = gls[0].gl_account_id.id
        return res

    def _compute_mode(self):
        icp = self.env['ir.config_parameter'].sudo()
        mode = icp.get_param('beast_budget.mode', 'external')
        mandate = icp.get_param(
            'beast_budget.external_evidence_required', 'False') == 'True'
        for rec in self:
            rec.mode = mode
            rec.evidence_required = mode == 'external' and mandate

    # ------------------------------------------------------------------
    # Late-GL write-back + dimension re-derivation (budgeting stage)
    # ------------------------------------------------------------------
    def _apply_gl_to_lines(self):
        """Write the chosen GL onto the source request's line(s) that have no
        GL yet and re-derive their dimensions from the GL Account Defaults
        (the shared ``_resolve_and_apply_dimensions`` path — fill empties,
        flag conflicts). Every line write is audited (PR-GL-BUDGET-SET). The
        role/stage gate is enforced by the PR's ``_check_editable`` via the
        ``beast_budget_gl_writeback`` context. Renders a summary."""
        self.ensure_one()
        from odoo.tools import html_escape as esc
        if not self.gl_account_id or self.model_name not in self.env:
            return
        record = self.env[self.model_name].browse(self.res_id)
        if not record.exists():
            return
        lines = getattr(record, 'line_ids', False)
        if not lines or 'gl_account_id' not in lines._fields:
            return
        targets = lines.filtered(lambda l: not l.gl_account_id)
        if not targets:
            self.derivation_summary = (
                '<div style="padding:8px 10px;background:#e2e3e5;'
                'color:#41464b;border-radius:4px;">%s</div>'
                % esc(_('All lines already carry a GL — nothing to write '
                        'back.')))
            return
        context_type = getattr(record, 'context_type', 'corporate')
        department = getattr(record, 'department_id', False)
        rows = []
        for line in targets.with_context(beast_budget_gl_writeback=True):
            old = line.gl_account_id
            line.write({'gl_account_id': self.gl_account_id.id})
            _short, conflicts = line._resolve_and_apply_dimensions(
                context_type, department)
            # flag the FP&A fill and reverse-engineer it onto the linked
            # catalogue item preset (fill-empty, audited) so future PRs inherit
            line.write({'dimensions_set_by_fpa': True})
            line._backfill_item_from_fpa()
            record.beast_audit(
                'PR-GL-BUDGET-SET',
                old_value=(old.display_name if old else _('(none)')),
                new_value=self.gl_account_id.display_name,
                reason=_('FP&A set the GL on line "%s" during budget '
                         'clearance; dimensions re-derived from the GL '
                         'Account Defaults.%s')
                % (line.display_name,
                   (_(' Conflicts flagged: %s') % '; '.join(conflicts))
                   if conflicts else ''))
            verdict = (
                '<span style="color:#856404;">%s</span>'
                % esc(_('%d conflict(s) — needs Override') % len(conflicts))
                if conflicts
                else '<span style="color:#155724;">%s</span>'
                % esc(_('derived')))
            rows.append(
                '<tr style="border-top:1px solid #e5e7eb;">'
                '<td style="padding:6px 10px;">%s</td>'
                '<td style="padding:6px 10px;">%s</td>'
                '<td style="padding:6px 10px;">%s</td></tr>'
                % (esc(line.display_name),
                   esc(self.gl_account_id.display_name), verdict))
        self.derivation_summary = (
            '<table style="width:100%%;border-collapse:collapse;'
            'background:#fff;border:1px solid #e5e7eb;border-radius:4px;">'
            '<thead><tr style="color:#6b7280;font-size:11px;'
            'text-transform:uppercase;">'
            '<th style="padding:4px 10px;text-align:left;">%s</th>'
            '<th style="padding:4px 10px;text-align:left;">%s</th>'
            '<th style="padding:4px 10px;text-align:left;">%s</th></tr>'
            '</thead><tbody>%s</tbody></table>'
            % (esc(_('Line')), esc(_('GL set')), esc(_('Dimensions')),
               ''.join(rows)))

    def action_apply_gl(self):
        """Button: write the GL back + re-derive, then re-open the wizard so
        FP&A reviews the summary before clearing."""
        self.ensure_one()
        self._apply_gl_to_lines()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Clear Budget'),
            'res_model': self._name,
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }

    def action_clear(self):
        self.ensure_one()
        if self.apply_gl_to_lines and self.gl_account_id:
            self._apply_gl_to_lines()
        record = self.env[self.model_name].browse(self.res_id)
        notes = []
        level_values = {}
        if self.mode == 'internal' and self.auto_create_line:
            line, how, notes = self.env['beast.budget.line'].find_or_create_for(
                company=getattr(record, 'company_id', False)
                or self.env.company,
                gl_account=self.gl_account_id,
                aa1=self.analytic_account_ids_level_1,
                aa2=self.analytic_account_ids_level_2,
                period_date=self.period_date,
                planned_amount=self.fpa_planned_amount or None)
        if self.analytic_account_ids_level_1:
            level_values[1] = self.analytic_account_ids_level_1
        if self.analytic_account_ids_level_2:
            level_values[2] = self.analytic_account_ids_level_2
        evidence_id = None
        if self.evidence_file:
            evidence_id = self.env['ir.attachment'].create({
                'name': self.evidence_filename or _('External budget evidence'),
                'datas': self.evidence_file,
                'res_model': self.model_name,
                'res_id': self.res_id,
            }).id
        Reservation = self.env['beast.budget.reservation']
        if self.override_line_id:
            Reservation = Reservation.with_context(
                beast_budget_override_line_id=self.override_line_id.id,
                beast_budget_override_reason=self.override_reason or '')
        reservation = Reservation.clear_for(
            record, self.amount,
            gl_account=self.gl_account_id or None,
            level_values=level_values or None,
            external_reference=self.external_reference or None,
            attestation=self.attestation or None,
            evidence_attachment_id=evidence_id)
        if notes:
            reservation.write({'notes': '\n'.join(
                ([reservation.notes] if reservation.notes else []) + notes)})
        return {
            'type': 'ir.actions.act_window',
            'name': _('Budget Reservation'),
            'res_model': 'beast.budget.reservation',
            'res_id': reservation.id,
            'view_mode': 'form',
        }


class BeastBudgetClearCandidate(models.TransientModel):
    """A selectable budget-line candidate card in the clearance wizard — the
    scored full/partial matches surfaced by ``rank_with_partials``. Clicking a
    card's Select button points the clearance/transfer at that budget line."""
    _name = 'beast.budget.clear.candidate'
    _description = 'BEAST PROC Budget Clearance Candidate (selectable)'
    _order = 'sequence, id'

    wizard_id = fields.Many2one(
        'beast.budget.clear.wizard', required=True, ondelete='cascade',
        index=True)
    sequence = fields.Integer(default=10)
    line_id = fields.Many2one('beast.budget.line', required=True)
    currency_id = fields.Many2one(related='wizard_id.currency_id')
    kind = fields.Selection(
        [('full', 'Full match'), ('partial', 'Partial — transfer target')])
    score = fields.Float()
    covers = fields.Boolean(string='Covers amount')
    available_amount = fields.Monetary(
        related='line_id.available_amount', currency_field='currency_id')
    needed_amount = fields.Monetary(
        related='wizard_id.amount', currency_field='currency_id')
    detail_html = fields.Html(sanitize=False, string='Coordinates')
    selected = fields.Boolean(compute='_compute_selected')

    @api.depends('wizard_id.override_line_id', 'wizard_id.recommended_line_id',
                 'line_id')
    def _compute_selected(self):
        for rec in self:
            chosen = (rec.wizard_id.override_line_id
                      or rec.wizard_id.recommended_line_id)
            rec.selected = bool(chosen) and chosen == rec.line_id

    def action_select(self):
        """Pick this line for the clearance/transfer. Selecting the recommended
        line clears the override; any other line sets it (reason then required,
        audited BUD-LINE-OVERRIDE). Reopens the wizard with the pick applied."""
        self.ensure_one()
        wizard = self.wizard_id
        if self.line_id == wizard.recommended_line_id:
            wizard.override_line_id = False
        else:
            wizard.override_line_id = self.line_id
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'beast.budget.clear.wizard',
            'res_id': wizard.id,
            'view_mode': 'form',
            'target': 'new',
        }
