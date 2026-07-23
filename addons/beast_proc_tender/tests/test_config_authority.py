# -*- coding: utf-8 -*-
"""Config-first authority (2026-07-19 directive): role gates are NOT
hard-coded — the authorised group(s) for an approval action resolve from
ir.config_parameter (per-action 'beast_authority.<key>' or per-role
'beast_authority.role.<group_xmlid>'), defaulting to the shipped group so
behaviour is unchanged until the business reconfigures it."""
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError

HEAD = 'beast_proc_core.group_role_head_procurement'
TENDER_ADMIN = 'beast_proc_core.group_role_tender_admin'


@tagged('post_install', '-at_install', 'beast_proc')
class TestConfigAuthority(TransactionCase):

    def setUp(self):
        super().setUp()
        ref = self.env.ref
        groups = [ref('base.group_user').id,
                  ref('beast_proc_core.group_beast_user').id,
                  ref(TENDER_ADMIN).id]   # tender_admin (NOT head of proc)
        self.user = self.env['res.users'].create({
            'name': 'CA User', 'login': 'ca_user', 'email': 'ca@beast.test',
            'groups_id': [(6, 0, groups)]})
        pr = self.env['beast.proc.request'].create(
            {'context_type': 'corporate'})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        self.tender = self.env['beast.tender.event'].create(
            {'name': 'CA Tender', 'sourcing_case_id': case.id})
        self.tender.sudo().write({'state': 'evaluation'})
        self.ICP = self.env['ir.config_parameter'].sudo()

    def test_default_authority_blocks_non_head(self):
        # default: only Head of Procurement marks awarded — tender_admin can't
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.tender.with_user(self.user).action_mark_awarded()

    def test_per_action_override_grants_authority(self):
        self.ICP.set_param('beast_authority.tender_award', TENDER_ADMIN)
        self.tender.with_user(self.user).action_mark_awarded()
        self.assertEqual(self.tender.state, 'awarded')

    def test_per_role_override_grants_authority(self):
        self.ICP.set_param('beast_authority.role.%s' % HEAD, TENDER_ADMIN)
        self.tender.with_user(self.user).action_mark_awarded()
        self.assertEqual(self.tender.state, 'awarded')

    def test_envelope_full_access_override(self):
        """The envelope full-access set resolves config-first too: by
        default a technical evaluator stays blocked (TND-001) on a
        commercial envelope; one 'beast_authority.tender.envelope_full_access'
        param re-points the full-access set without a code change."""
        TECH = 'beast_proc_core.group_role_technical_evaluator'
        ref = self.env.ref
        tech_user = self.env['res.users'].create({
            'name': 'CA Tech Eval', 'login': 'ca_tech_eval',
            'email': 'ca_tech@beast.test',
            'groups_id': [(6, 0, [ref('base.group_user').id,
                                  ref('beast_proc_core.group_beast_user').id,
                                  ref(TECH).id])]})
        partner = self.env['res.partner'].create({'name': 'CA Vendor'})
        vendor = self.env['beast.vendor.profile'].create({
            'partner_id': partner.id, 'qualification_status': 'qualified'})
        invitation = self.env['beast.vendor.invitation'].create({
            'tender_id': self.tender.id, 'vendor_profile_id': vendor.id})
        submission = self.env['beast.bid.submission'].create({
            'invitation_id': invitation.id, 'envelope': 'commercial'})
        # default: the shipped full-access set excludes the evaluator
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            submission.with_user(tech_user).check_envelope_access()
        # config-first: the business re-points the full-access set
        self.ICP.set_param(
            'beast_authority.tender.envelope_full_access', TECH)
        submission.with_user(tech_user).check_envelope_access()
