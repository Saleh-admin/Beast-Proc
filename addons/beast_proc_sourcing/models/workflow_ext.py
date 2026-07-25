# -*- coding: utf-8 -*-
"""Workflow ↔ Sourcing wiring (flow 9.4 auto-intake).

ADDITIVE cross-module inheritance of the core engine (allowed pattern — the
core files are never edited): when the engine moves a purchase request into
the ``sourcing`` stage, a sourcing case must exist for the buyer to work
(flow 9.4 step 1 "Assign buyer/category owner — System"). The hook is
idempotent (``create_for_pr``) — returns, re-entries and re-installs never
create a second case — and buyer assignment is a round-robin over the Buyer
ROLE pool (fewest open cases), never a named user (Ticket §11.5). The stage
owner's ``beast.task`` worklist entry is already created by the engine
(``_notify_stage_owner``); this hook only adds the case.

Creation runs as superuser: the user completing the previous stage (e.g. the
budget approver) legitimately triggers intake without needing create rights
on sourcing cases.
"""
from odoo import models, _

SOURCING_STAGE_CODE = 'sourcing'
PR_MODEL = 'beast.proc.request'


class BeastWorkflowInstance(models.Model):
    _inherit = 'beast.workflow.instance'

    def _enter_stage(self, stage, note=None, fast_track=None):
        res = super()._enter_stage(stage, note=note, fast_track=fast_track)
        if stage.code == SOURCING_STAGE_CODE and self.model_name == PR_MODEL:
            record = self._record()
            if record.exists():
                # §6: compatible lines group into execution PACKAGES —
                # one case per package; a single group keeps the classic
                # whole-PR case (idempotent either way)
                self.env['beast.sourcing.case'].sudo(
                ).create_packages_for_pr(record)
        return res

    def advance(self, reason=None, fast_track=None):
        """Flow 9.4 exit criterion: the PR leaves the Sourcing stage only
        when EVERY execution package carries an APPROVED sourcing
        strategy (§6 — completed/cancelled). Fast Track skips bypass
        with their own residual-action governance."""
        for instance in self:
            stage = instance.current_stage_id
            if (not fast_track and stage
                    and stage.code == SOURCING_STAGE_CODE
                    and instance.model_name == PR_MODEL):
                cases = self.env['beast.sourcing.case'].sudo().search(
                    [('pr_id', '=', instance.res_id)])
                blocking = cases.filtered(
                    lambda c: c.state not in ('completed', 'cancelled'))
                if not cases or blocking:
                    self.env['beast.error.code'].raise_error(
                        'APR-001',
                        reason=_('The Sourcing stage exits only with an '
                                 'APPROVED sourcing strategy on EVERY '
                                 'execution package (flow 9.4 / §6). '
                                 'Open: %s.')
                        % (', '.join('%s (%s)' % (c.reference, c.state)
                                     for c in blocking) or _('no case')),
                        required_action=_('Assess and confirm the route, '
                                          'then approve the strategy on '
                                          'every open package.'),
                        owner=_('Procurement Buyer'),
                        reference=blocking[:1].reference or '')
        return super().advance(reason=reason, fast_track=fast_track)
