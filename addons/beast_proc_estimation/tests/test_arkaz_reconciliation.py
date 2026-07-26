# -*- coding: utf-8 -*-
"""R5.2/R5.3 — THE Arkaz reconciliation (estimation spec §7,
acceptance #12): vendor FACTS from the typed addendum derive the
internal estimate through the driver mappings and the confidential
pricelist, and the finalized total is exactly SAR 910,465.60 — an
MDLBEAST internal estimate, never Arkaz's price list, and never a
universal rate card (rates live on ONE event's pricelist).
Source: docs/ARKAZ_WORKED_EXAMPLE.md."""
from odoo import fields
from odoo.addons.beast_proc_core.models.beast_error_code import (
    BeastProcError,
)
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestArkazReconciliation(TransactionCase):

    def setUp(self):
        super().setUp()
        self.addendum = self.env['beast.operational.addendum'].resolve_by_code('OA-STD')
        profile = self.env.ref(
            'beast_proc_tender.event_profile_major_festival')
        # the SS24 window: 34 equipment days (2026-11-01 → 2026-12-04),
        # 31 non-show catering days, 3 show days
        self.event = self.env['beast.event'].create({
            'name': 'SoundStorm (Arkaz fixture)',
            'event_profile_id': profile.id,
            'date_start': '2026-12-02', 'date_end': '2026-12-04',
            'preprod_date_start': '2026-11-01',
            'preprod_date_end': '2026-12-01',
            'live_date_start': '2026-12-02',
            'live_date_end': '2026-12-04',
            'loadout_date_start': '2026-12-04',
            'loadout_date_end': '2026-12-04'})
        pool = self.env.ref('beast_proc_core.sp_d07_c3_s1')
        pr = self.env['beast.proc.request'].create({
            'context_type': 'event', 'event_id': self.event.id,
            'line_ids': [(0, 0, {
                'name': 'event cleaning', 'quantity': 1.0,
                'price_estimate': 1.0, 'spend_pool_id': pool.id})]})
        case = self.env['beast.sourcing.case'].create_for_pr(pr)
        tender = self.env['beast.tender.event'].create({
            'name': 'Arkaz Cleaning RFP', 'pr_id': pr.id,
            'sourcing_case_id': case.id,
            'operational_addendum_id': self.addendum.id})
        tender.sudo().write({
            'state': 'released',
            'submission_deadline': fields.Datetime.add(
                fields.Datetime.now(), days=10)})
        partner = self.env['res.partner'].create(
            {'name': 'Arkaz Saudi', 'vat': '311111111111199'})
        vendor = self.env['beast.vendor.profile'].sudo().create(
            {'partner_id': partner.id,
             'qualification_status': 'qualified'})
        invitation = self.env['beast.vendor.invitation'].create({
            'tender_id': tender.id, 'vendor_profile_id': vendor.id})
        invitation.sudo().write({'state': 'acknowledged'})
        self.response = self.env['beast.addendum.response'].get_or_create(
            invitation)

        # ---- resources + drivers + the confidential pricelist --------
        Resource = self.env['beast.operational.resource']
        self.res_lunch = Resource.create({
            'name': 'Lunch', 'code': 'ARK-LUNCH',
            'section_code': 'catering', 'uom_name': 'meal',
            'qty_basis': 'people_service_days', 'owner_team': 'catering'})
        self.res_dinner = Resource.create({
            'name': 'Dinner', 'code': 'ARK-DINNER',
            'section_code': 'catering', 'uom_name': 'meal',
            'qty_basis': 'people_service_days', 'owner_team': 'catering'})
        self.res_radio = Resource.create({
            'name': 'Radio', 'code': 'ARK-RADIO',
            'section_code': 'onsite', 'uom_name': 'radio-day',
            'qty_basis': 'count_days', 'owner_team': 'event_ops'})
        self.res_earpiece = Resource.create({
            'name': 'Radio - Secret Service', 'code': 'ARK-EARPIECE',
            'section_code': 'onsite', 'uom_name': 'earpiece-day',
            'qty_basis': 'count_days', 'owner_team': 'event_ops'})
        self.res_buggy2 = Resource.create({
            'name': 'Buggy - 2pax Utility', 'code': 'ARK-BUGGY2',
            'section_code': 'onsite', 'uom_name': 'buggy-day',
            'qty_basis': 'count_days', 'owner_team': 'event_ops'})
        self.res_buggy4 = Resource.create({
            'name': 'Buggy - 4pax Passenger', 'code': 'ARK-BUGGY4',
            'section_code': 'onsite', 'uom_name': 'buggy-day',
            'qty_basis': 'count_days', 'owner_team': 'event_ops'})
        self.res_buggy6 = Resource.create({
            'name': 'Buggy - 6pax Passenger', 'code': 'ARK-BUGGY6',
            'section_code': 'onsite', 'uom_name': 'buggy-day',
            'qty_basis': 'count_days', 'owner_team': 'event_ops'})
        Driver = self.env['beast.estimation.driver']
        Driver.create([
            {'name': 'Lunch meals', 'section_code': 'catering',
             'resource_id': self.res_lunch.id,
             'question_hint': 'Estimated Lunch Meals Per Day',
             'days_mode': 'column_pair',
             'days_from_column': 'Onsite Start Date',
             'days_to_column': 'Onsite End Date'},
            {'name': 'Dinner meals', 'section_code': 'catering',
             'resource_id': self.res_dinner.id,
             'question_hint': 'Estimated Dinner Meals Per Day',
             'days_mode': 'column_pair',
             'days_from_column': 'Onsite Start Date',
             'days_to_column': 'Onsite End Date'},
            {'name': 'Radios', 'section_code': 'onsite',
             'resource_id': self.res_radio.id,
             'question_hint': 'Radio Quantity',
             'days_mode': 'event_window'},
            {'name': 'Earpieces', 'section_code': 'onsite',
             'resource_id': self.res_earpiece.id,
             'question_hint': 'Radio Earpiece Quantity',
             'days_mode': 'event_window'},
        ])
        self.pricelist = self.env['beast.event.pricelist'].create({
            'name': 'SoundStorm Ops Pricelist',
            'event_id': self.event.id,
            'line_ids': [
                (0, 0, {'resource_id': self.res_lunch.id,
                        'rate': 45.5, 'source': 'SS24 catering'}),
                (0, 0, {'resource_id': self.res_dinner.id,
                        'rate': 45.5, 'source': 'SS24 catering'}),
                (0, 0, {'resource_id': self.res_radio.id,
                        'rate': 21.44, 'source': 'SS24 rate card'}),
                (0, 0, {'resource_id': self.res_earpiece.id,
                        'rate': 2.68, 'source': 'SS24 rate card'}),
                (0, 0, {'resource_id': self.res_buggy2.id,
                        'rate': 210.0, 'source': 'SS24 rate card'}),
                (0, 0, {'resource_id': self.res_buggy4.id,
                        'rate': 250.0, 'source': 'SS24 rate card'}),
                (0, 0, {'resource_id': self.res_buggy6.id,
                        'rate': 250.0, 'source': 'SS24 rate card'}),
            ]})

        # ---- Arkaz's FACTS on the typed addendum ----------------------
        sections = self.addendum.section_ids
        catering = sections.filtered(lambda s: s.code == 'catering')
        cat_gate = catering.question_typed_ids.sorted('sequence')[0]
        cat_table = catering.question_typed_ids.filtered(
            lambda q: q.answer_type == 'table')
        onsite = sections.filtered(lambda s: s.code == 'onsite')
        onsite_qs = {q.name: q for q in onsite.question_typed_ids}
        self.response.save_answers({
            cat_gate.id: 'yes',
            cat_table.id: [
                {'Crew group': 'Non-show crew', 'Crew Quantity': '100',
                 'Onsite Start Date': '2026-11-01',
                 'Onsite End Date': '2026-12-01',
                 'Estimated Lunch Meals Per Day': '100',
                 'Estimated Dinner Meals Per Day': '100'},
                {'Crew group': 'Show-day crew', 'Crew Quantity': '1800',
                 'Onsite Start Date': '2026-12-02',
                 'Onsite End Date': '2026-12-04',
                 'Estimated Lunch Meals Per Day': '1800',
                 'Estimated Dinner Meals Per Day': '1800'},
            ],
            onsite_qs['Will the Supplier provide its own operational '
                      'resources?'].id: 'no',
            onsite_qs['Radio Quantity'].id: '70',
            onsite_qs['Radio Earpiece Quantity'].id: '70',
        })

    def test_arkaz_reconciles_to_910_465_60(self):
        Estimate = self.env['beast.operational.estimate']
        estimate = Estimate.get_or_create_for(self.response)

        # 1. deriving BEFORE rates approve flags missing_rate — and a
        #    missing rate blocks finalization (acceptance #9)
        estimate.action_derive()
        self.assertTrue(estimate.line_ids)
        self.assertTrue(all(l.status == 'missing_rate'
                            for l in estimate.line_ids))
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            estimate.action_finalize()

        # 2. FP&A approves the confidential pricelist; re-derive
        self.pricelist.action_approve()
        estimate.action_derive()
        derived = estimate.line_ids
        self.assertEqual(len(derived), 6)   # 2×lunch, 2×dinner, radio,
        #                                     earpiece
        radio = derived.filtered(
            lambda l: l.resource_id == self.res_radio)
        self.assertEqual(radio.quantity, 70 * 34)
        self.assertIn('34 days', radio.qty_trace)
        self.assertAlmostEqual(radio.amount, 51027.20, places=2)
        lunches = derived.filtered(
            lambda l: l.resource_id == self.res_lunch)
        self.assertEqual(sorted(lunches.mapped('quantity')),
                         [100 * 31, 1800 * 3])

        # 3. the buggy facts are free text — a specialist decision adds
        #    the manual lines (still rate-sourced from the pricelist)
        Line = self.env['beast.estimate.line']
        for resource, qty in ((self.res_buggy2, 4), (self.res_buggy4, 2),
                              (self.res_buggy6, 4)):
            rate, rate_line = self.env['beast.event.pricelist'].rate_for(
                self.event, resource)
            Line.create({
                'estimate_id': estimate.id, 'section_code': 'onsite',
                'resource_id': resource.id, 'origin': 'manual',
                'requirement': 'Buggy Type and Quantity (vendor text)',
                'qty_trace': '%d × event window 34 days' % qty,
                'quantity': qty * 34, 'rate': rate,
                'rate_line_id': rate_line.id,
                'responsibility': 'mdlbeast', 'status': 'proposed'})

        # 4. finalization still blocks while proposals are unconfirmed
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            estimate.action_finalize()
        estimate.line_ids.action_confirm()
        estimate.action_finalize()

        # 5. THE reconciliation: exactly SAR 910,465.60
        self.assertAlmostEqual(estimate.total_estimate, 910465.60,
                               places=2)
        # every line traces to a requirement AND a rate source
        # (acceptance #10)
        for line in estimate.line_ids:
            self.assertTrue(line.requirement)
            self.assertTrue(line.qty_trace)
            self.assertTrue(line.rate_line_id)
        derived_lines = estimate.line_ids.filtered(
            lambda l: l.origin == 'derived')
        self.assertTrue(all(l.source_answer_id for l in derived_lines))
        # the estimate is frozen
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            estimate.action_derive()

    def test_unsure_answers_clarify_never_guess(self):
        sections = self.addendum.section_ids
        storage = sections.filtered(lambda s: s.code == 'storage')
        gate = storage.question_typed_ids.sorted('sequence')[0]
        self.response.save_answers({gate.id: 'unsure'})
        estimate = self.env['beast.operational.estimate']\
            .get_or_create_for(self.response)
        self.pricelist.action_approve()
        estimate.action_derive()
        clarifications = estimate.line_ids.filtered(
            lambda l: l.status == 'clarification')
        self.assertTrue(clarifications)
        self.assertEqual(clarifications[0].amount, 0.0)
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            estimate.action_finalize()
        card = estimate.section_ids.filtered(
            lambda s: s.section_code == 'storage')
        self.assertEqual(card.status, 'clarification')


@tagged('post_install', '-at_install', 'beast_proc')
class TestResponsibilityAwareEstimation(TestArkazReconciliation):
    """P2.2 / §10.3 — responsibility-aware derivation: the hardcoded
    'mdlbeast' is retired; supplier-provided derives at zero internal
    cost; unresolved responsibility blocks finalization."""

    def _radio_driver(self):
        return self.env['beast.estimation.driver'].search(
            [('question_hint', '=', 'Radio Quantity')], limit=1)

    def test_gate_answer_drives_responsibility(self):
        """The section's 'Will the Supplier provide...' gate decides:
        'no' keeps MDLBEAST cost; 'yes' derives supplier-provided at
        ZERO internal cost (never double-counted)."""
        driver = self._radio_driver()
        driver.write({
            'responsibility_gate_hint': 'will the supplier provide'})
        self.pricelist.action_approve()
        estimate = self.env['beast.operational.estimate']\
            .get_or_create_for(self.response)
        estimate.action_derive()
        radio = estimate.line_ids.filtered(
            lambda l: l.resource_id == self.res_radio)
        # fixture answered 'no' → MDLBEAST provides, cost counts
        self.assertEqual(radio.responsibility, 'mdlbeast')
        self.assertGreater(radio.amount, 0.0)
        # flip to 'yes' → supplier provides, zero internal cost
        onsite = self.addendum.section_ids.filtered(
            lambda s: s.code == 'onsite')
        gate = onsite.question_typed_ids.filtered(
            lambda q: 'Will the Supplier provide' in q.name)
        self.response.save_answers({gate.id: 'yes'})
        estimate.action_derive()
        radio = estimate.line_ids.filtered(
            lambda l: l.resource_id == self.res_radio)
        self.assertEqual(radio.responsibility, 'vendor_separate')
        self.assertEqual(radio.amount, 0.0)
        # a supplier-provided line never blocks on a missing rate
        self.assertNotEqual(radio.status, 'missing_rate')

    def test_unresolved_responsibility_blocks_finalize(self):
        driver = self._radio_driver()
        driver.write({
            'responsibility_gate_hint': 'will the supplier provide'})
        onsite = self.addendum.section_ids.filtered(
            lambda s: s.code == 'onsite')
        gate = onsite.question_typed_ids.filtered(
            lambda q: 'Will the Supplier provide' in q.name)
        self.response.save_answers({gate.id: 'unsure'})
        self.pricelist.action_approve()
        estimate = self.env['beast.operational.estimate']\
            .get_or_create_for(self.response)
        estimate.action_derive()
        radio = estimate.line_ids.filtered(
            lambda l: l.resource_id == self.res_radio)
        self.assertEqual(radio.responsibility, 'unsure')
        self.assertEqual(radio.status, 'clarification')
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            estimate.action_finalize()
        self.assertIn('UNRESOLVED', str(ctx.exception))

    def test_row_column_hint_resolution(self):
        driver = self._radio_driver()
        driver.write({'responsibility_column_hint': 'responsibility'})
        resolve = driver.resolve_responsibility
        self.assertEqual(
            resolve(None, row={'Responsibility': 'Vendor provides'}),
            'vendor_separate')
        self.assertEqual(
            resolve(None, row={'Responsibility': 'MDLBEAST'}),
            'mdlbeast')
        self.assertEqual(
            resolve(None, row={'Responsibility': 'Included in price'}),
            'vendor_included')
        self.assertEqual(
            resolve(None, row={'Responsibility': ''}), 'unsure')
        self.assertEqual(
            resolve(None, row={'Other column': 'x'}), 'mdlbeast')


@tagged('post_install', '-at_install', 'beast_proc')
class TestRequirementAnchors(TestArkazReconciliation):
    """P2.1.4 / §10.2 — the requested PR lines auto-populate on the
    estimate as zero-cost anchors with source lineage."""

    def test_requested_lines_anchor_with_lineage(self):
        tender = self.response.invitation_id.tender_id
        tender._generate_rfp_parent_lines()
        self.pricelist.action_approve()
        estimate = self.env['beast.operational.estimate']\
            .get_or_create_for(self.response)
        estimate.action_derive()
        anchors = estimate.line_ids.filtered(
            lambda l: l.origin == 'requirement')
        self.assertEqual(len(anchors),
                         len(tender.rfp_parent_line_ids))
        anchor = anchors[0]
        self.assertEqual(anchor.amount, 0.0)
        self.assertEqual(anchor.status, 'confirmed')
        self.assertEqual(anchor.source_pr_line_id,
                         tender.rfp_parent_line_ids[0].pr_line_id)
        # the fixture line is free text → PROVISIONAL lineage
        self.assertIn('PROVISIONAL', anchor.qty_trace)
        # the §10.2 card exists and the anchors never affect the total
        card = estimate.section_ids.filtered(
            lambda s: s.section_code == 'requested_scope')
        self.assertTrue(card)
        self.assertEqual(card.status, 'no_cost')
        # re-derivation refreshes, never duplicates
        estimate.action_derive()
        self.assertEqual(
            len(estimate.line_ids.filtered(
                lambda l: l.origin == 'requirement')),
            len(tender.rfp_parent_line_ids))
