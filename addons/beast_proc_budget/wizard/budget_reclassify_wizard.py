# -*- coding: utf-8 -*-
"""Governed RECLASSIFICATION (user ask 2026-07-27, clearance workspace
"Correct Dimensions"): one screen that shows WHICH dimension signatures
already exist (and are funded) under the line's effective GL — pick one
to align the line to it — or edit ALL the line's dimensions directly.

Governance: mandatory reason; the write runs under the Budget-Approver
correction escape (audited PR-DIM-CORRECT per changed value, immediate
re-resolution + stale-reservation flag via the signature-change hook).
Reclassification never moves money — it changes the line's identity so
it resolves to an existing funded budget line; funding gaps stay the
transfer's job."""
from odoo import api, fields, models, _


class BeastBudgetReclassifyWizard(models.TransientModel):
    _name = 'beast.budget.reclassify.wizard'
    _description = 'BEAST PROC Governed Line Reclassification'

    clear_wizard_id = fields.Many2one(
        'beast.budget.clear.wizard', ondelete='cascade')
    line_model = fields.Char(required=True, readonly=True)
    line_res_id = fields.Integer(required=True, readonly=True)
    line_label = fields.Char(string='Line', readonly=True)
    need = fields.Monetary(
        string='Required', currency_field='currency_id', readonly=True)
    currency_id = fields.Many2one(
        'res.currency', default=lambda self: self.env.company.currency_id)
    version_id = fields.Many2one(
        'beast.budget.version', string='Budget Version', readonly=True)
    gl_account_id = fields.Many2one(
        'account.account', string='Effective GL', readonly=True)
    reason = fields.Text(
        help="Why the line reclassifies — mandatory, audited on every "
             "changed value (PR-DIM-CORRECT).")
    locked_summary = fields.Char(
        string='Fixed by configuration', readonly=True,
        help="Dimensions whose value is STATIC in the GL's configuration "
             "(user ruling 2026-07-27): reclassification changes VALUES "
             "only — a config-static assignment can never be overridden "
             "here; change the configuration instead.")
    signature_row_ids = fields.One2many(
        'beast.budget.reclassify.signature', 'wizard_id',
        string='Existing signatures under this GL', readonly=True)
    # the line's CURRENT dimension values — edit ANY of them on this one
    # screen (the canonical relabeler applies business labels / domains
    # and hides disabled dimensions)
    analytic_account_ids_level_1 = fields.Many2one(
        'account.analytic.account', string='Analytic Account 1')
    analytic_account_ids_level_2 = fields.Many2one(
        'account.analytic.account', string='Analytic Account 2')
    analytic_account_ids_level_3 = fields.Many2one(
        'account.analytic.account', string='Analytic Account 3')
    analytic_account_ids_level_4 = fields.Many2one(
        'account.analytic.account', string='Analytic Account 4')
    analytic_account_ids_level_5 = fields.Many2one(
        'account.analytic.account', string='Analytic Account 5')
    analytic_account_ids_level_6 = fields.Many2one(
        'account.analytic.account', string='Analytic Account 6')
    analytic_account_ids_level_7 = fields.Many2one(
        'account.analytic.account', string='Analytic Account 7')
    analytic_account_ids_level_8 = fields.Many2one(
        'account.analytic.account', string='Analytic Account 8')
    analytic_account_ids_level_9 = fields.Many2one(
        'account.analytic.account', string='Analytic Account 9')
    analytic_account_ids_level_10 = fields.Many2one(
        'account.analytic.account', string='Analytic Account 10')

    @api.model
    def fields_view_get(self, view_id=None, view_type='form', toolbar=False,
                        submenu=False):
        res = super().fields_view_get(
            view_id=view_id, view_type=view_type, toolbar=toolbar,
            submenu=submenu)
        if res.get('arch') and 'analytic_account_ids_level_' in res['arch'] \
                and 'beast.fd.dimension' in self.env:
            res['arch'] = self.env['beast.fd.dimension']._beast_relabel_arch(
                res['arch'])
        return res

    def _source_line(self):
        self.ensure_one()
        return self.env[self.line_model].browse(self.line_res_id)

    @api.model
    def open_for_line(self, line, version, gl_account, need=0.0,
                      clear_wizard=None):
        """Build the SAVED wizard (rows + current values populated) and
        return its dialog action — buttons work without the unsaved-form
        save dance."""
        vals = {
            'line_model': line._name,
            'line_res_id': line.id,
            'line_label': line.display_name,
            'need': need,
            'version_id': version.id if version else False,
            'gl_account_id': gl_account.id if gl_account else False,
            'clear_wizard_id': clear_wizard.id if clear_wizard else False,
        }
        for lvl in range(1, 11):
            field = 'analytic_account_ids_level_%d' % lvl
            if field in line._fields and line[field]:
                vals[field] = line[field].id
        wizard = self.create(vals)
        # config STATICS: prefill the fixed values and name them —
        # reclassification changes VALUES only (user ruling 2026-07-27)
        locked = wizard._locked_map()
        if locked:
            AA = self.env['account.analytic.account'].sudo()
            dims = ({d.level_index: d.name for d in self.env[
                'beast.fd.dimension'].sudo().search([])}
                if 'beast.fd.dimension' in self.env else {})
            wizard.write(dict(
                {('analytic_account_ids_level_%d' % lvl): value_id
                 for lvl, value_id in locked.items()},
                locked_summary=' · '.join(
                    '%s: %s' % (dims.get(lvl, lvl),
                                AA.browse(value_id).display_name)
                    for lvl, value_id in sorted(locked.items()))))
        wizard._refresh_signatures()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Reclassify — %s') % line.display_name,
            'res_model': self._name,
            'res_id': wizard.id,
            'view_mode': 'form',
            'target': 'new',
        }

    def _locked_map(self):
        """{level: static value id} — the dimensions the GL's
        configuration FIXES (static assignments): reclassification never
        overrides them (user ruling 2026-07-27: values only)."""
        self.ensure_one()
        if 'beast.fd.rule' not in self.env or not self.gl_account_id:
            return {}
        schema = self.env['beast.fd.rule'].resolve_schema(
            company=self.version_id.company_id or self.env.company,
            gl_account=self.gl_account_id)
        return {lvl: spec['default']
                for lvl, spec in schema['dimensions'].items()
                if spec['applicable'] and spec['default']}

    def _signature_compliant(self, bline):
        """User ruling 2026-07-27: a pickable line must carry the SAME
        dimensional coverage the GL's configuration mandates — mandated
        values present, every value domain-valid, nothing stale on
        non-applicable levels. Without a compliant line, the remedy is
        materialize + governed transfer, never adopting a broken
        identity."""
        if 'beast.fd.rule' not in self.env:
            return True
        Rule = self.env['beast.fd.rule']
        schema = Rule.resolve_schema(
            company=self.version_id.company_id or self.env.company,
            gl_account=self.gl_account_id)
        values = {lvl: bline['analytic_account_ids_level_%d' % lvl]
                  for lvl in range(1, 11)
                  if bline['analytic_account_ids_level_%d' % lvl]}
        return not (Rule.schema_missing(schema, values)
                    or Rule.schema_conflicts(schema, values))

    def _refresh_signatures(self):
        self.ensure_one()
        self.signature_row_ids.unlink()
        if not (self.version_id and self.gl_account_id):
            return
        if self.line_model == 'beast.budget.line':
            # the target IS a budget line (fixing a transfer destination):
            # aligning it to a sibling's signature would DUPLICATE the
            # signature — only the direct editor applies
            return
        Row = self.env['beast.budget.reclassify.signature']
        Line = self.env['beast.budget.line'].sudo()
        key_levels = Line._effective_key_levels(self.gl_account_id)
        dims = ({d.level_index: d.name for d in self.env[
            'beast.fd.dimension'].sudo().search([])}
            if 'beast.fd.dimension' in self.env else {})
        for bline in self.version_id.sudo().line_ids.filtered(
                lambda l: l.gl_account_id == self.gl_account_id
                and self._signature_compliant(l)):
            parts = []
            for lvl in key_levels:
                value = bline['analytic_account_ids_level_%d' % lvl]
                parts.append('%s: %s' % (
                    dims.get(lvl, _('Level %d') % lvl),
                    value.sudo().code or value.sudo().name
                    if value else '—'))
            Row.create({
                'wizard_id': self.id,
                'budget_line_id': bline.id,
                'dims_summary': ' · '.join(parts),
                'available': bline.available_amount,
                'covers': bline.available_amount >= (self.need or 0.0),
            })

    def _assert_reason(self):
        self.ensure_one()
        if not (self.reason or '').strip():
            self.env['beast.error.code'].raise_error(
                'THR-001',
                reason=_('Reclassifying a line\'s financial dimensions '
                         'requires a documented reason (audited on every '
                         'changed value).'),
                required_action=_('Fill the Reason, then apply.'),
                reference=self.line_label)

    def _write_levels(self, level_vals):
        """The ONE governed write: Budget-Approver correction escape,
        reason threaded into the PR-DIM-CORRECT audits, immediate
        re-resolution + stale-reservation flag (signature-change hook).
        For a BUDGET-LINE target (fixing a transfer destination) the PR
        hooks don't exist — the correction audits BUD-DIM-CORRECT here."""
        line = self._source_line()
        old = {f: line[f].display_name or '—' for f in level_vals}
        line.with_context(
            beast_budget_gl_writeback=True,
            beast_dim_correction_reason=self.reason,
        ).write(level_vals)
        if line._name == 'beast.budget.line':
            AA = self.env['account.analytic.account'].sudo()
            self.env['beast.audit.event'].sudo().log(
                line._name, line.id, 'BUD-DIM-CORRECT',
                old_value='; '.join(
                    '%s: %s' % (f.rsplit('_', 1)[1], v)
                    for f, v in old.items()),
                new_value='; '.join(
                    '%s: %s' % (f.rsplit('_', 1)[1],
                                AA.browse(v).display_name if v else '—')
                    for f, v in level_vals.items()),
                reason=_('Budget-line dimension correction by %s — %s')
                % (self.env.user.name, self.reason))
        return line

    def action_apply_manual(self):
        """Apply the screen's dimension values to the line — every
        ENABLED level as shown (hidden/disabled levels stay untouched).
        Config-STATIC dimensions are locked to their configured value;
        the RESULT must satisfy the GL's mandated coverage (missing/
        invalid values block by name)."""
        self.ensure_one()
        self._assert_reason()
        Error = self.env['beast.error.code']
        enabled = (self.env['beast.fd.dimension'].get_enabled(
            self.env.company).mapped('level_index')
            if 'beast.fd.dimension' in self.env else list(range(1, 11)))
        locked = self._locked_map()
        line = self._source_line()
        vals, result_values = {}, {}
        for lvl in enabled:
            field = 'analytic_account_ids_level_%d' % lvl
            if field not in line._fields:
                continue
            new_id = self[field].id or False
            if lvl in locked and new_id != locked[lvl]:
                Error.raise_error(
                    'FD-001',
                    reason=_('dimension level %d is FIXED by the GL\'s '
                             'configuration (static value) — '
                             'reclassification changes VALUES only, '
                             'never a config-static assignment.') % lvl,
                    required_action=_('Keep the configured value, or '
                                      'change the GL configuration '
                                      '(governed) instead.'),
                    owner=_('Finance (Dimension Owner)'),
                    reference=self.line_label)
            if new_id:
                result_values[lvl] = self[field]
            if (line[field].id or False) != new_id:
                vals[field] = new_id
        # the RESULT must carry the GL's mandated coverage (user ruling:
        # signatures without it are never allowed without a transfer/
        # materialization path)
        if 'beast.fd.rule' in self.env and self.gl_account_id:
            Rule = self.env['beast.fd.rule']
            schema = Rule.resolve_schema(
                company=self.version_id.company_id or self.env.company,
                gl_account=self.gl_account_id)
            problems = []
            for spec in Rule.schema_missing(schema, result_values):
                problems.append(_('%s is mandated by the GL and missing')
                                % spec['label'])
            for conflict in Rule.schema_conflicts(schema, result_values):
                label = (conflict['spec'] or {}).get(
                    'label', _('Level %d') % conflict['level'])
                problems.append(_('%s is outside the GL\'s value domain')
                                % label)
            if problems:
                Error.raise_error(
                    'FD-001',
                    reason=_('the reclassified signature does not carry '
                             'GL %s\'s mandated dimensional coverage: '
                             '%s.') % (self.gl_account_id.display_name,
                                       '; '.join(problems)),
                    required_action=_('Complete/correct the values, or '
                                      'materialize the destination and '
                                      'fund it through a governed '
                                      'transfer.'),
                    owner=_('FP&A Reviewer / Budget Approver'),
                    reference=self.line_label)
        if vals:
            self._write_levels(vals)
        if self.clear_wizard_id:
            return self.clear_wizard_id._reopen()
        return {'type': 'ir.actions.act_window_close'}


class BeastBudgetReclassifySignature(models.TransientModel):
    """One EXISTING budget-line signature under the effective GL — pick
    it to align the line's key dimensions to it exactly (empty matches
    empty: extra key values are cleared so the identity truly lands)."""
    _name = 'beast.budget.reclassify.signature'
    _description = 'BEAST PROC Existing Budget Signature Choice'
    _order = 'covers desc, available desc, id'

    wizard_id = fields.Many2one(
        'beast.budget.reclassify.wizard', required=True,
        ondelete='cascade', index=True)
    budget_line_id = fields.Many2one(
        'beast.budget.line', required=True, readonly=True,
        string='Budget Line')
    dims_summary = fields.Char(string='Signature', readonly=True)
    currency_id = fields.Many2one(related='wizard_id.currency_id')
    available = fields.Monetary(
        currency_field='currency_id', readonly=True)
    covers = fields.Boolean(string='Covers Need', readonly=True)

    def action_use_signature(self):
        """Align the LINE to this budget line's key-dimension signature
        (governed write; reason mandatory)."""
        self.ensure_one()
        wizard = self.wizard_id
        wizard._assert_reason()
        Line = self.env['beast.budget.line'].sudo()
        key_levels = Line._effective_key_levels(wizard.gl_account_id)
        line = wizard._source_line()
        vals = {}
        for lvl in key_levels:
            field = 'analytic_account_ids_level_%d' % lvl
            if field not in line._fields:
                continue
            target = self.budget_line_id.sudo()[field].id or False
            if (line[field].id or False) != target:
                vals[field] = target
        if vals:
            wizard._write_levels(vals)
        if wizard.clear_wizard_id:
            return wizard.clear_wizard_id._reopen()
        return {'type': 'ir.actions.act_window_close'}
