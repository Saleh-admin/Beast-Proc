# -*- coding: utf-8 -*-
"""Contract Coverage, Juro Workflow & Signature Gate — flow 9.12 (ZCTR01).

D8 / R-004: the EXISTING Juro integration is CONSUMED, never rebuilt — the
index links ``juro.contract`` records created by the existing webhook
(``wt_juro_contract_webhook``), the gate reads the raw Juro status through
the admin-editable ``beast.juro.status.map``, and the webhook handler is
extended additively (``juro_contract_ext.py``).

THE SIGNATURE GATE (protected invariant — signed contract before PO):
``check_po_gate(pr)`` is the EXACT API Phase 9's PO module consumes; the
caller raises CTR-001 when the gate fails. Fast Track may parallelize the
review work items but can never bypass the gate.

Like the tender/award sub-transactions, the index ``state`` is a plain
selection managed by explicit AUDITED actions + the Juro status sync; the
workflow ENGINE remains the sole state mutator of the PR itself.
"""
import json
import logging

from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)

#: EXACT Ticket §18.2 contract status set.
CONTRACT_STATES = [
    ('assessment', 'Assessment'),
    ('drafting', 'Drafting'),
    ('negotiation', 'Negotiation'),
    ('internal_approval', 'Internal Approval'),
    ('signature', 'Signature'),
    ('signed', 'Signed'),
    ('active', 'Active'),
    ('expired', 'Expired'),
    ('terminated', 'Terminated'),
]

FORMAL_TRIGGERS_PARAM = 'beast_contract.formal_triggers'
FORMAL_TRIGGERS_DEFAULT = '{"amount_sar": 5000000, "duration_months": 12}'
SIMULATION_PARAM = 'beast_contract.juro_simulation'

WORK_ITEM_KINDS = [
    ('draft_new', 'Draft New Contract'),
    ('amendment', 'Amendment'),
    ('sow', 'Statement of Work'),
    ('review_legal', 'Legal Review'),
    ('review_insurance', 'Insurance Review'),
    ('signature', 'Signature'),
]


class BeastContractIndex(models.Model):
    _name = 'beast.contract.index'
    _description = 'BEAST PROC Contract Index (Juro-linked)'
    _inherit = ['beast.transaction.mixin', 'mail.thread']
    _order = 'id desc'
    _rec_name = 'reference'

    reference = fields.Char(readonly=True, copy=False, index=True,
                            help="Assigned from the CTR/ sequence at creation.")
    award_id = fields.Many2one(
        'beast.award', string='Award', ondelete='restrict', index=True,
        tracking=True,
        help="The approved award this contract covers (flow 9.12 entry "
             "criteria: award approved).")
    pr_id = fields.Many2one(
        related='award_id.pr_id', store=True, readonly=True,
        string='Purchase Request')
    vendor_profile_id = fields.Many2one(
        'beast.vendor.profile', string='Vendor', ondelete='restrict',
        index=True)
    juro_contract_id = fields.Many2one(
        'juro.contract', string='Juro Contract', ondelete='restrict',
        index=True, tracking=True,
        help="The EXISTING Juro integration record (webhook-created or "
             "auto-linked by Juro contract id) — consumed, never rebuilt "
             "(D8/R-004).")
    juro_external_ref = fields.Char(
        string='Juro Contract Id', index=True,
        help="The Juro contract id, entered by Legal when known: when the "
             "webhook creates the juro.contract record, the index is "
             "auto-linked by this id.")
    juro_status_raw = fields.Char(
        related='juro_contract_id.status', readonly=True,
        string='Juro Status (raw)')
    juro_internal_url = fields.Char(
        related='juro_contract_id.internal_url', readonly=True,
        string='Juro Link')
    state = fields.Selection(
        CONTRACT_STATES, default='assessment', required=True, index=True,
        tracking=True, copy=False,
        help="EXACT Ticket contract status set — synced from the raw Juro "
             "status through the admin-editable status map, plus manual "
             "audited actions for the pre-Juro stages.")
    kind = fields.Selection([
        ('original', 'Original'),
        ('amendment', 'Amendment'),
    ], default='original', required=True, index=True)
    parent_contract_id = fields.Many2one(
        'beast.contract.index', string='Parent Contract', ondelete='restrict',
        index=True,
        help="Amendments are NEW index rows linked to the parent — the "
             "history is preserved (flow 9.12 AC).")
    amendment_ids = fields.One2many(
        'beast.contract.index', 'parent_contract_id', string='Amendments')

    # --- formal-contract requirement assessment (step 1) ---
    assessment_done = fields.Boolean(
        readonly=True, copy=False,
        help="Set by Assess Requirement — the PO gate treats an index "
             "without a completed assessment as 'contract assessment "
             "missing'.")
    requires_formal_contract = fields.Boolean(
        readonly=True, copy=False, tracking=True)
    trigger_note = fields.Text(
        readonly=True, copy=False,
        help="The trigger basis of the assessment decision (audited "
             "CTR-ASSESS).")
    multi_event = fields.Boolean(
        string='Multi-Event Use',
        help="Formal-contract trigger: the engagement spans multiple events.")
    recurring = fields.Boolean(
        string='Recurring / Renewable',
        help="Formal-contract trigger: recurring or renewable engagement.")
    framework = fields.Boolean(
        string='Framework Agreement',
        help="Formal-contract trigger: framework coverage intended.")
    vendor_request = fields.Boolean(
        string='Vendor Requests Contract',
        help="Formal-contract trigger: the vendor requires a formal contract.")
    legal_determination = fields.Boolean(
        string='Legal Determination',
        help="Formal-contract trigger: Legal determined a formal contract "
             "is required.")

    # --- coverage validation (step 3) ---
    ceiling_amount = fields.Monetary(
        currency_field='currency_id',
        help="Contract ceiling — entered by Legal from the Juro document.")
    date_from = fields.Date(
        string='Coverage From',
        help="Contract validity start — entered by Legal from the Juro "
             "document.")
    date_to = fields.Date(
        string='Coverage To',
        help="Contract validity end — entered by Legal from the Juro "
             "document.")
    currency_id = fields.Many2one(
        'res.currency', required=True,
        default=lambda self: self.env.ref('base.SAR', raise_if_not_found=False)
        or self.env.company.currency_id)
    award_amount = fields.Monetary(
        compute='_compute_award_amount', currency_field='currency_id',
        string='Awarded Amount',
        help="Awarded value covered by this contract (sum of the award "
             "lines; PR estimate when the lines carry no value).")
    coverage_valid = fields.Boolean(readonly=True, copy=False, tracking=True)
    coverage_note = fields.Text(readonly=True, copy=False)

    work_item_ids = fields.One2many(
        'beast.contract.work.item', 'contract_id', string='Work Items')
    juro_simulation_enabled = fields.Boolean(
        compute='_compute_juro_simulation_enabled')
    company_id = fields.Many2one(
        'res.company', default=lambda self: self.env.company)

    # ------------------------------------------------------------------
    # ORM / computes
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('reference'):
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'beast.contract.index') or '/'
        return super().create(vals_list)

    @api.depends('award_id.line_ids.amount', 'award_id.pr_id.amount_total')
    def _compute_award_amount(self):
        for rec in self:
            amount = sum(rec.award_id.line_ids.mapped('amount'))
            rec.award_amount = amount or rec.award_id.pr_id.amount_total or 0.0

    def _compute_juro_simulation_enabled(self):
        enabled = self.env['ir.config_parameter'].sudo().get_param(
            SIMULATION_PARAM) == 'True'
        for rec in self:
            rec.juro_simulation_enabled = enabled

    # ------------------------------------------------------------------
    # Step 1 — formal-contract requirement assessment (config-driven)
    # ------------------------------------------------------------------
    @api.model
    def _get_formal_triggers(self):
        raw = self.env['ir.config_parameter'].sudo().get_param(
            FORMAL_TRIGGERS_PARAM) or FORMAL_TRIGGERS_DEFAULT
        try:
            config = json.loads(raw)
        except ValueError:
            _logger.warning(
                'BEAST PROC: invalid %s JSON %r — falling back to default',
                FORMAL_TRIGGERS_PARAM, raw)
            config = json.loads(FORMAL_TRIGGERS_DEFAULT)
        return config

    def assess_requirement(self):
        """Determine the formal-contract requirement from the configured
        triggers (> SAR 5m / > 12 months by default) + the flag triggers.
        ANY trigger → a formal contract is required. Audited CTR-ASSESS."""
        config = self._get_formal_triggers()
        amount_threshold = float(config.get('amount_sar') or 0)
        duration_threshold = float(config.get('duration_months') or 0)
        flag_labels = [
            ('multi_event', _('multi-event use')),
            ('recurring', _('recurring / renewable')),
            ('framework', _('framework agreement')),
            ('vendor_request', _('vendor requests a contract')),
            ('legal_determination', _('legal determination')),
        ]
        for rec in self:
            triggers = []
            if amount_threshold and rec.award_amount > amount_threshold:
                triggers.append(
                    _('award amount %s SAR exceeds the configured SAR %s '
                      'threshold') % (rec.award_amount, amount_threshold))
            if duration_threshold and rec.date_from and rec.date_to:
                months = (rec.date_to - rec.date_from).days / 30.4375
                if months > duration_threshold:
                    triggers.append(
                        _('engagement duration %.1f months exceeds the '
                          'configured %s-month threshold')
                        % (months, duration_threshold))
            for field, label in flag_labels:
                if rec[field]:
                    triggers.append(label)
            required = bool(triggers)
            note = (_('Formal contract REQUIRED — trigger(s): %s.')
                    % '; '.join(triggers) if required
                    else _('No formal contract required: none of the '
                           'configured triggers (%s) applies.')
                    % ', '.join([_('amount > SAR %s') % amount_threshold,
                                 _('duration > %s months')
                                 % duration_threshold]
                                + [l for _f, l in flag_labels]))
            rec.write({
                'assessment_done': True,
                'requires_formal_contract': required,
                'trigger_note': note,
            })
            rec.beast_audit(
                'CTR-ASSESS',
                new_value='required' if required else 'not-required',
                reason=note)
        return True

    # ------------------------------------------------------------------
    # Step 3 — coverage validation (exact, not keyword-only)
    # ------------------------------------------------------------------
    def validate_coverage(self):
        """Entity/vendor legal name, dates and ceiling checks. Failures are
        recorded on ``coverage_note`` and drop ``coverage_valid`` — the PO
        gate then fails (the caller raises CTR-001). Audited CTR-COVERAGE."""
        today = fields.Date.context_today(self)
        for rec in self:
            notes, ok = [], True
            juro = rec.juro_contract_id
            if not juro:
                ok = False
                notes.append(_('FAIL: no Juro contract is linked.'))
            else:
                vendor_name = (rec.vendor_profile_id.partner_id.display_name
                               or '').strip()
                if not vendor_name:
                    ok = False
                    notes.append(_('FAIL: the index has no vendor to match '
                                   'the legal name against.'))
                elif vendor_name.lower() in (juro.name or '').lower():
                    notes.append(
                        _('OK: vendor legal name "%s" appears in the Juro '
                          'contract name "%s" (fuzzy contains check — '
                          'Legal must confirm the exact registered legal '
                          'name).') % (vendor_name, juro.name))
                else:
                    ok = False
                    notes.append(
                        _('FAIL: vendor legal name "%s" does not match the '
                          'Juro contract name "%s" — coverage must be '
                          'exact, not keyword-only.')
                        % (vendor_name, juro.name or ''))
            if not rec.date_from or not rec.date_to:
                ok = False
                notes.append(_('FAIL: coverage dates are not recorded '
                               '(entered by Legal from the Juro document).'))
            elif not (rec.date_from <= today <= rec.date_to):
                ok = False
                notes.append(
                    _('FAIL: today (%s) is outside the contract validity '
                      '%s → %s.') % (today, rec.date_from, rec.date_to))
            else:
                notes.append(_('OK: today is within the contract validity '
                               '%s → %s.') % (rec.date_from, rec.date_to))
            if not rec.ceiling_amount:
                ok = False
                notes.append(_('FAIL: no contract ceiling is recorded.'))
            elif rec.award_amount > rec.ceiling_amount:
                ok = False
                notes.append(
                    _('FAIL: award amount %s exceeds the contract ceiling '
                      '%s.') % (rec.award_amount, rec.ceiling_amount))
            else:
                notes.append(_('OK: award amount %s is within the ceiling '
                               '%s.') % (rec.award_amount,
                                         rec.ceiling_amount))
            rec.write({'coverage_valid': ok,
                       'coverage_note': '\n'.join(notes)})
            rec.beast_audit(
                'CTR-COVERAGE',
                new_value='valid' if ok else 'invalid',
                reason='\n'.join(notes))
        return True

    # ------------------------------------------------------------------
    # Manual pre-Juro stage actions (audited; Juro sync owns the rest)
    # ------------------------------------------------------------------
    def _set_state(self, new_state, why):
        for rec in self:
            old = rec.state
            if old == new_state:
                continue
            rec.write({'state': new_state})
            rec.beast_audit('CTR-STATE', old_value=old, new_value=new_state,
                            reason=why)
        return True

    def action_mark_drafting(self):
        return self._set_state('drafting', _('Drafting started (manual).'))

    def action_mark_negotiation(self):
        return self._set_state('negotiation', _('Negotiation started (manual).'))

    def action_mark_internal_approval(self):
        return self._set_state('internal_approval',
                               _('Internal approval started (manual).'))

    def action_mark_signature(self):
        return self._set_state('signature',
                               _('Sent for signature (manual).'))

    # ------------------------------------------------------------------
    # Amendments — NEW index rows linked to the parent (history preserved)
    # ------------------------------------------------------------------
    def action_create_amendment(self):
        self.ensure_one()
        amendment = self.create({
            'award_id': self.award_id.id,
            'vendor_profile_id': self.vendor_profile_id.id,
            'parent_contract_id': self.id,
            'kind': 'amendment',
            'currency_id': self.currency_id.id,
        })
        self.beast_audit(
            'CTR-AMEND', new_value=amendment.reference,
            reason=_('Amendment %s created — linked to parent %s (history '
                     'preserved).') % (amendment.reference, self.reference))
        return {
            'type': 'ir.actions.act_window',
            'res_model': self._name,
            'res_id': amendment.id,
            'view_mode': 'form',
        }

    # ------------------------------------------------------------------
    # Juro status sync (consumed by juro_contract_ext — additive, R-004)
    # ------------------------------------------------------------------
    def _sync_from_juro(self):
        """Remap the linked juro.contract raw status onto the Ticket
        contract status through ``beast.juro.status.map``. Unmapped raw
        statuses keep the current state (audited CTR-STATUS-UNMAPPED);
        newly signed contracts complete their signature work items."""
        Map = self.env['beast.juro.status.map'].sudo()
        for rec in self.sudo():
            juro = rec.juro_contract_id
            if not juro:
                continue
            raw = (juro.status or '').strip()
            row = Map.search([('juro_status', '=', raw)], limit=1)
            event = self.env['beast.integration.event'].sudo().log_event(
                'juro.sync',
                'juro:%s:%s:%s' % (juro.contract_id, rec.id, raw),
                'Juro', direction='in',
                payload={'contract_id': juro.contract_id, 'status': raw},
                model_name='beast.contract.index', res_id=rec.id)
            if not row:
                if event.state == 'queued':
                    event.mark_failed(
                        _('Juro raw status %r has no row in the status '
                          'map (ZCTR01)') % raw)
                rec.beast_audit(
                    'CTR-STATUS-UNMAPPED', new_value=raw,
                    reason=_('Juro raw status %r has no row in the status '
                             'map (ZCTR01 configuration) — the contract '
                             'state is kept at %s.') % (raw, rec.state))
                continue
            if event.state == 'queued':
                event.mark_sent(response_meta=_('status mapped'))
            old = rec.state
            newly_signed = row.is_signed and old not in ('signed', 'active')
            if row.beast_state != old:
                rec.write({'state': row.beast_state})
                rec.beast_audit(
                    'CTR-STATUS-SYNC', old_value=old,
                    new_value=row.beast_state,
                    reason=_('Synced from Juro raw status %r (contract %s).')
                           % (raw, juro.contract_id))
            if newly_signed:
                items = rec.work_item_ids.filtered(
                    lambda w: w.kind == 'signature' and w.state == 'open')
                if items:
                    items.write({'state': 'done',
                                 'evidence_ref': juro.contract_id})
                rec.message_post(body=_(
                    'Juro contract %s reached a SIGNED status (%s) — the '
                    'signature gate for this contract is now satisfied '
                    '(subject to coverage validity).')
                    % (juro.contract_id, raw))
        return True

    # ------------------------------------------------------------------
    # SIMULATED mode (directive 9): local E2E without Juro credentials
    # ------------------------------------------------------------------
    def action_simulate_juro_signature(self):
        """SIMULATED signature: creates/updates a juro.contract row with
        status SIGNED and runs the normal sync path. Available ONLY while
        ``beast_contract.juro_simulation`` is 'True' (never in production).
        Audited INT-SIMULATED."""
        self.ensure_one()
        if self.env['ir.config_parameter'].sudo().get_param(
                SIMULATION_PARAM) != 'True':
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Juro simulation is disabled '
                         '(%s is not "True").') % SIMULATION_PARAM,
                required_action=_('Use the real Juro workflow; simulation '
                                  'is a non-production aid only.'),
                owner=_('System Administrator'),
                reference=self.reference)
        vendor_name = (self.vendor_profile_id.partner_id.display_name
                       or self.reference)
        if self.juro_contract_id:
            # the additive juro.contract.write override runs the sync
            self.juro_contract_id.sudo().write({'status': 'SIGNED'})
        else:
            juro = self.env['juro.contract'].sudo().create({
                'name': vendor_name,
                'contract_id': self.juro_external_ref
                or 'SIM-%s' % (self.reference or self.id),
                'status': 'SIGNED',
            })
            if not self.juro_contract_id:  # not auto-linked by external ref
                self.write({'juro_contract_id': juro.id})
                self._sync_from_juro()
        self.beast_audit(
            'INT-SIMULATED', new_value='SIGNED', guardian_flag=False,
            reason=_('SIMULATED Juro signature (no external call): '
                     'juro.contract %s set to SIGNED and synced. '
                     'Non-production aid — %s must be False in production.')
                   % (self.juro_contract_id.contract_id, SIMULATION_PARAM))
        return True

    # ------------------------------------------------------------------
    # THE SIGNATURE GATE — Phase 9's PO module consumes EXACTLY this API
    # ------------------------------------------------------------------
    @api.model
    def check_po_gate(self, pr):
        """Signed-contract-before-PO gate (protected invariant).

        :param pr: a ``beast.proc.request`` record
        :returns: ``(ok: bool, reason: str)`` — the CALLER raises CTR-001
                  on ``ok == False``. Every call is audited CTR-GATE-CHECK.
        """
        indexes = self.sudo().search([('pr_id', '=', pr.id)])

        def _finish(ok, reason, index=None):
            model, res_id = ((index._name, index.id) if index
                             else (pr._name, pr.id))
            self.env['beast.audit.event'].log(
                model, res_id, 'CTR-GATE-CHECK',
                new_value='PASS' if ok else 'FAIL', reason=reason)
            return ok, reason

        if not indexes:
            return _finish(False, _(
                'contract assessment missing — no contract index exists '
                'for PR %s (flow 9.12 step 1 has not run).') % pr.reference)
        assessed = indexes.filtered('assessment_done')
        if not assessed:
            return _finish(False, _(
                'contract assessment missing — the formal-contract '
                'requirement assessment has not been completed on %s.')
                % ', '.join(indexes.mapped('reference')),
                index=indexes[:1])
        required = assessed.filtered('requires_formal_contract')
        if not required:
            index = assessed[:1]
            reason = _('no formal contract required — recorded (assessment '
                       'on %s: %s).') % (index.reference,
                                         index.trigger_note or '-')
            self.env['beast.audit.event'].log(
                index._name, index.id, 'CTR-GATE-PASS', reason=reason)
            return _finish(True, reason, index=index)
        Map = self.env['beast.juro.status.map'].sudo()
        failures = []
        for idx in required:
            juro = idx.juro_contract_id
            if not juro:
                failures.append(
                    _('%s: a formal contract is required but no Juro '
                      'contract is linked') % idx.reference)
                continue
            raw = (juro.status or '').strip()
            row = Map.search([('juro_status', '=', raw)], limit=1)
            if not row:
                failures.append(
                    _('%s: Juro status %r is not mapped in the status map '
                      '— signed status cannot be confirmed')
                    % (idx.reference, raw))
            elif not row.is_signed:
                failures.append(
                    _('%s: Juro status %r maps to "%s", which is not a '
                      'signed status') % (idx.reference, raw,
                                          row.beast_state))
            if not idx.coverage_valid:
                failures.append(
                    _('%s: coverage is not valid (%s)')
                    % (idx.reference,
                       idx.coverage_note or _('coverage never validated')))
        if failures:
            return _finish(False, _(
                'PO remains blocked until the required contract is signed '
                'with valid coverage: %s.') % '; '.join(failures),
                index=required[:1])
        return _finish(True, _(
            'signed contract coverage confirmed for %s — the signature '
            'gate passes.') % ', '.join(required.mapped('reference')),
            index=required[:1])


class BeastContractWorkItem(models.Model):
    _name = 'beast.contract.work.item'
    _description = 'BEAST PROC Contract Work Item'
    _order = 'contract_id, id'

    contract_id = fields.Many2one(
        'beast.contract.index', required=True, ondelete='cascade',
        index=True)
    name = fields.Char(required=True)
    kind = fields.Selection(WORK_ITEM_KINDS, required=True,
                            default='draft_new')
    assignee_group = fields.Char(
        string='Assignee Role (group XML id)',
        help="res.groups XML id of the owning role (a role, never a named "
             "user — Ticket §11.5), e.g. "
             "beast_proc_core.group_role_legal_contract_manager. Creates "
             "the role's beast.task worklist entry.")
    deadline = fields.Datetime(
        help="SLA deadline of the work item (drives the beast.task entry).")
    state = fields.Selection([
        ('open', 'Open'),
        ('done', 'Done'),
    ], default='open', required=True, index=True)
    evidence_ref = fields.Char(
        help="Evidence reference completing the item (document / Juro id).")

    @api.model_create_multi
    def create(self, vals_list):
        items = super().create(vals_list)
        Task = self.env['beast.task'].sudo()
        for item in items:
            group = item.assignee_group and self.env.ref(
                item.assignee_group, raise_if_not_found=False)
            Task.create({
                'name': _('Contract work item — %s (%s)')
                        % (item.name, item.contract_id.reference),
                'model_name': item.contract_id._name,
                'res_id': item.contract_id.id,
                'role_group_id': group and group.id or False,
                'deadline': item.deadline,
            })
            item.contract_id.beast_audit(
                'CTR-WORKITEM', new_value=item.kind,
                reason=_('Work item "%s" (%s) created — assignee role %s, '
                         'deadline %s.')
                       % (item.name, item.kind, item.assignee_group or '-',
                          item.deadline or '-'))
        return items

    def action_mark_done(self):
        for item in self:
            if item.state == 'done':
                continue
            item.write({'state': 'done'})
            item.contract_id.beast_audit(
                'CTR-WORKITEM-DONE', new_value=item.kind,
                reason=_('Work item "%s" completed (evidence: %s).')
                       % (item.name, item.evidence_ref or '-'))
        return True


class BeastJuroStatusMap(models.Model):
    """Admin-editable mapping of the RAW Juro webhook status strings onto
    the Ticket contract status set (ZCTR01 configuration block)."""
    _name = 'beast.juro.status.map'
    _description = 'BEAST PROC Juro Status Map'
    _order = 'juro_status'
    _rec_name = 'juro_status'

    juro_status = fields.Char(
        required=True, index=True,
        help="The RAW juro.contract.status string sent by the webhook.")
    beast_state = fields.Selection(
        CONTRACT_STATES, required=True, string='Contract Status')
    is_signed = fields.Boolean(
        help="True when this raw status satisfies the signed-contract-"
             "before-PO gate.")

    _sql_constraints = [
        ('juro_status_uniq', 'unique(juro_status)',
         'Each raw Juro status maps to exactly one contract status.'),
    ]
