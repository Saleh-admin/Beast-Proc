# -*- coding: utf-8 -*-
"""Emergency Fast Track (Ticket §10.1/§10.4, Spec v3 §8, ZFAST01).

A Fast Track lets an authorized user move a governed transaction directly to
a permitted downstream stage — but it must NEVER be silent: justification,
evidence, expiry, residual actions and a Guardian assignment are mandatory,
every affected stage stamps its own immutable event, and protected stages
remain unskippable because the workflow ENGINE enforces that invariant
(``beast.workflow.instance.skip_to`` — never reimplemented here).
"""
from odoo import api, fields, models, _

FT_STATES = [
    ('draft', 'Draft'),
    ('pending_approval', 'Pending Approval'),
    ('approved', 'Approved'),
    ('active', 'Active'),
    ('expired', 'Expired'),
    ('post_use_review', 'Post-Use Review'),
    ('closed', 'Closed'),
    ('rejected', 'Rejected'),
]

APPROVAL_SLA_PARAM = 'beast_fasttrack.approval_sla_hours'
APPROVAL_SLA_DEFAULT = 8.0

#: Stages where the vendor gets identified/selected — a Fast Track may
#: compress this cycle but never remove the universal pick-a-vendor floor
#: (emergency redesign: skipping past these requires ≥1 identified vendor).
VENDOR_SELECTION_STAGES = ('sourcing', 'tendering', 'bidding', 'evaluation')


class BeastFastTrack(models.Model):
    _name = 'beast.fasttrack'
    _description = 'BEAST PROC Emergency Fast Track'
    _inherit = ['beast.transaction.mixin', 'mail.thread', 'mail.activity.mixin']
    _order = 'id desc'
    _rec_name = 'reference'

    reference = fields.Char(
        default=lambda self: _('New'), readonly=True, copy=False, index=True)
    model_name = fields.Char(
        string='Transaction Model', required=True, index=True,
        help="Model of the transaction being accelerated (e.g. the PR).")
    res_id = fields.Integer(string='Transaction Record', required=True, index=True)
    requested_by_id = fields.Many2one(
        'res.users', string='Requested By', required=True, readonly=True,
        default=lambda self: self.env.uid, index=True)
    state = fields.Selection(
        FT_STATES, default='draft', required=True, tracking=True, index=True)
    justification = fields.Text(
        string='Reason / Business Urgency',
        help="Mandatory business urgency — no Fast Track completes without a reason "
             "and audit record (Ticket 10.4).")
    evidence_document_id = fields.Many2one(
        'beast.document', string='Evidence',
        help="Controlled evidence document — mandatory before submission (ATT-001).")
    declaration = fields.Boolean(
        string='Regularization Declaration',
        help="D10: the requester declares the emergency and commits to regularize "
             "all skipped controls via the residual actions.")
    action_plan = fields.Text(
        string='Action Plan',
        help="Which stages will be skipped / parallelized and how the route is restored.")
    target_stage_code = fields.Char(
        string='Target Stage',
        help="Stage code the workflow engine will skip to. Protected stages can never "
             "be crossed — the engine refuses, even with an approved Fast Track.")
    expiry_datetime = fields.Datetime(
        string='Expiry',
        help="Temporary authority always expires; the expiry cron closes it down.")
    residual_action_ids = fields.One2many(
        'beast.fasttrack.residual', 'fasttrack_id', string='Residual Actions')
    guardian_rule_id = fields.Many2one(
        'beast.guardian.rule', string='Guardian Assignment',
        help="1–3 named Guardians alerted simultaneously on activation.")
    approved_by_id = fields.Many2one('res.users', string='Approved By', readonly=True)
    approved_at = fields.Datetime(readonly=True)
    guardian_alert_ids = fields.One2many(
        'beast.guardian.alert', 'fasttrack_id', string='Guardian Alerts', readonly=True)
    guardian_ack_satisfied = fields.Boolean(
        compute='_compute_guardian_ack_satisfied',
        help="Merge plan 7.2: the rule's ack_mode decides — any one / "
             "the lead / all alerted guardians acknowledged.")
    original_route_snapshot = fields.Text(
        readonly=True, copy=False,
        help="The governed record's FULL stage route (and the position "
             "at approval) frozen when the Fast Track approves — the "
             "restoration reference (merge plan 7.2).")
    route_simulation_html = fields.Html(
        readonly=True, copy=False, sanitize=False,
        string='Route Simulation',
        help="Simulate Route: which stages the requested skip crosses, "
             "which are PROTECTED (the engine will refuse), and what "
             "residual actions the plan must cover.")

    @api.depends('guardian_alert_ids.state',
                 'guardian_alert_ids.guardian_user_id')
    def _compute_guardian_ack_satisfied(self):
        for rec in self:
            alerts = rec.guardian_alert_ids
            acked = alerts.filtered(lambda a: a.state == 'acknowledged')
            mode = rec.guardian_rule_id.ack_mode or 'any'
            if not alerts:
                rec.guardian_ack_satisfied = False
            elif mode == 'all':
                rec.guardian_ack_satisfied = len(acked) == len(alerts)
            elif mode == 'lead':
                lead = rec.guardian_rule_id.lead_guardian_id
                rec.guardian_ack_satisfied = bool(acked.filtered(
                    lambda a: a.guardian_user_id == lead))
            else:
                rec.guardian_ack_satisfied = bool(acked)

    def action_simulate_route(self):
        """Merge plan 7.2: READ-ONLY skip preview — nothing moves."""
        from odoo.tools import html_escape as esc
        for rec in self:
            instance = rec.model_name in self.env \
                and rec._target_instance()
            if not instance:
                rec.route_simulation_html = (
                    '<p class="text-muted">%s</p>'
                    % _('No running workflow instance — nothing to '
                        'simulate.'))
                continue
            stages = instance.workflow_id.stage_ids.sorted('sequence')
            current = instance.current_stage_id
            target = stages.filtered(
                lambda s: s.code == rec.target_stage_code)[:1]
            rows = []
            for stage in stages:
                if current and stage.sequence <= current.sequence:
                    status = _('done/current')
                elif target and stage.sequence < target.sequence:
                    status = _('PROTECTED — engine refuses') \
                        if stage.protected else _('would be SKIPPED')
                elif target and stage.sequence == target.sequence:
                    status = _('TARGET')
                else:
                    status = _('unchanged')
                rows.append('<tr><td>%s</td><td>%s</td><td>%s</td></tr>'
                            % (stage.sequence, esc(stage.name),
                               esc(status)))
            blocked = target and any(
                s.protected for s in stages.filtered(
                    lambda s: current and target
                    and s.sequence > current.sequence
                    and s.sequence < target.sequence))
            rec.route_simulation_html = (
                '<p>%s</p><table class="table table-sm table-striped">'
                '<thead><tr><th>%s</th><th>%s</th><th>%s</th></tr>'
                '</thead><tbody>%s</tbody></table>'
                % (blocked
                   and _('<b>The requested skip crosses a PROTECTED '
                         'stage — the engine will refuse it.</b>')
                   or _('The requested skip is engine-admissible; every '
                        'skipped control needs a residual action.'),
                   _('Seq'), _('Stage'), _('Simulated outcome'),
                   ''.join(rows)))
            rec.beast_audit(
                'FT-SIMULATE',
                reason=_('Route simulated by %s (target %s) — read-only.')
                       % (self.env.user.name, rec.target_stage_code))
        return True

    def _snapshot_original_route(self):
        import json as json_lib
        for rec in self:
            instance = rec.model_name in self.env \
                and rec._target_instance()
            if not instance:
                continue
            rec.write({'original_route_snapshot': json_lib.dumps({
                'workflow': instance.workflow_id.code,
                'current': instance.current_stage_id.code,
                'stages': [{'sequence': s.sequence, 'code': s.code,
                            'protected': s.protected}
                           for s in instance.workflow_id.stage_ids.sorted(
                               'sequence')],
            })})
    reject_reason = fields.Text(
        help="Mandatory reason recorded when the approver rejects the Fast Track.")
    review_outcome = fields.Text(
        string='Post-Use Review Outcome',
        help="Guardian's post-use review conclusion (mandatory at close).")
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    # ------------------------------------------------------------------
    # Plumbing
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('reference') or vals['reference'] == _('New'):
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'beast.fasttrack') or _('New')
        return super().create(vals_list)

    def write(self, vals):
        """Own-draft guard: while draft / pending approval, only the requester,
        the (config-first) Fast-Track edit authority or a BEAST administrator
        may modify."""
        if not self.env.su:
            privileged = self._beast_user_in_authority(
                'beast_proc_core.group_role_head_procurement',
                param_key='fasttrack.edit')
            for rec in self:
                if (rec.state in ('draft', 'pending_approval') and not privileged
                        and rec.requested_by_id.id != self.env.uid):
                    self.env['beast.error.code'].raise_error(
                        'APR-001',
                        reason=_('Only the requester or the Head of Procurement may '
                                 'modify a Fast Track in draft / pending approval.'),
                        required_action=_('Ask the requester to amend their own request.'),
                        owner=_('Emergency Fast Track User'),
                        reference=rec.reference)
        return super().write(vals)

    def target_record(self):
        """The transaction being accelerated."""
        self.ensure_one()
        if not self.model_name or self.model_name not in self.env:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Fast Track %s does not reference a valid transaction model.')
                       % self.reference,
                required_action=_('Set the accelerated transaction before executing.'),
                reference=self.reference)
        return self.env[self.model_name].browse(self.res_id)

    def _target_instance(self):
        """Running workflow instance of the target (mixin field when the target
        inherits the transaction mixin, engine search otherwise)."""
        self.ensure_one()
        target = self.target_record()
        if 'beast_instance_id' in target._fields and target.beast_instance_id:
            return target.beast_instance_id
        return self.env['beast.workflow.instance'].search([
            ('model_name', '=', self.model_name),
            ('res_id', '=', self.res_id),
        ], order='id desc', limit=1)

    def _alert_guardians_activity(self, summary, note):
        """Warning activity to every Guardian of the linked rule (never silent)."""
        self.ensure_one()
        warning_type = self.env.ref('mail.mail_activity_data_warning')
        ft_model_id = self.env['ir.model']._get_id('beast.fasttrack')
        for user in self.guardian_rule_id.guardian_user_ids:
            self.env['mail.activity'].sudo().create({
                'res_model_id': ft_model_id,
                'res_id': self.id,
                'activity_type_id': warning_type.id,
                'user_id': user.id,
                'summary': summary,
                'note': note,
            })

    # ------------------------------------------------------------------
    # EPA recommendation (req 9): the routing engine also recommends
    # Emergency Procurement automatically. Configurable, transparent —
    # the requester may still raise it manually; Procurement approves.
    # ------------------------------------------------------------------
    @api.model
    def recommend_for(self, record):
        """Return {'recommended': bool, 'basis': str} for a transaction
        (typically a PR). Reads generic attributes via getattr so this stays
        free of an upward module dependency (fast-track targets records
        generically)."""
        icp = self.env['ir.config_parameter'].sudo()
        lead_days = int(icp.get_param(
            'beast_fasttrack.epa_lead_days', '7') or 0)
        amount_threshold = float(icp.get_param(
            'beast_fasttrack.epa_amount_threshold', '0') or 0)
        critical = [c.strip().lower() for c in (icp.get_param(
            'beast_fasttrack.epa_critical_categories', '') or '').split(',')
            if c.strip()]
        reasons = []
        today = fields.Date.context_today(self)
        need_date = getattr(record, 'need_date', False)
        if need_date and lead_days and (need_date - today).days <= lead_days:
            reasons.append(_(
                'Need-by date %s is within the %s-day emergency lead '
                'window.') % (need_date, lead_days))
        event = getattr(record, 'event_id', False)
        if event and getattr(event, 'state', False) == 'active':
            reasons.append(_('The linked event %s is already active.')
                           % event.display_name)
        amount = getattr(record, 'amount_total', 0.0) or 0.0
        if amount_threshold and amount >= amount_threshold:
            reasons.append(_('Amount %.2f meets/exceeds the emergency '
                             'threshold %.2f.') % (amount, amount_threshold))
        if getattr(record, 'business_continuity', False):
            reasons.append(_('Business-continuity-critical requirement '
                             'flagged.'))
        if critical:
            cats = set()
            for line in getattr(record, 'line_ids', []):
                item = getattr(line, 'catalogue_item_id', False)
                if item and item.category:
                    cats.add(item.category.lower())
            hit = cats & set(critical)
            if hit:
                reasons.append(_('Critical operational category: %s.')
                               % ', '.join(sorted(hit)))
        return {
            'recommended': bool(reasons),
            'basis': '\n'.join(reasons) if reasons else _(
                'No emergency indicators — the standard route applies.'),
        }

    # ------------------------------------------------------------------
    # Lifecycle — submit
    # ------------------------------------------------------------------
    def action_submit(self):
        for rec in self:
            if rec.state != 'draft':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Only a draft Fast Track can be submitted.'),
                    reference=rec.reference)
            if not rec.justification:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('A Fast Track requires a mandatory reason / business urgency.'),
                    required_action=_('State the business urgency justifying the emergency.'),
                    owner=_('Emergency Fast Track User'),
                    reference=rec.reference)
            if not rec.declaration:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('The regularization declaration (D10) has not been made.'),
                    required_action=_('Tick the declaration committing to regularize all '
                                      'skipped controls via the residual actions.'),
                    owner=_('Emergency Fast Track User'),
                    reference=rec.reference)
            if not rec.evidence_document_id:
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('Fast Track requires evidence.'),
                    required_action=_('Attach the controlled evidence document supporting '
                                      'the emergency before submitting.'),
                    owner=_('Emergency Fast Track User'),
                    reference=rec.reference)
            if not rec.guardian_rule_id:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('A Guardian assignment (1–3 named users) is mandatory.'),
                    required_action=_('Select the Guardian rule overseeing this Fast Track.'),
                    owner=_('System Administrator'),
                    reference=rec.reference)
            if not rec.expiry_datetime or rec.expiry_datetime <= fields.Datetime.now():
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('A Fast Track is a temporary authority and requires a '
                             'future expiry.'),
                    required_action=_('Set the expiry date/time of the emergency authority.'),
                    owner=_('Emergency Fast Track User'),
                    reference=rec.reference)
            rec.write({'state': 'pending_approval'})
            rec.beast_audit('FT-SUBMIT', reason=rec.justification,
                            evidence_ref=rec.evidence_document_id.reference or
                                         rec.evidence_document_id.name)
            Task = self.env['beast.task']
            raw = self.env['ir.config_parameter'].sudo().get_param(
                APPROVAL_SLA_PARAM, str(APPROVAL_SLA_DEFAULT))
            try:
                sla_hours = float(raw)
            except (TypeError, ValueError):
                sla_hours = APPROVAL_SLA_DEFAULT
            Task.sudo().create({
                'name': _('Approve Emergency Fast Track %s') % rec.reference,
                'model_name': 'beast.fasttrack',
                'res_id': rec.id,
                'role_group_id': self.env.ref(
                    'beast_proc_core.group_role_head_procurement').id,
                'sla_hours': sla_hours,
                'deadline': Task.add_working_hours(fields.Datetime.now(), sla_hours),
            })
        return True

    # ------------------------------------------------------------------
    # Lifecycle — approve / activate (SOD-06 keys on FT-ACTIVATE)
    # ------------------------------------------------------------------
    def action_approve(self):
        for rec in self:
            if rec.state != 'pending_approval':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Only a Fast Track pending approval can be approved.'),
                    reference=rec.reference)
            if not self._beast_user_in_authority(
                    'beast_proc_core.group_role_head_procurement',
                    param_key='fasttrack.approve'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Fast Track approval is reserved to the Head of Procurement.'),
                    required_action=_('Route the approval task to the Head of Procurement.'),
                    owner=_('Head of Procurement'),
                    reference=rec.reference)
            self.env['beast.sod.rule'].assert_different_user(
                rec, rec.requested_by_id, 'FT-APPROVE',
                _('Fast Track approval'))
            # policy §8.3: the written HoP decision is due within 24h of the
            # emergency request — a LATE decision is not blocked (a decision
            # beats none) but IS a guardian-flagged breach (hardening,
            # external review 2026-07-23: the deadline used to be advisory).
            target = rec.target_record()
            deadline = target and getattr(
                target, 'emergency_hop_deadline', False)
            if deadline and fields.Datetime.now() > deadline:
                rec.beast_audit(
                    'FT-APPROVE-LATE', guardian_flag=True,
                    reason=_('Written HoP decision recorded AFTER the 24h '
                             'policy deadline (%s).') % deadline)
                # the breach is a first-class exception-register entry —
                # the register (and the FT audit trail the ERR reviews)
                # carry it; the audit event alone would understate it
                self.env['beast.exception.register'].log_exception(
                    'fast_track', rec.model_name, rec.res_id,
                    _('LATE written HoP decision on %s — due %s, decided '
                      '%s by %s (policy §8.3 breach).')
                    % (rec.reference, deadline, fields.Datetime.now(),
                       self.env.user.name),
                    severity='high')
            rec.write({
                'state': 'approved',
                'approved_by_id': self.env.uid,
                'approved_at': fields.Datetime.now(),
            })
            rec.write({'state': 'active'})
            rec.beast_audit('FT-ACTIVATE', reason=rec.justification,
                            new_value=rec.target_stage_code,
                            fast_track=True, guardian_flag=True)
            # merge plan 7.2: the ORIGINAL route freezes before any skip
            rec._snapshot_original_route()
            # Guardians: all alerted simultaneously, tracked individually
            self.env['beast.guardian.alert'].fire_for(rec)
            # Exception register: FT activation is always an exception entry
            self.env['beast.exception.register'].log_exception(
                'fast_track', rec.model_name, rec.res_id,
                _('Emergency Fast Track %s activated by %s (requested by %s). '
                  'Target stage: %s. Justification: %s')
                % (rec.reference, self.env.user.name, rec.requested_by_id.name,
                   rec.target_stage_code or '-', rec.justification),
                severity='high')
        return True

    def action_reject(self, reason=None):
        for rec in self:
            rec_reason = reason or rec.reject_reason
            if rec.state != 'pending_approval':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Only a Fast Track pending approval can be rejected.'),
                    reference=rec.reference)
            # the rejection is the SAME authority decision as the approval
            # (hardening, external review 2026-07-23: previously the button
            # was hidden but the method was RPC-callable by any writer)
            if not self._beast_user_in_authority(
                    'beast_proc_core.group_role_head_procurement',
                    param_key='fasttrack.approve'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Fast Track rejection is reserved to the Head '
                             'of Procurement.'),
                    required_action=_('Route the decision task to the Head '
                                      'of Procurement.'),
                    owner=_('Head of Procurement'),
                    reference=rec.reference)
            self.env['beast.sod.rule'].assert_different_user(
                rec, rec.requested_by_id, 'FT-APPROVE',
                _('Fast Track rejection'))
            if not rec_reason:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Rejecting a Fast Track requires a mandatory reason.'),
                    required_action=_('Record the rejection reason first.'),
                    owner=_('Head of Procurement'),
                    reference=rec.reference)
            rec.write({'state': 'rejected', 'reject_reason': rec_reason})
            rec.beast_audit('FT-REJECT', reason=rec_reason)
        return True

    # ------------------------------------------------------------------
    # Lifecycle — execute (the ENGINE enforces protected stages)
    # ------------------------------------------------------------------
    def _assert_vendor_identified(self, instance):
        """Emergency redesign: even the simplest emergency path REQUIRES at
        least one identified vendor. When the skip jumps over the
        vendor-selection stages, evidence must exist — a vendor
        recommendation on the PR or a live tender invitation — else the
        fast track could bypass the universal minimum-vendor floor
        entirely."""
        self.ensure_one()
        target = instance.workflow_id.get_stage(self.target_stage_code)
        current = instance.current_stage_id
        if not target or not current:
            return
        skipped = instance._stages_sorted().filtered(
            lambda s: current.sequence < s.sequence < target.sequence)
        if not any(s.code in VENDOR_SELECTION_STAGES for s in skipped):
            return
        record = self.target_record()
        if not record or record._name != 'beast.proc.request':
            return
        if 'beast.pr.vendor.recommendation' in self.env and self.env[
                'beast.pr.vendor.recommendation'].sudo().search_count([
                ('request_id', '=', record.id),
                ('vendor_profile_id', '!=', False)]):
            return
        if 'beast.vendor.invitation' in self.env and self.env[
                'beast.vendor.invitation'].sudo().search_count([
                ('tender_id.sourcing_case_id.pr_id', '=', record.id)]):
            return
        self.env['beast.error.code'].raise_error(
            'THR-001',
            reason=_('the Fast Track skips the vendor-selection stages but '
                     'NO vendor is identified for %s — even an emergency '
                     'names at least one vendor.') % record.display_name,
            required_action=_('Record a vendor recommendation on the PR '
                              '(or invite a vendor on the tender) before '
                              'executing the skip.'),
            owner=_('Requester / Buyer'),
            reference=self.reference)

    def action_execute_skip(self):
        for rec in self:
            # expiry is enforced SYNCHRONOUSLY — the cron is housekeeping,
            # never the authority boundary (hardening, external review
            # 2026-07-23: an expired-but-uncronned FT could still execute).
            if (rec.state == 'active' and rec.expiry_datetime
                    and rec.expiry_datetime < fields.Datetime.now()):
                rec.write({'state': 'expired'})
                rec.beast_audit(
                    'FT-EXPIRE',
                    reason=_('Temporary Fast Track authority expired (%s) — '
                             'caught at execution time.')
                           % rec.expiry_datetime,
                    fast_track=True)
            if rec.state != 'active':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Only an active (approved, unexpired) Fast Track may '
                             'redirect the transaction.'),
                    required_action=_('Submit and obtain Fast Track approval first.'),
                    owner=_('Head of Procurement'),
                    reference=rec.reference)
            if not rec.target_stage_code:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('No target stage is set on Fast Track %s.') % rec.reference,
                    required_action=_('Select the authorized downstream target stage.'),
                    reference=rec.reference)
            instance = rec._target_instance()
            if not instance:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('The accelerated transaction has no running workflow.'),
                    required_action=_('Fast Track applies to workflow-governed '
                                      'transactions only.'),
                    reference=rec.reference)
            # Merge plan 7.2: the Guardian oversight is a real gate, not
            # advisory — when Guardians were alerted, the rule's ack_mode
            # (any / lead / all) must be satisfied BEFORE the transaction is
            # redirected. Fast Tracks with no Guardian assignment carry no
            # alerts and are unaffected.
            if rec.guardian_alert_ids and not rec.guardian_ack_satisfied:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('the assigned Guardians have not acknowledged '
                             'this Fast Track skip (ack mode: %s).')
                           % (rec.guardian_rule_id.ack_mode or 'any'),
                    required_action=_('Wait for the required Guardian '
                                      'acknowledgement(s) before redirecting '
                                      'the transaction.'),
                    owner=_('Guardian'),
                    reference=rec.reference)
            # Protected stages are enforced by the engine — never reimplemented here.
            rec._assert_vendor_identified(instance)
            instance.skip_to(rec.target_stage_code, fast_track=rec,
                             reason=rec.justification)
            rec.beast_audit('FT-EXECUTE',
                            reason=rec.justification,
                            new_value=rec.target_stage_code,
                            fast_track=True, guardian_flag=True)
        return True

    # ------------------------------------------------------------------
    # Lifecycle — expiry cron
    # ------------------------------------------------------------------
    @api.model
    def _cron_expire(self):
        now = fields.Datetime.now()
        expired = self.sudo().search([
            ('state', '=', 'active'),
            ('expiry_datetime', '!=', False),
            ('expiry_datetime', '<', now),
        ])
        for rec in expired:
            rec.write({'state': 'expired'})
            rec.beast_audit('FT-EXPIRE',
                            reason=_('Temporary Fast Track authority expired (%s).')
                                   % rec.expiry_datetime,
                            fast_track=True)
            undone = rec.residual_action_ids.filtered(lambda r: not r.done)
            if undone:
                rec._alert_guardians_activity(
                    _('FAST TRACK EXPIRED WITH INCOMPLETE RESIDUALS: %s') % rec.reference,
                    _('Fast Track %s expired with incomplete residual actions: %s. '
                      'A post-use review is required.')
                    % (rec.reference, ', '.join(undone.mapped('name'))))
                self.env['beast.audit.event'].log(
                    'beast.fasttrack', rec.id, 'GDN-ALERT',
                    reason=_('Fast Track %s expired with incomplete residual actions.')
                           % rec.reference,
                    fast_track=True, guardian_flag=True)
        return expired

    # ------------------------------------------------------------------
    # Lifecycle — post-use review (Guardian oversight)
    # ------------------------------------------------------------------
    def action_start_post_use_review(self):
        for rec in self:
            if rec.state not in ('active', 'expired'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Post-use review starts from an active or expired '
                             'Fast Track.'),
                    reference=rec.reference)
            rec.write({'state': 'post_use_review'})
            rec.beast_audit('GDN-REVIEW-START',
                            reason=_('Post-use review opened for %s') % rec.reference,
                            guardian_flag=True)
            Task = self.env['beast.task']
            Task.sudo().create({
                'name': _('Post-use review of Fast Track %s') % rec.reference,
                'model_name': 'beast.fasttrack',
                'res_id': rec.id,
                'role_group_id': self.env.ref('beast_proc_core.group_role_guardian').id,
                'evidence_required': True,
            })
        return True

    def action_close_review(self, outcome=None):
        for rec in self:
            rec_outcome = outcome or rec.review_outcome
            if rec.state != 'post_use_review':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Only a Fast Track under post-use review can be closed.'),
                    reference=rec.reference)
            if not self.env.su and self.env.user not in \
                    rec.guardian_rule_id.guardian_user_ids:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Only a named Guardian of rule "%s" may close the '
                             'post-use review.') % rec.guardian_rule_id.name,
                    required_action=_('Route the review to one of: %s.')
                                    % ', '.join(rec.guardian_rule_id
                                                .guardian_user_ids.mapped('name')),
                    owner=_('BEAST PROC Guardian'),
                    reference=rec.reference)
            if not rec_outcome:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Closing the post-use review requires a mandatory outcome.'),
                    required_action=_('Record the review outcome / corrective conclusion.'),
                    owner=_('BEAST PROC Guardian'),
                    reference=rec.reference)
            # SOD-06 (warn-level): FT approver acting as sole reviewing Guardian
            # logs SEC-SOD-HIT; block-level rules would raise inside check_action.
            self.env['beast.sod.rule'].check_action(rec, 'GDN-REVIEW')
            undone = rec.residual_action_ids.filtered(lambda r: not r.done)
            if undone:
                self.env['beast.error.code'].raise_error(
                    'THR-001',
                    reason=_('Residual controls incomplete: %s.')
                           % ', '.join(undone.mapped('name')),
                    required_action=_('Complete (and evidence) every residual action '
                                      'before closing the review.'),
                    owner=_('Emergency Fast Track User'),
                    reference=rec.reference)
            # req 10: an open Emergency Recovery Review (raised at event
            # closure) must close before the EPA can fully close.
            open_err = self.env['beast.err'].sudo().search(
                [('fasttrack_ids', 'in', rec.id), ('state', '=', 'open')],
                limit=1)
            if open_err:
                self.env['beast.error.code'].raise_error(
                    'THR-001',
                    reason=_('Emergency Recovery Review %s (event %s) is '
                             'still open — the emergency procurement cannot '
                             'fully close until the recovery review is '
                             'completed.') % (open_err.reference,
                                              open_err.event_id.code),
                    required_action=_('Complete and close the Emergency '
                                      'Recovery Review first.'),
                    owner=_('BEAST PROC Guardian'),
                    reference=rec.reference)
            rec.write({'state': 'closed', 'review_outcome': rec_outcome})
            rec.beast_audit('GDN-REVIEW-CLOSE', reason=rec_outcome, guardian_flag=True)
        return True


class BeastFastTrackResidual(models.Model):
    """Controls to regularize after the emergency (blocking at review close)."""
    _name = 'beast.fasttrack.residual'
    _description = 'BEAST PROC Fast Track Residual Action'
    _order = 'deadline asc, id'

    fasttrack_id = fields.Many2one(
        'beast.fasttrack', required=True, ondelete='cascade', index=True)
    name = fields.Char(string='Residual Control', required=True)
    deadline = fields.Date()
    done = fields.Boolean(default=False)
    evidence_ref = fields.Char(
        help="beast.document reference evidencing the completed control.")
