# -*- coding: utf-8 -*-
"""Workflow engine and timeline projection (Ticket §6/§7.1, Spec v3 §3).

The engine is the SOLE mutator of transaction state fields (directive 6):
transaction models never write their own state — they call
``beast.workflow.instance`` methods, which

* resolve the stage graph from the published workflow definition,
* enforce SoD and protected stages,
* write the timeline event and the immutable audit event,
* create the next stage owner's activity/task,
* and only then move the state.

Protected stages can only be skipped through an approved Fast Track with a
Guardian alert (Phase 10 wires ``fast_track`` records; the engine API takes
the fast-track reference from day one so the invariant is structural).
"""
from odoo import api, fields, models, _

#: Stage code wired into cross-module behaviour (PR re-approval returns:
#: amend wizard, MATERIAL PO changes, beyond-tolerance PO amendments). The
#: stage itself stays a configurable ``beast.workflow.stage`` row — this
#: constant only names its code once instead of inlining the literal.
BUSINESS_REVIEW_STAGE_CODE = 'business_review'

TIMELINE_STATUSES = [
    ('completed', 'Completed'),
    ('current', 'Current — YOU ARE HERE NOW'),
    ('pending', 'Pending'),
    ('blocked', 'Blocked'),
    ('returned', 'Returned'),
    ('rejected', 'Rejected'),
    ('skipped_fast_track', 'Skipped — Fast Track'),
]


class BeastWorkflowDefinition(models.Model):
    _name = 'beast.workflow.definition'
    _description = 'BEAST PROC Workflow Definition'
    _order = 'code'

    code = fields.Char(required=True, index=True)
    name = fields.Char(required=True)
    model_name = fields.Char(required=True, help="Transaction model this workflow governs.")
    version_id = fields.Many2one('beast.config.version', string='Configuration Version')
    entry_state = fields.Char(required=True, default='draft')
    exit_state = fields.Char(required=True, default='closed')
    stage_ids = fields.One2many('beast.workflow.stage', 'workflow_id')
    active = fields.Boolean(default=True)

    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'Workflow code must be unique.'),
    ]

    def get_stage(self, code):
        self.ensure_one()
        return self.stage_ids.filtered(lambda s: s.code == code)[:1]


class BeastWorkflowStage(models.Model):
    _name = 'beast.workflow.stage'
    _description = 'BEAST PROC Workflow Stage'
    _order = 'workflow_id, sequence, id'

    @api.model
    def _beast_retire_doa_stage(self):
        """S3 (TOTAL_AGREED §6.1): DoA is approval-time authority — the
        permanent ``doa_approval`` stage is retired. Idempotent upgrade
        hook: transactions waiting AT the stage repoint to the anchor
        stage (their live band approval still completes them — its
        decision advances from the anchor), record states resync, then
        the stage records unlink (timeline events keep their stage_code;
        the m2o nulls at DB level). Codes are config-first parameters."""
        icp = self.env['ir.config_parameter'].sudo()
        band_code = icp.get_param(
            'beast_approvals.doa_band_code', 'doa_approval')
        anchor_code = icp.get_param(
            'beast_approvals.doa_anchor_stage', 'budget_check')
        stages = self.sudo().search([('code', '=', band_code)])
        for stage in stages:
            anchor = stage.workflow_id.get_stage(anchor_code)
            instances = self.env['beast.workflow.instance'].sudo().search([
                ('current_stage_id', '=', stage.id)])
            for instance in instances:
                if anchor:
                    instance.current_stage_id = anchor
                    instance._sync_record_state(anchor.code)
                self.env['beast.audit.event'].log(
                    instance.model_name, instance.res_id, 'WF-DOA-DESTAGE',
                    reason=_('The permanent DoA stage is retired (S3): '
                             'the transaction repoints to "%s"; its live '
                             'DoA approval still completes it.')
                    % (anchor and anchor.name or '-'))
            stage.unlink()
        return True

    workflow_id = fields.Many2one('beast.workflow.definition', required=True, ondelete='cascade')
    sequence = fields.Integer(default=10)
    code = fields.Char(required=True, help="Stage code — matches the transaction state value.")
    name = fields.Char(required=True)
    owner_group_xmlid = fields.Char(
        string='Owner Role (group XML id)',
        help="res.groups XML id of the canonical role owning this stage. A role, never a "
             "named user (Ticket §11.5).")
    is_approval = fields.Boolean(
        default=False,
        help="Stage fronted by the Enterprise Approvals app via beast_proc_approvals (D1/D9).")
    sla_hours = fields.Float(help="Working hours (Sun–Thu calendar) before escalation.")
    parallel_group = fields.Char(help="Stages sharing a code run in parallel.")
    protected = fields.Boolean(
        default=False,
        help="Protected invariant stage: cannot be skipped, even by Fast Track.")
    skippable = fields.Boolean(
        default=True,
        help="An approved Emergency Fast Track may skip this stage "
             "(emergency redesign: the simplest path skips every stage "
             "marked skippable). Protected stages can never be skipped "
             "regardless of this flag. Default True preserves the "
             "historical skip-anything-unprotected behaviour — tighten it "
             "per stage in the workflow designer.")
    auto_advance = fields.Boolean(
        default=False,
        help="Pass-through milestone: the timeline records the stage, then "
             "the engine advances immediately — no human hand-off, no "
             "worklist task. Ignored on approval stages.")
    description = fields.Text()


class BeastWorkflowInstance(models.Model):
    _name = 'beast.workflow.instance'
    _description = 'BEAST PROC Workflow Instance'
    _order = 'id desc'

    workflow_id = fields.Many2one('beast.workflow.definition', required=True)
    model_name = fields.Char(required=True, index=True)
    res_id = fields.Integer(required=True, index=True)
    current_stage_id = fields.Many2one('beast.workflow.stage')
    status = fields.Selection([
        ('running', 'Running'),
        ('done', 'Done'),
        ('cancelled', 'Cancelled'),
    ], default='running', required=True, index=True)
    started_at = fields.Datetime(default=fields.Datetime.now, readonly=True)
    config_snapshot = fields.Char(
        readonly=True,
        help="Published configuration versions in force at start (version preservation).")
    timeline_ids = fields.One2many('beast.timeline.event', 'instance_id')
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    # ------------------------------------------------------------------
    # Engine API
    # ------------------------------------------------------------------
    @api.model
    def start(self, record, workflow_code):
        """Create an instance for ``record`` and enter the first stage."""
        workflow = self.env['beast.workflow.definition'].search(
            [('code', '=', workflow_code), ('active', '=', True)], limit=1)
        if not workflow:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('No active workflow definition "%s".') % workflow_code,
                required_action=_('Publish the workflow configuration before submitting.'),
                owner=_('System Administrator'))
        instance = self.create({
            'workflow_id': workflow.id,
            'model_name': record._name,
            'res_id': record.id,
            'config_snapshot': self.env['beast.config.version'].snapshot_refs(),
        })
        first = workflow.stage_ids.sorted('sequence')[:1]
        instance._enter_stage(first, note=_('Workflow started'))
        return instance

    def _stages_sorted(self):
        self.ensure_one()
        return self.workflow_id.stage_ids.sorted('sequence')

    def _next_stage(self):
        self.ensure_one()
        stages = self._stages_sorted()
        if not self.current_stage_id:
            return stages[:1]
        following = stages.filtered(lambda s: s.sequence > self.current_stage_id.sequence)
        return following[:1]

    def _record(self):
        self.ensure_one()
        return self.env[self.model_name].browse(self.res_id)

    def _enter_stage(self, stage, note=None, fast_track=None):
        self.ensure_one()
        self.current_stage_id = stage
        self._post_timeline(stage, 'current', note)
        self._audit('WF-ENTER', stage, reason=note, fast_track=bool(fast_track))
        self._sync_record_state(stage.code)
        if stage.auto_advance and not stage.is_approval:
            # pass-through milestone: recorded on the timeline, then the
            # engine moves on — nobody waits here, so no worklist task
            return self.advance(
                reason=_('%s — pass-through milestone, auto-advanced.')
                % stage.name)
        if self.env.context.get('beast_workflow_returning'):
            # a targeted return: the record is with the requester for
            # correction — the stage owner is (re)notified at
            # resume_after_return(), not now; WF-RETURN already fired
            return
        self._notify_stage_owner(stage)
        # V-2608 §14: the configurable notification catalogue fires on
        # every stage entry (rules match 'WF-ENTER:<stage code>')
        self.env['beast.notification.rule'].sudo().fire(
            'WF-ENTER:%s' % stage.code, self._record())

    def advance(self, reason=None, fast_track=None):
        """Complete the current stage and enter the next one.

        ``fast_track``: an approved fast-track record (Phase 10) authorizing
        the skip of non-protected stages between here and the target.
        """
        self.ensure_one()
        current = self.current_stage_id
        if current:
            self._set_timeline_status(current, 'completed', reason)
            self._audit('WF-COMPLETE', current, reason=reason, fast_track=bool(fast_track))
            self._close_stage_tasks(current, 'completed')
        nxt = self._next_stage()
        if nxt:
            self._enter_stage(nxt, note=reason, fast_track=fast_track)
        else:
            self.status = 'done'
            self._sync_record_state(self.workflow_id.exit_state)
            self._audit('WF-DONE', current, reason=reason)
        return True

    def skip_to(self, stage_code, fast_track, reason):
        """Fast Track: jump forward, skipping only non-protected stages.
        Every skipped stage is stamped on the timeline — never silent."""
        self.ensure_one()
        if not fast_track:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Stage skipping requires an approved Emergency Fast Track.'),
                required_action=_('Invoke Fast Track (ZFAST01) with justification; '
                                  'Guardians are alerted automatically.'),
                owner=_('Emergency Fast Track User'))
        target = self.workflow_id.get_stage(stage_code)
        if not target:
            self.env['beast.error.code'].raise_error(
                'APR-001', reason=_('Unknown stage "%s".') % stage_code,
                required_action=_('Choose a stage of the governing workflow.'))
        stages = self._stages_sorted()
        between = stages.filtered(
            lambda s: (self.current_stage_id and s.sequence > self.current_stage_id.sequence)
            and s.sequence < target.sequence)
        protected = between.filtered('protected')
        if target.sequence <= (self.current_stage_id.sequence if self.current_stage_id else -1):
            self.env['beast.error.code'].raise_error(
                'APR-001', reason=_('Fast Track can only move forward.'),
                required_action=_('Use Return for backward movement.'))
        if protected:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Stage(s) %s are protected invariants and cannot be skipped, '
                         'even by Fast Track.') % ', '.join(protected.mapped('name')),
                required_action=_('Complete the protected stage(s); Fast Track may only '
                                  'parallelize or skip non-protected steps.'),
                owner=_('BEAST PROC Guardian'))
        # emergency redesign: the simplest path skips every stage MARKED
        # skippable — an unprotected stage the business un-flagged is still
        # a real stop (config-first: the flag lives on the stage row).
        not_skippable = between.filtered(lambda s: not s.skippable)
        if not_skippable:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Stage(s) %s are not marked skippable — the Fast '
                         'Track simplest path runs through them.')
                       % ', '.join(not_skippable.mapped('name')),
                required_action=_('Target an earlier stage (complete the '
                                  'non-skippable steps), or reconfigure the '
                                  'stage in the workflow designer.'),
                owner=_('BEAST PROC Guardian'))
        if self.current_stage_id:
            self._set_timeline_status(self.current_stage_id, 'completed', reason)
        for stage in between:
            self._post_timeline(stage, 'skipped_fast_track', reason)
            self._audit('FT-SKIP', stage, reason=reason, fast_track=True, guardian_flag=True)
        self._enter_stage(target, note=reason, fast_track=fast_track)
        return True

    def return_to(self, stage_code, reason):
        """Targeted return (Ticket 9.2): reopen an earlier stage with a
        correction instruction; unrelated content is not reopened."""
        self.ensure_one()
        if not reason:
            self.env['beast.error.code'].raise_error(
                'APR-001', reason=_('A return requires a correction instruction.'),
                required_action=_('State what must be corrected before resubmission.'))
        target = self.workflow_id.get_stage(stage_code)
        if self.current_stage_id:
            self._set_timeline_status(self.current_stage_id, 'returned', reason)
            self._audit('WF-RETURN', self.current_stage_id, reason=reason)
            self._close_stage_tasks(self.current_stage_id, 'cancelled')
        # beast_workflow_returning: the record is back in the REQUESTER's
        # hands — stage side-effects that presume a decision-ready record
        # (approval requests) hold off until resume_after_return()
        self.with_context(
            beast_workflow_returning=True)._enter_stage(target, note=reason)
        if self._record_supports_returned_state():
            # the record spends the correction window in its dedicated
            # 'returned' state — that is what unlocks the (flagged) content
            self._sync_record_state('returned')
        self.env['beast.notification.rule'].sudo().fire(
            'WF-RETURN', self._record(),
            body=_('Returned for correction: %s') % (reason or ''))
        return True

    def _record_supports_returned_state(self):
        """True when the governed record's state machine has a dedicated
        'returned' value (PRs do; technical hosts like res.partner don't)."""
        self.ensure_one()
        record = self._record()
        field = record.exists() and record._fields.get('state')
        selection = getattr(field, 'selection', None)
        return (isinstance(selection, (list, tuple))
                and any(value == 'returned' for value, _label in selection))

    def resume_after_return(self, note=None):
        """The corrected record was resubmitted: leave the 'returned' state,
        restart the current stage's clock and (re)notify its owner. The
        stage itself was already re-entered by return_to — this completes
        the half-open re-entry once the requester hands the record back."""
        self.ensure_one()
        stage = self.current_stage_id
        note = note or _('Resubmitted after correction.')
        self._audit('WF-RESUME', stage, reason=note)
        self._post_timeline(stage, 'current', note)
        self._sync_record_state(stage.code)
        self._notify_stage_owner(stage)
        self.env['beast.notification.rule'].sudo().fire(
            'WF-ENTER:%s' % stage.code, self._record())
        return True

    def reject(self, reason):
        self.ensure_one()
        if not reason:
            self.env['beast.error.code'].raise_error(
                'APR-001', reason=_('Rejection requires a mandatory reason.'),
                required_action=_('State the rejection reason.'))
        if self.current_stage_id:
            self._set_timeline_status(self.current_stage_id, 'rejected', reason)
        self.status = 'cancelled'
        self._audit('WF-REJECT', self.current_stage_id, reason=reason)
        self._sync_record_state('rejected')
        self._close_stage_tasks(None, 'cancelled')
        return True

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------
    def _sync_record_state(self, state_value):
        """The single place a transaction's state is written (directive 6)."""
        record = self._record()
        if record.exists() and 'state' in record._fields:
            record.with_context(beast_workflow_engine=True).write({'state': state_value})

    def _post_timeline(self, stage, status, note=None):
        self.ensure_one()
        deadline = False
        if stage.sla_hours and status == 'current':
            deadline = self.env['beast.task'].add_working_hours(
                fields.Datetime.now(), stage.sla_hours)
        # a stage re-entered (return) gets a fresh event — history is append-only
        self.env['beast.timeline.event'].sudo().create({
            'instance_id': self.id,
            'model_name': self.model_name,
            'res_id': self.res_id,
            'stage_id': stage.id,
            'stage_code': stage.code,
            'status': status,
            'user_id': self.env.uid,
            'note': note,
            'sla_deadline': deadline,
        })

    def _set_timeline_status(self, stage, status, note=None):
        """Close the open 'current' event of a stage by appending its outcome."""
        self._post_timeline(stage, status, note)

    def _audit(self, action_code, stage, **kw):
        self.ensure_one()
        self.env['beast.audit.event'].log(
            self.model_name, self.res_id, action_code,
            stage_code=stage and stage.code or False,
            config_version_ref=self.config_snapshot, **kw)

    def _close_stage_tasks(self, stage, outcome, note=None):
        """The workspace mirrors reality: when a stage completes (or the
        flow is returned/rejected), its worklist mirrors close themselves.
        Evidence-mandated tasks are real blockers, never auto-closed."""
        self.ensure_one()
        domain = [
            ('instance_id', '=', self.id),
            ('status', 'in', ('open', 'in_progress', 'overdue')),
            ('evidence_required', '=', False),
        ]
        if stage is not None:
            domain.append(('stage_code', '=', stage.code))
        tasks = self.env['beast.task'].sudo().search(domain)
        if not tasks:
            return
        if outcome == 'completed':
            tasks.with_context(beast_engine_close=True).action_complete()
        else:
            tasks.write({'status': 'cancelled'})
            if note:
                for task in tasks:
                    task.message_post(body=note)

    def _notify_stage_owner(self, stage):
        """Create the stage owner's worklist task (SLA-tracked)."""
        self.ensure_one()
        if not stage.owner_group_xmlid:
            return
        group = self.env.ref(stage.owner_group_xmlid, raise_if_not_found=False)
        if not group:
            return
        self.env['beast.task'].sudo().create({
            'name': _('%s — %s') % (stage.name, self._record().display_name),
            'model_name': self.model_name,
            'res_id': self.res_id,
            'role_group_id': group.id,
            'sla_hours': stage.sla_hours,
            'deadline': stage.sla_hours and self.env['beast.task'].add_working_hours(
                fields.Datetime.now(), stage.sla_hours) or False,
            'instance_id': self.id,
            'stage_code': stage.code,
        })

    # ------------------------------------------------------------------
    # Timeline projection (YOU ARE HERE NOW)
    # ------------------------------------------------------------------
    @api.model
    def get_timeline(self, model_name, res_id):
        """Projection consumed by the theme widget: every stage of the
        governing workflow with its latest status, plus pending future ones."""
        instance = self.search([
            ('model_name', '=', model_name), ('res_id', '=', res_id)],
            order='id desc', limit=1)
        if not instance:
            return []
        result = []
        events = instance.timeline_ids.sorted(lambda e: (e.stage_id.sequence, e.id))
        latest_by_stage = {}
        entered_by_stage = {}
        ended_by_stage = {}
        for ev in events:
            latest_by_stage[ev.stage_id.id] = ev
            if ev.status == 'current':
                # a re-entered stage (return) restarts its clock
                entered_by_stage[ev.stage_id.id] = ev
                ended_by_stage.pop(ev.stage_id.id, None)
            elif ev.status in ('completed', 'returned', 'rejected',
                               'skipped_fast_track'):
                ended_by_stage[ev.stage_id.id] = ev
        now = fields.Datetime.now()
        for stage in instance._stages_sorted():
            ev = latest_by_stage.get(stage.id)
            if ev:
                status = ev.status
            elif instance.status == 'cancelled':
                status = 'blocked'
            else:
                status = 'pending'
            # cycle time (one-page flow item 12): elapsed in the stage vs
            # the SLA deadline stamped at entry (working-hours calendar)
            entered = entered_by_stage.get(stage.id)
            ended = ended_by_stage.get(stage.id)
            elapsed_hours = 0.0
            over_sla = False
            if entered:
                end_dt = ended and ended.create_date or now
                elapsed_hours = max(
                    0.0,
                    (end_dt - entered.create_date).total_seconds() / 3600.0)
                if entered.sla_deadline:
                    over_sla = end_dt > entered.sla_deadline
            result.append({
                'stage': stage.name,
                'code': stage.code,
                'status': status,
                'is_here': status == 'current',
                'protected': stage.protected,
                'user': ev and ev.user_id.name or '',
                'at': ev and fields.Datetime.to_string(ev.create_date) or '',
                'note': ev and (ev.note or '') or '',
                'sla_deadline': ev and ev.sla_deadline and
                                fields.Datetime.to_string(ev.sla_deadline) or '',
                'elapsed_hours': round(elapsed_hours, 2),
                'over_sla': over_sla,
            })
        return result


class BeastTimelineEvent(models.Model):
    """Append-only timeline entries — corrections append, never edit."""
    _name = 'beast.timeline.event'
    _description = 'BEAST PROC Timeline Event'
    _order = 'id'

    instance_id = fields.Many2one('beast.workflow.instance', required=True, ondelete='cascade')
    model_name = fields.Char(index=True)
    res_id = fields.Integer(index=True)
    stage_id = fields.Many2one('beast.workflow.stage')
    stage_code = fields.Char()
    status = fields.Selection(TIMELINE_STATUSES, required=True)
    user_id = fields.Many2one('res.users')
    note = fields.Text()
    sla_deadline = fields.Datetime()

    def write(self, vals):
        self.env['beast.error.code'].raise_error(
            'APR-001', reason=_('Timeline events are append-only.'),
            required_action=_('History is corrected by appending new events.'))

    def unlink(self):
        self.env['beast.error.code'].raise_error(
            'APR-001', reason=_('Timeline events are append-only.'),
            required_action=_('History can never be deleted.'))
