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
from odoo import models

SOURCING_STAGE_CODE = 'sourcing'
PR_MODEL = 'beast.proc.request'


class BeastWorkflowInstance(models.Model):
    _inherit = 'beast.workflow.instance'

    def _enter_stage(self, stage, note=None, fast_track=None):
        res = super()._enter_stage(stage, note=note, fast_track=fast_track)
        if stage.code == SOURCING_STAGE_CODE and self.model_name == PR_MODEL:
            record = self._record()
            if record.exists():
                self.env['beast.sourcing.case'].sudo().create_for_pr(record)
        return res
