# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError, UserError
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestWorkflowDesigner(TransactionCase):

    def setUp(self):
        super().setUp()
        self.admin = self.env.ref('base.user_admin')
        self.Definition = self.env['beast.workflow.definition'].with_user(self.admin)
        self.plain_user = self.env['res.users'].create({
            'name': 'WFD Plain', 'login': 'beast_wfd_plain',
            'email': 'beast_wfd_plain@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id])],
        })

    def _save_new(self):
        return self.Definition.designer_save({
            'workflow_id': False,
            'vals': {'code': 'TEST.WFD', 'name': 'Designer Flow',
                     'model_name': 'res.partner',
                     'entry_state': 'draft', 'exit_state': 'closed'},
            'stages': [
                {'id': False, 'code': 'intake', 'name': 'Intake',
                 'owner_group_xmlid': 'beast_proc_core.group_role_buyer',
                 'is_approval': False, 'protected': False,
                 'auto_advance': False, 'sla_hours': 4.0,
                 'parallel_group': False, 'description': False},
                {'id': False, 'code': 'wfd_review', 'name': 'Review',
                 'owner_group_xmlid': False, 'is_approval': True,
                 'protected': False, 'auto_advance': False,
                 'sla_hours': 8.0, 'parallel_group': False,
                 'description': False},
                {'id': False, 'code': 'wfd_done', 'name': 'Done',
                 'owner_group_xmlid': False, 'is_approval': False,
                 'protected': True, 'auto_advance': False,
                 'sla_hours': 0, 'parallel_group': False,
                 'description': False},
            ],
            'rules': [
                {'id': False, 'stage_code': 'wfd_review', 'sequence': 10,
                 'value_from': 0, 'value_to': 250000, 'mode': 'single',
                 'quorum_count': 0, 'risk': False,
                 'context_applicability': 'both',
                 'approver_group_id': self.env.ref(
                     'beast_proc_core.group_role_business_approver').id,
                 'approver_user_id': False},
            ],
            'deleted_stage_ids': [],
            'deleted_rule_ids': [],
        })

    def test_designer_save_round_trip(self):
        """A new workflow built on the canvas lands as real engine records:
        resequenced stages, matrix rule linked to the approval stage, and a
        WFD-SAVE audit event."""
        res = self._save_new()
        wf = self.env['beast.workflow.definition'].browse(res['workflow_id'])
        self.assertEqual(wf.code, 'TEST.WFD')
        stages = wf.stage_ids.sorted('sequence')
        self.assertEqual(stages.mapped('code'),
                         ['intake', 'wfd_review', 'wfd_done'])
        self.assertEqual(stages.mapped('sequence'), [10, 20, 30])
        self.assertTrue(stages[1].is_approval)
        self.assertTrue(stages[2].protected)
        rule = self.env['beast.approval.matrix'].search(
            [('stage_code', '=', 'wfd_review')])
        self.assertEqual(len(rule), 1)
        self.assertEqual(rule.stage_id, stages[1])
        self.assertEqual(rule.mode, 'single')
        audit = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'beast.workflow.definition'),
            ('res_id', '=', wf.id),
            ('action_code', '=', 'WFD-SAVE')])
        self.assertTrue(audit)

    def test_designer_load_and_reorder(self):
        """designer_load returns the canvas payload; saving a new visual
        order rewrites sequences; deletions remove stage and rule."""
        wf_id = self._save_new()['workflow_id']
        data = self.Definition.designer_load(wf_id)
        self.assertEqual([s['code'] for s in data['stages']],
                         ['intake', 'wfd_review', 'wfd_done'])
        self.assertEqual(len(data['rules']), 1)
        self.assertTrue(data['groups'])
        self.assertTrue(data['users'])

        # drag 'wfd_done' before 'wfd_review', drop 'intake', drop the rule
        stages = data['stages']
        reordered = [stages[0], stages[2], stages[1]]
        self.Definition.designer_save({
            'workflow_id': wf_id,
            'vals': {},
            'stages': [reordered[1], reordered[2]],
            'rules': [],
            'deleted_stage_ids': [stages[0]['id']],
            'deleted_rule_ids': [data['rules'][0]['id']],
        })
        wf = self.env['beast.workflow.definition'].browse(wf_id)
        stages_after = wf.stage_ids.sorted('sequence')
        self.assertEqual(stages_after.mapped('code'),
                         ['wfd_done', 'wfd_review'])
        self.assertEqual(stages_after.mapped('sequence'), [10, 20])
        self.assertFalse(self.env['beast.approval.matrix'].search(
            [('stage_code', '=', 'wfd_review')]))

    def test_designer_validations_and_access(self):
        """Duplicate/empty stage codes refuse; non-admins are locked out."""
        with self.assertRaises(UserError):
            self.Definition.designer_save({
                'workflow_id': False,
                'vals': {'code': 'TEST.WFD2', 'name': 'Dupes',
                         'model_name': 'res.partner'},
                'stages': [
                    {'id': False, 'code': 'same', 'name': 'A'},
                    {'id': False, 'code': 'same', 'name': 'B'},
                ],
                'rules': [], 'deleted_stage_ids': [], 'deleted_rule_ids': [],
            })
        with self.assertRaises(UserError):
            self.Definition.designer_save({
                'workflow_id': False,
                'vals': {'code': 'TEST.WFD3', 'name': 'Empty code',
                         'model_name': 'res.partner'},
                'stages': [{'id': False, 'code': '', 'name': 'A'}],
                'rules': [], 'deleted_stage_ids': [], 'deleted_rule_ids': [],
            })
        with self.assertRaises(AccessError):
            self.env['beast.workflow.definition'].with_user(
                self.plain_user).designer_load(False)
