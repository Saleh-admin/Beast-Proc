# -*- coding: utf-8 -*-
"""Canonical schema service tests (corrective handoff §3.1/§5.2 — B1).

resolve_schema is THE configured financial-dimension schema every surface
consumes; these tests pin its precedence semantics and the stable-identity
layer (codes) it exposes.
"""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestFdSchemaService(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Rule = self.env['beast.fd.rule']
        self.Dimension = self.env['beast.fd.dimension']
        self.Default = self.env['account.analytic.default']
        self.company = self.env.company
        self.gl = self.env['account.account'].create({
            'code': 'GLSCH1', 'name': 'GL Schema Service',
            'user_type_id': self.env.ref(
                'account.data_account_type_expenses').id,
            'company_id': self.company.id})
        self.gtype = self.env['account.analytic.group.type'].create(
            {'name': 'Schema Test Type'})
        self.agroup = self.env['account.analytic.group'].create({
            'name': 'Schema Test Group',
            'analytical_group_type_id': self.gtype.id})
        self.other_group = self.env['account.analytic.group'].create(
            {'name': 'Schema Other Group'})
        # PIN the registry state the tests assume (beast_test carries
        # dimension drift — never rely on the seeded defaults)
        self.dim1 = self.env.ref('beast_proc_mof.fd_dimension_1')
        self.dim2 = self.env.ref('beast_proc_mof.fd_dimension_2')
        self.dim3 = self.env.ref('beast_proc_mof.fd_dimension_3')
        for dim in (self.dim1, self.dim2, self.dim3):
            dim.write({'enabled': True, 'group_type_id': self.gtype.id,
                       'analytic_group_ids': [(5, 0, 0)],
                       'company_ids': [(5, 0, 0)],
                       'effective_from': False, 'effective_to': False,
                       'mandatory_default': False})

    # ------------------------------------------------------------------
    # stable identity (§5.2)
    # ------------------------------------------------------------------
    def test_stable_codes_present_and_resolvable(self):
        """Every registry row carries a stable code (seed or init
        backfill); level_for_code translates identity → storage."""
        for dim in self.Dimension.search([]):
            self.assertTrue(dim.code,
                            'dimension L%d has no stable code'
                            % dim.level_index)
        self.assertEqual(self.dim1.code, 'COST_CENTRE')
        self.assertEqual(
            self.env.ref('beast_proc_mof.fd_dimension_9').code, 'EVENT')
        self.assertEqual(self.Dimension.level_for_code('COST_CENTRE'), 1)
        self.assertEqual(self.Dimension.level_for_code('2'), 2)
        self.assertIsNone(self.Dimension.level_for_code('NO_SUCH_CODE'))
        self.assertEqual(self.Dimension.by_code('EVENT').level_index, 9)

    # ------------------------------------------------------------------
    # precedence 1: tree baseline (deliberate difference from resolve_line)
    # ------------------------------------------------------------------
    def test_schema_tree_baseline_without_gl(self):
        """§3.2: with no GL the TREE BASELINE applies (where legacy
        resolve_line returns nothing-applicable)."""
        self.dim1.write({'mandatory_default': True})
        schema = self.Rule.resolve_schema(company=self.company)
        enabled = self.Dimension.get_enabled(self.company)
        self.assertEqual(set(schema['dimensions']),
                         set(enabled.mapped('level_index')))
        spec1 = schema['dimensions'][1]
        self.assertTrue(spec1['applicable'])
        self.assertTrue(spec1['mandatory'])
        self.assertEqual(spec1['source'], 'l1_tree')
        self.assertEqual(spec1['code'], 'COST_CENTRE')
        spec2 = schema['dimensions'][2]
        self.assertFalse(spec2['mandatory'])
        # legacy resolve_line keeps its no-GL behaviour for its callers
        legacy = self.Rule.resolve_line()
        self.assertFalse(any(s['applicable'] for s in legacy.values()))

    # ------------------------------------------------------------------
    # precedence 3: curated per-GL lines are the replacement set
    # ------------------------------------------------------------------
    def test_schema_curated_replacement_semantics(self):
        rule = self.Default.create({'account_id': self.gl.id})  # auto-seeds
        lines = rule.beast_dimension_line_ids
        line1 = lines.filtered(lambda l: l.dimension_id == self.dim1)
        line2 = lines.filtered(lambda l: l.dimension_id == self.dim2)
        line3 = lines.filtered(lambda l: l.dimension_id == self.dim3)
        line1.write({'mandatory_override': 'mandatory',
                     'value_group_id': self.other_group.id})
        line2.write({'applicable': False})     # EXPLICIT exclusion
        line3.unlink()                         # merely uncovered
        schema = self.Rule.resolve_schema(gl_account=self.gl)
        spec1 = schema['dimensions'][1]
        self.assertTrue(spec1['applicable'] and spec1['mandatory'])
        self.assertEqual(spec1['source'], 'gl_exception')
        self.assertEqual(spec1['domain'],
                         [('group_id', '=', self.other_group.id)])
        spec2 = schema['dimensions'][2]
        self.assertFalse(spec2['applicable'])
        self.assertEqual(spec2['source'], 'gl_exception')
        spec3 = schema['dimensions'][3]
        self.assertFalse(spec3['applicable'])
        self.assertEqual(spec3['source'], 'none')

    # ------------------------------------------------------------------
    # precedence 2: GL defaults without curated lines refine the baseline
    # ------------------------------------------------------------------
    def test_schema_legacy_defaults_fallback(self):
        static_acc = self.env['account.analytic.account'].create(
            {'name': 'Schema Static', 'code': 'SCHSTAT'})
        rule = self.Default.create({
            'account_id': self.gl.id, 'is_tag_required': True,
            'boolean_account_1': True,
            'analytic_account_ids_level_1': static_acc.id})
        rule.beast_dimension_line_ids.unlink()   # legacy/un-seeded GL
        schema = self.Rule.resolve_schema(gl_account=self.gl)
        for lvl in (1, 2, 3):
            self.assertTrue(schema['dimensions'][lvl]['applicable'])
            self.assertTrue(schema['dimensions'][lvl]['mandatory'])
        self.assertEqual(schema['dimensions'][1]['default'], static_acc.id)
        self.assertEqual(schema['dimensions'][1]['source'],
                         'analytic_default')

    # ------------------------------------------------------------------
    # validation helpers (§3.3/§3.4)
    # ------------------------------------------------------------------
    def test_schema_missing_and_conflicts(self):
        self.dim1.write({'mandatory_default': True})
        schema = self.Rule.resolve_schema(company=self.company)
        missing = self.Rule.schema_missing(schema, {})
        self.assertIn(1, [spec['level'] for spec in missing])
        in_domain = self.env['account.analytic.account'].create({
            'name': 'In Domain', 'code': 'INDOM',
            'group_id': self.agroup.id})
        self.assertFalse(
            self.Rule.schema_missing(schema, {1: in_domain}))
        # out-of-domain value → flagged, never dropped
        stray = self.env['account.analytic.account'].create({
            'name': 'Stray Value', 'code': 'STRAY',
            'group_id': self.other_group.id})
        conflicts = self.Rule.schema_conflicts(schema, {1: stray})
        self.assertEqual(
            [(c['level'], c['why']) for c in conflicts],
            [(1, 'out_of_domain')])
        # a value on a level outside the schema → not_applicable
        conflicts = self.Rule.schema_conflicts(schema, {7: stray})
        self.assertEqual(
            [(c['level'], c['why']) for c in conflicts],
            [(7, 'not_applicable')])
        # identity-keyed view for cross-GL mapping (§5.2)
        by_code = self.Rule.schema_by_code(schema)
        self.assertEqual(by_code['COST_CENTRE']['level'], 1)

    # ------------------------------------------------------------------
    # §3.4: the control-point enforcement hook (B4)
    # ------------------------------------------------------------------
    def test_assert_signature_control_point(self):
        from odoo.addons.beast_proc_core.models.beast_error_code import (
            BeastProcError,
        )
        self.dim1.write({'mandatory_default': True})
        in_domain = self.env['account.analytic.account'].create({
            'name': 'Sig In', 'code': 'SIGIN', 'group_id': self.agroup.id})
        stray = self.env['account.analytic.account'].create({
            'name': 'Sig Stray', 'code': 'SIGSTRAY',
            'group_id': self.other_group.id})
        Line = self.env['beast.budget.line']
        # missing mandatory dimension blocks, naming the checkpoint
        bad = Line.new({'gl_account_id': self.gl.id})
        with self.assertRaises(BeastProcError) as cm:
            self.Rule.assert_signature(bad, 'award', company=self.company)
        self.assertIn('award', str(cm.exception))
        self.assertIn('missing mandatory', str(cm.exception))
        # out-of-domain value blocks (never silently dropped/remapped)
        bad2 = Line.new({'gl_account_id': self.gl.id,
                         'analytic_account_ids_level_1': stray.id})
        with self.assertRaises(BeastProcError) as cm:
            self.Rule.assert_signature(bad2, 'po', company=self.company)
        self.assertIn('outside the set', str(cm.exception))
        # a clean signature passes
        good = Line.new({'gl_account_id': self.gl.id,
                         'analytic_account_ids_level_1': in_domain.id})
        self.assertTrue(self.Rule.assert_signature(
            good, 'po', company=self.company))
