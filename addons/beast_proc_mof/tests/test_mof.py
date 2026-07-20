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
        # enabling a further dimension is pure configuration — but the tree
        # invariant requires a group link on every enabled dimension.
        four = rows.filtered(lambda d: d.level_index == 4)
        four.write({'enabled': True, 'group_type_id': self.group_type.id})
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

    def test_gl_first_resolution(self):
        """GL-first (2026-07 redesign): a dimension derives SOLELY from the GL
        account's GL Account Defaults. A group type ⇒ applicable + narrowed
        domain; a static account ⇒ default value; the registry flag decides
        mandatory. No GL ⇒ nothing applies."""
        company = self.env.company
        gl = self.env['account.account'].create({
            'code': 'MOFGL1', 'name': 'MoF GL',
            'user_type_id': self.env.ref('account.data_account_type_expenses').id,
            'company_id': company.id})
        gtype = self.env['account.analytic.group.type'].create(
            {'name': 'MoF GType'})
        # deterministic value set: bind ONLY the group type (clear any ambient
        # explicit value groups so value_domain uses the group-type branch)
        self.dim1.write({'group_type_id': gtype.id,
                         'analytic_group_ids': [(5, 0, 0)],
                         'mandatory_default': True})
        self.env['account.analytic.default'].create({
            'account_id': gl.id, 'analytic_group_type_id_1': gtype.id})
        # no GL → dim1 not applicable, not mandatory
        bare = self.Rule.resolve_line()
        self.assertFalse(bare[1]['applicable'])
        self.assertFalse(bare[1]['mandatory'])
        # GL activates dim1 → applicable, mandatory (registry), domain=AAG
        res = self.Rule.resolve_line(gl_account=gl)
        self.assertTrue(res[1]['applicable'])
        self.assertTrue(res[1]['mandatory'])
        self.assertEqual(
            res[1]['domain'],
            [('group_id.analytical_group_type_id', '=', gtype.id)])
        self.dim1.write({'mandatory_default': False})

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


@tagged('post_install', '-at_install', 'beast_proc')
class TestGlDimensionLayer(TransactionCase):
    """L1 tree invariant + L2 per-GL curated override layer with deviation log."""

    def setUp(self):
        super().setUp()
        self.Rule = self.env['beast.fd.rule']
        self.Default = self.env['account.analytic.default']
        self.company = self.env.company
        self.gl = self.env['account.account'].create({
            'code': 'GLDIM1', 'name': 'GL Dim Layer',
            'user_type_id': self.env.ref(
                'account.data_account_type_expenses').id,
            'company_id': self.company.id})
        self.gtype = self.env['account.analytic.group.type'].create(
            {'name': 'Dim Layer Type'})
        self.agroup = self.env['account.analytic.group'].create({
            'name': 'Dim Layer Group',
            'analytical_group_type_id': self.gtype.id})
        self.other_group = self.env['account.analytic.group'].create(
            {'name': 'Other Group'})
        self.dim1 = self.env.ref('beast_proc_mof.fd_dimension_1')

    def _gl_rule(self):
        return self.Default.create({'account_id': self.gl.id})

    # (a) tree invariant
    def test_enabled_dimension_requires_group_link(self):
        dim5 = self.env.ref('beast_proc_mof.fd_dimension_5')  # disabled, no link
        self.assertFalse(dim5.enabled)
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            dim5.write({'enabled': True})
        # with a group link it is allowed
        dim5.write({'enabled': True, 'group_type_id': self.gtype.id})
        dim5.write({'enabled': False})

    # (b) auto-seed from the tree
    def test_create_autoseeds_from_tree(self):
        rule = self._gl_rule()
        seeded = rule.beast_dimension_line_ids
        self.assertEqual(
            sorted(seeded.mapped('dimension_id.level_index')),
            sorted(self.env['beast.fd.dimension'].get_enabled(
                self.company).mapped('level_index')))
        self.assertTrue(all(l.mandatory_override == 'inherit' for l in seeded))
        self.assertFalse(any(l.is_deviation for l in seeded))

    # (c) matched GL + curated lines drive resolution; mandatory inherits tree
    def test_resolution_uses_curated_and_inherits_mandatory(self):
        self.dim1.write({'group_type_id': self.gtype.id,
                         'analytic_group_ids': [(5, 0, 0)],
                         'mandatory_default': False})
        rule = self._gl_rule()
        res = self.Rule.resolve_line(gl_account=self.gl)
        lvl = self.dim1.level_index
        self.assertTrue(res[lvl]['applicable'])
        self.assertFalse(res[lvl]['mandatory'])  # tree default False
        self.dim1.write({'mandatory_default': True})
        res = self.Rule.resolve_line(gl_account=self.gl)
        self.assertTrue(res[lvl]['mandatory'])  # inherited live from the tree
        self.dim1.write({'mandatory_default': False})

    # (d) overrides win over the tree and are logged as deviations
    def test_overrides_and_deviation_log(self):
        rule = self._gl_rule()
        line1 = rule.beast_dimension_line_ids.filtered(
            lambda l: l.dimension_id == self.dim1)
        # make dim1 mandatory (override) + point it at another value list
        line1.write({'mandatory_override': 'mandatory',
                     'value_group_id': self.other_group.id})
        self.assertTrue(line1.is_deviation)
        res = self.Rule.resolve_line(gl_account=self.gl)
        lvl = self.dim1.level_index
        self.assertTrue(res[lvl]['mandatory'])
        self.assertEqual(res[lvl]['domain'],
                         [('group_id', '=', self.other_group.id)])
        # removing a dimension (untick applies) is a deviation and drops it
        dim2 = self.env.ref('beast_proc_mof.fd_dimension_2')
        line2 = rule.beast_dimension_line_ids.filtered(
            lambda l: l.dimension_id == dim2)
        line2.write({'applicable': False})
        res = self.Rule.resolve_line(gl_account=self.gl)
        self.assertFalse(res[dim2.level_index]['applicable'])
        # deviations were logged on the GL rule
        devs = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'account.analytic.default'),
            ('res_id', '=', rule.id),
            ('action_code', '=', 'FD-L2-DEVIATION')])
        self.assertTrue(len(devs) >= 2)
        self.assertEqual(rule.beast_deviation_count, 2)

    # (e) legacy GL rule with no curated lines → whole tree applies (fallback),
    # and the GL rule's NATIVE per-level static value still derives.
    def test_legacy_no_lines_fallback(self):
        lvl = self.dim1.level_index
        static_acc = self.env['account.analytic.account'].create(
            {'name': 'Legacy Static', 'code': 'LGSTAT'})
        rule = self.Default.create({
            'account_id': self.gl.id, 'is_tag_required': True,
            'boolean_account_%d' % lvl: True,
            'analytic_account_ids_level_%d' % lvl: static_acc.id})
        rule.beast_dimension_line_ids.unlink()  # simulate a legacy/un-seeded GL
        res = self.Rule.resolve_line(gl_account=self.gl)
        enabled = self.env['beast.fd.dimension'].get_enabled(self.company)
        for dim in enabled:
            self.assertTrue(res[dim.level_index]['applicable'])
            self.assertTrue(res[dim.level_index]['mandatory'])  # is_tag_required
        # the native static value is fetched even with no curated lines
        self.assertEqual(res[lvl]['default'], static_acc.id)

    # (f) no GL → nothing applies
    def test_no_gl_nothing_applies(self):
        res = self.Rule.resolve_line()
        self.assertTrue(res)  # rows exist for enabled dims
        self.assertFalse(any(s['applicable'] for s in res.values()))
