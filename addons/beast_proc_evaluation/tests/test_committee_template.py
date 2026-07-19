# -*- coding: utf-8 -*-
"""Reusable committee configuration: a named committee = members + a
designated head, defined once and instantiated (head preserved) per tender."""
from odoo.tests.common import TransactionCase, tagged
from odoo.exceptions import ValidationError


@tagged('post_install', '-at_install', 'beast_proc')
class TestCommitteeTemplate(TransactionCase):

    def _user(self, login):
        return self.env['res.users'].create({
            'name': login, 'login': login, 'email': '%s@beast.test' % login,
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref(
                                      'beast_proc_core.group_beast_user').id])]})

    def setUp(self):
        super().setUp()
        self.u1 = self._user('ct_chair')
        self.u2 = self._user('ct_sec')
        self.u3 = self._user('ct_member')
        self.CT = self.env['beast.committee.template']

    def _template(self):
        return self.CT.create({
            'name': 'Technical Committee', 'committee_type': 'Technical',
            'is_approving': True, 'quorum_count': 3,
            'member_ids': [
                (0, 0, {'user_id': self.u1.id, 'role': 'chair'}),
                (0, 0, {'user_id': self.u2.id, 'role': 'secretary'}),
                (0, 0, {'user_id': self.u3.id, 'role': 'voting'})]})

    def test_head_computed(self):
        ct = self._template()
        self.assertEqual(ct.head_user_id, self.u1)
        self.assertEqual(ct.member_count, 3)

    def test_single_head_constraint(self):
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            self.CT.create({'name': 'Two heads', 'member_ids': [
                (0, 0, {'user_id': self.u1.id, 'role': 'chair'}),
                (0, 0, {'user_id': self.u2.id, 'role': 'chair'})]})

    def test_live_committee_built_from_reusable_template(self):
        ct = self._template()
        etmpl = self.env['beast.evaluation.template'].create({
            'code': 'CT-TPL', 'name': 'CT',
            'committee_ids': [(0, 0, {
                'name': 'from-line', 'weight': 100.0,
                'committee_template_id': ct.id})]})
        pr = self.env['beast.proc.request'].create(
            {'context_type': 'corporate'})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        tender = self.env['beast.tender.event'].create(
            {'name': 'CT Tender', 'sourcing_case_id': case.id})
        ev = self.env['beast.evaluation'].create({'tender_id': tender.id})
        ev._apply_template(etmpl)
        committee = ev.committee_ids
        self.assertEqual(len(committee), 1)
        # structural attrs come from the reusable committee; weight from the line
        self.assertEqual(committee.committee_type, 'Technical')
        self.assertTrue(committee.is_approving)
        self.assertEqual(committee.weight, 100.0)
        # members + head preserved
        self.assertEqual(len(committee.member_ids), 3)
        chair = committee.member_ids.filtered(lambda m: m.role == 'chair')
        self.assertEqual(chair.user_id, self.u1)
        sec = committee.member_ids.filtered(lambda m: m.role == 'secretary')
        self.assertEqual(sec.user_id, self.u2)
