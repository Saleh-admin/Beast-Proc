# -*- coding: utf-8 -*-
"""Vendor profile + scorecard tests (flows 9.5 / 9.16, R-002 / R-008 / D10)."""
from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestVendorCommon(TransactionCase):

    def setUp(self):
        super().setUp()
        Users = self.env['res.users'].with_context(no_reset_password=True)

        def _user(login, group_xmlids):
            groups = [self.env.ref('base.group_user').id]
            groups += [self.env.ref(x).id for x in group_xmlids]
            return Users.create({
                'name': login, 'login': login, 'email': '%s@test.beast' % login,
                'groups_id': [(6, 0, groups)],
            })

        self.buyer_user = _user('beast_vnd_buyer',
                                ['beast_proc_core.group_role_buyer'])
        self.head_user = _user('beast_vnd_head',
                               ['beast_proc_core.group_role_head_procurement'])
        self.vpo_a = _user('beast_vnd_vpo_a',
                           ['beast_proc_core.group_role_vendor_performance_owner'])
        self.vpo_b = _user('beast_vnd_vpo_b',
                           ['beast_proc_core.group_role_vendor_performance_owner'])
        self.Profile = self.env['beast.vendor.profile']
        self.Scorecard = self.env['beast.vendor.scorecard']
        self.Audit = self.env['beast.audit.event']

    # -- helpers -------------------------------------------------------
    def _partner(self, name):
        return self.env['res.partner'].create({
            'name': name, 'supplier_rank': 1, 'is_company': True,
        })

    def _profile(self, name):
        return self.Profile.create({'partner_id': self._partner(name).id})

    def _audit_events(self, record, action_code):
        return self.Audit.search([
            ('model_name', '=', record._name), ('res_id', '=', record.id),
            ('action_code', '=', action_code)])

    def _scorecard(self, profile, lines, user=None):
        return self.Scorecard.with_user(user or self.vpo_a).create({
            'vendor_profile_id': profile.id,
            'line_ids': [(0, 0, line) for line in lines],
        })

    def _good_lines(self, score_a=80.0, score_b=80.0):
        return [
            {'criterion': 'Delivery', 'weight': 60.0, 'score': score_a,
             'reason': 'On-time delivery across the period.'},
            {'criterion': 'HSE', 'weight': 40.0, 'score': score_b,
             'reason': 'No HSE incidents recorded.'},
        ]


class TestVendorProfile(TestVendorCommon):

    # -- portal identity chain (R-002 / D5) ----------------------------
    def test_profile_auto_links_portal_vendor(self):
        partner = self._partner('Portal Linked Vendor')
        portal = self.env['portal.vendor'].create({'partner_id': partner.id})
        profile = self.Profile.create({'partner_id': partner.id})
        self.assertEqual(profile.portal_vendor_id, portal,
                         "Profile must auto-resolve partner.vendor_id on create")
        self.assertEqual(profile.portal_state, 'new')
        self.assertFalse(profile.portal_info_validated)
        self.assertTrue(self._audit_events(profile, 'VND-PORTAL-LINK'))

    def test_sync_portal_link_after_creation(self):
        partner = self._partner('Late Portal Vendor')
        profile = self.Profile.create({'partner_id': partner.id})
        self.assertFalse(profile.portal_vendor_id)
        portal = self.env['portal.vendor'].create({'partner_id': partner.id})
        profile._sync_portal_link()
        self.assertEqual(profile.portal_vendor_id, portal)

    # -- THE invitation gate -------------------------------------------
    def test_assert_invitable_gate(self):
        profile = self._profile('Gate Vendor')
        # unqualified → QUO-001
        with self.assertRaises(BeastProcError) as cm:
            profile.assert_invitable()
        self.assertEqual(cm.exception.beast_code, 'QUO-001')
        self.assertIn('Gate Vendor', str(cm.exception))
        self.assertIn('qualification status', str(cm.exception))
        # qualified + restricted → QUO-001 naming the restriction
        profile.action_mark_qualified()
        profile.with_user(self.head_user).action_restrict(
            'restricted', 'Pending compliance review.')
        with self.assertRaises(BeastProcError) as cm:
            profile.assert_invitable()
        self.assertEqual(cm.exception.beast_code, 'QUO-001')
        self.assertIn('Restricted', str(cm.exception))
        # qualified + none → passes
        profile.with_user(self.head_user).action_lift_restriction(
            'Compliance review closed without findings.')
        self.assertTrue(profile.assert_invitable())
        self.assertIn(profile, self.Profile.get_invitable_profiles())

    def test_qualification_flow_and_audit(self):
        profile = self._profile('Qualifying Vendor')
        profile.with_user(self.buyer_user).action_start_qualification()
        self.assertEqual(profile.qualification_status, 'in_progress')
        self.assertTrue(self._audit_events(profile, 'VND-QUAL-START'))
        task = self.env['beast.task'].search([
            ('model_name', '=', profile._name), ('res_id', '=', profile.id)])
        self.assertTrue(task, "Start qualification must create a buyer worklist task")
        self.assertEqual(task.role_group_id,
                         self.env.ref('beast_proc_core.group_role_buyer'))
        profile.action_mark_qualified()
        self.assertEqual(profile.qualification_status, 'qualified')
        # context_today: the clock the model stamps with — Date.today() is
        # the UTC date and drifts a day behind around midnight in an
        # eastern user timezone
        today = fields.Date.context_today(profile)
        self.assertEqual(profile.qualified_on, today)
        validity = int(self.env['ir.config_parameter'].sudo().get_param(
            'beast_vendor.qualification_validity_days', '365'))
        self.assertEqual(profile.qualification_expiry,
                         today + timedelta(days=validity))
        self.assertTrue(self._audit_events(profile, 'VND-QUALIFIED'))

    def test_mark_qualified_requires_survey_answer(self):
        profile = self._profile('Survey Vendor')
        survey = self.env['survey.survey'].create({'title': 'Vendor Prequalification'})
        profile.qualification_survey_id = survey
        with self.assertRaises(BeastProcError) as cm:
            profile.action_mark_qualified()
        self.assertEqual(cm.exception.beast_code, 'ATT-001')

    # -- restriction (independent approval authority) ------------------
    def test_restriction_requires_head_and_reason(self):
        profile = self._profile('Restrictable Vendor')
        # buyer lacks the independent approval authority
        with self.assertRaises(BeastProcError) as cm:
            profile.with_user(self.buyer_user).action_restrict(
                'suspended', 'Fraud indications.')
        self.assertEqual(cm.exception.beast_code, 'APR-001')
        # head without a reason is blocked
        with self.assertRaises(BeastProcError) as cm:
            profile.with_user(self.head_user).action_restrict('suspended', '')
        self.assertEqual(cm.exception.beast_code, 'APR-001')
        # direct restriction writes are blocked (must use guarded action)
        with self.assertRaises(BeastProcError):
            profile.with_user(self.head_user).write({'restriction': 'suspended'})
        # head + reason succeeds; suspension carries the Guardian flag
        profile.with_user(self.head_user).action_restrict(
            'suspended', 'Fraud investigation opened by Legal.')
        self.assertEqual(profile.restriction, 'suspended')
        self.assertEqual(profile.restricted_by_id, self.head_user)
        event = self._audit_events(profile, 'VND-RESTRICT')
        self.assertTrue(event)
        self.assertTrue(event[0].guardian_flag,
                        "Suspension must raise the Guardian flag")
        # lift needs the same authority
        with self.assertRaises(BeastProcError):
            profile.with_user(self.buyer_user).action_lift_restriction('Cleared.')
        profile.with_user(self.head_user).action_lift_restriction(
            'Investigation closed, vendor cleared.')
        self.assertEqual(profile.restriction, 'none')
        self.assertTrue(self._audit_events(profile, 'VND-RESTRICT-LIFT'))

    # -- expiry cron ----------------------------------------------------
    def test_qualification_expiry_cron(self):
        profile = self._profile('Expiring Vendor')
        profile.action_mark_qualified()
        profile.write({
            'qualification_expiry': fields.Date.today() - timedelta(days=1)})
        expired = self.Profile._cron_expire_qualifications()
        self.assertIn(profile, expired)
        self.assertEqual(profile.qualification_status, 'expired')
        self.assertTrue(self._audit_events(profile, 'VND-QUAL-EXPIRED'))
        task = self.env['beast.task'].search([
            ('model_name', '=', profile._name), ('res_id', '=', profile.id),
            ('name', 'like', 'Re-qualify')])
        self.assertTrue(task, "Expiry must open a re-qualification task")
        # expired vendors fail the invitation gate again
        with self.assertRaises(BeastProcError):
            profile.assert_invitable()

    # -- merge survival (R-008) ------------------------------------------
    def test_merge_survival_fk_remap(self):
        """R-008 merge-survival emulation.

        The full wizard path (``base.partner.merge.automatic.wizard``) is hard
        to execute in this test environment: ``mdl_vendor_merge_control``
        requires a ``merge_reason`` and a dedicated permission group. This
        test therefore emulates exactly what the wizard's
        ``_update_foreign_keys`` does to this model — re-pointing the
        ``partner_id`` FK from the merged partner (B) to the surviving
        partner (A) — and asserts the profile survives intact. The full
        wizard-path merge is covered in Part D integration testing.
        """
        partner_a = self._partner('Merge Survivor A')
        partner_b = self._partner('Merge Victim B')
        profile = self.Profile.create({'partner_id': partner_b.id})
        profile.action_mark_qualified()
        qualified_on = profile.qualified_on
        # emulate the wizard's FK re-map (B → A)
        profile.write({'partner_id': partner_a.id})
        self.assertEqual(profile.partner_id, partner_a)
        self.assertEqual(profile.qualification_status, 'qualified',
                         "Qualification data must survive the merge re-map")
        self.assertEqual(profile.qualified_on, qualified_on)
        self.assertNotIn(profile, self.Profile.verify_partner_links())
        # find-or-create resolves to the surviving profile, never duplicates
        self.assertEqual(self.Profile._find_or_create_for_partner(partner_a),
                         profile)
        # integrity check flags archived/missing partners post-merge
        partner_a.active = False
        self.assertIn(profile, self.Profile.verify_partner_links())


class TestVendorScorecard(TestVendorCommon):

    def test_submit_blocks_weights_not_100(self):
        profile = self._profile('Weights Vendor')
        card = self._scorecard(profile, [
            {'criterion': 'Delivery', 'weight': 50.0, 'score': 80.0,
             'reason': 'ok'},
            {'criterion': 'HSE', 'weight': 40.0, 'score': 70.0,
             'reason': 'ok'},
        ])
        with self.assertRaises(BeastProcError) as cm:
            card.with_user(self.vpo_a).action_submit()
        self.assertEqual(cm.exception.beast_code, 'THR-001')

    def test_submit_blocks_score_without_reason(self):
        profile = self._profile('Reason Vendor')
        card = self._scorecard(profile, [
            {'criterion': 'Delivery', 'weight': 60.0, 'score': 80.0,
             'reason': 'Documented.'},
            {'criterion': 'HSE', 'weight': 40.0, 'score': 70.0},
        ])
        with self.assertRaises(BeastProcError) as cm:
            card.with_user(self.vpo_a).action_submit()
        self.assertEqual(cm.exception.beast_code, 'ATT-001')

    def test_score_out_of_range_blocked(self):
        profile = self._profile('Range Vendor')
        with self.assertRaises(BeastProcError):
            self._scorecard(profile, [
                {'criterion': 'Delivery', 'weight': 100.0, 'score': 140.0,
                 'reason': 'impossible'}])

    def test_approval_sod_and_rolling_score(self):
        profile = self._profile('Scored Vendor')
        card = self._scorecard(profile, self._good_lines(80.0, 80.0))
        card.with_user(self.vpo_a).action_submit()
        # creator cannot approve their own scorecard (no self-scoring)
        with self.assertRaises(BeastProcError) as cm:
            card.with_user(self.vpo_a).action_approve()
        self.assertEqual(cm.exception.beast_code, 'APR-001')
        # a buyer (not performance owner) cannot approve either
        with self.assertRaises(BeastProcError):
            card.with_user(self.buyer_user).action_approve()
        # independent performance owner approves
        card.with_user(self.vpo_b).action_approve()
        self.assertEqual(card.state, 'approved')
        self.assertAlmostEqual(card.total_score, 80.0, places=2)
        self.assertAlmostEqual(profile.rolling_score, 80.0, places=2)
        self.assertEqual(profile.last_scorecard_id, card)
        self.assertTrue(self._audit_events(profile, 'PERF-SCORE'))
        # second approved scorecard → simple mean
        card2 = self._scorecard(profile, self._good_lines(60.0, 60.0))
        card2.with_user(self.vpo_a).action_submit()
        card2.with_user(self.vpo_b).action_approve()
        self.assertAlmostEqual(profile.rolling_score, 70.0, places=2)
        self.assertEqual(profile.last_scorecard_id, card2)

    def test_low_score_soft_flag_only(self):
        profile = self._profile('Low Score Vendor')
        self.assertEqual(profile.classification, 'approved')
        card = self._scorecard(profile, self._good_lines(40.0, 40.0))
        card.with_user(self.vpo_a).action_submit()
        card.with_user(self.vpo_b).action_approve()
        # D10: soft flag — classification only, never restriction
        self.assertEqual(profile.classification, 'improvement_plan')
        self.assertEqual(profile.restriction, 'none',
                         "Low score must NEVER auto-restrict (D10)")
        low_event = self._audit_events(profile, 'PERF-LOW-SCORE')
        self.assertTrue(low_event)
        self.assertFalse(low_event[0].guardian_flag)
        self.assertTrue(self._audit_events(profile, 'VND-CLASSIFY'))

    def test_low_score_flag_only_when_plain_approved(self):
        profile = self._profile('Preferred Vendor')
        profile.write({'classification': 'preferred'})
        card = self._scorecard(profile, self._good_lines(30.0, 30.0))
        card.with_user(self.vpo_a).action_submit()
        card.with_user(self.vpo_b).action_approve()
        self.assertEqual(
            profile.classification, 'preferred',
            "Soft flag applies only when classification is currently 'approved'")
        self.assertTrue(self._audit_events(profile, 'PERF-LOW-SCORE'))


@tagged('post_install', '-at_install', 'beast_proc')
class TestPortalQualificationSync(TestVendorCommon):
    """portal.vendor is the qualification system of record: its approval
    qualifies the BEAST profile (creating it when missing); its expiry
    expires the qualification."""

    def _portal_vendor(self):
        partner = self._partner('Portal Sync Vendor Co')
        return self.env['portal.vendor'].create({'partner_id': partner.id})

    def test_portal_approval_creates_and_qualifies_profile(self):
        portal = self._portal_vendor()
        self.assertFalse(self.Profile.search(
            [('partner_id', '=', portal.partner_id.id)]))
        portal.write({'state': 'approved'})
        profile = self.Profile.search(
            [('partner_id', '=', portal.partner_id.id)])
        self.assertEqual(len(profile), 1)
        self.assertEqual(profile.qualification_status, 'qualified')
        self.assertEqual(portal.beast_qualification_status, 'qualified')

    def test_portal_expiry_expires_qualification(self):
        portal = self._portal_vendor()
        portal.write({'state': 'approved'})
        profile = self.Profile.search(
            [('partner_id', '=', portal.partner_id.id)])
        portal.write({'state': 'expired'})
        self.assertEqual(profile.qualification_status, 'expired')
        with self.assertRaises(BeastProcError):
            profile.assert_invitable()
