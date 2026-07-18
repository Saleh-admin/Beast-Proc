# -*- coding: utf-8 -*-
"""Tender Workspace vs Evaluation Workspace (re-engineering batch 8): the
tender owns vendor management and renders the vendor workspace; the internal
evaluation workspace is launched FROM the tender once vendors have
responded."""
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestTenderWorkspace(TransactionCase):

    def _tender(self):
        pr = self.env['beast.proc.request'].create(
            {'context_type': 'corporate'})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        return self.env['beast.tender.event'].create(
            {'name': 'WS Tender', 'sourcing_case_id': case.id})

    def test_workspace_renders(self):
        tender = self._tender()
        html = tender.workspace_html
        self.assertIn('Tender Workspace', html)
        self.assertIn('Invited', html)  # vendor-management tiles present

    def test_invitation_selector_restricted_to_approved(self):
        # the vendor selector only offers qualified + unrestricted vendors
        domain = str(self.env['beast.vendor.invitation']._fields[
            'vendor_profile_id'].domain)
        self.assertIn('qualified', domain)
        self.assertIn('restriction', domain)

    def test_evaluation_launched_from_tender(self):
        tender = self._tender()
        # no evaluation yet → launch guides the user instead of failing blind
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            tender.action_open_evaluation_workspace()
        evaluation = self.env['beast.evaluation'].create(
            {'tender_id': tender.id})
        act = tender.action_open_evaluation_workspace()
        self.assertEqual(act['res_model'], 'beast.evaluation')
        self.assertEqual(act['res_id'], evaluation.id)
