# -*- coding: utf-8 -*-
"""PR relational access (re-engineering batch 6): the EPA / ERR relations are
reachable from the PR via search-based counts + actions (no data
duplication)."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestPrAccess(TransactionCase):

    def test_epa_err_counts_and_actions(self):
        pr = self.env['beast.proc.request'].create({'context_type': 'corporate'})
        # a bare PR has no EPA / ERR
        self.assertEqual(pr.epa_count, 0)
        self.assertEqual(pr.err_count, 0)
        # an EPA (fast-track) on the PR is counted + reachable
        self.env['beast.fasttrack'].create({
            'model_name': 'beast.proc.request', 'res_id': pr.id})
        pr.invalidate_cache(['epa_count'])
        self.assertEqual(pr.epa_count, 1)
        act = pr.action_view_epa()
        self.assertEqual(act['res_model'], 'beast.fasttrack')
        self.assertIn(('res_id', '=', pr.id), act['domain'])
        # ERR action is scoped to the PR's event
        err_act = pr.action_view_err()
        self.assertEqual(err_act['res_model'], 'beast.err')
