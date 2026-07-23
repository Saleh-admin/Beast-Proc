# -*- coding: utf-8 -*-
"""Reviewer-portal batch scoring is ALL-OR-NOTHING (hardening, external
review 2026-07-23): one invalid row (e.g. a missing mandatory reason) must
never leave the earlier rows of the same submission committed behind an
error page. Controller-level proof: row 1 valid, row 2 invalid → the
response reports the failure and NEITHER score persists."""
import re

from odoo.tests.common import HttpCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestReviewerPortalAtomicity(HttpCase):

    def setUp(self):
        super().setUp()
        env = self.env
        ref = env.ref
        self.password = 'BeastReviewer!234'
        self.reviewer = env['res.users'].with_context(
            no_reset_password=True).create({
                'name': 'Atomic Reviewer', 'login': 'beast_atomic_reviewer',
                'email': 'beast_atomic_reviewer@beast.test',
                'password': self.password,
                'groups_id': [(6, 0, [
                    ref('base.group_user').id,
                    ref('beast_proc_core.group_beast_user').id,
                    ref('beast_proc_core.group_role_technical_evaluator').id,
                ])]})
        pr = env['beast.proc.request'].sudo().create(
            {'context_type': 'corporate'})
        case = env['beast.sourcing.case'].sudo().create({'pr_id': pr.id})
        self.tender = env['beast.tender.event'].sudo().create({
            'name': 'ATOM Tender', 'sourcing_case_id': case.id})
        crit = env['beast.tender.criterion'].sudo().create({
            'tender_id': self.tender.id, 'name': 'Method',
            'kind': 'technical', 'weight': 100.0})
        self.invitations = env['beast.vendor.invitation'].sudo()
        for name in ('ATOM Vendor A', 'ATOM Vendor B'):
            partner = env['res.partner'].sudo().create({'name': name})
            profile = env['beast.vendor.profile'].sudo().create(
                {'partner_id': partner.id,
                 'qualification_status': 'qualified'})
            self.invitations |= env['beast.vendor.invitation'].sudo().create(
                {'tender_id': self.tender.id,
                 'vendor_profile_id': profile.id})
        self.evaluation = env['beast.evaluation'].sudo().create(
            {'tender_id': self.tender.id})
        self.evaluation.sudo().write({'state': 'in_progress'})
        self.assignment = env['beast.evaluation.assignment'].sudo().create({
            'evaluation_id': self.evaluation.id, 'criterion_id': crit.id,
            'evaluator_id': self.reviewer.id})

    def test_invalid_row_rolls_back_the_whole_batch(self):
        self.authenticate('beast_atomic_reviewer', self.password)
        page = self.url_open('/reviewer/beast/eval/%d' % self.evaluation.id)
        token = re.search(
            rb'name="csrf_token"\s+value="([^"]+)"', page.content)
        self.assertTrue(token, 'the reviewer form must carry a CSRF token')
        inv1, inv2 = self.invitations
        a = self.assignment
        response = self.url_open(
            '/reviewer/beast/eval/%d/score' % self.evaluation.id, data={
                'csrf_token': token.group(1).decode(),
                # row 1: valid
                's_%d_%d_score' % (a.id, inv1.id): '80',
                's_%d_%d_reason' % (a.id, inv1.id): 'Solid methodology.',
                # row 2: INVALID — the mandatory reason is missing (ATT-001)
                's_%d_%d_score' % (a.id, inv2.id): '90',
            })
        self.assertIn('error=', response.url,
                      'the response must report the failed batch')
        self.assertFalse(
            self.env['beast.evaluation.score'].sudo().search([
                ('evaluation_id', '=', self.evaluation.id)]),
            'no score of the failed batch may persist (all-or-nothing)')
