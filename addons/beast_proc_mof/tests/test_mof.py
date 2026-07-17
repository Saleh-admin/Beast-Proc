# -*- coding: utf-8 -*-
"""MoF tests (TESTPLAN T-DIM-1..4). Regression scope: the existing
`multilevel_analytic_accounting` behavior must be byte-identical for
levels 1–8 and for non-PO bills."""
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestDimensionSubstrate(TransactionCase):

    def setUp(self):
        super().setUp()
        self.group_type = self.env['account.analytic.group.type'].create({'name': 'Beast Test Type'})
        self.aa_group = self.env['account.analytic.group'].create({
            'name': 'Beast Test Group',
            'analytical_group_type_id': self.group_type.id,
        })
        self.aa_1 = self.env['account.analytic.account'].create({
            'name': 'BT-100', 'code': 'BT100', 'group_id': self.aa_group.id})
        self.aa_2 = self.env['account.analytic.account'].create({
            'name': 'BT-200', 'code': 'BT200', 'group_id': self.aa_group.id})

    def test_levels_9_10_exist_on_substrate_models(self):
        """The new levels live on the SAME mixin — present on every model the
        existing module mixes it into (no parallel fields, R-001)."""
        for model in ('purchase.order.line', 'account.move.line',
                      'account.analytic.default'):
            fields_def = self.env[model]._fields
            for level in (9, 10):
                self.assertIn('analytic_account_ids_level_%d' % level, fields_def,
                              '%s missing level %d' % (model, level))
                self.assertIn('analytic_account_type_level_%d' % level, fields_def)

    def test_propagation_po_line_to_bill_line(self):
        """T-DIM-1 (unit slice): _prepare_account_move_line carries levels
        1–8 (existing behavior — regression) AND 9–10 (BEAST extension)."""
        vendor = self.env['res.partner'].create({'name': 'Dim Vendor'})
        product = self.env['product.product'].create({
            'name': 'Dim Product', 'purchase_method': 'purchase'})
        po = self.env['purchase.order'].create({
            'partner_id': vendor.id,
            'order_line': [(0, 0, {
                'name': 'line', 'product_id': product.id,
                'product_qty': 1, 'price_unit': 100,
                'product_uom': product.uom_po_id.id,
                'date_planned': '2026-08-01',
                'analytic_account_ids_level_1': self.aa_1.id,
                'analytic_account_ids_level_9': self.aa_2.id,
                'analytic_account_ids_level_10': self.aa_1.id,
            })],
        })
        vals = po.order_line._prepare_account_move_line()
        self.assertEqual(vals['analytic_account_ids_level_1'], self.aa_1.id)   # existing range intact
        self.assertEqual(vals['analytic_account_ids_level_9'], self.aa_2.id)   # BEAST extension
        self.assertEqual(vals['analytic_account_ids_level_10'], self.aa_1.id)

    def test_registry_seed_and_enablement(self):
        Dimension = self.env['beast.fd.dimension']
        rows = Dimension.search([])
        self.assertEqual(len(rows), 10)
        # live levels 1-3 + the out-of-pack Event dimension (level 9,
        # scoped to the Event context)
        enabled = Dimension.get_enabled()
        self.assertEqual(sorted(enabled.mapped('level_index')), [1, 2, 3, 9])
        self.assertEqual(sorted(Dimension.get_enabled(
            context_applicability='corporate').mapped('level_index')),
            [1, 2, 3])
        # enabling a further dimension is pure configuration
        four = rows.filtered(lambda d: d.level_index == 4)
        four.enabled = True
        self.assertEqual(len(Dimension.get_enabled()), 5)
        four.enabled = False

    def test_cost_string(self):
        Dimension = self.env['beast.fd.dimension']
        line = self.env['purchase.order.line'].new({
            'analytic_account_ids_level_1': self.aa_1.id,
            'analytic_account_ids_level_2': self.aa_2.id,
        })
        full, short, complete = Dimension.compose_cost_string(line)
        self.assertIn('BT100', short)
        self.assertIn('BT200', short)
        self.assertFalse(complete)  # level 3 enabled+included but empty
        line.analytic_account_ids_level_3 = self.aa_1
        full, short, complete = Dimension.compose_cost_string(line)
        self.assertTrue(complete)
        self.assertEqual(short, 'BT100-BT200-BT100')


@tagged('post_install', '-at_install', 'beast_proc')
class TestRuleResolution(TransactionCase):

    def setUp(self):
        super().setUp()
        self.dim1 = self.env.ref('beast_proc_mof.fd_dimension_1')
        self.Rule = self.env['beast.fd.rule']

    def test_l1_stricter_wins(self):
        """T-DIM-4: mandatory beats optional across conflicting L1 rules."""
        r_opt = self.Rule.create({
            'layer': 'l1', 'dimension_id': self.dim1.id, 'mandatory': 'optional'})
        r_mand = self.Rule.create({
            'layer': 'l1', 'dimension_id': self.dim1.id, 'mandatory': 'mandatory'})
        resolved = self.Rule.resolve_line(context_applicability='corporate')
        self.assertTrue(resolved[1]['mandatory'])
        (r_opt + r_mand).unlink()

    def test_static_value_group_and_specificity(self):
        """Third-batch MoF: a STATIC rule auto-sets its account; the rule
        with MORE matching conditions wins the default — global <
        applicability < applicability + department."""
        group = self.env['account.analytic.group'].create(
            {'name': 'Static Value Group'})
        aa_ctx = self.env['account.analytic.account'].create(
            {'name': 'CTX-Value', 'group_id': group.id})
        aa_dept = self.env['account.analytic.account'].create(
            {'name': 'DEPT-Value', 'group_id': group.id})
        dept = self.env['hr.department'].create({'name': 'MoF Dept'})
        r_ctx = self.Rule.create({
            'layer': 'l1', 'dimension_id': self.dim1.id,
            'context_applicability': 'corporate',
            'value_mode': 'static', 'value_group_id': group.id,
            'static_account_id': aa_ctx.id})
        r_dept = self.Rule.create({
            'layer': 'l1', 'dimension_id': self.dim1.id,
            'context_applicability': 'corporate',
            'department_id': dept.id,
            'value_mode': 'static', 'value_group_id': group.id,
            'static_account_id': aa_dept.id})
        # applicability + department matches BOTH rules → the more
        # specific department rule supplies the value
        resolved = self.Rule.resolve_line(
            context_applicability='corporate', department=dept)
        self.assertEqual(resolved[1]['default'], aa_dept.id)
        self.assertEqual(resolved[1]['domain'],
                         [('group_id', '=', group.id)])
        # no department → the department rule does not match at all
        resolved = self.Rule.resolve_line(
            context_applicability='corporate')
        self.assertEqual(resolved[1]['default'], aa_ctx.id)
        # a different department → same
        other = self.env['hr.department'].create({'name': 'Other Dept'})
        resolved = self.Rule.resolve_line(
            context_applicability='corporate', department=other)
        self.assertEqual(resolved[1]['default'], aa_ctx.id)
        (r_ctx + r_dept).unlink()

    def test_static_rule_requires_account_in_group(self):
        group = self.env['account.analytic.group'].create(
            {'name': 'Guarded Group'})
        outsider = self.env['account.analytic.account'].create(
            {'name': 'Outside-AA'})
        with self.assertRaises(BeastProcError):
            self.Rule.create({
                'layer': 'l1', 'dimension_id': self.dim1.id,
                'value_mode': 'static'})
        with self.assertRaises(BeastProcError):
            self.Rule.create({
                'layer': 'l1', 'dimension_id': self.dim1.id,
                'value_mode': 'static', 'value_group_id': group.id,
                'static_account_id': outsider.id})

    def test_crosswalk_engine_and_config_fix(self):
        """Merge plan 7.5: external codes resolve through the crosswalk;
        unknown codes raise guidance; the config-fix action opens an
        admin task and audits."""
        dimension = self.env.ref('beast_proc_mof.fd_dimension_1')
        dimension.write({'source_mode': 'crosswalk'})
        account = self.env['account.analytic.account'].create(
            {'name': 'XW Target', 'code': 'XW1'})
        self.env['beast.fd.crosswalk'].create({
            'dimension_id': dimension.id,
            'external_code': 'SAP-1000',
            'external_label': 'External CC 1000',
            'analytic_account_id': account.id,
        })
        self.assertEqual(dimension.resolve_crosswalk('SAP-1000'), account)
        with self.assertRaises(BeastProcError) as ctx:
            dimension.resolve_crosswalk('SAP-9999')
        self.assertIn('crosswalk', str(ctx.exception))
        dimension.action_request_config_fix()
        self.assertTrue(self.env['beast.task'].sudo().search([
            ('model_name', '=', dimension._name),
            ('res_id', '=', dimension.id), ('status', '=', 'open')]))
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', dimension._name),
            ('res_id', '=', dimension.id),
            ('action_code', '=', 'FD-CONFIG-FIX')]))
        # the explanation panel renders (rules or the empty-state row)
        self.assertIn('<table', dimension.rule_explanation_html)

    def test_smart_question_set_resolution(self):
        """Merge plan 7.5: an item without its own question set resolves
        the most specific configured set (category beats global)."""
        survey_global = self.env['survey.survey'].create(
            {'title': 'Global Qs'})
        survey_cat = self.env['survey.survey'].create(
            {'title': 'Rental Qs'})
        Set = self.env['beast.smart.question.set']
        Set.create({'name': 'Global', 'survey_id': survey_global.id})
        Set.create({'name': 'Rental', 'survey_id': survey_cat.id,
                    'category': 'rental'})
        item = self.env.ref(
            'beast_proc_catalogue.catalogue_item_sample_generator')
        item_survey = item.smart_question_survey_id
        try:
            item.sudo().write({'smart_question_survey_id': False,
                               'category': 'rental'})
            self.assertEqual(
                item.resolve_smart_survey(context_type='corporate'),
                survey_cat)
            item.sudo().write({'category': 'other-cat'})
            self.assertEqual(
                item.resolve_smart_survey(context_type='corporate'),
                survey_global)
            # the item's own set always wins
            item.sudo().write(
                {'smart_question_survey_id': survey_global.id})
            self.assertEqual(
                item.resolve_smart_survey(context_type='corporate'),
                survey_global)
        finally:
            item.sudo().write(
                {'smart_question_survey_id': item_survey.id
                 if item_survey else False})

    def test_mandatory_hidden_is_config_error(self):
        """T-DIM-4: mandatory+hidden surfaces in Simulate as a config error."""
        rules = self.Rule.create([
            {'layer': 'l1', 'dimension_id': self.dim1.id, 'mandatory': 'mandatory'},
            {'layer': 'l1', 'dimension_id': self.dim1.id, 'visible': 'hidden'},
        ])
        with self.assertRaises(BeastProcError):
            self.Rule.validate_configuration()
        rules.unlink()

    def test_layer3_flag_off_by_default(self):
        """T-DIM-4: L3 rules are inert until beast_mof.enable_layer3 is set."""
        self.assertFalse(self.Rule._layer3_enabled())
        group = self.env['account.analytic.group'].create({'name': 'L3 Group'})
        dim0 = self.env['account.analytic.account'].create({
            'name': 'L3-AA', 'group_id': group.id})
        rule = self.Rule.create({
            'layer': 'l3', 'dimension_id': self.dim1.id,
            'trigger_group_id': group.id, 'mandatory': 'mandatory'})
        self.dim1.mandatory_default = False
        resolved = self.Rule.resolve_line(dim0_account=dim0)
        self.assertFalse(resolved[1]['mandatory'])  # flag off → L3 inert
        self.env['ir.config_parameter'].sudo().set_param('beast_mof.enable_layer3', 'True')
        resolved = self.Rule.resolve_line(dim0_account=dim0)
        self.assertTrue(resolved[1]['mandatory'])   # flag on → L3 applies
        self.env['ir.config_parameter'].sudo().set_param('beast_mof.enable_layer3', 'False')
        rule.unlink()

    def test_pr_only_enforcement_helper(self):
        """T-DIM-3 (unit slice): the FD-001 blocker fires only when invoked —
        it is wired to PR submission alone; PO/bill never call it."""
        Dimension = self.env['beast.fd.dimension']
        line = self.env['purchase.order.line'].new({})
        resolved = {1: {'mandatory': True, 'label': 'Cost Center'}}
        with self.assertRaises(BeastProcError) as cm:
            Dimension.check_line_dimensions(line, resolved, reference='TEST')
        self.assertEqual(cm.exception.beast_code, 'FD-001')
        aa = self.env['account.analytic.account'].create({'name': 'OK'})
        line.analytic_account_ids_level_1 = aa
        self.assertTrue(Dimension.check_line_dimensions(line, resolved))

    def test_non_po_bill_fallback_untouched(self):
        """T-DIM-2 (structural): BEAST adds no constraint on account.move —
        no BEAST override of _post/_analytical_tag_constrain exists."""
        move_cls = type(self.env['account.move'])
        for klass in move_cls.__mro__:
            module = getattr(klass, '__module__', '')
            if module.startswith('odoo.addons.beast_proc'):
                self.fail('BEAST module unexpectedly extends account.move: %s' % module)
