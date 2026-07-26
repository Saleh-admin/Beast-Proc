# -*- coding: utf-8 -*-
"""Budget transfers — move budget authority between dimension signatures
WITHIN one GL (TOTAL_AGREED §7.6 / P0.3).

The in-context shortfall remedy: the blocked clearance's exact line is the
FIXED destination; FP&A picks a same-GL SOURCE, the transfer posts, and
the same transaction is automatically re-checked and reserved.

Controls:
* Only the FP&A / Budget Approver role (or a BEAST administrator) executes.
* Same budget version only; a transfer never crosses fiscal years silently.
* Source and destination must carry the SAME GL — different-GL movement is
  a separate Finance process, never this flow.
* Only FREE money moves: source availability (amount minus active
  reservations) must cover the transfer — committed funds never move.
* Row-locked posting; immutable before/after balances; executed transfers
  are frozen (reversal = a new opposite transfer).
* Reason mandatory; both lines and the transfer itself are audited
  (BUD-TRANSFER / BUD-TRANSFER-OUT / BUD-TRANSFER-IN); the automatic
  re-check audits BUD-RECHECK.
"""
from odoo import api, fields, models, _
from odoo.tools import float_compare

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError

TRANSFER_STATES = [
    ('draft', 'Draft'),
    ('done', 'Done'),
    ('cancelled', 'Cancelled'),
]


class BeastBudgetTransfer(models.Model):
    _name = 'beast.budget.transfer'
    _description = 'BEAST PROC Budget Transfer (line to line)'
    _inherit = ['beast.authority.mixin']
    _order = 'id desc'
    _rec_name = 'reference'

    reference = fields.Char(
        readonly=True, copy=False, default=lambda self: _('New'), index=True)
    version_id = fields.Many2one(
        'beast.budget.version', required=True, string='Budget Version',
        # §2.1: default the APPLICABLE active fiscal-year version —
        # displayed and changeable, never an arbitrary first-active pick
        default=lambda self: self.env['beast.budget.version'].search(
            [('company_id', '=', self.env.company.id),
             ('fiscal_year', '=', str(fields.Date.context_today(
                 self).year)),
             ('state', '=', 'active')], limit=1))
    transfer_type = fields.Selection(
        [('standard', 'Standard (same GL)'),
         ('cross_gl', 'Cross-GL (separately governed)')],
        default='standard', required=True,
        help="§5.4: the STANDARD transfer moves budget within ONE GL. A "
             "cross-GL movement is a separately governed class — explicit "
             "opt-in, elevated authority (config key "
             "budget.transfer.cross_gl), evidence, both-side schema "
             "validation, guardian audit. Never silent.")
    evidence_ref = fields.Char(
        string='Evidence Reference',
        help="Cross-GL: the accounting/FP&A review evidence reference "
             "(mandatory for the governed cross-GL class).")
    signature_map_html = fields.Html(
        readonly=True, sanitize=False, string='Signature Mapping',
        help="§5.2: source vs destination signatures mapped by STABLE "
             "dimension identity (code) — Reused / Not applicable / "
             "Required-new / Incompatible per dimension. Derivation is "
             "automatic on every input change; there is no derive "
             "button.")
    company_id = fields.Many2one(
        related='version_id.company_id', store=True, readonly=True)
    currency_id = fields.Many2one(
        related='version_id.currency_id', string='Currency', readonly=True)
    source_line_id = fields.Many2one(
        'beast.budget.line', required=True, string='From Line',
        domain="[('version_id', '=', version_id)]")
    dest_line_id = fields.Many2one(
        'beast.budget.line', string='To Line',
        domain="[('version_id', '=', version_id)]",
        help="The existing exact destination — or leave empty and "
             "MATERIALIZE it in-form (§5.1: the user never leaves the "
             "transfer to configure the destination elsewhere).")
    dest_mode = fields.Selection(
        [('existing', 'Existing exact line'),
         ('materialize', 'Materialize zero-balance destination (§2.4)')],
        default='existing', required=True, string='Destination')
    dest_gl_account_id = fields.Many2one(
        'account.account', string='Destination GL',
        help="Materialize mode: the destination signature's GL — its "
             "schema derives AUTOMATICALLY (§5.3, no derive button); "
             "compatible source values map by stable identity.")
    # destination signature coordinates (materialize mode) — named like
    # the mixin levels so the canonical relabeler applies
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
    source_available = fields.Monetary(
        related='source_line_id.available_amount', readonly=True,
        currency_field='currency_id', string='Source Available')
    dest_available = fields.Monetary(
        related='dest_line_id.available_amount', readonly=True,
        currency_field='currency_id', string='Destination Available')
    amount = fields.Monetary(
        required=True, currency_field='currency_id',
        string='Transfer Amount')
    reason = fields.Text(
        help="Why the budget moves — mandatory at execution, audited.")
    state = fields.Selection(
        TRANSFER_STATES, default='draft', required=True, index=True)
    executed_by_id = fields.Many2one('res.users', readonly=True)
    executed_at = fields.Datetime(readonly=True)
    # immutable posting evidence (§7.6): line budget amounts around the move
    source_before = fields.Monetary(
        readonly=True, currency_field='currency_id',
        string='Source Before')
    source_after = fields.Monetary(
        readonly=True, currency_field='currency_id', string='Source After')
    dest_before = fields.Monetary(
        readonly=True, currency_field='currency_id',
        string='Destination Before')
    dest_after = fields.Monetary(
        readonly=True, currency_field='currency_id',
        string='Destination After')
    # in-context re-check (§7.6): the blocked clearance this transfer funds —
    # after posting, the SAME transaction re-clears automatically against
    # the destination's signature
    recheck_model = fields.Char(
        string='Re-check Model', readonly=True,
        help="Model of the blocked transaction to re-clear after posting.")
    recheck_res_id = fields.Integer(
        string='Re-check Record', readonly=True)
    recheck_amount = fields.Monetary(
        currency_field='currency_id', string='Re-check Amount',
        help="The full clearance amount re-checked after posting "
             "(all-or-nothing, as always).")

    @api.model_create_multi
    def create(self, vals_list):
        Line = self.env['beast.budget.line']
        for vals in vals_list:
            if not vals.get('reference') or vals['reference'] == _('New'):
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'beast.budget.transfer') or _('New')
            # AUTO-CLASSIFY the transfer type from the facts (the class is
            # a fact; the GOVERNANCE — elevated authority + evidence — is
            # what the cross-GL execution demands): records created
            # programmatically never ran the onchange
            if not vals.get('transfer_type'):
                src_gl = (Line.browse(vals['source_line_id']).gl_account_id
                          if vals.get('source_line_id') else False)
                dest_gl = (Line.browse(vals['dest_line_id']).gl_account_id
                           if vals.get('dest_line_id') else False)
                if not dest_gl and vals.get('dest_gl_account_id'):
                    dest_gl = self.env['account.account'].browse(
                        vals['dest_gl_account_id'])
                if src_gl and dest_gl and src_gl != dest_gl:
                    vals['transfer_type'] = 'cross_gl'
        return super().create(vals_list)

    def action_fix_destination_dims(self):
        """User ask 2026-07-27 (BTRF/2026/00012): the §5.2 destination-
        schema block names invalid values but gave no path — this opens
        the governed one-screen dimension editor ON the destination
        budget line (business labels + configured value domains applied),
        so the values can be corrected to domain-valid ones and the
        transfer re-executed."""
        self.ensure_one()
        Error = self.env['beast.error.code']
        if not self.dest_line_id:
            Error.raise_error(
                'BUD-001',
                reason=_('No destination line to correct — pick or '
                         'materialize the destination first.'),
                required_action=_('Set the destination, then correct its '
                                  'dimensions.'),
                reference=self.reference)
        return self.env['beast.budget.reclassify.wizard'].open_for_line(
            self.dest_line_id, self.version_id,
            self.dest_line_id.gl_account_id, need=self.amount)

    @api.model
    def fields_view_get(self, view_id=None, view_type='form', toolbar=False,
                        submenu=False):
        """Business labels + value domains on the destination coordinate
        fields (the canonical relabeler)."""
        res = super().fields_view_get(
            view_id=view_id, view_type=view_type, toolbar=toolbar,
            submenu=submenu)
        if res.get('arch') and 'analytic_account_ids_level_' in res['arch'] \
                and 'beast.fd.dimension' in self.env:
            res['arch'] = self.env['beast.fd.dimension']._beast_relabel_arch(
                res['arch'])
        return res

    def _dest_level_values(self):
        self.ensure_one()
        return {lvl: self['analytic_account_ids_level_%d' % lvl]
                for lvl in range(1, 11)
                if self['analytic_account_ids_level_%d' % lvl]}

    def _signature_mapping(self, source_line, dest_gl, dest_values):
        """§5.2/§5.3: map source → destination by STABLE dimension
        identity (code), never by numeric level. Returns
        (rows, mapped_values): rows are (label, source, destination,
        status) with status Reused / Set / Not applicable / Required-new /
        Incompatible / Open; mapped_values are the destination-valid
        values (a source value is reused ONLY when the destination
        domain permits it — incompatible values are flagged, kept in the
        display, never transported)."""
        Rule = (self.env['beast.fd.rule']
                if 'beast.fd.rule' in self.env else None)
        if Rule is None or not dest_gl:
            return [], {}
        company = self.version_id.company_id or self.env.company
        src_schema = Rule.resolve_schema(
            company=company,
            gl_account=source_line.gl_account_id or None) \
            if source_line else None
        dst_schema = Rule.resolve_schema(company=company,
                                         gl_account=dest_gl)
        src_by_code = (Rule.schema_by_code(src_schema)
                       if src_schema else {})
        rows, mapped = [], {}
        for lvl in sorted(dst_schema['dimensions']):
            spec = dst_schema['dimensions'][lvl]
            code = spec['code']
            src_spec = src_by_code.get(code)
            src_val = False
            if source_line and src_spec and src_spec['applicable']:
                src_val = source_line[
                    'analytic_account_ids_level_%d' % src_spec['level']]
            if not spec['applicable']:
                if src_val:
                    # source-only value: retained in the audit display,
                    # never a destination key (§5.2)
                    rows.append((spec['label'], src_val, False,
                                 'not_applicable'))
                continue
            candidate = dest_values.get(lvl) or src_val
            if candidate:
                if Rule.schema_conflicts(dst_schema, {lvl: candidate}):
                    rows.append((spec['label'], src_val, candidate,
                                 'incompatible'))
                    continue
                mapped[lvl] = candidate
                rows.append((spec['label'], src_val, candidate,
                             'reused' if src_val and candidate == src_val
                             else 'set'))
            elif spec['mandatory']:
                rows.append((spec['label'], False, False, 'required'))
            else:
                rows.append((spec['label'], False, False, 'open'))
        return rows, mapped

    @api.onchange('source_line_id', 'dest_line_id', 'dest_mode',
                  'dest_gl_account_id',
                  'analytic_account_ids_level_1',
                  'analytic_account_ids_level_2',
                  'analytic_account_ids_level_3',
                  'analytic_account_ids_level_4',
                  'analytic_account_ids_level_5',
                  'analytic_account_ids_level_6',
                  'analytic_account_ids_level_7',
                  'analytic_account_ids_level_8',
                  'analytic_account_ids_level_9',
                  'analytic_account_ids_level_10')
    def _onchange_signature_map(self):
        """§5.3 AUTOMATIC destination derivation — on every relevant
        input change (no derive button): resolve the destination schema,
        map compatible source values by stable identity, prefill, flag
        incompatibles, and reuse an existing exact destination when the
        mapped signature already lives on the version."""
        from odoo.tools import html_escape as esc
        status_style = {
            'reused': ('Reused', '#d4edda', '#155724'),
            'set': ('Set', '#d4edda', '#155724'),
            'not_applicable': ('Not applicable', '#e2e3e5', '#41464b'),
            'required': ('Required — new', '#fff3cd', '#856404'),
            'incompatible': ('Incompatible', '#f8d7da', '#721c24'),
            'open': ('Optional — open', '#eef2f7', '#6b7280'),
        }
        for rec in self:
            rec.signature_map_html = False
            dest_gl = (rec.dest_line_id.gl_account_id
                       if rec.dest_mode == 'existing' and rec.dest_line_id
                       else rec.dest_gl_account_id)
            if rec.source_line_id and dest_gl:
                rec.transfer_type = (
                    'cross_gl'
                    if rec.source_line_id.gl_account_id
                    and rec.source_line_id.gl_account_id != dest_gl
                    else 'standard')
            if not dest_gl:
                continue
            dest_values = (
                {lvl: rec.dest_line_id['analytic_account_ids_level_%d'
                                       % lvl]
                 for lvl in range(1, 11)
                 if rec.dest_line_id['analytic_account_ids_level_%d'
                                     % lvl]}
                if rec.dest_mode == 'existing' and rec.dest_line_id
                else rec._dest_level_values())
            rows, mapped = rec._signature_mapping(
                rec.source_line_id, dest_gl, dest_values)
            if rec.dest_mode == 'materialize':
                for lvl, value in mapped.items():
                    field = 'analytic_account_ids_level_%d' % lvl
                    if not rec[field]:
                        rec[field] = value
                # an exact destination already carrying the mapped
                # signature is REUSED, never duplicated (§5.3 step 7)
                if rec.version_id and dest_gl:
                    exact, _why = self.env[
                        'beast.budget.line'].resolve_exact(
                        rec.version_id, gl_account=dest_gl,
                        level_values=mapped or None)
                    if exact is not None:
                        rec.dest_line_id = exact
                        rec.dest_mode = 'existing'
            if not rows:
                continue
            body = []
            for label, src, dst, status in rows:
                text, bg, fg = status_style[status]
                body.append(
                    '<tr><td style="padding:4px 8px;">%s</td>'
                    '<td style="padding:4px 8px;">%s</td>'
                    '<td style="padding:4px 8px;">%s</td>'
                    '<td style="padding:4px 8px;"><span style="background:'
                    '%s;color:%s;padding:0 8px;border-radius:9px;">%s'
                    '</span></td></tr>'
                    % (esc(label),
                       esc(src.display_name if src else '—'),
                       esc(dst.display_name if dst else '—'),
                       bg, fg, esc(text)))
            rec.signature_map_html = (
                '<table style="width:100%%;border-collapse:collapse;'
                'background:#fff;border:1px solid #e5e7eb;">'
                '<thead><tr style="color:#6b7280;font-size:11px;'
                'text-transform:uppercase;">'
                '<th style="padding:4px 8px;text-align:left;">%s</th>'
                '<th style="padding:4px 8px;text-align:left;">%s</th>'
                '<th style="padding:4px 8px;text-align:left;">%s</th>'
                '<th style="padding:4px 8px;text-align:left;">%s</th>'
                '</tr></thead><tbody>%s</tbody></table>'
                % (esc(_('Dimension')), esc(_('Source')),
                   esc(_('Destination')), esc(_('Status')),
                   ''.join(body)))

    def _check_authority(self):
        if not self._beast_user_in_authority(
                'beast_proc_core.group_role_budget_approver',
                param_key='budget.transfer'):
            self.env['beast.error.code'].raise_error(
                'BUD-001',
                reason=_('Budget transfers are an FP&A action: only the '
                         'Budget Approver role (or a BEAST administrator) '
                         'moves budget between lines.'),
                required_action=_('Route the transfer to FP&A.'),
                owner=_('FP&A Reviewer / Budget Approver'))

    def action_execute(self):
        Error = self.env['beast.error.code']
        Audit = self.env['beast.audit.event']
        for rec in self:
            rec._check_authority()
            if rec.state != 'draft':
                Error.raise_error(
                    'BUD-001',
                    reason=_('Transfer %s is already %s — transfers execute '
                             'exactly once.') % (rec.reference, rec.state),
                    reference=rec.reference)
            if rec.dest_mode == 'materialize' and not rec.dest_line_id:
                # §5.1/§2.4: the destination is materialized IN-FORM at
                # zero balance from the mapped signature — the user
                # never leaves the transfer to configure it elsewhere
                rec.dest_line_id = self.env[
                    'beast.budget.line'].materialize_zero_destination(
                    rec.version_id,
                    rec.dest_gl_account_id,
                    level_values=rec._dest_level_values(),
                    context_ref=rec.reference)
            if not rec.dest_line_id:
                Error.raise_error(
                    'BUD-001',
                    reason=_('The transfer has no destination — pick the '
                             'existing exact line or materialize the '
                             'zero-balance destination in-form.'),
                    required_action=_('Set the destination, then '
                                      'execute.'),
                    reference=rec.reference)
            if rec.source_line_id == rec.dest_line_id:
                Error.raise_error(
                    'BUD-001',
                    reason=_('Source and destination are the same budget '
                             'line — nothing to move.'),
                    required_action=_('Pick two different lines.'),
                    reference=rec.reference)
            if (rec.source_line_id.version_id != rec.version_id
                    or rec.dest_line_id.version_id != rec.version_id):
                Error.raise_error(
                    'BUD-001',
                    reason=_('Both lines must belong to budget version %s — '
                             'a transfer never crosses versions.')
                    % rec.version_id.code,
                    reference=rec.reference)
            cross_gl = (rec.source_line_id.gl_account_id
                        != rec.dest_line_id.gl_account_id)
            if cross_gl:
                # §5.4 (refines the S1g ruling — cross-GL movement stays
                # POSSIBLE, but as a SEPARATELY GOVERNED class): explicit
                # opt-in, elevated authority (own config key), evidence,
                # destination re-formed under the destination GL's rules.
                if rec.transfer_type != 'cross_gl':
                    Error.raise_error(
                        'BUD-001',
                        reason=_('Source and destination carry DIFFERENT '
                                 'GLs — cross-GL movement is a '
                                 'SEPARATELY GOVERNED transfer class, '
                                 'never the standard flow.'),
                        required_action=_('Switch the transfer type to '
                                          'Cross-GL (governed): elevated '
                                          'authority, evidence reference '
                                          'and full audit apply.'),
                        owner=_('FP&A Reviewer / Budget Approver'),
                        reference=rec.reference)
                if not self._beast_user_in_authority(
                        'beast_proc_core.group_role_budget_approver',
                        param_key='budget.transfer.cross_gl'):
                    Error.raise_error(
                        'BUD-001',
                        reason=_('Cross-GL transfers demand the ELEVATED '
                                 'authority (config key '
                                 'budget.transfer.cross_gl).'),
                        required_action=_('Route to the configured '
                                          'cross-GL authority.'),
                        owner=_('FP&A Reviewer / Budget Approver'),
                        reference=rec.reference)
                if not (rec.evidence_ref or '').strip():
                    Error.raise_error(
                        'BUD-001',
                        reason=_('Cross-GL transfers require the '
                                 'accounting/FP&A review EVIDENCE '
                                 'reference (§5.4).'),
                        required_action=_('Record the evidence reference '
                                          '(review/approval), then '
                                          'execute.'),
                        reference=rec.reference)
                dest = rec.dest_line_id
                if not dest.gl_account_id:
                    Error.raise_error(
                        'BUD-001',
                        reason=_('A cross-GL transfer needs a GL-keyed '
                                 'destination line — the destination '
                                 'carries none.'),
                        required_action=_('Pick/create the destination '
                                          'under its GL.'),
                        reference=rec.reference)
                # S1g: the destination budget RE-FORMS under the
                # destination GL's dimension rules — every dimension that
                # GL's governed configuration mandates must be set
                mandated = self.env[
                    'beast.budget.line']._gl_mandatory_levels(
                    dest.gl_account_id)
                missing = [
                    name for level, name in sorted(mandated.items())
                    if not dest['analytic_account_ids_level_%d' % level]]
                if missing:
                    Error.raise_error(
                        'BUD-001',
                        reason=_('CROSS-GL transfer: the destination '
                                 'budget re-forms under GL %s, whose '
                                 'configuration mandates %d '
                                 'dimension(s) the destination line '
                                 'does not carry: %s.')
                        % (dest.gl_account_id.display_name,
                           len(missing), ', '.join(missing)),
                        required_action=_('Set the mandated dimension '
                                          'values on the destination '
                                          'budget line per the GL\'s '
                                          'configuration, then '
                                          'execute.'),
                        owner=_('FP&A Reviewer / Budget Approver'),
                        reference=rec.reference)
                # §5.2: destination values must be VALID under the
                # destination GL — a stale/incompatible transported value
                # blocks by name (both sides validated; the source side
                # is immutable evidence and validates by construction)
                if 'beast.fd.rule' in self.env:
                    Rule = self.env['beast.fd.rule']
                    dst_schema = Rule.resolve_schema(
                        company=rec.version_id.company_id,
                        gl_account=dest.gl_account_id)
                    dest_values = {
                        lvl: dest['analytic_account_ids_level_%d' % lvl]
                        for lvl in range(1, 11)
                        if dest['analytic_account_ids_level_%d' % lvl]}
                    conflicts = Rule.schema_conflicts(
                        dst_schema, dest_values)
                    if conflicts:
                        labels = []
                        for conflict in conflicts:
                            spec = conflict['spec'] or {}
                            labels.append('%s (%s)' % (
                                spec.get('label',
                                         _('Level %d')
                                         % conflict['level']),
                                conflict['why']))
                        Error.raise_error(
                            'BUD-001',
                            reason=_('CROSS-GL transfer: destination '
                                     'value(s) conflict with GL %s\'s '
                                     'schema: %s — a value is copied '
                                     'only when valid under the '
                                     'receiving GL.')
                            % (dest.gl_account_id.display_name,
                               ', '.join(labels)),
                            required_action=_('Use "Fix Destination '
                                              'Dimensions" on this '
                                              'transfer to correct the '
                                              'values to the GL\'s '
                                              'configured domains, then '
                                              'execute.'),
                            reference=rec.reference)
            if rec.version_id.state != 'active':
                Error.raise_error(
                    'BUD-001',
                    reason=_('Budget version %s is %s: transfers only move '
                             'money inside the ACTIVE version.')
                    % (rec.version_id.code, rec.version_id.state),
                    required_action=_('Activate the version (ZBUD01) or '
                                      'work in the active one.'),
                    reference=rec.reference)
            rounding = rec.currency_id.rounding or 0.01
            if float_compare(rec.amount, 0.0,
                             precision_rounding=rounding) <= 0:
                Error.raise_error(
                    'BUD-001',
                    reason=_('The transfer amount must be positive.'),
                    reference=rec.reference)
            if not (rec.reason or '').strip():
                Error.raise_error(
                    'THR-001',
                    reason=_('Moving budget between lines requires a '
                             'documented reason.'),
                    required_action=_('State why the budget moves.'),
                    reference=rec.reference)
            # row-lock BOTH lines before reading balances — genuinely
            # parallel transfers/reservations serialize onto this
            # arithmetic (§7.6 atomic, row-locked posting)
            self.env.cr.execute(
                'SELECT id FROM beast_budget_line WHERE id IN %s FOR UPDATE',
                (tuple({rec.source_line_id.id, rec.dest_line_id.id}),))
            rec.source_line_id.invalidate_cache(
                ['amount', 'reserved_amount', 'available_amount'],
                (rec.source_line_id + rec.dest_line_id).ids)
            if float_compare(rec.source_line_id.available_amount, rec.amount,
                             precision_rounding=rounding) < 0:
                Error.raise_error(
                    'BUD-001',
                    reason=_('Only FREE budget moves: line "%s" has %s %.2f '
                             'available (reservations never move) but the '
                             'transfer asks for %s %.2f.')
                    % (rec.source_line_id.name, rec.currency_id.name,
                       rec.source_line_id.available_amount,
                       rec.currency_id.name, rec.amount),
                    required_action=_('Lower the amount or release '
                                      'reservations first.'),
                    reference=rec.reference)
            src_before = rec.source_line_id.amount
            dst_before = rec.dest_line_id.amount
            rec.source_line_id.amount = src_before - rec.amount
            rec.dest_line_id.amount = dst_before + rec.amount
            rec.write({'state': 'done',
                       'executed_by_id': self.env.uid,
                       'executed_at': fields.Datetime.now(),
                       'source_before': src_before,
                       'source_after': src_before - rec.amount,
                       'dest_before': dst_before,
                       'dest_after': dst_before + rec.amount})
            note = _('%s %.2f moved from "%s" to "%s" by %s. Reason: %s') % (
                rec.currency_id.name, rec.amount, rec.source_line_id.name,
                rec.dest_line_id.name, self.env.user.name, rec.reason)
            if cross_gl:
                note += _(' CROSS-GL (governed class): %s -> %s — the '
                          'destination budget re-formed under the '
                          'destination GL\'s mandated dimensions; review '
                          'evidence: %s.') % (
                    rec.source_line_id.gl_account_id.code,
                    rec.dest_line_id.gl_account_id.code,
                    rec.evidence_ref)
            Audit.log(rec._name, rec.id,
                      'BUD-TRANSFER-XGL' if cross_gl else 'BUD-TRANSFER',
                      reason=note, evidence_ref=rec.reference,
                      guardian_flag=cross_gl or None,
                      new_value='done')
            Audit.log(rec.source_line_id._name, rec.source_line_id.id,
                      'BUD-TRANSFER-OUT', reason=note,
                      old_value='%.2f' % src_before,
                      new_value='%.2f' % rec.source_line_id.amount,
                      evidence_ref=rec.reference)
            Audit.log(rec.dest_line_id._name, rec.dest_line_id.id,
                      'BUD-TRANSFER-IN', reason=note,
                      old_value='%.2f' % dst_before,
                      new_value='%.2f' % rec.dest_line_id.amount,
                      evidence_ref=rec.reference)
            rec._recheck_clearance()
        return True

    def _recheck_clearance(self):
        """§7.6: after posting, the SAME blocked transaction re-checks
        automatically and creates its single reservation. The clearance
        coordinates derive from the DESTINATION line — it carries the
        financial signature, so the recheck can never drift to another
        budget. Runs in the posting transaction (atomic); a still-blocked
        recheck audits BUD-RECHECK without voiding the posted transfer."""
        self.ensure_one()
        if not (self.recheck_model and self.recheck_res_id
                and self.recheck_model in self.env):
            return False
        record = self.env[self.recheck_model].browse(self.recheck_res_id)
        if not record.exists():
            return False
        dest = self.dest_line_id
        level_values = {}
        for level in self.env['beast.budget.line']._get_key_levels():
            value = getattr(
                dest, 'analytic_account_ids_level_%d' % level, False)
            if value:
                level_values[level] = value
        amount = self.recheck_amount or 0.0
        Audit = self.env['beast.audit.event']
        try:
            with self.env.cr.savepoint():
                reservation = self.env['beast.budget.reservation'].clear_for(
                    record, amount,
                    gl_account=dest.gl_account_id or None,
                    org_unit_ref=dest.org_unit_ref or None,
                    level_values=level_values or None)
        except BeastProcError as exc:
            Audit.log(
                self.recheck_model, self.recheck_res_id, 'BUD-RECHECK',
                reason=_('Automatic re-check after transfer %s did NOT '
                         'clear: %s') % (self.reference, exc),
                new_value='blocked', evidence_ref=self.reference)
            return False
        # rule 5: the recheck may clear PER LINE — one reservation each
        Audit.log(
            self.recheck_model, self.recheck_res_id, 'BUD-RECHECK',
            reason=_('Automatic re-check after transfer %s cleared '
                     '%d reservation(s) [%s] totalling %s %.2f.')
            % (self.reference, len(reservation),
               ', '.join(reservation.mapped('reference')),
               self.currency_id.name,
               sum(reservation.mapped('amount'))),
            new_value='cleared',
            evidence_ref=', '.join(reservation.mapped('reference'))[:64])
        return reservation

    def write(self, vals):
        """Executed transfers are FROZEN posting evidence (§7.6): the
        immutable before/after balances and coordinates never change; a
        reversal is a NEW transfer in the opposite direction."""
        for rec in self:
            if rec.state == 'done':
                self.env['beast.error.code'].raise_error(
                    'BUD-001',
                    reason=_('Transfer %s is executed — posted transfers '
                             'are immutable evidence.') % rec.reference,
                    required_action=_('Create the opposite transfer to '
                                      'reverse it.'),
                    reference=rec.reference)
        return super().write(vals)

    def action_cancel(self):
        for rec in self:
            if rec.state == 'done':
                self.env['beast.error.code'].raise_error(
                    'BUD-001',
                    reason=_('Transfer %s is executed — an executed transfer '
                             'is reversed by a NEW transfer in the opposite '
                             'direction, never deleted.') % rec.reference,
                    required_action=_('Create the opposite transfer.'),
                    reference=rec.reference)
            rec.state = 'cancelled'
        return True
