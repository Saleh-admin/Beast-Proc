# -*- coding: utf-8 -*-
"""Workflow ↔ Budget wiring (flow 9.3).

The ``budget_check`` stage cannot complete without the Budget Validation
Engine's verdict: the full financial context is validated (context,
mappings, Odoo budget location, availability incl. commitments and
reservations, period/fiscal year, funding source, CAPEX/OPEX, duplicates,
reservation status) and the stage advances only on PASS/WARNING — REBUDGET
and FAIL block with the engine's structured, procurement-friendly reasons.
Every check and tolerance is a ``beast.budget.policy`` row; the seeded
defaults keep the historical hard rule: a cleared reservation for the FULL
amount, all-or-nothing (BUD-001).

Rejection/cancellation releases the record's reservations through the same
engine (closure already releases through the Phase-10 chain).

Entering ``budget_check`` with NO budget cleared actively notifies FP&A
(chatter ping + to-do activity per FP&A member) and stamps the journey
timeline with who the request is pending on — the request never waits
silently for a team that does not know about it.
"""
from odoo import models, _

from .beast_budget import RESERVING_STATES

BUDGET_STAGE_CODE = 'budget_check'
FPA_GROUP_XMLID = 'beast_proc_core.group_role_budget_approver'


class BeastWorkflowInstance(models.Model):
    _inherit = 'beast.workflow.instance'

    def advance(self, reason=None, fast_track=None):
        for instance in self:
            stage = instance.current_stage_id
            if stage and stage.code == BUDGET_STAGE_CODE:
                instance._assert_budget_cleared()
        return super().advance(reason=reason, fast_track=fast_track)

    def _enter_stage(self, stage, note=None, fast_track=None):
        res = super()._enter_stage(stage, note=note, fast_track=fast_track)
        if stage.code == BUDGET_STAGE_CODE:
            record = self._record()
            reserving = self.env['beast.budget.reservation'].sudo().search_count([
                ('model_name', '=', record._name),
                ('res_id', '=', record.id),
                ('state', 'in', RESERVING_STATES),
            ])
            if not reserving:
                self._notify_fpa_budget_clearance(stage, record)
        return res

    def _notify_fpa_budget_clearance(self, stage, record):
        """No budget cleared at Budget Check entry: ping FP&A to clear it
        (ZFUND01) and stamp the pending-on party on the journey timeline."""
        self.ensure_one()
        group = self.env.ref(FPA_GROUP_XMLID, raise_if_not_found=False)
        users = group and group.users.filtered('active') or self.env['res.users']
        amount = 0.0
        for field in ('amount_sar', 'amount_total'):
            if field in record._fields and record[field]:
                amount = record[field]
                break
        body = _('Budget clearance needed: no budget is cleared for %s'
                 '%s. FP&A must clear the budget (ZFUND01) before the '
                 'Budget Check stage can complete.') % (
            record.display_name,
            amount and _(' (required amount: %.2f SAR, all-or-nothing)')
            % amount or '')
        if hasattr(record, 'message_post'):
            record.message_post(
                body=body,
                partner_ids=users.mapped('partner_id').ids,
                message_type='notification')
        todo = self.env.ref('mail.mail_activity_data_todo',
                            raise_if_not_found=False)
        model_id = self.env['ir.model']._get_id(record._name)
        Activity = self.env['mail.activity'].sudo()
        for user in users:
            already = Activity.search_count([
                ('res_model_id', '=', model_id),
                ('res_id', '=', record.id),
                ('user_id', '=', user.id),
                ('summary', 'like', 'Clear budget%'),
            ])
            if already or not todo:
                continue
            try:
                with self.env.cr.savepoint():
                    Activity.create({
                        'res_model_id': model_id,
                        'res_id': record.id,
                        'activity_type_id': todo.id,
                        'user_id': user.id,
                        'summary': _('Clear budget — %s')
                        % record.display_name,
                        'note': body,
                    })
            except Exception:  # noqa: BLE001 — a to-do must never block
                # the transaction (e.g. assignee without document access)
                continue
        self.env['beast.audit.event'].log(
            record._name, record.id, 'BUD-FPA-NOTIFIED',
            stage_code=stage.code,
            reason=_('FP&A notified to clear the budget (%d member(s): %s).')
            % (len(users), ', '.join(users.mapped('name')) or '-'))
        # journey rail: the current Budget Check node says who it waits on
        # (timeline history is append-only — a fresh 'current' event carries
        # the pending-on note; the projection reads the latest per stage)
        self._post_timeline(
            stage, 'current',
            _('Waiting on FP&A to clear the budget (ZFUND01) — team '
              'notified.'))

    def _assert_budget_cleared(self):
        self.ensure_one()
        record = self._record()
        engine = self.env['beast.budget.validation']
        # after Budget Approval: policy-gated auto-reservation (internal
        # mode only — external keeps FP&A's attestation, ZFUND01)
        engine.ensure_reservation(record)
        return engine.assert_valid(record, checkpoint='pr')

    def reject(self, reason):
        res = super().reject(reason)
        for instance in self:
            self.env['beast.budget.validation'].release_for(
                instance._record(), reason=reason)
        return res
