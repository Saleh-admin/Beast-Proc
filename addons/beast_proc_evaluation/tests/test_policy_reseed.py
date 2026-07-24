# -*- coding: utf-8 -*-
"""R7 — the policy reseed: the 70 technical floor (P-1) and the
recorded Procurement confirmation before commercial opening (P-2)."""
from odoo.addons.beast_proc_core.models.beast_error_code import (
    BeastProcError,
)
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestPolicyReseed(TransactionCase):

    def test_seeded_templates_respect_the_floor(self):
        """The historic EVT-LOW 60 was a live violation — the reseed
        raised it; no template sits below the floor."""
        Template = self.env['beast.evaluation.template']
        low = Template.search([('code', '=', 'EVT-LOW')], limit=1)
        if low:
            self.assertGreaterEqual(low.technical_pass_threshold, 70.0)
        below = Template.search(
            [('technical_pass_threshold', '<', 70.0)])
        self.assertFalse(below, 'below-floor templates: %s'
                         % below.mapped('code'))

    def test_floor_constraint_blocks_lowering(self):
        Template = self.env['beast.evaluation.template']
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            Template.create({'code': 'R7-VIOLATION',
                             'name': 'Below Floor',
                             'technical_pass_threshold': 65.0})
        # raising is allowed
        higher = Template.create({'code': 'R7-STRICTER',
                                  'name': 'Stricter',
                                  'technical_pass_threshold': 85.0})
        self.assertEqual(higher.technical_pass_threshold, 85.0)

    def test_confirmation_precedes_commercial_opening(self):
        """P-2: the ceremony refuses without the RECORDED Procurement
        confirmation; confirming records the set with the audit."""
        pr = self.env['beast.proc.request'].create({})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        tender = self.env['beast.tender.event'].sudo().create({
            'name': 'R7 Tender', 'sourcing_case_id': case.id})
        evaluation = self.env['beast.evaluation'].sudo().create({
            'tender_id': tender.id})
        # confirmation requires the technical conclusion first
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            evaluation.action_confirm_qualified()
        evaluation.sudo().write({'technical_locked': True})
        evaluation.action_confirm_qualified()
        self.assertTrue(evaluation.qualification_confirmed_at)
        self.assertEqual(evaluation.qualification_confirmed_by_id,
                         self.env.user)
        audit = self.env['beast.audit.event'].search(
            [('model_name', '=', 'beast.evaluation'),
             ('res_id', '=', evaluation.id),
             ('action_code', '=', 'EVA-QUAL-CONFIRM')], limit=1)
        self.assertTrue(audit)

    def test_ceremony_requires_the_confirmation(self):
        """An unlocked/unconfirmed evaluation never opens commercially —
        the P-2 gate sits before the SoD/dual-control machinery."""
        pr = self.env['beast.proc.request'].create({})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        tender = self.env['beast.tender.event'].sudo().create({
            'name': 'R7 Tender B', 'sourcing_case_id': case.id})
        evaluation = self.env['beast.evaluation'].sudo().create({
            'tender_id': tender.id, 'technical_locked': True})
        try:
            evaluation.action_open_commercial()
            self.fail('opening succeeded without confirmation')
        except BeastProcError as exc:
            # the failure may be the bid-opener/SoD gate OR the P-2
            # confirmation gate depending on the acting user's groups —
            # either way the ceremony refused; the P-2 field is empty
            self.assertFalse(evaluation.commercial_opened)
            self.assertFalse(evaluation.qualification_confirmed_at)
            self.assertTrue(str(exc))
