# -*- coding: utf-8 -*-
"""Flow 9.2 wiring: approval stages auto-open matrix-resolved requests
(TESTPLAN T-APR-1 slice)."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestApprovalStageWiring(TransactionCase):

    def setUp(self):
        super().setUp()
        self.approver = self.env['res.users'].create({
            'name': 'Wire Approver', 'login': 'beast_wire_appr', 'email': 'beast_wire_appr@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref('approvals.group_approval_user').id,
                                  self.env.ref('purchase.group_purchase_user').id,
                                  self.env.ref('beast_proc_core.group_beast_user').id])],
        })
        self.env['beast.approval.matrix'].create({
            'stage_code': 'business_review',
            'value_from': 0, 'value_to': 0,
            'approver_user_id': self.approver.id,
        })
        self.workflow = self.env['beast.workflow.definition'].create({
            'code': 'TEST.WIRE', 'name': 'Wire Flow', 'model_name': 'res.partner',
            'entry_state': 'draft', 'exit_state': 'closed',
            'stage_ids': [
                (0, 0, {'sequence': 1, 'code': 'submitted', 'name': 'Submitted'}),
                (0, 0, {'sequence': 2, 'code': 'business_review', 'name': 'Business Review',
                        'is_approval': True, 'protected': True}),
                (0, 0, {'sequence': 3, 'code': 'approved', 'name': 'Approved'}),
            ],
        })
        self.record = self.env['res.partner'].create({'name': 'Wire Target'})

    def test_entering_approval_stage_opens_request(self):
        instance = self.env['beast.workflow.instance'].start(self.record, 'TEST.WIRE')
        self.assertFalse(instance.approval_request_ids)   # submitted: not an approval stage
        instance.advance(reason='to review')
        self.assertEqual(instance.current_stage_id.code, 'business_review')
        request = instance.approval_request_ids
        self.assertEqual(len(request), 1)
        self.assertEqual(request.beast_stage_code, 'business_review')
        self.assertEqual(request.approver_ids.mapped('user_id'), self.approver)
        # decision drives the transaction forward (engine callback)
        request.with_user(self.approver).action_approve()
        self.assertEqual(instance.current_stage_id.code, 'approved')

    def _approval_activities(self, user):
        model_id = self.env['ir.model']._get_id('res.partner')
        return self.env['mail.activity'].sudo().search([
            ('res_model_id', '=', model_id),
            ('res_id', '=', self.record.id),
            ('user_id', '=', user.id),
            ('summary', 'like', 'Decide approval%')])

    def test_approver_activity_points_at_the_record(self):
        """One-page flow item 5: the approver's to-do lands on the governed
        record and closes itself on decision."""
        instance = self.env['beast.workflow.instance'].start(
            self.record, 'TEST.WIRE')
        instance.advance(reason='to review')
        self.assertTrue(self._approval_activities(self.approver))
        # the LIVE notification catalogue (NTF-102, approvers mode) landed
        # an inbox row for the pending approver
        self.assertTrue(self.env['beast.notification'].sudo().search([
            ('user_id', '=', self.approver.id),
            ('trigger_code', '=', 'APR-REQUESTED'),
            ('res_id', '=', self.record.id)]))
        request = instance.approval_request_ids
        request.with_user(self.approver).action_approve()
        self.assertFalse(self._approval_activities(self.approver))

    def test_claim_narrows_approver_activities(self):
        member2 = self._second_approver()
        role = self.env['res.groups'].create({
            'name': 'Wire Activity Role',
            'category_id': self.env.ref(
                'beast_proc_core.module_category_beast_proc').id,
            'users': [(6, 0, (self.approver | member2).ids)],
        })
        self.env['beast.approval.matrix'].search(
            [('stage_code', '=', 'business_review')]).write(
            {'mode': 'single', 'approver_user_id': False,
             'approver_group_id': role.id})
        instance = self.env['beast.workflow.instance'].start(
            self.record, 'TEST.WIRE')
        instance.advance()
        # unassigned: every eligible member is told
        self.assertTrue(self._approval_activities(self.approver))
        self.assertTrue(self._approval_activities(member2))
        # claimed: only the claimer keeps the to-do
        instance.sudo().approval_request_ids.with_user(member2).action_claim()
        self.assertFalse(self._approval_activities(self.approver))
        self.assertTrue(self._approval_activities(member2))

    def test_idempotent_no_duplicate_requests(self):
        instance = self.env['beast.workflow.instance'].start(self.record, 'TEST.WIRE')
        instance.advance()
        instance._open_stage_approval(instance.current_stage_id)
        self.assertEqual(len(instance.approval_request_ids), 1)

    def test_refusal_returns_to_first_stage(self):
        instance = self.env['beast.workflow.instance'].start(self.record, 'TEST.WIRE')
        instance.advance()
        request = instance.approval_request_ids
        request.with_user(self.approver).action_refuse()
        self.assertEqual(instance.current_stage_id.code, 'submitted')

    def test_matrix_mode_defaults_single_and_role_xor_user(self):
        """Third-batch item 1: hand-made rows default to the claimable
        'single' semantic, and a row cannot carry BOTH a role and a named
        approver."""
        from odoo.addons.beast_proc_core.models.beast_error_code import (
            BeastProcError)
        Matrix = self.env['beast.approval.matrix']
        row = Matrix.search(
            [('stage_code', '=', 'business_review')], limit=1)
        self.assertEqual(row.mode, 'single')   # setUp row set no mode
        with self.assertRaises(BeastProcError):
            Matrix.create({
                'stage_code': 'business_review',
                'value_from': 0, 'value_to': 0,
                'approver_user_id': self.approver.id,
                'approver_group_id': self.env.ref(
                    'beast_proc_core.group_role_buyer').id})

    def test_single_named_approver_is_stamped_assigned(self):
        """A request resolving to exactly one approver is ASSIGNED — the
        claimed-by stamp is written without a claim step."""
        instance = self.env['beast.workflow.instance'].start(
            self.record, 'TEST.WIRE')
        instance.advance(reason='to review')
        request = instance.sudo().approval_request_ids
        self.assertEqual(request.claimed_by_id, self.approver)
        request.with_user(self.approver).action_approve()
        self.assertEqual(instance.current_stage_id.code, 'approved')

    def test_targeted_refusal_returns_to_chosen_stage(self):
        """One-page flow item 8: the refusal wizard carries the correction
        instruction and the chosen return stage into the engine."""
        instance = self.env['beast.workflow.instance'].start(
            self.record, 'TEST.WIRE')
        instance.advance(reason='to review')
        request = instance.sudo().approval_request_ids
        submitted = instance.workflow_id.get_stage('submitted')
        wizard = self.env['beast.approval.refuse.wizard'].with_user(
            self.approver).create({
                'request_id': request.id,
                'return_stage_id': submitted.id,
                'instruction': 'Fix the specification on line 2'})
        self.assertIn(submitted, wizard.allowed_stage_ids)
        wizard.action_refuse()
        self.assertEqual(instance.current_stage_id.code, 'submitted')
        note = self.env['beast.timeline.event'].sudo().search([
            ('instance_id', '=', instance.id),
            ('stage_code', '=', 'submitted'),
            ('status', '=', 'current')], order='id desc', limit=1).note
        self.assertIn('CORRECTION REQUIRED', note or '')
        self.assertIn('line 2', note or '')

    def test_per_decision_delegation(self):
        """Merge plan 4.6: the assigned approver hands THIS decision to
        another user — audited; non-holders are refused."""
        from odoo.addons.beast_proc_core.models.beast_error_code import (
            BeastProcError)
        delegate = self._second_approver()
        instance = self.env['beast.workflow.instance'].start(
            self.record, 'TEST.WIRE')
        instance.advance(reason='to review')
        request = instance.sudo().approval_request_ids
        Wizard = self.env['beast.approval.delegate.wizard']
        # a non-holder cannot delegate someone else's decision
        with self.assertRaises(BeastProcError):
            Wizard.with_user(delegate).create({
                'request_id': request.id,
                'delegate_to_id': self.approver.id,
                'reason': 'not mine to give'}).action_delegate()
        Wizard.with_user(self.approver).create({
            'request_id': request.id,
            'delegate_to_id': delegate.id,
            'reason': 'On leave — handing this decision over.'
        }).action_delegate()
        self.assertIn(delegate, request.approver_ids.mapped('user_id'))
        self.assertNotIn(self.approver,
                         request.approver_ids.mapped('user_id'))
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'res.partner'),
            ('res_id', '=', self.record.id),
            ('action_code', '=', 'APR-DELEGATE')]))
        # the delegate decides and the engine advances
        request.with_user(delegate).action_approve()
        self.assertEqual(instance.current_stage_id.code, 'approved')

    def test_return_defers_approval_reopen_until_resume(self):
        """Targeted return v2: returning INTO an approval stage does not
        reopen the fronting request while the requester corrects — it
        reopens at resume_after_return(), resolved against the corrected
        content."""
        instance = self.env['beast.workflow.instance'].start(
            self.record, 'TEST.WIRE')
        instance.advance(reason='to review')
        request = instance.sudo().approval_request_ids
        request.with_user(self.approver).action_approve()
        self.assertEqual(instance.current_stage_id.code, 'approved')
        instance.return_to('business_review', 'unit price wrong')
        live = instance.sudo().approval_request_ids.filtered(
            lambda r: r.request_status in ('new', 'pending',
                                           'under_approval'))
        self.assertFalse(live)   # correction window: nobody is asked yet
        instance.resume_after_return()
        live = instance.sudo().approval_request_ids.filtered(
            lambda r: r.request_status in ('new', 'pending',
                                           'under_approval'))
        self.assertEqual(len(live), 1)
        self.assertEqual(live.beast_stage_code, 'business_review')

    def test_non_approver_decision_raises_clearly(self):
        """The legacy app silently no-ops when a non-approver clicks
        Approve — on BEAST requests that must be a loud, named refusal."""
        from odoo.addons.beast_proc_core.models.beast_error_code import (
            BeastProcError)
        outsider = self.env['res.users'].create({
            'name': 'Wire Outsider', 'login': 'beast_wire_outsider',
            'email': 'beast_wire_outsider@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref('approvals.group_approval_user').id,
                                  self.env.ref('purchase.group_purchase_user').id,
                                  self.env.ref('beast_proc_core.group_beast_user').id])],
        })
        instance = self.env['beast.workflow.instance'].start(self.record, 'TEST.WIRE')
        instance.advance()
        request = instance.sudo().approval_request_ids
        with self.assertRaises(BeastProcError) as cm:
            request.with_user(outsider).action_approve()
        self.assertIn('Wire Approver', str(cm.exception))
        # the real approver still decides normally
        request.with_user(self.approver).action_approve()
        self.assertEqual(instance.current_stage_id.code, 'approved')

    # ------------------------------------------------------------------
    # Matrix mode: multi-approver chains
    # ------------------------------------------------------------------
    def _second_approver(self):
        return self.env['res.users'].create({
            'name': 'Wire Approver 2', 'login': 'beast_wire_appr2',
            'email': 'beast_wire_appr2@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref('approvals.group_approval_user').id,
                                  self.env.ref('purchase.group_purchase_user').id,
                                  self.env.ref('beast_proc_core.group_beast_user').id])],
        })

    def test_sequential_two_approvers_decide_in_order(self):
        approver2 = self._second_approver()
        # a second row on the same stage/band: sequence orders the chain
        self.env['beast.approval.matrix'].create({
            'stage_code': 'business_review',
            'value_from': 0, 'value_to': 0, 'sequence': 20,
            'mode': 'sequential', 'approver_user_id': approver2.id,
        })
        instance = self.env['beast.workflow.instance'].start(self.record, 'TEST.WIRE')
        instance.advance()
        request = instance.sudo().approval_request_ids
        self.assertTrue(request.approver_sequence)
        lines = request.approver_ids.sorted(key=lambda a: (a.sequence, a.id))
        self.assertEqual(lines.mapped('user_id'), self.approver | approver2)
        self.assertEqual(lines.mapped('status'), ['pending', 'waiting'])
        # jumping the queue is refused with a clear message
        from odoo.addons.beast_proc_core.models.beast_error_code import (
            BeastProcError)
        with self.assertRaises(BeastProcError) as cm:
            request.with_user(approver2).action_approve()
        self.assertIn('not your turn', str(cm.exception))
        # first decision does NOT complete the stage; it wakes approver 2
        request.with_user(self.approver).action_approve()
        self.assertEqual(instance.current_stage_id.code, 'business_review')
        self.assertEqual(
            lines.sorted(key=lambda a: (a.sequence, a.id)).mapped('status'),
            ['approved', 'pending'])
        # second decision completes the chain and advances the transaction
        request.with_user(approver2).action_approve()
        self.assertEqual(request.request_status, 'approved')
        self.assertEqual(instance.current_stage_id.code, 'approved')

    def test_beast_user_sees_all_stage_approvers(self):
        """Batch A: the PR Approvals tab lists EVERY approver of a stage
        (sequential chains included). A BEAST user who is neither the request
        owner nor an approver must still read the whole approver chain — the
        parallel record rule on approval.approver makes that possible; the
        stock 'read own request' rule alone would hide the siblings, so the
        tab would show only the viewer's own row (or none)."""
        approver2 = self._second_approver()
        self.env['beast.approval.matrix'].create({
            'stage_code': 'business_review',
            'value_from': 0, 'value_to': 0, 'sequence': 20,
            'mode': 'sequential', 'approver_user_id': approver2.id,
        })
        instance = self.env['beast.workflow.instance'].start(
            self.record, 'TEST.WIRE')
        instance.advance()
        request = instance.sudo().approval_request_ids
        self.assertEqual(len(request.approver_ids), 2)
        # a third BEAST user: not the request owner, not in the chain
        viewer = self.env['res.users'].create({
            'name': 'Wire Viewer', 'login': 'beast_wire_viewer',
            'email': 'beast_wire_viewer@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id])],
        })
        self.assertNotIn(viewer, request.approver_ids.mapped('user_id'))
        self.assertNotEqual(request.request_owner_id, viewer)
        seen = request.with_user(viewer).approver_ids
        self.assertEqual(len(seen), 2,
                         'a non-owner BEAST user must see the whole chain')
        self.assertEqual(set(seen.mapped('user_id')),
                         {self.approver, approver2})
        # the per-approver stage label the tab renders
        self.assertEqual(set(seen.mapped('beast_stage_code')),
                         {'business_review'})

    def test_claim_takes_the_ticket_from_the_role(self):
        """Role-resolved single-mode tickets: any member may claim; the
        others drop to Waiting and cannot decide until it is released."""
        from odoo.addons.beast_proc_core.models.beast_error_code import (
            BeastProcError)
        member2 = self._second_approver()
        role = self.env['res.groups'].create({
            'name': 'Wire Claim Role',
            'category_id': self.env.ref(
                'beast_proc_core.module_category_beast_proc').id,
            'users': [(6, 0, (self.approver | member2).ids)],
        })
        self.env['beast.approval.matrix'].search(
            [('stage_code', '=', 'business_review')]).write(
            {'mode': 'single', 'approver_user_id': False,
             'approver_group_id': role.id})
        instance = self.env['beast.workflow.instance'].start(self.record, 'TEST.WIRE')
        instance.advance()
        request = instance.sudo().approval_request_ids
        self.assertEqual(len(request.approver_ids), 2)
        # UNCLAIMED: nobody may decide — the ticket must be assigned first
        with self.assertRaises(BeastProcError) as cm:
            request.with_user(member2).action_approve()
        self.assertIn('UNASSIGNED', str(cm.exception))
        self.assertTrue(request.with_user(member2).beast_requires_claim)
        # member2 claims
        req2 = request.with_user(member2)
        self.assertTrue(req2.can_claim)
        req2.action_claim()
        self.assertEqual(request.claimed_by_id, member2)
        lines = request.approver_ids
        self.assertEqual(
            lines.filtered(lambda a: a.user_id == self.approver).status,
            'waiting')
        # the released member can no longer decide
        with self.assertRaises(BeastProcError):
            request.with_user(self.approver).action_approve()
        # release re-opens it to the role
        req2.action_unclaim()
        self.assertEqual(
            lines.filtered(lambda a: a.user_id == self.approver).status,
            'pending')
        # the claimer (or any member again) decides normally
        req2.action_claim()
        req2.action_approve()
        self.assertEqual(instance.current_stage_id.code, 'approved')

    def test_parallel_two_approvers_all_must_approve(self):
        approver2 = self._second_approver()
        self.env['beast.approval.matrix'].search(
            [('stage_code', '=', 'business_review')]).write({'mode': 'parallel'})
        self.env['beast.approval.matrix'].create({
            'stage_code': 'business_review',
            'value_from': 0, 'value_to': 0, 'sequence': 20,
            'mode': 'parallel', 'approver_user_id': approver2.id,
        })
        instance = self.env['beast.workflow.instance'].start(self.record, 'TEST.WIRE')
        instance.advance()
        request = instance.sudo().approval_request_ids
        self.assertFalse(request.approver_sequence)
        self.assertEqual(request.approver_ids.mapped('status'),
                         ['pending', 'pending'])   # everyone acts at once
        request.with_user(approver2).action_approve()
        self.assertEqual(instance.current_stage_id.code, 'business_review')
        request.with_user(self.approver).action_approve()
        self.assertEqual(instance.current_stage_id.code, 'approved')
