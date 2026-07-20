# -*- coding: utf-8 -*-
"""A non-eval user (e.g. a Business Approver) must be able to OPEN a PR that
has an evaluation. beast.evaluation is gated to eval roles, so the PR-hub
count computes + Action HQ read it with sudo; the Evaluation tab stays gated.
Regression for the AccessError when an approver opened such a PR."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestPrEvaluationAccess(TransactionCase):

    def setUp(self):
        super().setUp()
        ref = self.env.ref
        base = [ref('base.group_user').id,
                ref('beast_proc_core.group_beast_user').id]
        # a Business Approver — deliberately NOT any evaluation role
        self.approver = self.env['res.users'].create({
            'name': 'PA Approver', 'login': 'pa_approver',
            'email': 'pa@beast.test',
            'groups_id': [(6, 0, base + [
                ref('beast_proc_core.group_role_business_approver').id])]})
        pr = self.env['beast.proc.request'].create(
            {'context_type': 'corporate'})
        self.pr = pr
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        tender = self.env['beast.tender.event'].create(
            {'name': 'PA Tender', 'sourcing_case_id': case.id})
        self.env['beast.evaluation'].create({'tender_id': tender.id})

    def test_approver_can_read_pr_counts(self):
        pr = self.pr.with_user(self.approver)
        # these compute over beast.evaluation (no beast_user read) — must not raise
        self.assertEqual(pr.evaluation_count, 1)
        self.assertGreaterEqual(pr.committee_count, 0)

    def test_approver_can_open_pr_form(self):
        # the exact web path: read every field the form view exposes to this
        # user. The restricted One2many fields (evaluation_ids /
        # tender_event_ids) carry field-level groups, so they are absent from
        # the approver's view and never read → no AccessError.
        PR = self.env['beast.proc.request'].with_user(self.approver)
        fv = PR.fields_view_get(view_type='form')
        self.assertNotIn('evaluation_ids', fv['fields'])
        self.pr.with_user(self.approver).read(list(fv['fields'].keys()))

    def test_approver_hq_excludes_evaluation_workspace(self):
        pr = self.pr.with_user(self.approver)
        keys = [a['key'] for a in pr._hq_actions()]
        # no crash, and the eval-gated workspace is not offered to the approver
        self.assertNotIn('evaluation_workspace', keys)
