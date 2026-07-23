# -*- coding: utf-8 -*-
"""R1.2 — classification-first PR lines (requester spec §2-3, L1 spec §3).

Every line carries ONE spend classification: the catalogue item supplies it
(server-side, not just onchange); descriptive lines pick a selectable node.
GL resolves server-side through the L1 domain. The submission gate lives
behind the feature boundary (``beast_pr.line_classification_required``)."""
from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestLineClassification(TransactionCase):

    def setUp(self):
        super().setUp()
        Pool = self.env['beast.spend.pool']
        self.gl = self.env['account.account'].create({
            'code': 'R12GL1', 'name': 'R12 Domain GL',
            'user_type_id': self.env.ref(
                'account.data_account_type_expenses').id})
        self.dom = Pool.create({
            'code': 'R12-DOM', 'name': 'R12 Domain', 'level': 'domain',
            'default_gl_account_id': self.gl.id,
            'fallback_product_id': self.env['product.product'].create({
                'name': 'R12 Fallback', 'type': 'service'}).id})
        cat = Pool.create({
            'code': 'R12-CAT', 'name': 'R12 Category', 'level': 'category',
            'parent_id': self.dom.id})
        self.sub = Pool.create({
            'code': 'R12-SUB', 'name': 'R12 Sub', 'level': 'subcategory',
            'parent_id': cat.id})
        self.item = self.env['beast.catalogue.item'].sudo().create({
            'name': 'R12 Catalogued Service',
            'suggested_spend_pool_id': self.sub.id})
        self.ICP = self.env['ir.config_parameter'].sudo()

    def _pr(self, line_vals):
        return self.env['beast.proc.request'].create({
            'context_type': 'corporate',
            'line_ids': [(0, 0, vals) for vals in line_vals]})

    def test_catalogue_item_supplies_the_classification_server_side(self):
        pr = self._pr([{'name': 'x', 'quantity': 1.0,
                        'catalogue_item_id': self.item.id}])
        self.assertEqual(pr.line_ids.spend_pool_id, self.sub)
        # writing a different item re-supplies (RPC path, not just UI)
        other_pool = self.env['beast.spend.pool'].create({
            'code': 'R12-SUB2', 'name': 'R12 Sub2',
            'level': 'subcategory',
            'parent_id': self.sub.parent_id.id})
        other_item = self.env['beast.catalogue.item'].sudo().create({
            'name': 'R12 Other', 'suggested_spend_pool_id': other_pool.id})
        pr.line_ids.write({'catalogue_item_id': other_item.id})
        self.assertEqual(pr.line_ids.spend_pool_id, other_pool)

    def test_descriptive_line_keeps_the_picked_classification(self):
        pr = self._pr([{'name': 'described need', 'quantity': 1.0,
                        'spend_pool_id': self.sub.id}])
        self.assertEqual(pr.line_ids.spend_pool_id, self.sub)

    def test_effective_line_gl_resolution_chain(self):
        pr = self._pr([{'name': 'described need', 'quantity': 1.0,
                        'spend_pool_id': self.sub.id}])
        line = pr.line_ids
        # no explicit GL, no item → the L1 domain default
        self.assertEqual(line.effective_line_gl(), self.gl)
        # an explicit line GL wins
        other_gl = self.env['account.account'].create({
            'code': 'R12GL2', 'name': 'R12 Explicit GL',
            'user_type_id': self.env.ref(
                'account.data_account_type_expenses').id})
        line.gl_account_id = other_gl
        self.assertEqual(line.effective_line_gl(), other_gl)

    def test_submission_gate_behind_the_feature_boundary(self):
        pr = self._pr([{'name': 'unclassified', 'quantity': 1.0}])
        # boundary OFF (default): no classification gate fires
        pr.line_ids._check_editable()   # sanity: line machinery intact
        self.ICP.set_param('beast_pr.line_classification_required', 'True')
        with self.assertRaises(BeastProcError) as err, \
                self.env.cr.savepoint():
            pr.line_ids._assert_line_classified()
        self.assertIn('DEPT-001', str(err.exception))
        # classified against an UNREADY domain → financial-readiness gate
        bare_dom = self.env['beast.spend.pool'].create({
            'code': 'R12-BARE', 'name': 'R12 Bare', 'level': 'domain'})
        pr.line_ids.write({'spend_pool_id': bare_dom.id})
        with self.assertRaises(BeastProcError) as err, \
                self.env.cr.savepoint():
            pr.line_ids._assert_line_classified()
        self.assertIn('FD-001', str(err.exception))
        # classified against a READY domain → passes
        pr.line_ids.write({'spend_pool_id': self.sub.id})
        pr.line_ids._assert_line_classified()

    def test_event_linkage_rules(self):
        """R1.3 (event/MSA spec §2): event context needs its Event; a
        corporate request's declared linkage is binding both ways; the
        Event freezes with the submitted content."""
        event = self.env['beast.event'].create({'name': 'R13 Event'})
        # event context without the operational Event
        pr = self.env['beast.proc.request'].create(
            {'context_type': 'event'})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            pr._assert_event_linkage()
        pr.event_id = event
        pr._assert_event_linkage()
        # corporate declared event-related without an Event
        bu = self.env['beast.proc.request'].create(
            {'context_type': 'corporate', 'event_related': 'yes'})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            bu._assert_event_linkage()
        bu.event_id = event
        bu._assert_event_linkage()
        # general business must NOT carry an Event
        general = self.env['beast.proc.request'].create(
            {'context_type': 'corporate', 'event_related': 'no',
             'event_id': event.id})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            general._assert_event_linkage()
        # the Event freezes with the submitted content (protected header)
        pr.sudo().with_context(beast_workflow_engine=True).write(
            {'state': 'submitted'})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            pr.write({'event_id': False})

    def test_classification_summary(self):
        pr = self._pr([
            {'name': 'a', 'quantity': 1.0, 'spend_pool_id': self.sub.id}])
        self.assertEqual(pr.classification_summary, self.sub.display_name)
        other = self.env['beast.spend.pool'].create({
            'code': 'R12-SUB3', 'name': 'R12 Sub3', 'level': 'subcategory',
            'parent_id': self.sub.parent_id.id})
        pr.write({'line_ids': [(0, 0, {
            'name': 'b', 'quantity': 1.0, 'spend_pool_id': other.id})]})
        self.assertIn('Multiple classifications', pr.classification_summary)
