# -*- coding: utf-8 -*-
"""Funding clearance wizard (ZFUND01, flow 9.3).

The wizard is a thin UI shell over the transactional API
``beast.budget.reservation.clear_for()`` — it collects the external
reference + attestation (external mode) and delegates everything else
(mode resolution, matching, all-or-nothing check, duplicate guard, audit)
to the engine, so both entry points behave identically.
"""
from odoo import api, fields, models, _


class BeastBudgetClearWizard(models.TransientModel):
    _name = 'beast.budget.clear.wizard'
    _description = 'BEAST PROC Budget Clearance Wizard'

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
    candidate_summary = fields.Text(
        readonly=True, string='Eligible Lines (scored)',
        help="Transparent match ranking (F.11): the top line is the "
             "recommendation; picking another one is a logged override "
             "with a mandatory reason.")
    override_line_id = fields.Many2one(
        'beast.budget.line', string='Select Another Line',
        help="Overrides the recommended line — requires a reason; the "
             "override is audited (BUD-LINE-OVERRIDE).")
    override_reason = fields.Text(string='Override Reason')

    @api.onchange('gl_account_id', 'analytic_account_ids_level_1',
                  'analytic_account_ids_level_2', 'amount')
    def _onchange_rank_candidates(self):
        for wizard in self:
            wizard.candidate_summary = False
            if wizard.mode != 'internal':
                continue
            company = self.env.company
            version = self.env['beast.budget.version'].search([
                ('company_id', '=', company.id),
                ('state', '=', 'active')], limit=1)
            if not version:
                wizard.candidate_summary = _(
                    'No ACTIVE budget version — activate one (ZBUD01).')
                continue
            level_values = {}
            if wizard.analytic_account_ids_level_1:
                level_values[1] = wizard.analytic_account_ids_level_1
            if wizard.analytic_account_ids_level_2:
                level_values[2] = wizard.analytic_account_ids_level_2
            ranked = self.env['beast.budget.line'].rank_candidates(
                version, gl_account=wizard.gl_account_id or None,
                level_values=level_values or None,
                amount=wizard.amount or 0.0)
            if not ranked:
                wizard.candidate_summary = _(
                    'No eligible budget line matches these coordinates.')
                continue
            lines = [_('RECOMMENDED: %s — score %.0f (%s)')
                     % (ranked[0][0].name, ranked[0][1], ranked[0][2])]
            for line, score, note in ranked[1:5]:
                lines.append('%s — score %.0f (%s)' % (line.name, score,
                                                       note))
            wizard.candidate_summary = chr(10).join(lines)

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

    def action_clear(self):
        self.ensure_one()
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
