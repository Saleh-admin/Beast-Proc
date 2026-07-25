# -*- coding: utf-8 -*-
"""R4.3 — typed responses: release-time resolution, the bid-lifecycle
gate, autosave upserts, conditional visibility, N/A sections,
submission validation and post-submit immutability."""
import json

from odoo import fields
from odoo.addons.beast_proc_core.models.beast_error_code import (
    BeastProcError,
)
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestAddendumResponse(TransactionCase):

    def setUp(self):
        super().setUp()
        # the canonical handle is the LATEST published version — the
        # governed plant-gate correction bumps it past the v1 xmlid
        self.addendum = self.env[
            'beast.operational.addendum'].resolve_by_code('OA-STD')
        self.profile = self.env.ref(
            'beast_proc_tender.event_profile_major_festival')
        today = fields.Date.context_today(self.env['res.users'])
        self.event = self.env['beast.event'].create({
            'name': 'R43 Festival', 'event_profile_id': self.profile.id,
            'date_start': today, 'date_end': today})
        self.pool = self.env.ref('beast_proc_core.sp_d07_c3_s1')
        self.pr = self.env['beast.proc.request'].create({
            'context_type': 'event', 'event_id': self.event.id,
            'line_ids': [(0, 0, {
                'name': 'event cleaning', 'quantity': 1.0,
                'price_estimate': 100.0,
                'spend_pool_id': self.pool.id})]})
        case = self.env['beast.sourcing.case'].create_for_pr(self.pr)
        self.tender = self.env['beast.tender.event'].create({
            'name': 'R43 Tender', 'pr_id': self.pr.id,
            'sourcing_case_id': case.id})
        partner = self.env['res.partner'].create({'name': 'R43 Vendor'})
        vendor = self.env['beast.vendor.profile'].sudo().create(
            {'partner_id': partner.id,
             'qualification_status': 'qualified'})
        self.invitation = self.env['beast.vendor.invitation'].create({
            'tender_id': self.tender.id,
            'vendor_profile_id': vendor.id})

    def _open_window(self):
        """Fixture discipline: content in DRAFT, then flip state."""
        self.tender.sudo().write({
            'state': 'released',
            'submission_deadline': fields.Datetime.add(
                fields.Datetime.now(), days=5)})
        self.invitation.sudo().write({'state': 'acknowledged'})

    def test_release_time_resolution_freezes_the_template(self):
        self.assertFalse(self.tender.operational_addendum_id)
        self.tender._ensure_operational_addendum()
        self.assertEqual(self.tender.operational_addendum_id,
                         self.addendum)
        # idempotent: a second run keeps the frozen version
        self.tender._ensure_operational_addendum()
        self.assertEqual(self.tender.operational_addendum_id,
                         self.addendum)

    def test_response_lifecycle(self):
        self.tender._ensure_operational_addendum()
        self._open_window()
        Response = self.env['beast.addendum.response']
        response = Response.get_or_create(self.invitation)
        self.assertTrue(response)
        # idempotent get-or-create
        self.assertEqual(Response.get_or_create(self.invitation),
                         response)
        sections = self.addendum.section_ids
        shipping = sections.filtered(
            lambda s: s.code == 'shipping_mdlbeast')
        gate = shipping.question_typed_ids.sorted('sequence')[0]
        table = shipping.question_typed_ids.filtered(
            lambda q: q.answer_type == 'table')
        # conditional visibility: the cargo table hides until 'yes'
        self.assertNotIn(table, response._visible_questions())
        response.save_answers({gate.id: 'yes'})
        self.assertIn(table, response._visible_questions())
        # table rows round-trip as JSON
        response.save_answers({table.id: [
            {'Cargo description': 'stage decking',
             'Approximate weight (kg)': 1200},
            {'Cargo description': 'lighting rig'}]})
        answer = response.answer_ids.filtered(
            lambda a: a.question_id == table)
        self.assertEqual(len(answer.row_ids), 2)
        self.assertEqual(answer.row_ids[0].parsed()['Cargo description'],
                         'stage decking')
        # N/A a section that allows it; refuse one that does not
        storage = sections.filtered(lambda s: s.code == 'storage')
        response.set_section_not_applicable(storage)
        insurance = sections.filtered(lambda s: s.code == 'insurance')
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            response.set_section_not_applicable(insurance)
        # submission blocks while required answers are missing
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            response.action_submit_response()
        # answer every EFFECTIVELY required visible question minimally
        # (gates drive requiredness, so fill iteratively until stable)
        response.save_answers({gate.id: 'yes'})
        for _pass in range(3):
            answers_map = {a.question_id.id: a.value_text
                           for a in response.answer_ids}
            answered = {a.question_id.id for a in response.answer_ids
                        if a.row_ids or (a.value_text or '').strip()}
            payload = {}
            for question in response._visible_questions(
                    answers_map).filtered(
                    lambda q: response._is_effectively_required(
                        q, answers_map)):
                if question.id in answered:
                    continue
                if question.answer_type == 'table':
                    row = {}
                    for col in question.column_ids:
                        row[col.name] = ('1' if col.column_type
                                         == 'number' else 'x')
                    payload[question.id] = [row]
                elif question.answer_type == 'yes_no_unsure':
                    payload[question.id] = 'no'
                elif question.answer_type == 'date':
                    payload[question.id] = '2026-08-01'
                elif question.answer_type == 'number':
                    payload[question.id] = '1'
                else:
                    payload[question.id] = 'n/a'
            if not payload:
                break
            response.save_answers(payload)
        response.action_submit_response(portal_identity='r43-vendor')
        self.assertEqual(response.state, 'submitted')
        self.assertEqual(response.completion_pct, 100.0)
        # submitted responses are immutable
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            response.save_answers({gate.id: 'no'})

    def test_window_gates_vendor_writes(self):
        self.tender._ensure_operational_addendum()
        # release with the deadline already in the past (set while
        # DRAFT — post-release the deadline is frozen content)
        self.tender.sudo().write({
            'state': 'released',
            'submission_deadline': fields.Datetime.subtract(
                fields.Datetime.now(), days=1)})
        self.invitation.sudo().write({'state': 'acknowledged'})
        response = self.env['beast.addendum.response'].get_or_create(
            self.invitation)
        gate = self.addendum.section_ids.filtered(
            lambda s: s.code == 'shipping_mdlbeast'
        ).question_typed_ids.sorted('sequence')[0]
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            response.save_answers({gate.id: 'yes'})


@tagged('post_install', '-at_install', 'beast_proc')
class TestAddendumPrefill(TransactionCase):
    """R4.4 — Event Essentials / Supplier Info prefill: event and
    onboarding data are never re-entered (acceptance #2)."""

    def test_prefill_context(self):
        addendum = self.env['beast.operational.addendum'].resolve_by_code('OA-STD')
        profile = self.env.ref(
            'beast_proc_tender.event_profile_major_festival')
        today = fields.Date.context_today(self.env['res.users'])
        contact = self.env['res.partner'].create(
            {'name': 'R44 Festival Ops'})
        event = self.env['beast.event'].create({
            'name': 'R44 Festival', 'event_profile_id': profile.id,
            'venue': 'Banban', 'festival_contact_id': contact.id,
            'date_start': today, 'date_end': today,
            'preprod_date_start': today, 'preprod_date_end': today,
            'live_date_start': today, 'live_date_end': today})
        pr = self.env['beast.proc.request'].create({
            'context_type': 'event', 'event_id': event.id,
            'description': 'Site cleaning across build and show days',
            'line_ids': [(0, 0, {
                'name': 'cleaning', 'quantity': 1.0,
                'price_estimate': 10.0,
                'spend_pool_id': self.env.ref(
                    'beast_proc_core.sp_d07_c3_s1').id})]})
        case = self.env['beast.sourcing.case'].create_for_pr(pr)
        tender = self.env['beast.tender.event'].create({
            'name': 'R44 Tender', 'pr_id': pr.id,
            'sourcing_case_id': case.id,
            'operational_addendum_id': addendum.id})
        partner = self.env['res.partner'].create(
            {'name': 'R44 Vendor Co', 'vat': '311111111111113'})
        vendor = self.env['beast.vendor.profile'].sudo().create(
            {'partner_id': partner.id,
             'qualification_status': 'qualified'})
        invitation = self.env['beast.vendor.invitation'].create({
            'tender_id': tender.id, 'vendor_profile_id': vendor.id})
        response = self.env['beast.addendum.response'].get_or_create(
            invitation)
        ctx = response.prefill_context()
        self.assertEqual(ctx['event']['name'], 'R44 Festival')
        self.assertEqual(ctx['event']['venue'], 'Banban')
        self.assertEqual(ctx['event']['contact'], 'R44 Festival Ops')
        self.assertIn('Site cleaning', ctx['event']['scope'])
        self.assertEqual(ctx['supplier']['name_en'], 'R44 Vendor Co')
        self.assertEqual(ctx['supplier']['vat'], '311111111111113')

    def test_attachment_answers_store_files(self):
        """R10a: attachment questions store real files on the answer
        through the same bid-lifecycle gate."""
        addendum = self.env['beast.operational.addendum'].resolve_by_code('OA-STD')
        profile = self.env.ref(
            'beast_proc_tender.event_profile_major_festival')
        today = fields.Date.context_today(self.env['res.users'])
        event = self.env['beast.event'].create({
            'name': 'R10a Event', 'event_profile_id': profile.id,
            'date_start': today, 'date_end': today})
        pr = self.env['beast.proc.request'].create({
            'context_type': 'event', 'event_id': event.id,
            'line_ids': [(0, 0, {
                'name': 'clean', 'quantity': 1.0, 'price_estimate': 1.0,
                'spend_pool_id': self.env.ref(
                    'beast_proc_core.sp_d07_c3_s1').id})]})
        case = self.env['beast.sourcing.case'].create_for_pr(pr)
        tender = self.env['beast.tender.event'].create({
            'name': 'R10a Tender', 'pr_id': pr.id,
            'sourcing_case_id': case.id,
            'operational_addendum_id': addendum.id})
        tender.sudo().write({
            'state': 'released',
            'submission_deadline': fields.Datetime.add(
                fields.Datetime.now(), days=5)})
        partner = self.env['res.partner'].create({'name': 'R10a Vendor'})
        vendor = self.env['beast.vendor.profile'].sudo().create(
            {'partner_id': partner.id,
             'qualification_status': 'qualified'})
        invitation = self.env['beast.vendor.invitation'].create({
            'tender_id': tender.id, 'vendor_profile_id': vendor.id})
        invitation.sudo().write({'state': 'acknowledged'})
        response = self.env['beast.addendum.response'].get_or_create(
            invitation)
        insurance = addendum.section_ids.filtered(
            lambda s: s.code == 'insurance')
        attach_q = insurance.question_typed_ids.filtered(
            lambda q: q.answer_type == 'attachment')[:1]
        response.attach_files(
            attach_q, [('policy.pdf', b'%PDF-1.4 evidence')],
            portal_identity='r10a-vendor')
        uploads = response.attachments_for(attach_q)
        self.assertEqual(uploads.mapped('name'), ['policy.pdf'])
        answer = response.answer_ids.filtered(
            lambda a: a.question_id == attach_q)
        self.assertIn('policy.pdf', answer.value_text)
        # submitted responses refuse new files (same gate)
        response.sudo().write({'state': 'submitted'})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            response.attach_files(attach_q, [('late.pdf', b'x')])


@tagged('post_install', '-at_install', 'beast_proc')
class TestConditionalRequiredness(TestAddendumResponse):
    """The gate drives what is REQUIRED (user ruling 2026-07-25)."""

    def test_plant_rows_required_when_mdlbeast_provides(self):
        self.tender._ensure_operational_addendum()
        self._open_window()
        response = self.env['beast.addendum.response'].get_or_create(
            self.invitation)
        plant = self.addendum.section_ids.filtered(
            lambda s: s.code == 'plant')
        gate = plant.question_typed_ids.sorted('sequence')[0]
        table = plant.question_typed_ids.filtered(
            lambda q: q.answer_type == 'table')
        # visible either way (responsibility question)
        self.assertIn(table, response._visible_questions())
        # supplier provides its own -> rows optional
        response.save_answers({gate.id: 'yes'})
        answers_map = {a.question_id.id: a.value_text
                       for a in response.answer_ids}
        self.assertFalse(response._is_effectively_required(
            table, answers_map))
        # MDLBEAST must provide -> rows REQUIRED
        response.save_answers({gate.id: 'no'})
        answers_map = {a.question_id.id: a.value_text
                       for a in response.answer_ids}
        self.assertTrue(response._is_effectively_required(
            table, answers_map))

    def test_demand_gate_requires_its_detail_on_yes(self):
        """Saying yes to 'do you need MDLBEAST shipping?' makes the
        cargo rows MANDATORY — yes + empty table blocks submission."""
        self.tender._ensure_operational_addendum()
        self._open_window()
        response = self.env['beast.addendum.response'].get_or_create(
            self.invitation)
        shipping = self.addendum.section_ids.filtered(
            lambda s: s.code == 'shipping_mdlbeast')
        gate = shipping.question_typed_ids.sorted('sequence')[0]
        cargo = shipping.question_typed_ids.filtered(
            lambda q: q.answer_type == 'table')
        response.save_answers({gate.id: 'yes'})
        answers_map = {a.question_id.id: a.value_text
                       for a in response.answer_ids}
        self.assertTrue(response._is_effectively_required(
            cargo, answers_map))
        with self.assertRaises(BeastProcError) as caught, \
                self.env.cr.savepoint():
            response.action_submit_response()
        self.assertIn('Cargo requirements', str(caught.exception))
