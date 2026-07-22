# -*- coding: utf-8 -*-
"""Track E5 — external committee reviewers (member_kind), barred from the
commercial committee (policy §3.3.3)."""
from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestExternalReviewer(TransactionCase):

    def setUp(self):
        super().setUp()
        env = self.env
        pr = env['beast.proc.request'].sudo().create({'context_type': 'event'})
        case = env['beast.sourcing.case'].sudo().create({'pr_id': pr.id})
        self.tender = env['beast.tender.event'].sudo().create({
            'name': 'ER Tender', 'sourcing_case_id': case.id})
        self.ext = env['res.users'].create({
            'name': 'External Reviewer', 'login': 'beast_ext_reviewer',
            'email': 'beast_ext_reviewer@beast.test',
            'groups_id': [(6, 0, [
                env.ref('base.group_user').id,
                env.ref('beast_proc_core.group_role_external_reviewer').id])]})

    def test_member_kind_stored(self):
        com = self.env['beast.committee'].sudo().create({
            'tender_id': self.tender.id, 'committee_type': 'Technical'})
        m = self.env['beast.committee.member'].sudo().create({
            'committee_id': com.id, 'user_id': self.ext.id,
            'role': 'voting', 'member_kind': 'external'})
        self.assertEqual(m.member_kind, 'external')

    def test_external_barred_from_commercial_committee(self):
        com = self.env['beast.committee'].sudo().create({
            'tender_id': self.tender.id, 'committee_type': 'Commercial'})
        self.env['beast.committee.member'].sudo().create({
            'committee_id': com.id, 'user_id': self.ext.id,
            'role': 'chair', 'member_kind': 'external'})
        with self.assertRaises(BeastProcError) as err:
            com.sudo().action_constitute()
        self.assertIn('APR-001', str(err.exception))
        self.assertIn('commercial', str(err.exception).lower())

    def test_external_allowed_on_technical_committee(self):
        """The commercial bar must NOT fire for a technical committee (it may
        still stop later for COI/quorum — just not the commercial-party rule)."""
        com = self.env['beast.committee'].sudo().create({
            'tender_id': self.tender.id, 'committee_type': 'Technical'})
        self.env['beast.committee.member'].sudo().create({
            'committee_id': com.id, 'user_id': self.ext.id,
            'role': 'chair', 'member_kind': 'external'})
        try:
            com.sudo().action_constitute()
        except BeastProcError as exc:
            # allowed to fail on a LATER control, but never the commercial bar
            self.assertNotIn('commercial', str(exc).lower())
