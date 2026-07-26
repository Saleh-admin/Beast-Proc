# -*- coding: utf-8 -*-
"""Budget Validation Engine tests — structured results, policy-driven
severities/tolerances, Odoo budget location + availability math, and the
engine-managed reservation lifecycle, reused across checkpoints."""
from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestBudgetValidation(TransactionCase):

    def setUp(self):
        super().setUp()
        env = self.env
        # pin the config this class is written for — beast_test carries
        # persisted param values (mode=internal, evidence mandate on) and
        # the param ormcache survives sibling-test rollbacks, so relying
        # on defaults is order- and landscape-dependent
        env['ir.config_parameter'].sudo().set_param(
            'beast_budget.mode', 'external')
        env['ir.config_parameter'].sudo().set_param(
            'beast_budget.external_evidence_required', 'False')
        self.Engine = env['beast.budget.validation']
        self.Reservation = env['beast.budget.reservation']
        self.today = fields.Date.context_today(env['res.users'].browse(env.uid))
        self.aa = env['account.analytic.account'].create(
            {'name': 'BVE Cost Center', 'code': 'BVE-CC'})
        self.expense_acc = env['account.account'].search(
            [('user_type_id.internal_group', '=', 'expense')], limit=1)
        self.asset_acc = env['account.account'].search(
            [('user_type_id.internal_group', '=', 'asset')], limit=1)

    def _pr(self, amount=50000.0, gl=None, extra_line=None):
        lines = [(0, 0, {
            'name': 'BVE line', 'quantity': 1.0,
            'uom_id': self.env.ref('uom.product_uom_unit').id,
            'price_estimate': amount,
            'gl_account_id': (gl or self.expense_acc).id,
            'analytic_account_ids_level_1': self.aa.id,
        })]
        if extra_line:
            lines.append((0, 0, extra_line))
        return self.env['beast.proc.request'].create({
            'context_type': 'corporate', 'org_unit_ref': 'BVE-BU',
            'need_date': self.today + timedelta(days=30),
            'line_ids': lines,
        })

    def _clear(self, pr):
        return self.Reservation.clear_for(
            pr, pr.amount_total, external_reference='BVE-%d' % pr.id,
            attestation='BVE test attestation')

    def _odoo_budget(self, planned=-100000.0):
        budget = self.env['crossovered.budget'].create({
            'name': 'BVE Budget',
            'date_from': self.today.replace(month=1, day=1),
            'date_to': self.today.replace(month=12, day=31),
            'crossovered_budget_line': [(0, 0, {
                'analytic_account_id': self.aa.id,
                'date_from': self.today.replace(month=1, day=1),
                'date_to': self.today.replace(month=12, day=31),
                'planned_amount': planned,
            })],
        })
        budget.action_budget_confirm()
        return budget

    def _check(self, result, code):
        return next(c for c in result['checks'] if c['code'] == code)

    # ------------------------------------------------------------------
    def test_structured_result_and_missing_reservation_fails(self):
        pr = self._pr()
        result = self.Engine.validate(pr, checkpoint='pr')
        self.assertEqual(result['status'], 'fail')
        self.assertEqual(result['checkpoint'], 'pr')
        self.assertIn('BVE-RESERVATION_STATUS', result['reason_codes'])
        self.assertEqual(self._check(result, 'reservation_status')['status'],
                         'fail')
        self.assertEqual(result['context']['org_unit'], 'BVE-BU')
        self.assertTrue(result['context']['dimensions'])
        # persisted, procurement-friendly
        self.assertEqual(pr.budget_validation_status, 'fail')
        self.assertIn('Reservation', pr.budget_validation_summary)
        with self.assertRaises(BeastProcError) as cm:
            self.Engine.assert_valid(pr, checkpoint='pr')
        self.assertIn('BVE-RESERVATION_STATUS', str(cm.exception))

    def test_pass_with_cleared_reservation(self):
        pr = self._pr()
        self._clear(pr)
        result = self.Engine.validate(pr, checkpoint='pr')
        self.assertNotIn(result['status'], ('fail', 'rebudget'))
        self.assertEqual(self._check(result, 'reservation_status')['status'],
                         'pass')
        self.assertEqual(self._check(result, 'duplicate_reservation')['status'],
                         'pass')
        # assert_valid does not raise on pass/warning
        self.Engine.assert_valid(pr, checkpoint='pr')

    def test_duplicate_reservations_fail(self):
        pr = self._pr()
        for _i in range(2):
            self.Reservation.create({
                'model_name': pr._name, 'res_id': pr.id,
                'amount': pr.amount_total, 'state': 'cleared',
                'kind': 'provisional'})
        result = self.Engine.validate(pr, checkpoint='pr')
        self.assertEqual(self._check(result, 'duplicate_reservation')['status'],
                         'fail')
        self.assertIn('BVE-DUPLICATE_RESERVATION', result['reason_codes'])

    def test_odoo_budget_location_and_availability_tolerance(self):
        self._odoo_budget(planned=-100000.0)
        pr = self._pr(amount=50000.0)
        self._clear(pr)
        result = self.Engine.validate(pr, checkpoint='pr')
        self.assertEqual(self._check(result, 'odoo_budget_line')['status'],
                         'pass')
        avail = self._check(result, 'availability')
        self.assertEqual(avail['status'], 'pass')
        self.assertIn('planned 100000.00', avail['message'])

        # overshoot within the 10% tolerance → WARNING, not blocking
        pr2 = self._pr(amount=105000.0)
        self._clear(pr2)
        result2 = self.Engine.validate(pr2, checkpoint='pr')
        self.assertEqual(self._check(result2, 'availability')['status'],
                         'warning')
        self.Engine.assert_valid(pr2, checkpoint='pr')  # does not raise

        # tighten policy: 1% tolerance, severity Rebudget → BLOCKS
        self.env.ref('beast_proc_budget.policy_availability').write(
            {'tolerance_pct': 1.0, 'severity': 'rebudget'})
        result3 = self.Engine.validate(pr2, checkpoint='pr')
        self.assertEqual(self._check(result3, 'availability')['status'],
                         'rebudget')
        self.assertEqual(result3['status'], 'rebudget')
        with self.assertRaises(BeastProcError) as cm:
            self.Engine.assert_valid(pr2, checkpoint='pr')
        self.assertIn('REBUDGET', str(cm.exception))

    def test_period_check_flags_out_of_window_need_date(self):
        self._odoo_budget()
        version = self.env['beast.budget.version'].create({
            'code': 'BVE-FY', 'name': 'BVE FY',
            'fiscal_year': str(self.today.year)})
        version.action_activate()
        pr = self._pr()
        pr.write({'need_date': self.today + timedelta(days=800)})
        self._clear(pr)
        result = self.Engine.validate(pr, checkpoint='pr')
        # the need date's fiscal year disagrees with the active version
        period = self._check(result, 'period_fiscal')
        self.assertEqual(period['status'], 'warning')
        self.assertIn('FY', period['message'])
        # and no Odoo budget line covers that date
        located = self._check(result, 'odoo_budget_line')
        self.assertNotEqual(located['status'], 'pass')

    def test_capex_opex_classification(self):
        if not self.asset_acc:
            self.skipTest('no asset account in the chart')
        pr = self._pr(gl=self.expense_acc, extra_line={
            'name': 'BVE capex line', 'quantity': 1.0,
            'uom_id': self.env.ref('uom.product_uom_unit').id,
            'price_estimate': 1000.0,
            'gl_account_id': self.asset_acc.id,
            'analytic_account_ids_level_1': self.aa.id,
        })
        self._clear(pr)
        result = self.Engine.validate(pr, checkpoint='pr')
        capex = self._check(result, 'capex_opex')
        self.assertEqual(capex['status'], 'info')   # mixed → policy severity
        self.assertIn('Mixed CAPEX', capex['message'])
        self.assertTrue(result['context']['capex'])
        self.assertTrue(result['context']['opex'])

    def test_reservation_lifecycle_adjust_commit_release(self):
        pr = self._pr(amount=50000.0)
        reservation = self._clear(pr)
        # adjust after award (re-sized + audited)
        self.Engine.adjust_after_award(pr, 42000.0)
        self.assertEqual(reservation.amount, 42000.0)
        audit = self.env['beast.audit.event'].search([
            ('model_name', '=', pr._name), ('res_id', '=', pr.id),
            ('action_code', '=', 'BUD-ADJUST')])
        self.assertTrue(audit)
        # commit on PO confirmation
        self.Engine.commit_for_po(pr)
        self.assertEqual(reservation.state, 'consumed')
        # release on cancellation/closure
        self.Engine.release_for(pr, reason='test cancel')
        self.assertEqual(reservation.state, 'released')

    def test_same_engine_reused_at_award_and_po_checkpoints(self):
        pr = self._pr()
        self._clear(pr)
        for checkpoint in ('award', 'po'):
            result = self.Engine.assert_valid(pr, checkpoint=checkpoint)
            self.assertEqual(result['checkpoint'], checkpoint)
            self.assertNotIn(result['status'], ('fail', 'rebudget'))
        # and the blocking behavior is identical once the reservation dies
        self.Engine.release_for(pr)
        for checkpoint in ('award', 'po'):
            with self.assertRaises(BeastProcError):
                self.Engine.assert_valid(pr, checkpoint=checkpoint)


@tagged('post_install', '-at_install', 'beast_proc')
class TestBudgetLineAutoGeneration(TransactionCase):
    """Find-or-create budget lines from clearance coordinates: amounts pull
    from the Odoo budget via the budgetary position (never the reservation),
    versions/lines materialize with audited provenance."""

    def setUp(self):
        super().setUp()
        env = self.env
        self.Line = env['beast.budget.line']
        self.today = fields.Date.context_today(env['res.users'].browse(env.uid))
        self.aa1 = env['account.analytic.account'].create(
            {'name': 'AUTO BU', 'code': 'AUTO-BU'})
        # a DEDICATED GL (never a pre-existing account) so find-or-create has no
        # matching budget line to collide with — GL is the primary budget key,
        # so the test GL must be unique to assert the CREATE path deterministically.
        self.gl = env['account.account'].create({
            'code': 'AUTOGL01', 'name': 'AUTO Expense GL',
            'user_type_id': env.ref('account.data_account_type_expenses').id,
            'company_id': env.company.id})
        self.position = env['account.budget.post'].create({
            'name': 'AUTO Opex Position',
            'account_ids': [(6, 0, self.gl.ids)],
        })
        self.odoo_budget = env['crossovered.budget'].create({
            'name': 'AUTO FY Budget',
            'date_from': self.today.replace(month=1, day=1),
            'date_to': self.today.replace(month=12, day=31),
            'crossovered_budget_line': [(0, 0, {
                'analytic_account_id': self.aa1.id,
                'general_budget_id': self.position.id,
                'date_from': self.today.replace(month=1, day=1),
                'date_to': self.today.replace(month=12, day=31),
                'planned_amount': -120000.0,
            })],
        })
        self.odoo_budget.action_budget_confirm()
        # §2.1: the ACTIVE version is EXPLICIT fixture state — clearance
        # never creates or activates one (its auto-create was removed)
        self.fixture_version = env['beast.budget.version'].create({
            'code': 'AUTOV-FIX', 'fiscal_year': str(self.today.year)})
        self.fixture_version.action_activate()

    def test_version_defaults(self):
        version = self.env['beast.budget.version'].create({})
        self.assertEqual(version.code, 'FY%s' % self.today.year)
        self.assertIn(str(self.today.year), version.name)
        self.assertEqual(version.fiscal_year, str(self.today.year))

    def test_materializes_line_from_odoo_budget_via_position(self):
        line, how, notes = self.Line.find_or_create_for(
            gl_account=self.gl, aa1=self.aa1, period_date=self.today)
        self.assertEqual(how, 'created')
        self.assertEqual(line.amount, 120000.0)          # from the Odoo budget
        self.assertIn('AUTO Opex Position', line.name)   # named from position
        self.assertIn('AUTO-BU', line.name)
        self.assertIn('FY%s' % self.today.year, line.name)
        self.assertEqual(line.analytic_account_ids_level_1, self.aa1)
        self.assertEqual(line.gl_account_id, self.gl)
        self.assertTrue(line.version_id.state == 'active')
        audit = self.env['beast.audit.event'].search([
            ('model_name', '=', 'beast.budget.line'),
            ('res_id', '=', line.id),
            ('action_code', '=', 'BUD-LINE-AUTOCREATE')])
        self.assertTrue(audit)
        self.assertIn('AUTO FY Budget', audit.reason)
        # second call MATCHES — no duplicate line
        line2, how2, _n = self.Line.find_or_create_for(
            gl_account=self.gl, aa1=self.aa1, period_date=self.today)
        self.assertEqual(line2, line)
        self.assertEqual(how2, 'matched')

    def test_clearance_never_mutates_versions(self):
        """§2.1 (corrective handoff): opening/using clearance must not
        create a version, activate a draft, or supersede anything —
        those are separate governed actions. Without an active version
        the materializer BLOCKS pointing at ZBUD01."""
        Version = self.env['beast.budget.version']
        fy = str(self.today.year)
        actives = Version.search([
            ('company_id', '=', self.env.company.id),
            ('state', '=', 'active')])
        actives.write({'state': 'closed'})   # test-local retirement
        draft = Version.create({'code': 'AUTOV-DRAFT', 'fiscal_year': fy})
        before = Version.search_count([])
        with self.assertRaises(BeastProcError) as cm, \
                self.env.cr.savepoint():
            self.Line.find_or_create_for(
                gl_account=self.gl, aa1=self.aa1, period_date=self.today)
        self.assertEqual(cm.exception.beast_code, 'BUD-001')
        self.assertIn('never creates or activates', str(cm.exception))
        # NOTHING moved: the draft stays draft, no version appeared
        self.assertEqual(draft.state, 'draft')
        self.assertEqual(Version.search_count([]), before)
        self.assertFalse(Version.search([
            ('company_id', '=', self.env.company.id),
            ('state', '=', 'active')]))

    def test_explicit_fpa_amount_when_no_odoo_budget(self):
        other_aa = self.env['account.analytic.account'].create(
            {'name': 'AUTO Other', 'code': 'AUTO-OTH'})
        line, how, notes = self.Line.find_or_create_for(
            aa1=other_aa, period_date=self.today, planned_amount=77000.0)
        self.assertEqual(how, 'created')
        self.assertEqual(line.amount, 77000.0)

    def test_no_amount_source_blocks(self):
        orphan_aa = self.env['account.analytic.account'].create(
            {'name': 'AUTO Orphan', 'code': 'AUTO-ORPH'})
        with self.assertRaises(BeastProcError) as cm:
            self.Line.find_or_create_for(aa1=orphan_aa,
                                         period_date=self.today)
        self.assertIn('never define its own budget', str(cm.exception))

    def test_wizard_internal_mode_end_to_end(self):
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_budget.mode', 'internal')
        pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate', 'org_unit_ref': 'AUTO-BU-REF',
            'line_ids': [(0, 0, {
                'name': 'auto line', 'quantity': 1.0,
                'uom_id': self.env.ref('uom.product_uom_unit').id,
                'price_estimate': 30000.0,
                'gl_account_id': self.gl.id,
                'analytic_account_ids_level_1': self.aa1.id,
            })],
        })
        # FP&A materializes the line's budget line first (rule 5: a
        # line-carrying record clears PER LINE; the wizard's single-
        # coordinate find-or-create serves line-less records only)
        budget_line, how, _notes = self.Line.find_or_create_for(
            gl_account=self.gl, aa1=self.aa1, period_date=self.today,
            version=self.fixture_version)
        self.assertEqual(how, 'created')
        self.assertEqual(budget_line.amount, 120000.0)
        wizard = self.env['beast.budget.clear.wizard'].with_context(
            active_model=pr._name, active_id=pr.id).create({
                'model_name': pr._name, 'res_id': pr.id,
                'amount': pr.amount_total,
                'gl_account_id': self.gl.id,
                'analytic_account_ids_level_1': self.aa1.id,
                'period_date': self.today,
            })
        # §2.1 version-first: the wizard DEFAULTED the applicable active
        # version and shows it
        self.assertEqual(wizard.budget_version_id, self.fixture_version)
        # §2.2: the workspace carries one actionable row per line
        self.assertEqual(len(wizard.line_row_ids), 1)
        row = wizard.line_row_ids
        self.assertEqual(row.gl_account_id, self.gl)
        self.assertEqual(row.gl_source, 'explicit')
        self.assertEqual(row.budget_line_id, budget_line)
        self.assertEqual(row.state, 'ready')
        wizard.action_clear()
        reservation = self.env['beast.budget.reservation'].search([
            ('model_name', '=', pr._name), ('res_id', '=', pr.id)])
        self.assertEqual(reservation.state, 'cleared')
        self.assertEqual(reservation.kind, 'official')
        self.assertEqual(reservation.budget_line_id, budget_line)
        self.assertEqual(reservation.budget_line_id.amount, 120000.0)
        # wizard defaults pre-fill the amount from the source record, but
        # NEVER a header GL from its lines (corrective handoff §1.3 — the
        # first line's GL stamping a heterogeneous request was the
        # PR/26/00291 failure; lines resolve their own effective GL)
        defaults = self.env['beast.budget.clear.wizard'].with_context(
            active_model=pr._name, active_id=pr.id).default_get(
            ['model_name', 'res_id', 'amount', 'gl_account_id',
             'analytic_account_ids_level_1'])
        self.assertFalse(defaults.get('gl_account_id'))
        self.assertEqual(defaults.get('amount'), 30000.0)


@tagged('post_install', '-at_install', 'beast_proc')
class TestExternalEvidenceFlow(TransactionCase):
    """Evidence mandate: external clearances demand an evidence document and
    a configurable approver's decision before the reservation clears."""

    def setUp(self):
        super().setUp()
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_budget.mode', 'external')
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_budget.external_evidence_required', 'True')
        self.pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate', 'org_unit_ref': 'EVD-BU',
            'line_ids': [(0, 0, {
                'name': 'evidence line', 'quantity': 1.0,
                'uom_id': self.env.ref('uom.product_uom_unit').id,
                'price_estimate': 10000.0})],
        })
        self.approver = self.env['res.users'].create({
            'name': 'EVD Approver', 'login': 'beast_evd_approver',
            'email': 'beast_evd_approver@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id,
                self.env.ref('beast_proc_core.group_role_budget_approver').id])]})
        self.outsider = self.env['res.users'].create({
            'name': 'EVD Outsider', 'login': 'beast_evd_outsider',
            'email': 'beast_evd_outsider@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id])]})

    def _evidence(self):
        import base64
        return self.env['ir.attachment'].create({
            'name': 'evidence.pdf',
            'datas': base64.b64encode(b'external budget evidence').decode(),
        }).id

    def test_evidence_mandatory(self):
        with self.assertRaises(BeastProcError) as cm:
            self.env['beast.budget.reservation'].clear_for(
                self.pr, 10000.0, external_reference='EVD-1',
                attestation='attested')
        self.assertIn('MANDATORY', str(cm.exception))

    def test_pending_until_configured_approver_approves(self):
        reservation = self.env['beast.budget.reservation'].clear_for(
            self.pr, 10000.0, external_reference='EVD-2',
            attestation='attested',
            evidence_attachment_id=self._evidence())
        self.assertEqual(reservation.state, 'draft')  # NOT cleared yet
        confirmation = reservation.external_confirmation_ids
        self.assertEqual(confirmation.state, 'pending')
        # the gate does not accept a draft reservation
        result = self.env['beast.budget.validation'].validate(
            self.pr, checkpoint='pr')
        self.assertEqual(result['status'], 'fail')
        # an outsider cannot decide
        with self.assertRaises(BeastProcError):
            confirmation.with_user(self.outsider).action_approve()
        # the configured approver clears it
        confirmation.with_user(self.approver).action_approve()
        self.assertEqual(confirmation.state, 'approved')
        self.assertEqual(reservation.state, 'cleared')
        self.assertEqual(reservation.cleared_by_id, self.approver)

    def test_rejection_voids_the_reservation(self):
        reservation = self.env['beast.budget.reservation'].clear_for(
            self.pr, 10000.0, external_reference='EVD-3',
            attestation='attested',
            evidence_attachment_id=self._evidence())
        confirmation = reservation.external_confirmation_ids
        confirmation.with_user(self.approver).action_reject()
        self.assertEqual(confirmation.state, 'rejected')
        self.assertEqual(reservation.state, 'released')

    def test_mandate_off_keeps_direct_clearance(self):
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_budget.external_evidence_required', 'False')
        reservation = self.env['beast.budget.reservation'].clear_for(
            self.pr, 10000.0, external_reference='EVD-4',
            attestation='attested')
        self.assertEqual(reservation.state, 'cleared')
        self.assertEqual(reservation.external_confirmation_ids.state,
                         'approved')
