# -*- coding: utf-8 -*-
"""Flow 9.1 acceptance tests: context XOR, blocking submit validations with
the right error codes, submission snapshot freeze, post-submit immutability,
dimension defaults."""
import base64
import json
from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestPrSubmission(TransactionCase):

    def setUp(self):
        super().setUp()
        self.laptop = self.env.ref('beast_proc_catalogue.catalogue_item_sample_laptop')
        self.cleaning = self.env.ref('beast_proc_catalogue.catalogue_item_sample_cleaning')
        self.generator = self.env.ref('beast_proc_catalogue.catalogue_item_sample_generator')
        self.dim1 = self.env.ref('beast_proc_mof.fd_dimension_1')
        self.today = fields.Date.context_today(self.env['beast.proc.request'])
        # GL-first dimension fixture: a GL that ACTIVATES dimensions 1-3
        # (dynamic AAG) via GL Account Defaults. Dimensions derive only from
        # the GL now, so every PR line carries this GL.
        self.company = self.env.company
        self.exp_type = self.env.ref('account.data_account_type_expenses')
        self.gl = self.env['account.account'].create({
            'code': 'PRTGL01', 'name': 'PR Test GL',
            'user_type_id': self.exp_type.id, 'company_id': self.company.id})
        self.gtype = self.env['account.analytic.group.type'].create(
            {'name': 'PR Test Group Type'})
        self.agroup = self.env['account.analytic.group'].create(
            {'name': 'PR Test AGroup', 'analytical_group_type_id': self.gtype.id})
        # analytic values (in the group) for the three cost-string dimensions
        self.aa = {
            i: self.env['account.analytic.account'].create(
                {'name': 'PRT-%d00' % i, 'code': 'PRT%d00' % i,
                 'group_id': self.agroup.id})
            for i in (1, 2, 3)
        }
        # bind registry dims 1-3 to this group type (their AAG / value domain)
        for i in (1, 2, 3):
            self.env.ref('beast_proc_mof.fd_dimension_%d' % i).write(
                {'group_type_id': self.gtype.id})
        # GL rule: this GL activates dims 1-3 dynamically (any value of the AAG)
        self.env['account.analytic.default'].create({
            'account_id': self.gl.id,
            'analytic_group_type_id_1': self.gtype.id,
            'analytic_group_type_id_2': self.gtype.id,
            'analytic_group_type_id_3': self.gtype.id})
        # P0.2 (rule 2): every line classifies against a financially
        # READY domain (default GL + fallback product)
        self.pool_product = self.env['product.product'].create(
            {'name': 'PRT Fallback Service', 'type': 'service'})
        self.pool_domain = self.env['beast.spend.pool'].create({
            'code': 'PRT-DOM', 'name': 'PRT Domain', 'level': 'domain',
            'fallback_product_id': self.pool_product.id,
            'default_gl_account_id': self.gl.id})
        self.pool = self.env['beast.spend.pool'].create({
            'code': 'PRT-CAT', 'name': 'PRT Category',
            'level': 'category', 'parent_id': self.pool_domain.id})

    def _line_vals(self, item=None, **kw):
        vals = {
            'catalogue_item_id': (item or self.laptop).id,
            'spend_pool_id': self.pool.id,
            'name': (item or self.laptop).name,
            'quantity': 2.0,
            'uom_id': (item or self.laptop).uom_id.id,
            'price_estimate': 4500.0,
            'gl_account_id': self.gl.id,
            'analytic_account_ids_level_1': self.aa[1].id,
            'analytic_account_ids_level_2': self.aa[2].id,
            'analytic_account_ids_level_3': self.aa[3].id,
        }
        vals.update(kw)
        return vals

    def _pr(self, lines=None, **kw):
        vals = {
            'context_type': 'corporate',
            'org_unit_ref': 'BU-TECH',
            'need_date': self.today + timedelta(days=10),
            'line_ids': [(0, 0, v) for v in (lines or [self._line_vals()])],
        }
        vals.update(kw)
        return self.env['beast.proc.request'].create(vals)

    def _assert_blocks(self, pr, code):
        with self.assertRaises(BeastProcError) as cm:
            pr.action_submit()
        self.assertEqual(cm.exception.beast_code, code)
        return cm.exception

    DOC_B64 = base64.b64encode(b'demo document content').decode()

    def _doc_vals(self):
        """The four sourcing-pack slots (mandatory for Event requests)."""
        return {
            'scope_of_work_file': self.DOC_B64,
            'scope_of_work_filename': 'sow.pdf',
            'specification_file': self.DOC_B64,
            'specification_filename': 'spec.pdf',
            'schedule_file': self.DOC_B64,
            'schedule_filename': 'schedule.pdf',
            'cost_estimate_file': self.DOC_B64,
            'cost_estimate_filename': 'cost.pdf',
        }

    def _enable_event_dimension(self):
        """Level 9 becomes THE event dimension (registry-scoped to the
        Event context)."""
        dim = self.env.ref('beast_proc_mof.fd_dimension_9')
        dim.write({'enabled': True, 'name': 'Event',
                   'context_applicability': 'event'})
        account = self.env['account.analytic.account'].create(
            {'name': 'Soundstorm 2027', 'code': 'SS27'})
        return dim, account

    # ------------------------------------------------------------------
    # Context switch (acceptance: Corporate/Event changes the mandate)
    # ------------------------------------------------------------------
    def test_event_context_requires_event_dimension(self):
        line = self._line_vals(item=self.generator)
        pr = self._pr(lines=[line], context_type='event', event_ref=False,
                      org_unit_ref=False, **self._doc_vals())
        self._assert_blocks(pr, 'DEPT-001')
        # the event IS a dimension value — filling it satisfies DEPT-001 and
        # auto-fills the technical refs at submission
        dim, account = self._enable_event_dimension()
        pr.write({dim.field_name: account.id})
        pr.action_submit()
        self.assertEqual(pr.state, 'submitted')
        self.assertEqual(pr.event_ref, 'SS27')
        self.assertEqual(pr.org_unit_ref, 'SS27')

    def test_corporate_context_does_not_require_event_ref(self):
        pr = self._pr()  # corporate, no event_ref
        pr.action_submit()
        self.assertEqual(pr.state, 'submitted')

    def test_missing_context_blocks(self):
        pr = self._pr(context_type=False)
        self._assert_blocks(pr, 'DEPT-001')

    # ------------------------------------------------------------------
    # Blocking validations, each with its error code
    # ------------------------------------------------------------------
    def test_missing_org_unit_blocks_dept_001(self):
        pr = self._pr(org_unit_ref=False)
        self._assert_blocks(pr, 'DEPT-001')

    def test_zero_quantity_blocks_thr_001(self):
        pr = self._pr(lines=[self._line_vals(quantity=0.0)])
        self._assert_blocks(pr, 'THR-001')

    def test_past_need_date_blocks_thr_001(self):
        pr = self._pr(need_date=self.today - timedelta(days=1))
        self._assert_blocks(pr, 'THR-001')

    def test_no_lines_blocks_att_001(self):
        pr = self._pr(lines=[])
        # empty o2m → no line was created
        pr.line_ids.unlink()
        self._assert_blocks(pr, 'ATT-001')

    def test_unpublished_item_blocks_aa_001(self):
        draft_item = self.env['beast.catalogue.item'].create(
            {'name': 'Unpublished Test Item', 'uom_id': self.laptop.uom_id.id})
        pr = self._pr(lines=[self._line_vals(item=draft_item)])
        self._assert_blocks(pr, 'AA-001')

    def test_context_unavailable_item_blocks_aa_001(self):
        """Generator Rental is event-only — a corporate PR cannot use it."""
        pr = self._pr(lines=[self._line_vals(item=self.generator)])
        self._assert_blocks(pr, 'AA-001')

    def test_unresolved_catalogue_request_blocks_att_001(self):
        """§4.6 rewrite (2026-07-26): the pending-cycle block is part of
        the OPT-IN catalogue-only policy — by default the PR submits
        while the request runs its governance in parallel."""
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_pr.allow_free_lines', 'False')
        try:
            request = self.env['beast.catalogue.request'].create({
                'name': 'Missing Item',
                'justification': 'Not in catalogue yet.'})
            line = self._line_vals()
            line.update(catalogue_item_id=False,
                        pending_catalogue_request_id=request.id)
            pr = self._pr(lines=[line])
            exc = self._assert_blocks(pr, 'ATT-001')
            self.assertIn('still in the cataloguing cycle', exc.args[0])
        finally:
            self.env['ir.config_parameter'].sudo().set_param(
                'beast_pr.allow_free_lines', 'True')

    def test_unanswered_smart_questions_block_att_001(self):
        survey = self.env['survey.survey'].create({'title': 'Laptop Smart Questions'})
        self.laptop.smart_question_survey_id = survey
        pr = self._pr(lines=[self._line_vals(smart_questions_done=False)])
        self._assert_blocks(pr, 'ATT-001')
        pr.line_ids.smart_questions_done = True
        pr.action_submit()
        self.assertEqual(pr.state, 'submitted')

    def test_requester_least_privilege_scopes_pr_visibility(self):
        """Batch B1: a requester sees and edits only their OWN PRs; a second
        requester cannot see them; a staff role (buyer) still sees all. Before
        B1 every BEAST user had full CRUD on every PR."""
        from odoo.exceptions import AccessError
        Users = self.env['res.users']
        base_user = self.env.ref('base.group_user').id
        req_group = self.env.ref('beast_proc_core.group_role_requester').id
        r1 = Users.create({'name': 'B1 R1', 'login': 'b1_r1',
                           'email': 'b1_r1@beast.test',
                           'groups_id': [(6, 0, [base_user, req_group])]})
        r2 = Users.create({'name': 'B1 R2', 'login': 'b1_r2',
                           'email': 'b1_r2@beast.test',
                           'groups_id': [(6, 0, [base_user, req_group])]})
        buyer = Users.create({'name': 'B1 Buyer', 'login': 'b1_buyer',
                              'email': 'b1_buyer@beast.test',
                              'groups_id': [(6, 0, [base_user, self.env.ref(
                                  'beast_proc_core.group_role_buyer').id])]})
        vals = {'context_type': 'corporate', 'org_unit_ref': 'BU-TECH',
                'need_date': self.today + timedelta(days=10),
                'line_ids': [(0, 0, self._line_vals())]}
        pr = self.env['beast.proc.request'].with_user(r1).create(vals)
        self.assertEqual(pr.requester_id, r1)
        # owner reads own
        self.assertEqual(pr.with_user(r1).org_unit_ref, 'BU-TECH')
        # a different requester cannot see it — scoped away and read blocked
        self.assertFalse(self.env['beast.proc.request'].with_user(r2).search(
            [('id', '=', pr.id)]))
        with self.assertRaises(AccessError):
            pr.with_user(r2).read(['org_unit_ref'])
        # a staff role keeps full visibility (unchanged from before B1)
        self.assertTrue(self.env['beast.proc.request'].with_user(buyer).search(
            [('id', '=', pr.id)]))

    def test_browse_catalogue_adds_lines_from_pr(self):
        """Batch D1: the prominent PR-level 'Browse Catalogue' entry point is a
        searchable catalogue list from which ONE OR MORE items are added — each
        becomes its own line, with no pre-existing line required."""
        pr = self._pr()
        n0 = len(pr.line_ids)
        action = pr.action_browse_catalogue()
        self.assertEqual(action['res_model'], 'beast.catalogue.search.wizard')
        self.assertEqual(action['context']['default_request_id'], pr.id)
        wiz = self.env['beast.catalogue.search.wizard'].with_context(
            default_request_id=pr.id).create(
            {'request_id': pr.id,
             'item_ids': [(6, 0, [self.laptop.id, self.cleaning.id])]})
        wiz.action_add_items()
        # both picked items become lines
        self.assertEqual(len(pr.line_ids), n0 + 2)
        added = pr.line_ids.mapped('catalogue_item_id')
        self.assertIn(self.laptop, added)
        self.assertIn(self.cleaning, added)

    def test_missing_mandatory_dimension_blocks_fd_001(self):
        # GL-first: dim1 is applicable (GL activates it) + registry-mandatory,
        # and the line leaves it empty → FD-001.
        self.dim1.write({'mandatory_default': True})
        pr = self._pr(lines=[self._line_vals(analytic_account_ids_level_1=False)])
        self._assert_blocks(pr, 'FD-001')
        self.dim1.write({'mandatory_default': False})

    def test_incomplete_cost_string_blocks_cost_001(self):
        # level 3 is enabled + cost_string_include but not mandatory → the FD
        # gate passes and the cost-string completeness gate must catch it
        pr = self._pr(lines=[self._line_vals(analytic_account_ids_level_3=False)])
        self._assert_blocks(pr, 'COST-001')

    # ------------------------------------------------------------------
    # Successful submission: snapshot freeze + engine hand-off
    # ------------------------------------------------------------------
    def _publish_config_version(self):
        maker = self.env['res.users'].create({
            'name': 'PR Maker', 'login': 'beast_pr_maker', 'email': 'beast_pr_maker@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref('base.group_system').id,
                                  self.env.ref('beast_proc_core.group_beast_admin').id])]})
        checker = self.env['res.users'].create({
            'name': 'PR Checker', 'login': 'beast_pr_checker', 'email': 'beast_pr_checker@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref('base.group_system').id,
                                  self.env.ref('beast_proc_core.group_beast_admin').id])]})
        version = self.env['beast.config.version'].with_user(maker).create({
            'code': 'PR.TEST.POLICY', 'name': 'PR Test Policy', 'domain': 'policy'})
        version.with_user(maker).action_validate()
        version.with_user(maker).action_simulate()
        version.with_user(maker).action_submit_review()
        version.with_user(checker).action_approve()
        version.with_user(checker).action_publish()
        return version

    def test_successful_submit_freezes_snapshots(self):
        self._publish_config_version()
        pr = self._pr()
        self.assertTrue(pr.reference.startswith('PR/'))
        pr.action_submit()
        # state moved by the ENGINE, not by the model
        self.assertEqual(pr.state, 'submitted')
        self.assertTrue(pr.beast_instance_id)
        self.assertEqual(pr.beast_instance_id.current_stage_id.code, 'submitted')
        # config snapshot frozen and non-empty
        self.assertTrue(pr.config_snapshot)
        self.assertIn('PR.TEST.POLICY v1', pr.config_snapshot)
        # catalogue snapshot: item code + version
        self.assertIn('%s v%s' % (self.laptop.code, self.laptop.version),
                      pr.catalogue_snapshot)
        self.assertTrue(pr.submitted_at)
        # dimension rule set frozen per line as JSON
        snapshot = json.loads(pr.line_ids.dimension_rules_snapshot)
        self.assertIn('1', snapshot)
        self.assertIn('label', snapshot['1'])
        # cost string composed on line + header roll-up
        self.assertEqual(pr.line_ids.cost_string, 'PRT100-PRT200-PRT300')
        self.assertEqual(pr.cost_string, pr.line_ids.cost_string)
        # timeline: first stage current (YOU ARE HERE NOW)
        timeline = json.loads(pr.beast_timeline_json)
        self.assertEqual(timeline[0]['code'], 'submitted')
        self.assertEqual(timeline[0]['status'], 'current')
        self.assertTrue(timeline[0]['is_here'])
        # audit: PR-SUBMIT logged with the config reference; chain verifies
        Audit = self.env['beast.audit.event']
        submit_events = Audit.search([
            ('model_name', '=', 'beast.proc.request'), ('res_id', '=', pr.id),
            ('action_code', '=', 'PR-SUBMIT')])
        self.assertEqual(len(submit_events), 1)
        self.assertIn('PR.TEST.POLICY v1', submit_events.config_version_ref)
        self.assertTrue(Audit.verify_chain('beast.proc.request', pr.id))

    # ------------------------------------------------------------------
    # Version preservation: frozen after submit, reopened by return
    # ------------------------------------------------------------------
    def test_frozen_after_submit_reopened_on_return(self):
        pr = self._pr()
        pr.action_submit()
        with self.assertRaises(BeastProcError):
            pr.line_ids[0].write({'quantity': 99})
        with self.assertRaises(BeastProcError):
            pr.write({'org_unit_ref': 'BU-OTHER'})
        with self.assertRaises(BeastProcError):
            pr.line_ids[0].unlink()
        with self.assertRaises(BeastProcError):
            pr.unlink()  # only draft PRs can be deleted
        # direct state writes are refused — the engine is the sole mutator
        with self.assertRaises(BeastProcError):
            pr.write({'state': 'approved'})
        # a targeted return (engine-driven) reopens the content
        pr.with_context(beast_workflow_engine=True).write({'state': 'returned'})
        pr.line_ids[0].write({'quantity': 3})
        self.assertEqual(pr.line_ids[0].quantity, 3)

    def test_targeted_return_v2_flags_scope_and_resume(self):
        """Merge plan batch 2.4: the refusal flags specific LINES — only
        they reopen; the header and unrelated lines stay frozen; the
        resubmission resumes the SAME workflow instance and clears the
        scope."""
        approver = self.env['res.users'].create({
            'name': 'Return Approver', 'login': 'beast_return_appr',
            'email': 'beast_return_appr@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('approvals.group_approval_user').id,
                self.env.ref('purchase.group_purchase_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id])],
        })
        self.env['beast.approval.matrix'].create({
            'stage_code': 'business_review',
            'value_from': 0, 'value_to': 0,
            'approver_user_id': approver.id,
        })
        pr = self._pr(lines=[
            self._line_vals(),
            self._line_vals(item=self.cleaning, price_estimate=100.0)])
        pr.action_submit()
        instance = pr.beast_instance_id
        instance.advance(reason='to review')
        self.assertEqual(pr.state, 'business_review')
        request = instance.sudo().approval_request_ids
        flagged, frozen = pr.line_ids[0], pr.line_ids[1]
        submitted = instance.workflow_id.get_stage('submitted')
        wizard = self.env['beast.approval.refuse.wizard'].with_user(
            approver).create({
                'request_id': request.id,
                'return_stage_id': submitted.id,
                'instruction': 'Fix the laptop quantity',
                'flagged_line_ids': [(6, 0, flagged.ids)]})
        self.assertIn(flagged, wizard.allowed_line_ids)
        wizard.action_refuse()
        # the record lands in the EDITABLE 'returned' state, scope stamped
        self.assertEqual(pr.state, 'returned')
        self.assertEqual(pr.return_flagged_line_ids, flagged)
        self.assertIn('Fix the laptop quantity', pr.return_instruction)
        self.assertIn('RETURNED', pr.next_action_hint)
        # only the flagged line reopens
        flagged.write({'quantity': 5})
        with self.assertRaises(BeastProcError):
            frozen.write({'quantity': 9})
        with self.assertRaises(BeastProcError):
            pr.write({'org_unit_ref': 'BU-OTHER'})
        # resubmission RESUMES the same instance and clears the scope
        pr.action_submit()
        self.assertEqual(pr.beast_instance_id, instance)
        self.assertEqual(pr.state, 'submitted')
        self.assertFalse(pr.return_flagged_line_ids)
        self.assertFalse(pr.return_instruction)

    def test_plain_return_reopens_whole_record(self):
        """A return WITHOUT flagged lines keeps the historical semantics:
        the whole record (header + every line) reopens."""
        pr = self._pr(lines=[self._line_vals(),
                             self._line_vals(item=self.cleaning)])
        pr.action_submit()
        pr.beast_return_to('submitted', 'rework everything')
        self.assertEqual(pr.state, 'returned')
        pr.write({'org_unit_ref': 'BU-OTHER'})
        pr.line_ids[1].write({'quantity': 4})
        pr.action_submit()
        self.assertEqual(pr.state, 'submitted')

    # ------------------------------------------------------------------
    # Merge plan 2.4: context flip hygiene + apply-common-details wizard
    # ------------------------------------------------------------------
    def test_context_flip_clears_incompatible_keys(self):
        dim, account = self._enable_event_dimension()
        dept = self.env['hr.department'].create({'name': 'Flip Dept'})
        pr = self._pr(org_unit_ref=False, department_id=dept.id)
        # corporate → event: business-org keys drop
        pr.context_type = 'event'
        pr._onchange_context_type()
        self.assertFalse(pr.department_id)
        self.assertFalse(pr.org_unit_ref)
        # event (with identity set) → corporate: event keys drop
        pr.write({dim.field_name: account.id, 'event_ref': 'SS27'})
        pr.context_type = 'corporate'
        pr._onchange_context_type()
        self.assertFalse(pr.event_ref)
        self.assertFalse(pr[dim.field_name])

    def test_apply_common_details_wizard(self):
        common = self.env['account.analytic.account'].create(
            {'name': 'PRT-COMMON', 'code': 'PRTCMN'})
        pr = self._pr(lines=[
            self._line_vals(),
            self._line_vals(item=self.cleaning,
                            analytic_account_ids_level_1=False)])
        wizard = self.env['beast.pr.apply.common.wizard'].create({
            'request_id': pr.id,
            'analytic_account_ids_level_1': common.id})
        wizard.action_apply()   # fill-gaps mode (default)
        self.assertEqual(pr.line_ids[0].analytic_account_ids_level_1,
                         self.aa[1])   # existing value kept
        self.assertEqual(pr.line_ids[1].analytic_account_ids_level_1,
                         common)       # gap filled
        # overwrite mode, scoped to line 1 only
        wizard2 = self.env['beast.pr.apply.common.wizard'].create({
            'request_id': pr.id,
            'line_ids': [(6, 0, pr.line_ids[0].ids)],
            'analytic_account_ids_level_1': common.id,
            'only_empty': False})
        wizard2.action_apply()
        self.assertEqual(pr.line_ids[0].analytic_account_ids_level_1, common)
        # governance intact: frozen lines refuse the stamp like any edit
        pr.action_submit()
        wizard3 = self.env['beast.pr.apply.common.wizard'].create({
            'request_id': pr.id,
            'analytic_account_ids_level_1': self.aa[2].id,
            'only_empty': False})
        with self.assertRaises(BeastProcError):
            wizard3.action_apply()

    def test_governed_split_moves_lines_to_new_pr(self):
        pr = self._pr(lines=[
            self._line_vals(),
            self._line_vals(item=self.cleaning),
            self._line_vals(item=self.generator)])
        carve = pr.line_ids[2]
        wizard = self.env['beast.pr.split.wizard'].create({
            'request_id': pr.id,
            'line_ids': [(6, 0, carve.ids)],
            'reason': 'Budget covers only the first two lines.'})
        action = wizard.action_split()
        new_pr = self.env['beast.proc.request'].browse(action['res_id'])
        self.assertEqual(new_pr.state, 'draft')
        self.assertEqual(new_pr.split_origin_id, pr)
        self.assertEqual(new_pr.line_ids, carve)
        self.assertEqual(len(pr.line_ids), 2)
        self.assertIn(new_pr, pr.split_child_ids)
        Audit = self.env['beast.audit.event']
        for rec in (pr, new_pr):
            self.assertTrue(Audit.search([
                ('model_name', '=', rec._name), ('res_id', '=', rec.id),
                ('action_code', '=', 'PR-SPLIT')]))
        # both sides remain independently submittable
        pr.action_submit()
        self.assertEqual(pr.state, 'submitted')

    def test_split_blocked_when_frozen_scoped_or_total(self):
        pr = self._pr(lines=[self._line_vals(),
                             self._line_vals(item=self.cleaning)])
        Wizard = self.env['beast.pr.split.wizard']
        # frozen content: no split after submission
        pr.action_submit()
        wizard = Wizard.create({
            'request_id': pr.id,
            'line_ids': [(6, 0, pr.line_ids[0].ids)],
            'reason': 'x'})
        with self.assertRaises(BeastProcError):
            wizard.action_split()
        # scoped targeted return: only flagged lines reopened → no split
        pr.sudo().write({
            'return_flagged_line_ids': [(6, 0, pr.line_ids[0].ids)]})
        pr.with_context(beast_workflow_engine=True).write(
            {'state': 'returned'})
        with self.assertRaises(BeastProcError):
            wizard.action_split()
        # moving EVERY line is not a split
        pr2 = self._pr(lines=[self._line_vals()])
        wizard2 = Wizard.create({
            'request_id': pr2.id,
            'line_ids': [(6, 0, pr2.line_ids.ids)],
            'reason': 'x'})
        with self.assertRaises(BeastProcError):
            wizard2.action_split()

    def test_version_snapshots_and_controlled_amendment(self):
        approver = self.env['res.users'].create({
            'name': 'Amend Approver', 'login': 'beast_amend_appr',
            'email': 'beast_amend_appr@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('approvals.group_approval_user').id,
                self.env.ref('purchase.group_purchase_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id])],
        })
        self.env['beast.approval.matrix'].create({
            'stage_code': 'business_review',
            'value_from': 0, 'value_to': 0,
            'approver_user_id': approver.id,
        })
        pr = self._pr(lines=[self._line_vals(),
                             self._line_vals(item=self.cleaning)])
        pr.action_submit()
        # v1 recorded at first submission; no diff yet
        self.assertEqual(pr.version_count, 1)
        self.assertEqual(pr.version_ids.version_no, 1)
        self.assertFalse(pr.version_diff_html)
        # snapshots are append-only evidence
        with self.assertRaises(BeastProcError):
            pr.version_ids.write({'reason': 'tampered'})
        with self.assertRaises(BeastProcError):
            pr.version_ids.unlink()
        # amendment refuses pre-approval states
        wizard = self.env['beast.pr.amend.wizard'].create({
            'request_id': pr.id, 'reason': 'Need seven units, not two.'})
        with self.assertRaises(BeastProcError):
            wizard.action_amend()
        # approved content (engine-placed in sourcing) → amendment opens
        pr.with_context(beast_workflow_engine=True).write(
            {'state': 'sourcing'})
        wizard.action_amend()
        self.assertEqual(pr.state, 'returned')
        self.assertIn('seven units', pr.return_instruction)
        pr.line_ids[0].write({'quantity': 7})
        # resubmission: v2 recorded, chain re-runs from Business Review,
        # and the diff shows exactly what the re-approval decides on
        pr.action_submit()
        self.assertEqual(pr.state, 'business_review')
        self.assertEqual(pr.version_count, 2)
        self.assertIn('7', pr.version_diff_html)
        request = pr.beast_instance_id.sudo().approval_request_ids.filtered(
            lambda r: r.request_status in ('new', 'pending',
                                           'under_approval'))
        self.assertEqual(request.beast_stage_code, 'business_review')
        self.assertTrue(self.env['beast.audit.event'].search([
            ('model_name', '=', pr._name), ('res_id', '=', pr.id),
            ('action_code', '=', 'PR-AMEND')]))

    def test_capex_line_requires_asset_details(self):
        """Merge plan 2.5: a line booking to an asset GL account must carry
        the capex sub-form (class + useful life) before submission."""
        asset_gl = self.env['account.account'].create({
            'name': 'Fixed Assets — BEAST test', 'code': 'BEASTFA1',
            'user_type_id': self.env.ref(
                'account.data_account_type_fixed_assets').id})
        pr = self._pr(lines=[self._line_vals(gl_account_id=asset_gl.id)])
        self.assertTrue(pr.line_ids.is_capex)
        exc = self._assert_blocks(pr, 'ATT-001')
        self.assertIn('ASSET', exc.args[0])
        pr.line_ids.write({'asset_class': 'IT Equipment',
                           'asset_useful_life_months': 36,
                           'asset_location': 'HQ / Floor 2'})
        pr.action_submit()
        self.assertEqual(pr.state, 'submitted')
        # opex lines are untouched by the mandate
        pr2 = self._pr()
        self.assertFalse(pr2.line_ids.is_capex)
        pr2.action_submit()
        self.assertEqual(pr2.state, 'submitted')

    def test_access_controlled_bu_gates_submission(self):
        """Merge plan 3.2: a NON-EMPTY access list makes the BU controlled;
        a grant through beast.access.request opens it."""
        base = [self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id]
        stranger = self.env['res.users'].create({
            'name': 'ACC Stranger', 'login': 'beast_acc_stranger',
            'email': 'beast_acc_stranger@beast.test',
            'groups_id': [(6, 0, base)]})
        approver = self.env['res.users'].create({
            'name': 'ACC Approver', 'login': 'beast_acc_appr',
            'email': 'beast_acc_appr@beast.test',
            'groups_id': [(6, 0, base + [self.env.ref(
                'beast_proc_core.group_role_business_approver').id])]})
        member = self.env['res.users'].create({
            'name': 'ACC Member', 'login': 'beast_acc_member',
            'email': 'beast_acc_member@beast.test',
            'groups_id': [(6, 0, base)]})
        dept = self.env['hr.department'].create({'name': 'Controlled Dept'})
        dept.write({'beast_allowed_user_ids': [(4, stranger.id)]})
        pr = self._pr(org_unit_ref=False, department_id=dept.id,
                      requester_id=member.id)
        exc = self._assert_blocks(pr, 'DEPT-001')
        self.assertIn('ACCESS-CONTROLLED', exc.args[0])
        # grant through the governed access request
        access = self.env['beast.access.request'].create({
            'user_id': member.id, 'target_kind': 'bu',
            'department_id': dept.id,
            'justification': 'Runs procurement for this BU.'})
        access.action_submit()
        access.with_user(approver).action_grant()
        self.assertEqual(access.state, 'granted')
        self.assertIn(member, dept.beast_allowed_user_ids)
        pr.action_submit()
        self.assertEqual(pr.state, 'submitted')
        # revoke pulls the grant back off the list
        access.with_user(approver).action_revoke()
        self.assertNotIn(member, dept.beast_allowed_user_ids)

    def test_copy_resets_reference_state_and_snapshots(self):
        pr = self._pr()
        pr.action_submit()
        clone = pr.copy()
        self.assertEqual(clone.state, 'draft')
        self.assertNotEqual(clone.reference, pr.reference)
        self.assertFalse(clone.config_snapshot)
        self.assertFalse(clone.catalogue_snapshot)
        self.assertFalse(clone.submitted_at)
        self.assertEqual(len(clone.line_ids), 1)

    # ------------------------------------------------------------------
    # Business Org (hr.department) / Event (beast.event) selection
    # ------------------------------------------------------------------
    def test_department_selection_fills_org_ref_and_submits(self):
        dept = self.env['hr.department'].create({'name': 'PR Tech Dept'})
        pr = self._pr(org_unit_ref=False, department_id=dept.id)
        self.assertEqual(pr.org_unit_ref,
                         dept.complete_name or dept.name)
        pr.action_submit()
        self.assertEqual(pr.state, 'submitted')

    def test_corporate_without_department_or_ref_blocks_dept_001(self):
        pr = self._pr(org_unit_ref=False)
        self._assert_blocks(pr, 'DEPT-001')

    def test_event_context_without_event_blocks_dept_001(self):
        line = self._line_vals(item=self.generator)
        pr = self._pr(lines=[line], context_type='event',
                      org_unit_ref='EVT-BU', event_ref=False)
        self._assert_blocks(pr, 'DEPT-001')

    def test_event_docs_mandatory_att_001(self):
        dim, account = self._enable_event_dimension()
        line = self._line_vals(item=self.generator)
        pr = self._pr(lines=[line], context_type='event',
                      **{dim.field_name: account.id})
        exc = self._assert_blocks(pr, 'ATT-001')
        self.assertIn('Scope of Work', exc.args[0])
        pr.write(self._doc_vals())
        pr.action_submit()
        self.assertEqual(pr.state, 'submitted')
        # uploads registered as controlled documents on the PR
        docs = self.env['beast.document'].search([
            ('res_model', '=', pr._name), ('res_id', '=', pr.id)])
        self.assertEqual(len(docs), 4)

    def test_corporate_docs_optional(self):
        pr = self._pr()  # corporate, no documents attached
        pr.action_submit()
        self.assertEqual(pr.state, 'submitted')

    def test_dimension_labels_and_visibility_in_form_view(self):
        """§8.2 — requesters see business labels, never 'Analytic account';
        disabled dimensions are hidden."""
        import json as _json
        from lxml import etree as _etree
        dim1 = self.env.ref('beast_proc_mof.fd_dimension_1')
        res = self.env['beast.proc.request'].fields_view_get(view_type='form')
        arch = _etree.fromstring(res['arch'])
        headers = arch.xpath(
            "//group//field[@name='analytic_account_ids_level_1']")
        self.assertTrue(headers)
        self.assertEqual(headers[0].get('string'), dim1.name)
        # a disabled level (5 in the seed) is invisible everywhere
        disabled = arch.xpath(
            "//field[@name='analytic_account_ids_level_5']")
        self.assertTrue(disabled)
        for node in disabled:
            modifiers = _json.loads(node.get('modifiers') or '{}')
            self.assertTrue(modifiers.get('invisible')
                            or modifiers.get('column_invisible'))

    # ------------------------------------------------------------------
    # Catalogue-only policy (default): free lines go through the
    # cataloguing cycle; the legacy carry-over needs the opt-in param
    # ------------------------------------------------------------------
    def test_free_line_blocked_under_catalogue_only_policy(self):
        """§4.6 rewrite (2026-07-26): catalogue-only is now the explicit
        OPT-IN policy control — free text is first-class by default."""
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_pr.allow_free_lines', 'False')
        try:
            free = self._line_vals()
            free.update(catalogue_item_id=False,
                        name='Custom stage rigging — nature TBD')
            pr = self._pr(lines=[self._line_vals(), free])
            self._assert_blocks(pr, 'ATT-001')
        finally:
            self.env['ir.config_parameter'].sudo().set_param(
                'beast_pr.allow_free_lines', 'True')

    def test_free_line_with_description_submits_by_default(self):
        """§4.6: a described free-text line submits WITHOUT any opt-in —
        the linked cataloguing runs in parallel, never blocking."""
        free = self._line_vals()
        free.update(catalogue_item_id=False,
                    name='Custom stage rigging — nature TBD')
        pr = self._pr(lines=[self._line_vals(), free])
        pr.action_submit()
        self.assertEqual(pr.state, 'submitted')
        flagged = pr.line_ids.filtered('needs_cataloguing')
        self.assertEqual(len(flagged), 1)
        self.assertFalse(flagged.catalogue_item_id)
        # the catalogue snapshot only covers catalogued lines
        self.assertIn(self.laptop.code, pr.catalogue_snapshot)

    def test_pending_cataloguing_never_blocks_by_default(self):
        """§4.6: a line whose catalogue request is still in the cycle
        submits — the request continues its governance in parallel."""
        free = self._line_vals()
        free.update(catalogue_item_id=False,
                    name='Pending rigging works')
        pr = self._pr(lines=[free])
        pr.line_ids.action_request_cataloguing()
        self.assertTrue(pr.line_ids.pending_catalogue_request_id)
        pr.action_submit()
        self.assertEqual(pr.state, 'submitted')

    def test_free_line_without_description_blocks_att_001(self):
        free = self._line_vals()
        free.update(catalogue_item_id=False, name=False)
        pr = self._pr(lines=[free])
        self._assert_blocks(pr, 'ATT-001')

    # ------------------------------------------------------------------
    # Header-level dimensions inherit into lines (explicit line wins)
    # ------------------------------------------------------------------
    def test_header_dimensions_inherited_by_lines(self):
        bare = self._line_vals(analytic_account_ids_level_1=False,
                               analytic_account_ids_level_2=False,
                               analytic_account_ids_level_3=False)
        pr = self._pr(lines=[bare],
                      analytic_account_ids_level_1=self.aa[1].id,
                      analytic_account_ids_level_2=self.aa[2].id,
                      analytic_account_ids_level_3=self.aa[3].id)
        pr.action_submit()
        self.assertEqual(pr.state, 'submitted')
        line = pr.line_ids
        self.assertEqual(line.analytic_account_ids_level_1, self.aa[1])
        self.assertEqual(line.analytic_account_ids_level_2, self.aa[2])
        self.assertEqual(line.analytic_account_ids_level_3, self.aa[3])
        self.assertEqual(line.cost_string, 'PRT100-PRT200-PRT300')

    def test_explicit_line_dimension_wins_over_header(self):
        other = self.env['account.analytic.account'].create(
            {'name': 'PRT-LINE', 'code': 'PRTLINE', 'group_id': self.agroup.id})
        line = self._line_vals(analytic_account_ids_level_1=other.id)
        pr = self._pr(lines=[line],
                      analytic_account_ids_level_1=self.aa[1].id)
        pr.action_submit()
        self.assertEqual(pr.line_ids.analytic_account_ids_level_1, other)
        self.assertEqual(pr.line_ids.cost_string, 'PRTLINE-PRT200-PRT300')

    # ------------------------------------------------------------------
    # Advance Stage button (intake hand-off)
    # ------------------------------------------------------------------
    def test_advance_stage_button(self):
        # entering business_review auto-opens the matrix-resolved approval
        approver = self.env['res.users'].create({
            'name': 'PR Adv Approver', 'login': 'beast_pr_adv_appr',
            'email': 'beast_pr_adv_appr@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id,
                self.env.ref('approvals.group_approval_user').id,
                self.env.ref('purchase.group_purchase_user').id])]})
        for stage in ('business_review', 'budget_check', 'doa_approval'):
            self.env['beast.approval.matrix'].create({
                'stage_code': stage,
                'value_from': 0, 'value_to': 0,
                'approver_user_id': approver.id})
        # this test exercises stage advancement, not dimensions — a GL-less
        # line keeps budget validation off the account.budget.post path
        pr = self._pr(lines=[self._line_vals(gl_account_id=False)])
        self.assertFalse(pr.can_advance)          # draft: nothing to advance
        pr.action_submit()
        self.assertTrue(pr.can_advance)           # submitted: intake hand-off
        pr.action_advance_stage()
        self.assertEqual(pr.state, 'business_review')
        self.assertFalse(pr.can_advance)          # approval stage: decision-driven

        # one-page consolidation: the request surfaces on the PR, the
        # approver decides right there, and the request links back
        self.assertEqual(pr.approval_count, 1)
        request = pr.approval_request_ids
        self.assertEqual(request.beast_stage_code, 'business_review')
        redirect = request.sudo().action_open_beast_record()
        self.assertEqual(redirect['res_model'], 'beast.proc.request')
        self.assertEqual(redirect['res_id'], pr.id)
        pr_as_approver = pr.with_user(approver)
        self.assertEqual(pr_as_approver.my_pending_approval_id, request)
        pr_as_approver.action_approve_request()
        self.assertEqual(pr.state, 'budget_check')
        self.assertFalse(pr_as_approver.my_pending_approval_id.beast_stage_code
                         == 'business_review')

        # budget cleared + approved → S3: DoA is a FOLLOW-ON approval
        # within budget_check (approval-time authority), not a stage
        self.env['beast.budget.reservation'].sudo().clear_for(
            pr, pr.amount_total or 1.0,
            external_reference='TEST-BUD-ADV', attestation='Confirmed')
        pr.with_user(approver).action_approve_request()
        self.assertEqual(pr.state, 'budget_check')
        doa_request = pr.approval_request_ids.filtered(
            lambda r: r.beast_stage_code == 'doa_approval'
            and r.request_status in ('new', 'pending', 'under_approval'))
        self.assertTrue(doa_request, 'the DoA band approval must open '
                                     'when the budget approval completes')
        # DoA decision → 'approved' is a pass-through milestone → sourcing
        pr.with_user(approver).action_approve_request()
        self.assertEqual(pr.state, 'sourcing')

    # ------------------------------------------------------------------
    # Pre-submission checklist mirrors the submit validations (advisory)
    # ------------------------------------------------------------------
    def test_submission_checklist_mirrors_blockers(self):
        pr = self._pr()
        html = pr.submission_checklist_html
        self.assertIn('checks pass', html)
        self.assertNotIn('text-danger', html)
        # break a validation → the checklist flags it live
        pr.need_date = False
        self.assertIn('text-danger', pr.submission_checklist_html)
        self.assertIn('Need-by date', pr.submission_checklist_html)
        # fix and submit → the checklist leaves the stage
        pr.need_date = fields.Date.context_today(self.env.user) \
            + timedelta(days=30)
        pr.action_submit()
        self.assertFalse(pr.submission_checklist_html)

    # ------------------------------------------------------------------
    # The Amazon cycle: request item → validate → FP&A maps → published →
    # requester notified, line auto-linked, PR submits
    # ------------------------------------------------------------------
    def test_catalogue_cycle_autolinks_line_and_notifies_requester(self):
        # free line carries NO GL so the FP&A financial mapping fills it on
        # auto-link (the copy only fills empty fields)
        free = self._line_vals(gl_account_id=False)
        free.update(catalogue_item_id=False, name='LED Wall Panels XL')
        pr = self._pr(lines=[free])
        line = pr.line_ids
        line.action_request_cataloguing()
        request = line.pending_catalogue_request_id
        # blocked while the item is in the cataloguing cycle
        self._assert_blocks(pr, 'ATT-001')
        # Procurement validates → FP&A stage
        request.action_review()
        request.action_approve()
        self.assertEqual(request.state, 'financial_mapping')
        self._assert_blocks(pr, 'ATT-001')   # still not available
        # FP&A assigns GL + a dimension default, completes the mapping
        item = request.created_item_id
        gl = self.env['account.account'].search([], limit=1)
        aa4 = self.env['account.analytic.account'].create(
            {'name': 'PRT-CYCLE', 'code': 'PRTCYC'})
        item.sudo().write({'gl_account_id': gl.id,
                           'uom_id': self.laptop.uom_id.id,
                           'analytic_account_ids_level_4': aa4.id})
        fpa = self.env['res.users'].create({
            'name': 'PR Cycle FPA', 'login': 'beast_pr_cycle_fpa',
            'email': 'beast_pr_cycle_fpa@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref(
                    'beast_proc_core.group_role_budget_approver').id])]})
        request.with_user(fpa).action_complete_mapping()
        # the waiting line auto-linked, inheriting the financial mapping
        self.assertEqual(line.catalogue_item_id, item)
        self.assertEqual(line.gl_account_id, gl)
        self.assertEqual(line.analytic_account_ids_level_4, aa4)
        self.assertFalse(line.needs_cataloguing)
        # the requester is notified the item is available
        activity = self.env['mail.activity'].sudo().search([
            ('res_model_id', '=', self.env['ir.model']._get_id(pr._name)),
            ('res_id', '=', pr.id),
            ('summary', 'like', 'Catalogue item available%')])
        self.assertTrue(activity)
        self.assertEqual(activity.user_id, pr.requester_id)
        # and the cycle completes: the PR submits for business approval
        pr.action_submit()
        self.assertEqual(pr.state, 'submitted')

    # ------------------------------------------------------------------
    # MoF static value auto-sets live on the PR (third-batch MoF item)
    # ------------------------------------------------------------------
    def test_static_dimension_auto_sets_on_pr(self):
        # GL-first: a GL rule with a STATIC value for level 1 auto-fills the
        # empty line level at submit (derivation from GL Account Defaults).
        aa = self.env['account.analytic.account'].create(
            {'name': 'PR-STATIC', 'code': 'PRSTAT', 'group_id': self.agroup.id})
        gl2 = self.env['account.account'].create({
            'code': 'PRTGL02', 'name': 'PR Static GL',
            'user_type_id': self.exp_type.id, 'company_id': self.company.id})
        self.env['account.analytic.default'].create({
            'account_id': gl2.id,
            'boolean_account_1': True,
            'analytic_account_ids_level_1': aa.id})
        pr = self._pr(lines=[self._line_vals(
            gl_account_id=gl2.id, analytic_account_ids_level_1=False,
            analytic_account_ids_level_2=False,
            analytic_account_ids_level_3=False)])
        pr.action_submit()
        self.assertEqual(pr.line_ids.analytic_account_ids_level_1, aa)

    # ------------------------------------------------------------------
    # Catalogue follow-up loop on free-text lines
    # ------------------------------------------------------------------
    def test_request_cataloguing_from_free_line(self):
        free = self._line_vals()
        free.update(catalogue_item_id=False, name='Custom rigging works')
        pr = self._pr(lines=[free])
        line = pr.line_ids
        line.action_request_cataloguing()
        request = line.pending_catalogue_request_id
        self.assertTrue(request)
        self.assertEqual(request.state, 'new')
        self.assertEqual(request.name, 'Custom rigging works')
        # one live request per line
        with self.assertRaises(BeastProcError):
            line.action_request_cataloguing()

    def test_catalogue_suggestion_hints_similar_items(self):
        free = self._line_vals()
        free.update(catalogue_item_id=False,
                    name='%s replacement' % self.laptop.name)
        pr = self._pr(lines=[free])
        self.assertIn(self.laptop.name, pr.line_ids.catalogue_suggestion)

    # ------------------------------------------------------------------
    # DoA preview reads the matrix live while drafting
    # ------------------------------------------------------------------
    def test_doa_preview_reads_matrix_live(self):
        approver = self.env['res.users'].create({
            'name': 'PR Preview Approver', 'login': 'beast_pr_prev_appr',
            'email': 'beast_pr_prev_appr@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id])]})
        self.env['beast.approval.matrix'].create({
            'stage_code': 'doa_approval',
            'value_from': 0, 'value_to': 0,
            'approver_user_id': approver.id})
        pr = self._pr()
        html = pr.doa_preview_html
        # S3: DoA renders as follow-on approval authority, not a stage
        self.assertIn('DoA Authority', html)
        self.assertIn(approver.name, html)
        # uncovered stages surface as configuration warnings, not errors
        self.assertIn('no matrix row', html)
        # the chain panel STAYS on the submitted request — the requester
        # follows their approvers to the decision (live finding)
        pr.action_submit()
        self.assertTrue(pr.doa_preview_html)
        self.assertIn('Approval chain', pr.doa_preview_html)
        # ... and disappears once the approval flow is over
        pr.sudo().write({'state': 'sourcing'})
        pr.invalidate_cache()
        self.assertFalse(pr.doa_preview_html)

    # ------------------------------------------------------------------
    # Budget Check banner names who the request is pending on
    # ------------------------------------------------------------------
    def test_budget_check_banner_names_pending_party(self):
        approver = self.env['res.users'].create({
            'name': 'PR Banner Approver', 'login': 'beast_pr_banner_appr',
            'email': 'beast_pr_banner_appr@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id,
                self.env.ref('approvals.group_approval_user').id,
                self.env.ref('purchase.group_purchase_user').id])]})
        for stage in ('business_review', 'budget_check'):
            self.env['beast.approval.matrix'].create({
                'stage_code': stage,
                'value_from': 0, 'value_to': 0,
                'approver_user_id': approver.id})
        pr = self._pr()
        pr.action_submit()
        pr.action_advance_stage()
        pr.with_user(approver).action_approve_request()
        self.assertEqual(pr.state, 'budget_check')
        # no budget yet: the banner says FP&A must clear and was notified
        hint = pr.next_action_hint
        self.assertIn('NO budget cleared', hint)
        self.assertIn('Pending on FP&A', hint)
        # cleared: the banner flips to the stage approver
        self.env['beast.budget.reservation'].sudo().clear_for(
            pr, pr.amount_total or 1000.0,
            external_reference='ERP-REF-BANNER', attestation='Confirmed')
        pr.invalidate_cache(['next_action_hint'], pr.ids)
        hint = pr.next_action_hint
        self.assertIn('budget cleared', hint)
        self.assertIn(approver.name, hint)

    # ------------------------------------------------------------------
    # Dimension defaults (L1 rule default fills the level at submit)
    # ------------------------------------------------------------------
    def test_dimension_default_applied_on_submit(self):
        # GL-first: a GL rule static value for level 1 fills the empty level at
        # submit; levels 2-3 stay dynamic (AAG) with the line's own values.
        default_aa = self.env['account.analytic.account'].create(
            {'name': 'PRT-DEF', 'code': 'PRTDEF', 'group_id': self.agroup.id})
        gl3 = self.env['account.account'].create({
            'code': 'PRTGL03', 'name': 'PR Default GL',
            'user_type_id': self.exp_type.id, 'company_id': self.company.id})
        self.env['account.analytic.default'].create({
            'account_id': gl3.id,
            'boolean_account_1': True,
            'analytic_account_ids_level_1': default_aa.id,
            'analytic_group_type_id_2': self.gtype.id,
            'analytic_group_type_id_3': self.gtype.id})
        pr = self._pr(lines=[self._line_vals(
            gl_account_id=gl3.id, analytic_account_ids_level_1=False)])
        pr.action_submit()
        self.assertEqual(pr.line_ids.analytic_account_ids_level_1, default_aa)
        self.assertEqual(pr.line_ids.cost_string, 'PRTDEF-PRT200-PRT300')


@tagged('post_install', '-at_install', 'beast_proc')
class TestDimensionCorrectionAudit(TransactionCase):
    """§7.3 / scenario 30: a post-submission signature correction
    records old value, new value, user and reason — and the identity
    re-resolves. Standalone fixture (subclassing the submission suite
    would re-run it and trip shared claim-pool artifacts)."""

    def _fixture(self):
        env = self.env
        exp = env.ref('account.data_account_type_expenses')
        gl = env['account.account'].search(
            [('code', '=', 'DCAGL1')], limit=1) or env[
            'account.account'].create({
                'code': 'DCAGL1', 'name': 'DCA GL',
                'user_type_id': exp.id, 'company_id': env.company.id})
        pool = env['beast.spend.pool'].search(
            [('code', '=', 'DCA-DOM')], limit=1)
        if not pool:
            product = env['product.product'].create(
                {'name': 'DCA Fallback', 'type': 'service'})
            pool = env['beast.spend.pool'].create({
                'code': 'DCA-DOM', 'name': 'DCA Domain',
                'level': 'domain',
                'fallback_product_id': product.id,
                'default_gl_account_id': gl.id})
        pr = env['beast.proc.request'].create({
            'context_type': 'corporate', 'org_unit_ref': 'DCA-BU',
            'need_date': fields.Date.add(
                fields.Date.context_today(env.user), days=15),
            'line_ids': [(0, 0, {
                'name': 'DCA need', 'quantity': 1.0,
                'uom_id': env.ref('uom.product_uom_unit').id,
                'price_estimate': 100.0, 'spend_pool_id': pool.id,
                'gl_account_id': gl.id})]})
        return pr, gl, exp

    def test_correction_audits_old_new_user_reason(self):
        pr, gl, exp = self._fixture()
        pr.action_submit()
        # the governed writeback window opens at budget_check
        # (sanctioned fixture shortcut through the engine context)
        pr.sudo().with_context(beast_workflow_engine=True).write(
            {'state': 'budget_check'})
        line = pr.line_ids
        new_gl = self.env['account.account'].create({
            'code': 'DCAGL2', 'name': 'DCA Corrected GL',
            'user_type_id': exp.id,
            'company_id': self.env.company.id})
        fpa = self.env['res.users'].create({
            'name': 'DCA FPA', 'login': 'dca_fpa',
            'email': 'dca_fpa@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id,
                self.env.ref(
                    'beast_proc_core.group_role_budget_approver').id])]})
        line.with_user(fpa).with_context(
            beast_budget_gl_writeback=True,
            beast_dim_correction_reason='wrong cost nature — '
                                        'reclassified to services'
        ).write({'gl_account_id': new_gl.id})
        audit = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', pr._name), ('res_id', '=', pr.id),
            ('action_code', '=', 'PR-DIM-CORRECT')])
        self.assertEqual(len(audit), 1)
        self.assertIn('DCAGL1', audit.old_value)
        self.assertIn('DCAGL2', audit.new_value)
        self.assertIn('reclassified to services', audit.reason)
        self.assertIn('re-resolves', audit.reason)
        # draft lines correct silently (drafting is not a correction)
        draft_pr, _gl, _exp = self._fixture()
        draft_pr.line_ids.write({'gl_account_id': new_gl.id})
        self.assertFalse(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', draft_pr._name),
            ('res_id', '=', draft_pr.id),
            ('action_code', '=', 'PR-DIM-CORRECT')]))
