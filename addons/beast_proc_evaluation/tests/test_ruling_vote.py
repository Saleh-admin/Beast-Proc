# -*- coding: utf-8 -*-
"""Tender-engagement RULING VOTE: among the APPROVING committees, the
highest-weight ("primary shareholder") committee's head decision is the
binding engagement verdict — a lower-weight head cannot override it, and a
heavier NON-approving (score-only) committee never rules (A + B-i)."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestRulingVote(TransactionCase):

    def setUp(self):
        super().setUp()
        pr = self.env['beast.proc.request'].create(
            {'context_type': 'corporate'})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        self.tender = self.env['beast.tender.event'].create(
            {'name': 'RV Tender', 'sourcing_case_id': case.id})
        self.ev = self.env['beast.evaluation'].create(
            {'tender_id': self.tender.id})
        self.big = self.env['beast.committee'].create({
            'tender_id': self.tender.id, 'evaluation_id': self.ev.id,
            'name': 'Business (majority)', 'weight': 70.0,
            'is_approving': True})
        self.small = self.env['beast.committee'].create({
            'tender_id': self.tender.id, 'evaluation_id': self.ev.id,
            'name': 'Technical (minority)', 'weight': 30.0,
            'is_approving': True})

    def test_primary_shareholder_rules(self):
        self.big.decision = 'approved'
        self.small.decision = 'rejected'
        self.ev.invalidate_cache()
        self.assertEqual(self.ev.ruling_committee_id, self.big)
        self.assertEqual(self.ev.engagement_verdict, 'approved')

    def test_minority_head_cannot_override(self):
        # majority rejects, minority approves → the majority verdict stands
        self.big.decision = 'rejected'
        self.small.decision = 'approved'
        self.ev.invalidate_cache()
        self.assertEqual(self.ev.ruling_committee_id, self.big)
        self.assertEqual(self.ev.engagement_verdict, 'rejected')

    def test_heavier_non_approving_never_rules(self):
        self.env['beast.committee'].create({
            'tender_id': self.tender.id, 'evaluation_id': self.ev.id,
            'name': 'Finance (score-only)', 'weight': 90.0,
            'is_approving': False})
        self.big.decision = 'approved'
        self.ev.invalidate_cache()
        self.assertEqual(self.ev.ruling_committee_id, self.big)
        self.assertEqual(self.ev.engagement_verdict, 'approved')
