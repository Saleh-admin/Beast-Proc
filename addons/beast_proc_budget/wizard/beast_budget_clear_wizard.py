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
        compute='_compute_line_preview',
        help="The record's lines carry their own financial signatures "
             "(rule 5): the clearance runs PER LINE and the single-"
             "coordinate tools below only serve line-less records.")
    line_preview_html = fields.Html(
        compute='_compute_line_preview', sanitize=False,
        string='Per-line Clearance',
        help="One row per requirement line: its GL, ITS exact budget "
             "line, availability and verdict — the same resolver the "
             "clearance executes (S1f).")

    def _compute_line_preview(self):
        from odoo.tools import html_escape as esc
        Reservation = self.env['beast.budget.reservation']
        for wizard in self:
            wizard.has_signature_lines = False
            wizard.line_preview_html = False
            if wizard.mode != 'internal' or not wizard.res_id                     or wizard.model_name not in self.env:
                continue
            record = self.env[wizard.model_name].browse(wizard.res_id)
            if not record.exists():
                continue
            rows = Reservation.line_clearance_preview(record)
            if not rows:
                continue
            wizard.has_signature_lines = True
            colors = {'ready': ('#d4edda', '#155724'),
                      'cleared': ('#cfe2ff', '#084298'),
                      'blocked': ('#f8d7da', '#721c24')}
            body = []
            for row in rows:
                bg, fg = colors[row['state']]
                body.append(
                    '<tr><td style="padding:5px 8px;">%s</td>'
                    '<td style="padding:5px 8px;">%s</td>'
                    '<td style="padding:5px 8px;">%s</td>'
                    '<td style="padding:5px 8px;text-align:right;">'
                    '%s</td>'
                    '<td style="padding:5px 8px;text-align:right;">'
                    '%s</td>'
                    '<td style="padding:5px 8px;"><span style="'
                    'background:%s;color:%s;padding:0 8px;'
                    'border-radius:9px;">%s</span></td></tr>'
                    % (esc(row['line'].name or ''),
                       esc(row['gl'].code if row['gl'] else '—'),
                       esc(row['budget_line'].name
                           if row['budget_line'] else '—'),
                       '{:,.2f}'.format(row['need']),
                       '{:,.2f}'.format(row['available']),
                       bg, fg, esc(row['verdict'])))
            wizard.line_preview_html = (
                '<table style="width:100%%;border-collapse:collapse;'
                'background:#fff;border:1px solid #e5e7eb;">'
                '<thead><tr style="color:#6b7280;font-size:11px;'
                'text-transform:uppercase;">'
                '<th style="padding:4px 8px;text-align:left;">%s</th>'
                '<th style="padding:4px 8px;text-align:left;">%s</th>'
                '<th style="padding:4px 8px;text-align:left;">%s</th>'
                '<th style="padding:4px 8px;text-align:right;">%s</th>'
                '<th style="padding:4px 8px;text-align:right;">%s</th>'
                '<th style="padding:4px 8px;text-align:left;">%s</th>'
                '</tr></thead><tbody>%s</tbody></table>'
                % (esc(_('Line')), esc(_('GL')),
                   esc(_('Its budget line')), esc(_('Needs')),
                   esc(_('Available')), esc(_('Verdict')),
                   ''.join(body)))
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
            company = self.env.company
            version = self.env['beast.budget.version'].search([
                ('company_id', '=', company.id),
                ('state', '=', 'active')], limit=1)
            if not version:
                wizard.exact_summary = (
                    '<div style="padding:10px 12px;background:#fff3cd;'
                    'color:#856404;border-radius:4px;">%s</div>'
                    % _('No ACTIVE budget version — activate one (ZBUD01).'))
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
        """§7.3/§7.6: the dimensions are confirmed correct but no line
        carries the signature → auto-generate the destination with ZERO
        balance from the signature itself; it is then funded through the
        same-GL transfer. The requester never configures or selects it."""
        self.ensure_one()
        Error = self.env['beast.error.code']
        if not self.gl_account_id:
            Error.raise_error(
                'BUD-001',
                reason=_('The financial signature is incomplete (no GL) — '
                         'the destination budget line cannot be '
                         'materialized.'),
                required_action=_('Set the GL account, then request the '
                                  'transfer.'))
        version = self.env['beast.budget.version'].search([
            ('company_id', '=', self.env.company.id),
            ('state', '=', 'active')], limit=1)
        if not version:
            Error.raise_error(
                'BUD-001',
                reason=_('No ACTIVE budget version exists — the destination '
                         'line has no version to live in.'),
                required_action=_('Activate the fiscal-year budget version '
                                  '(ZBUD01).'))
        line = self.env['beast.budget.line'].create({
            'version_id': version.id,
            'gl_account_id': self.gl_account_id.id,
            'analytic_account_ids_level_1':
                self.analytic_account_ids_level_1.id or False,
            'analytic_account_ids_level_2':
                self.analytic_account_ids_level_2.id or False,
            'amount': 0.0,
        })
        self.env['beast.audit.event'].log(
            line._name, line.id, 'BUD-LINE-AUTOCREATE',
            reason=_('Zero-balance destination "%s" materialized from the '
                     'financial signature for an in-context transfer '
                     '(%s,%s).') % (line.name, self.model_name, self.res_id),
            new_value='0.00')
        self.exact_line_id = line
        return line

    def action_open_transfer(self, source_line=None):
        """Fund the EXACT line (the fixed destination) via a governed
        same-GL transfer; the same transaction then re-checks and reserves
        automatically. The destination is never a choice — only the source
        is. A missing destination is materialized with zero balance."""
        self.ensure_one()
        dest = self.exact_line_id or self._materialize_destination()
        shortfall = max(0.0, (self.amount or 0.0) - dest.available_amount)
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
                'default_amount': shortfall or (self.amount or 0.0),
                'default_recheck_model': self.model_name,
                'default_recheck_res_id': self.res_id,
                'default_recheck_amount': self.amount or 0.0,
                'default_reason': _('Fund the exact budget line for '
                                    'clearance of %s %.2f (%s,%s) — '
                                    'same-GL transfer.')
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
                           'analytic_account_ids_level_2'),
                          ('analytic_account_ids_level_3',
                           'analytic_account_ids_level_3')):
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
                aa3=self.analytic_account_ids_level_3,
                period_date=self.period_date,
                planned_amount=self.fpa_planned_amount or None)
        if self.analytic_account_ids_level_1:
            level_values[1] = self.analytic_account_ids_level_1
        if self.analytic_account_ids_level_2:
            level_values[2] = self.analytic_account_ids_level_2
        if self.analytic_account_ids_level_3:
            level_values[3] = self.analytic_account_ids_level_3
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
            evidence_attachment_id=evidence_id)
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
