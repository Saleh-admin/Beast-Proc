# -*- coding: utf-8 -*-
"""Workflow designer enhancements: duplicate a build (auto-unique code) and
configure workflow ROUTES inside the builder (load/save round-trip)."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestDesignerEnhancements(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Def = self.env['beast.workflow.definition']
        self.Stage = self.env['beast.workflow.stage']
        self.admin = self.env['res.users'].create({
            'name': 'WFD Admin', 'login': 'wfd_admin',
            'email': 'wfd_admin@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_admin').id])]})

    def _wf(self, code):
        wf = self.Def.create(
            {'code': code, 'name': code, 'model_name': 'beast.proc.request'})
        self.Stage.create(
            {'workflow_id': wf.id, 'code': 's1', 'name': 'S1', 'sequence': 10})
        return wf

    def test_duplicate_creates_copy_with_unique_code_and_stages(self):
        wf = self._wf('DUP.WF')
        data = self.Def.with_user(self.admin).designer_duplicate(wf.id)
        new = self.Def.browse(data['workflow']['id'])
        self.assertNotEqual(new.id, wf.id)
        self.assertEqual(new.code, 'DUP.WF-COPY')
        self.assertEqual(len(new.stage_ids), 1)      # stages deep-copied
        self.assertEqual(new.stage_ids.code, 's1')

    def test_duplicate_twice_increments_suffix(self):
        wf = self._wf('DUP2.WF')
        d1 = self.Def.with_user(self.admin).designer_duplicate(wf.id)
        d2 = self.Def.with_user(self.admin).designer_duplicate(wf.id)
        self.assertEqual(
            self.Def.browse(d1['workflow']['id']).code, 'DUP2.WF-COPY')
        self.assertEqual(
            self.Def.browse(d2['workflow']['id']).code, 'DUP2.WF-COPY2')

    def test_routes_configured_in_builder_roundtrip(self):
        if 'beast.workflow.route' not in self.env:
            self.skipTest('beast_proc_pr (workflow routes) not installed')
        wf = self._wf('RT.WF')
        dept = self.env['hr.department'].create({'name': 'WFD Dept'})
        payload = {
            'workflow_id': wf.id,
            'vals': {'code': wf.code, 'name': wf.name,
                     'model_name': 'beast.proc.request'},
            'stages': [{'id': wf.stage_ids.id, 'code': 's1', 'name': 'S1',
                        'is_approval': False}],
            'routes': [{'id': False, 'name': 'Event route',
                        'context_type': 'event', 'department_id': dept.id,
                        'allowed_sourcing_routes': 'rfp,tender',
                        'required_doc_types': 'specification',
                        'allow_dimension_override': True, 'sequence': 10}],
        }
        self.Def.with_user(self.admin).designer_save(payload)
        route = self.env['beast.workflow.route'].search(
            [('workflow_code', '=', wf.code)])
        self.assertEqual(len(route), 1)
        self.assertEqual(route.context_type, 'event')
        self.assertEqual(route.department_id, dept)
        self.assertEqual(route.allowed_sourcing_routes, 'rfp,tender')
        self.assertTrue(route.allow_dimension_override)
        # and the builder reloads it
        data = self.Def.with_user(self.admin).designer_load(wf.id)
        self.assertEqual(len(data['routes']), 1)
        self.assertEqual(data['routes'][0]['department_id'], dept.id)

    def test_route_allowed_templates_roundtrip(self):
        if 'beast.workflow.route' not in self.env \
                or 'beast.evaluation.template' not in self.env:
            self.skipTest('routes / evaluation templates not installed')
        wf = self._wf('RT.TPL')
        tmpl = self.env['beast.evaluation.template'].create(
            {'code': 'WFD-TPL', 'name': 'WFD Tpl'})
        payload = {
            'workflow_id': wf.id,
            'vals': {'code': wf.code, 'name': wf.name,
                     'model_name': 'beast.proc.request'},
            'stages': [{'id': wf.stage_ids.id, 'code': 's1', 'name': 'S1',
                        'is_approval': False}],
            'routes': [{'id': False, 'name': 'Tpl route',
                        'context_type': 'corporate',
                        'allowed_template_ids': [tmpl.id], 'sequence': 10}],
        }
        self.Def.with_user(self.admin).designer_save(payload)
        route = self.env['beast.workflow.route'].search(
            [('workflow_code', '=', wf.code)])
        self.assertEqual(route.allowed_template_ids, tmpl)
        data = self.Def.with_user(self.admin).designer_load(wf.id)
        self.assertEqual(data['routes'][0]['allowed_template_ids'], [tmpl.id])
        self.assertTrue(data['has_templates'])

    def test_stage_entry_notifications_roundtrip(self):
        wf = self._wf('NT.WF')
        role = self.env.ref('beast_proc_core.group_beast_user')
        payload = {
            'workflow_id': wf.id,
            'vals': {'code': wf.code, 'name': wf.name,
                     'model_name': 'beast.proc.request'},
            'stages': [{'id': wf.stage_ids.id, 'code': 's1', 'name': 'S1',
                        'is_approval': False}],
            'notifications': [{'id': False, 'stage_code': 's1',
                               'channel': 'email', 'recipient_mode': 'role',
                               'role_group_id': role.id, 'active': True}],
        }
        self.Def.with_user(self.admin).designer_save(payload)
        rule = self.env['beast.notification.rule'].search(
            [('trigger_code', '=', 'WF-ENTER:s1')])
        self.assertEqual(len(rule), 1)
        self.assertEqual(rule.channel, 'email')
        self.assertEqual(rule.recipient_mode, 'role')
        self.assertEqual(rule.role_group_id, role)
        self.assertEqual(rule.model_name, 'beast.proc.request')
        # reloads under the stage
        data = self.Def.with_user(self.admin).designer_load(wf.id)
        self.assertEqual(len(data['notifications']), 1)
        self.assertEqual(data['notifications'][0]['stage_code'], 's1')
        # deletion round-trip
        payload['notifications'] = []
        payload['deleted_notif_ids'] = [rule.id]
        self.Def.with_user(self.admin).designer_save(payload)
        self.assertFalse(rule.exists())
