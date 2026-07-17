# -*- coding: utf-8 -*-
"""Tender & bid-management tests (flows 9.6/9.7 acceptance criteria).

Covers: template publish envelope separation (price token → TND-001);
the protected qualification gate on invitations (QUO-001); release
validations (weights=100 per kind — both kinds for RFP —, future deadline,
≥1 invitation), the release freeze (post-release template swap / criteria
edits → TND-001), the stable content hash recorded in the TND-RELEASE
audit; the addendum as the sanctioned deadline-change path and its
mandatory acknowledgement before submit; submission validations (mandatory
fields ATT-001, locked buyer values TND-001), on-time vs late handling,
sealing at close (late bids never sealed), versioned resubmission;
clarification publishing (equal visibility) and the envelope-separation
access guard (SEC-ENVELOPE-ATTEMPT, guardian-flagged).
"""
import json
from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestTender(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Template = self.env['beast.response.template']
        self.Tender = self.env['beast.tender.event']
        self.Invitation = self.env['beast.vendor.invitation']
        self.Clarification = self.env['beast.tender.clarification']
        self.Addendum = self.env['beast.tender.addendum']
        self.Submission = self.env['beast.bid.submission']
        self.Audit = self.env['beast.audit.event']
        self.item = self.env.ref(
            'beast_proc_catalogue.catalogue_item_sample_laptop')
        self.uom_unit = self.env.ref('uom.product_uom_unit')
        group_user = self.env.ref('base.group_user')
        beast_user = self.env.ref('beast_proc_core.group_beast_user')

        def make_user(name, login, group_xmlid):
            return self.env['res.users'].create({
                'name': name, 'login': login,
                'email': '%s@test.example' % login,
                'groups_id': [(6, 0, [
                    group_user.id, beast_user.id,
                    self.env.ref(group_xmlid).id])],
            })
        self.tender_admin = make_user(
            'TND Admin', 'tnd_test_admin',
            'beast_proc_core.group_role_tender_admin')
        self.head_user = make_user(
            'TND Head', 'tnd_test_head',
            'beast_proc_core.group_role_head_procurement')
        self.tech_eval = make_user(
            'TND Tech Evaluator', 'tnd_test_tech_eval',
            'beast_proc_core.group_role_technical_evaluator')
        self._seq = 0

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _make_case(self, route='rfq'):
        """A sourcing case carrying the confirmed route (the tender's
        ``method`` is related from it)."""
        self._seq += 1
        pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate',
            'org_unit_ref': 'OU-TND-%02d' % self._seq,
            'need_date': fields.Date.today() + timedelta(days=90),
            'line_ids': [(0, 0, {
                'name': 'Tender test line',
                'catalogue_item_id': self.item.id,
                'quantity': 1.0,
                'uom_id': self.uom_unit.id,
                'price_estimate': 400000.0,
            })],
        })
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        case.write({'selected_route': route, 'min_vendor_threshold': 1})
        return case

    def _make_template(self, publish=True, extra_fields=None):
        template = self.Template.create({
            'name': 'RFQ Response Template %s' % self._seq,
            'field_ids': [
                (0, 0, {'name': 'Delivery Approach', 'field_type': 'text',
                        'envelope': 'technical', 'mandatory': True,
                        'sequence': 1}),
                (0, 0, {'name': 'Total Bid Price (SAR)',
                        'field_type': 'number', 'envelope': 'commercial',
                        'mandatory': True, 'sequence': 2}),
                (0, 0, {'name': 'Currency', 'field_type': 'text',
                        'envelope': 'administrative',
                        'is_locked_value': True, 'locked_value': 'SAR',
                        'sequence': 3}),
            ] + [(0, 0, vals) for vals in (extra_fields or [])],
        })
        if publish:
            template.with_user(self.tender_admin).action_publish()
        return template

    def _make_vendor(self, name, qualified=True):
        partner = self.env['res.partner'].create({'name': name})
        return self.env['beast.vendor.profile'].create({
            'partner_id': partner.id,
            'qualification_status': 'qualified' if qualified else 'unqualified',
        })

    def _make_tender(self, route='rfq', template=None, invite=1,
                     criteria=None, deadline_hours=48):
        self._seq += 1
        case = self._make_case(route)
        now = fields.Datetime.now()
        if criteria is None:
            criteria = [
                {'name': 'Technical fit', 'kind': 'technical', 'weight': 100.0},
                {'name': 'Total cost', 'kind': 'commercial', 'weight': 100.0},
            ]
        tender = self.Tender.create({
            'name': 'Test Tender %s' % self._seq,
            'sourcing_case_id': case.id,
            'template_id': (template or self._make_template()).id,
            'submission_deadline': now + timedelta(hours=deadline_hours),
            'clarification_deadline': now + timedelta(hours=deadline_hours - 24),
            'criteria_ids': [(0, 0, vals) for vals in criteria],
        })
        for i in range(invite):
            vendor = self._make_vendor(
                'Bidder %s-%s' % (self._seq, i))
            self.Invitation.create({
                'tender_id': tender.id, 'vendor_profile_id': vendor.id})
        return tender

    def _release(self, tender):
        attachment = self.env['ir.attachment'].create({
            'name': 'tender_pack.pdf', 'datas': b'dGVuZGVyIHBhY2s=',
            'res_model': 'beast.tender.event', 'res_id': tender.id})
        tender.beast_attach_document(attachment, doc_type='specification')
        tender.with_user(self.tender_admin).action_approve_release()
        tender.with_user(self.tender_admin).action_release()
        return tender

    def _submit(self, tender, invitation=None, envelope='technical',
                payload=None):
        invitation = invitation or tender.invitation_ids[:1]
        submission = self.Submission.create({
            'invitation_id': invitation.id, 'envelope': envelope})
        defaults = {
            'technical': {'Delivery Approach': 'On-site within 2 weeks'},
            'commercial': {'Total Bid Price (SAR)': '350000'},
            'administrative': {'Currency': 'SAR'},
        }
        submission.action_vendor_submit(
            defaults[envelope] if payload is None else payload)
        return submission

    def _audit(self, record, action_code):
        return self.Audit.search([
            ('model_name', '=', record._name), ('res_id', '=', record.id),
            ('action_code', '=', action_code)])

    def _push_past_deadline(self, tender):
        """Test-only clock simulation through the sanctioned addendum flag
        (the ONLY path the freeze guard accepts)."""
        tender.with_context(beast_addendum_change=True).write({
            'submission_deadline':
                fields.Datetime.now() - timedelta(minutes=5)})

    # ------------------------------------------------------------------
    # Template: envelope separation + versioning
    # ------------------------------------------------------------------
    def test_template_publish_blocks_price_token_in_technical(self):
        template = self.Template.create({
            'name': 'Leaky Template',
            'field_ids': [(0, 0, {
                'name': 'Unit Price Breakdown', 'field_type': 'number',
                'envelope': 'technical'})],
        })
        with self.assertRaises(BeastProcError) as ctx:
            template.with_user(self.tender_admin).action_publish()
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        self.assertIn('technical envelope', str(ctx.exception))
        self.assertEqual(template.state, 'draft')
        # price token hidden in the help text is caught too
        template.field_ids.write({
            'name': 'Approach', 'help_text': 'include the total cost here'})
        with self.assertRaises(BeastProcError):
            template.with_user(self.tender_admin).action_publish()

    def test_template_publish_requires_field_and_audits(self):
        empty = self.Template.create({'name': 'Empty Template'})
        with self.assertRaises(BeastProcError) as ctx:
            empty.with_user(self.tender_admin).action_publish()
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        template = self._make_template()
        self.assertEqual(template.state, 'published')
        self.assertEqual(len(self._audit(template, 'TND-TPL-PUBLISH')), 1)
        # published content is immutable
        with self.assertRaises(BeastProcError):
            template.write({'name': 'Renamed'})
        with self.assertRaises(BeastProcError):
            template.field_ids[:1].write({'name': 'Edited'})
        # new version copies the lines and bumps the counter
        action = template.with_user(self.tender_admin).action_new_version()
        new = self.Template.browse(action['res_id'])
        self.assertEqual(new.version, template.version + 1)
        self.assertEqual(new.state, 'draft')
        self.assertEqual(len(new.field_ids), len(template.field_ids))

    # ------------------------------------------------------------------
    # Invitation: THE protected qualification gate
    # ------------------------------------------------------------------
    def test_invitation_gate_blocks_unqualified_vendor(self):
        tender = self._make_tender(invite=0)
        bad = self._make_vendor('Unqualified Co', qualified=False)
        with self.assertRaises(BeastProcError) as ctx:
            self.Invitation.create({
                'tender_id': tender.id, 'vendor_profile_id': bad.id})
        self.assertEqual(ctx.exception.beast_code, 'QUO-001')
        # the gate also fires on a vendor swap
        good = self._make_vendor('Qualified Co')
        invitation = self.Invitation.create({
            'tender_id': tender.id, 'vendor_profile_id': good.id})
        with self.assertRaises(BeastProcError) as ctx:
            invitation.write({'vendor_profile_id': bad.id})
        self.assertEqual(ctx.exception.beast_code, 'QUO-001')

    # ------------------------------------------------------------------
    # Release: validations, freeze, hash
    # ------------------------------------------------------------------
    def test_release_requires_weights_100_per_kind(self):
        tender = self._make_tender(criteria=[
            {'name': 'Technical fit', 'kind': 'technical', 'weight': 60.0}])
        with self.assertRaises(BeastProcError) as ctx:
            tender.with_user(self.tender_admin).action_approve_release()
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        self.assertIn('100', str(ctx.exception))

    def test_release_rfp_requires_both_criterion_kinds(self):
        tender = self._make_tender(route='rfp', criteria=[
            {'name': 'Technical fit', 'kind': 'technical', 'weight': 100.0}])
        with self.assertRaises(BeastProcError) as ctx:
            tender.with_user(self.tender_admin).action_approve_release()
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        self.assertIn('commercial', str(ctx.exception).lower())

    def test_release_requires_future_deadline_and_invitation(self):
        tender = self._make_tender(invite=0)
        with self.assertRaises(BeastProcError) as ctx:
            tender.with_user(self.tender_admin).action_approve_release()
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        self.assertIn('invitation', str(ctx.exception))
        vendor = self._make_vendor('Deadline Co')
        self.Invitation.create({
            'tender_id': tender.id, 'vendor_profile_id': vendor.id})
        tender.write({'submission_deadline':
                      fields.Datetime.now() - timedelta(hours=1)})
        with self.assertRaises(BeastProcError) as ctx:
            tender.with_user(self.tender_admin).action_approve_release()
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        self.assertIn('future', str(ctx.exception))

    def test_release_min_invitations_gate_and_exception(self):
        """Merge plan 4.1: fewer invitations than the configured minimum
        blocks the release unless a documented exception is recorded —
        the exceptional release is guardian-flagged."""
        tender = self._make_tender(invite=1)
        tender.sourcing_case_id.write({'min_vendor_threshold': 3})
        with self.assertRaises(BeastProcError) as ctx:
            tender.with_user(self.tender_admin).action_approve_release()
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        self.assertIn('minimum', str(ctx.exception))
        tender.write({'min_invitation_exception':
                      'Single-source market — documented in the case.'})
        self._release(tender)
        self.assertEqual(tender.state, 'released')
        flagged = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', tender._name), ('res_id', '=', tender.id),
            ('action_code', '=', 'TND-MIN-INV-EXCEPTION')])
        self.assertTrue(flagged)
        self.assertTrue(flagged.guardian_flag)

    def test_release_requires_tender_document(self):
        """Merge plan 4.1: the released tender pack is evidence — no
        controlled document, no release."""
        tender = self._make_tender(invite=1)
        with self.assertRaises(BeastProcError) as ctx:
            tender.with_user(self.tender_admin).action_approve_release()
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        self.assertIn('controlled document', str(ctx.exception))

    def test_release_hash_freezes_scoring_scale(self):
        """Merge plan 4.1: the technical threshold + combined weights are
        stamped at release approval and enter the release hash — moving
        the goalposts after release changes the hash."""
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_evaluation.tech_pass_threshold', '75')
        tender = self._make_tender(invite=1)
        self._release(tender)
        self.assertEqual(tender.technical_pass_threshold, 75.0)
        self.assertTrue(tender.combined_weights)
        recomputed = tender._compute_release_hash()
        self.assertEqual(recomputed, tender.content_hash)
        tender.sudo().write({'technical_pass_threshold': 60.0})
        self.assertNotEqual(tender._compute_release_hash(),
                            tender.content_hash)

    # ------------------------------------------------------------------
    # Merge plan 4.3: submission validation report, invitation lifecycle,
    # invite-by-email with provisional onboarding + dedupe
    # ------------------------------------------------------------------
    def test_submission_collects_all_violations_with_numeric_check(self):
        tender = self._release(self._make_tender())
        invitation = tender.invitation_ids[:1]
        submission = self.Submission.create({
            'invitation_id': invitation.id, 'envelope': 'commercial'})
        with self.assertRaises(BeastProcError) as ctx:
            submission.action_vendor_submit(
                {'Total Bid Price (SAR)': 'three hundred'})
        message = str(ctx.exception)
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        self.assertIn('must be a NUMBER', message)
        self.assertIn('validation(s)', message)
        # a clean resubmission passes and clears nothing (report only
        # persists outside tests — the message carried it here)
        submission.action_vendor_submit({'Total Bid Price (SAR)': '350000'})
        self.assertEqual(submission.state, 'submitted')

    def test_invitation_resend_and_cancel(self):
        tender = self._release(self._make_tender(invite=2))
        first, second = tender.invitation_ids
        first.with_user(self.tender_admin).action_resend_invite()
        self.assertTrue(self._audit(first, 'VND-REINVITE'))
        # a live submission blocks the cancel
        self._submit(tender, invitation=first)
        with self.assertRaises(BeastProcError) as ctx:
            first.with_user(self.tender_admin).action_cancel_invite()
        self.assertIn('already submitted', str(ctx.exception))
        # a submission-free invitation cancels fine
        second.with_user(self.tender_admin).action_cancel_invite()
        self.assertEqual(second.state, 'cancelled')
        self.assertTrue(self._audit(second, 'VND-INVITE-CANCEL'))

    def test_invite_by_email_dedupe_and_provisional(self):
        tender = self._make_tender(invite=1)
        Wizard = self.env['beast.invite.vendor.wizard']
        # dedupe: the existing QUALIFIED vendor is reused, invited at once
        existing = tender.invitation_ids.vendor_profile_id
        existing.partner_id.write({'email': 'known@vendor.test'})
        result = Wizard.create({
            'tender_id': tender.id,
            'email': 'KNOWN@vendor.test'}).action_invite()
        invitation = self.env['beast.vendor.invitation'].browse(
            result['res_id'])
        self.assertEqual(invitation.vendor_profile_id, existing)
        profiles = self.env['beast.vendor.profile'].search(
            [('partner_id.email', '=ilike', 'known@vendor.test')])
        self.assertEqual(len(profiles), 1)   # no duplicate profile
        # unknown e-mail without a company name → honest block
        with self.assertRaises(BeastProcError):
            Wizard.create({'tender_id': tender.id,
                           'email': 'new@vendor.test'}).action_invite()
        # unknown e-mail + name → PROVISIONAL onboarding, no invitation
        result = Wizard.create({
            'tender_id': tender.id, 'email': 'new@vendor.test',
            'name': 'Brand New Trading Co',
            'tax_id': 'TAX-9911'}).action_invite()
        self.assertEqual(result['type'], 'ir.actions.client')
        profile = self.env['beast.vendor.profile'].search(
            [('partner_id.email', '=', 'new@vendor.test')])
        self.assertEqual(profile.qualification_status, 'in_progress')
        self.assertTrue(self.env['beast.task'].search([
            ('model_name', '=', profile._name),
            ('res_id', '=', profile.id),
            ('status', '=', 'open')]))
        self.assertFalse(tender.invitation_ids.filtered(
            lambda i: i.vendor_profile_id == profile))
        # tax-id dedupe: same tax id with a different e-mail reuses it
        result2 = Wizard.create({
            'tender_id': tender.id, 'email': 'other@vendor.test',
            'name': 'Anything', 'tax_id': 'TAX-9911'}).action_invite()
        self.assertEqual(result2['type'], 'ir.actions.client')
        self.assertEqual(len(self.env['beast.vendor.profile'].search(
            [('partner_id.vat', '=', 'TAX-9911')])), 1)

    def test_release_requires_published_template(self):
        draft_template = self._make_template(publish=False)
        tender = self._make_tender(template=draft_template)
        with self.assertRaises(BeastProcError) as ctx:
            tender.with_user(self.tender_admin).action_approve_release()
        self.assertEqual(ctx.exception.beast_code, 'TND-001')

    def test_release_freezes_content_and_records_hash(self):
        tender = self._make_tender()
        self._release(tender)
        self.assertEqual(tender.state, 'released')
        self.assertTrue(tender.content_hash)
        self.assertEqual(tender.released_by_id, self.tender_admin)
        self.assertTrue(tender.release_datetime)
        self.assertEqual(tender.min_invitations, 1)
        # hash is stable and recorded in the TND-RELEASE audit event
        self.assertEqual(tender._compute_release_hash(), tender.content_hash)
        release_audit = self._audit(tender, 'TND-RELEASE')
        self.assertEqual(len(release_audit), 1)
        self.assertEqual(release_audit.new_value, tender.content_hash)
        self.assertEqual(release_audit.user_id, self.tender_admin)
        # invitations notified: invited + audited
        self.assertTrue(all(i.state == 'invited'
                            for i in tender.invitation_ids))
        self.assertEqual(
            len(self._audit(tender.invitation_ids[:1], 'VND-INVITE')), 1)
        # FREEZE: template swap raises TND-001
        other = self._make_template()
        with self.assertRaises(BeastProcError) as ctx:
            tender.write({'template_id': other.id})
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        self.assertIn('addendum', str(ctx.exception))
        # criteria edits blocked too
        with self.assertRaises(BeastProcError):
            tender.criteria_ids[:1].write({'weight': 50.0})
        with self.assertRaises(BeastProcError):
            tender.criteria_ids[:1].unlink()
        # direct deadline write blocked (addendum is the sanctioned path)
        with self.assertRaises(BeastProcError):
            tender.write({'submission_deadline':
                          fields.Datetime.now() + timedelta(days=9)})

    # ------------------------------------------------------------------
    # Addendum: sanctioned change path + mandatory acknowledgement
    # ------------------------------------------------------------------
    def test_addendum_extends_deadline_and_gates_submission(self):
        tender = self._make_tender()
        self._release(tender)
        invitation = tender.invitation_ids[:1]
        old_deadline = tender.submission_deadline
        new_deadline = old_deadline + timedelta(days=3)
        addendum = self.Addendum.create({
            'tender_id': tender.id,
            'name': 'Addendum 1',
            'description': 'Scope note + deadline extension.',
            'new_submission_deadline': new_deadline,
        })
        addendum.with_user(self.tender_admin).action_issue()
        self.assertEqual(addendum.state, 'issued')
        # sanctioned path wrote the frozen field
        self.assertEqual(tender.submission_deadline, new_deadline)
        self.assertTrue(self._audit(addendum, 'TND-ADDENDUM'))
        self.assertTrue(self._audit(tender, 'TND-ADDENDUM'))
        # vendor with an unacknowledged addendum is blocked from submitting
        with self.assertRaises(BeastProcError) as ctx:
            self._submit(tender, invitation)
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        self.assertIn('Addendum 1', str(ctx.exception))
        # acknowledge → submit passes
        addendum.action_portal_acknowledge(invitation)
        self.assertTrue(addendum.is_acknowledged_by(invitation))
        submission = self._submit(tender, invitation)
        self.assertEqual(submission.state, 'submitted')

    def test_addendum_only_on_released_tenders(self):
        tender = self._make_tender()
        addendum = self.Addendum.create({
            'tender_id': tender.id, 'name': 'Early',
            'description': 'Too early.'})
        with self.assertRaises(BeastProcError) as ctx:
            addendum.with_user(self.tender_admin).action_issue()
        self.assertEqual(ctx.exception.beast_code, 'TND-001')

    # ------------------------------------------------------------------
    # Submission: validations, hash, late, seal, versions
    # ------------------------------------------------------------------
    def test_submit_blocks_missing_mandatory_field(self):
        tender = self._make_tender()
        self._release(tender)
        with self.assertRaises(BeastProcError) as ctx:
            self._submit(tender, envelope='technical', payload={})
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        self.assertIn('Delivery Approach', str(ctx.exception))

    def test_submit_blocks_tampered_locked_value(self):
        tender = self._make_tender()
        self._release(tender)
        with self.assertRaises(BeastProcError) as ctx:
            self._submit(tender, envelope='administrative',
                         payload={'Currency': 'USD'})
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        self.assertIn('Currency', str(ctx.exception))

    def test_submit_on_time_records_hash_and_audit(self):
        tender = self._make_tender()
        self._release(tender)
        submission = self._submit(tender)
        self.assertEqual(submission.state, 'submitted')
        self.assertFalse(submission.is_late)
        self.assertTrue(submission.submitted_at)
        self.assertTrue(submission.payload_hash)
        self.assertEqual(
            json.loads(submission.response_json)['Delivery Approach'],
            'On-site within 2 weeks')
        received = self._audit(submission, 'SUB-RECEIVED')
        self.assertEqual(len(received), 1)
        self.assertEqual(received.new_value, submission.payload_hash)
        self.assertFalse(received.guardian_flag)
        # submitting on a non-released tender is blocked
        tender.with_user(self.tender_admin).action_enter_clarification()
        with self.assertRaises(BeastProcError) as ctx:
            self._submit(tender, envelope='commercial')
        self.assertEqual(ctx.exception.beast_code, 'TND-001')

    def test_late_submission_flagged_and_never_sealed(self):
        tender = self._make_tender()
        self._release(tender)
        on_time = self._submit(tender)
        self._push_past_deadline(tender)
        late = self._submit(tender, envelope='commercial')
        self.assertEqual(late.state, 'late')
        self.assertTrue(late.is_late)
        self.assertTrue(late.payload_hash)  # stored + flagged per policy
        # close: seals submitted ones, leaves late ones unsealed
        tender.with_user(self.tender_admin).action_close_submissions()
        self.assertEqual(tender.state, 'submission_closed')
        self.assertEqual(on_time.state, 'sealed')
        self.assertTrue(on_time.sealed_at)
        self.assertEqual(late.state, 'late')
        self.assertFalse(late.sealed_at)
        self.assertTrue(self._audit(on_time, 'SUB-SEALED'))
        self.assertTrue(self._audit(late, 'SUB-LATE'))
        self.assertTrue(self._audit(tender, 'TND-CLOSE'))
        # sealed submissions are immutable
        with self.assertRaises(BeastProcError):
            on_time.write({'response_json': '{}'})

    def test_resubmission_bumps_version_and_supersedes(self):
        tender = self._make_tender()
        self._release(tender)
        first = self._submit(tender)
        self.assertEqual(first.version, 1)
        second = self._submit(
            tender, payload={'Delivery Approach': 'Revised plan'})
        self.assertEqual(second.version, 2)
        self.assertTrue(first.superseded)
        self.assertFalse(second.superseded)
        self.assertTrue(second.latest)
        self.assertFalse(first.latest)
        self.assertNotEqual(first.payload_hash, second.payload_hash)

    def test_cron_closes_expired_tenders(self):
        tender = self._make_tender()
        self._release(tender)
        self._submit(tender)
        self._push_past_deadline(tender)
        closed = self.Tender._cron_close_expired_tenders()
        self.assertIn(tender, closed)
        self.assertEqual(tender.state, 'submission_closed')

    # ------------------------------------------------------------------
    # Clarifications: equal published answers
    # ------------------------------------------------------------------
    def test_clarification_publish_flow(self):
        tender = self._make_tender()
        self._release(tender)
        invitation = tender.invitation_ids[:1]
        question = self.Clarification.create({
            'tender_id': tender.id,
            'invitation_id': invitation.id,
            'question': 'Is delivery to Riyadh included?',
        })
        self.assertTrue(self._audit(question, 'TND-QA-ASK'))
        # publish requires an answer
        with self.assertRaises(BeastProcError) as ctx:
            question.with_user(self.tender_admin).action_publish_answer()
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        # unpublished rows are invisible to the portal projection
        self.assertNotIn(
            question, self.Clarification.get_portal_visible(tender))
        question.write({'answer': 'Yes, DDP Riyadh.'})
        question.with_user(self.tender_admin).action_publish_answer()
        self.assertTrue(question.published)
        self.assertTrue(self._audit(question, 'TND-QA-PUBLISH'))
        self.assertIn(
            question, self.Clarification.get_portal_visible(tender))
        # publishing is blocked after submissions close
        self._submit(tender)
        self._push_past_deadline(tender)
        tender.with_user(self.tender_admin).action_close_submissions()
        late_q = self.Clarification.create({
            'tender_id': tender.id, 'question': 'Too late?',
            'answer': 'n/a'})
        with self.assertRaises(BeastProcError):
            late_q.with_user(self.tender_admin).action_publish_answer()

    # ------------------------------------------------------------------
    # Envelope separation (SoD-03 flavor)
    # ------------------------------------------------------------------
    def test_envelope_access_guard_blocks_and_logs_technical_evaluator(self):
        tender = self._make_tender()
        self._release(tender)
        commercial = self._submit(tender, envelope='commercial')
        technical = self._submit(tender, envelope='technical')
        with self.assertRaises(BeastProcError) as ctx:
            commercial.with_user(self.tech_eval).check_envelope_access()
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        attempt = self._audit(commercial, 'SEC-ENVELOPE-ATTEMPT')
        self.assertEqual(len(attempt), 1)
        self.assertTrue(attempt.guardian_flag)
        self.assertEqual(attempt.user_id, self.tech_eval)
        # the technical envelope stays available to the evaluator
        technical.with_user(self.tech_eval).check_envelope_access()
        # full-access roles pass on commercial
        commercial.with_user(self.tender_admin).check_envelope_access()

    # ------------------------------------------------------------------
    # Cancel: mandatory reason, Head of Procurement, guardian flag
    # ------------------------------------------------------------------
    def test_cancel_requires_reason_and_head(self):
        tender = self._make_tender()
        with self.assertRaises(BeastProcError) as ctx:
            tender.with_user(self.tender_admin).action_cancel('why not')
        self.assertEqual(ctx.exception.beast_code, 'APR-001')
        with self.assertRaises(BeastProcError) as ctx:
            tender.with_user(self.head_user).action_cancel()
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        tender.with_user(self.head_user).action_cancel(
            'Requirement withdrawn by the business.')
        self.assertEqual(tender.state, 'cancelled')
        cancel_audit = self._audit(tender, 'TND-CANCEL')
        self.assertEqual(len(cancel_audit), 1)
        self.assertTrue(cancel_audit.guardian_flag)
