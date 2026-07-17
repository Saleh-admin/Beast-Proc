# -*- coding: utf-8 -*-
"""Phase 1 foundation tests (executed post-install, see docs/TESTPLAN.md)."""
import base64

from odoo.tests.common import TransactionCase, tagged

from ..models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestErrorStandard(TransactionCase):

    def test_seeded_codes_present(self):
        """All 11 canonical domain codes are seeded (Build Prompt Phase 1)."""
        expected = {'BUD-001', 'COST-001', 'AA-001', 'FD-001', 'DEPT-001', 'CTR-001',
                    'ATT-001', 'APR-001', 'TND-001', 'QUO-001', 'THR-001'}
        found = set(self.env['beast.error.code'].search([]).mapped('code'))
        self.assertTrue(expected <= found, 'Missing seeded codes: %s' % (expected - found))

    def test_raise_error_format(self):
        """Errors follow: BEAST PROC Error <Code> — Reason / Required Action / Owner."""
        with self.assertRaises(BeastProcError) as cm:
            self.env['beast.error.code'].raise_error(
                'FD-001', reference='PR/2026/00001', dimension='Cost Center')
        msg = str(cm.exception)
        self.assertIn('BEAST PROC Error FD-001', msg)
        self.assertIn('Reason:', msg)
        self.assertIn('Cost Center', msg)  # format-context substitution
        self.assertIn('Required Action:', msg)
        self.assertIn('Owner:', msg)
        self.assertIn('Reference: PR/2026/00001', msg)
        self.assertEqual(cm.exception.beast_code, 'FD-001')

    def test_error_is_catchable(self):
        """R-015: BEAST errors subclass UserError so wt_crash_manager can catch them."""
        from odoo.exceptions import UserError
        self.assertTrue(issubclass(BeastProcError, UserError))


@tagged('post_install', '-at_install', 'beast_proc')
class TestTcodeRegistry(TransactionCase):

    def setUp(self):
        super().setUp()
        self.beast_user = self.env['res.users'].create({
            'name': 'Beast Test User',
            'login': 'beast_test_user',
            'email': 'beast_test_user@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref('beast_proc_core.group_beast_user').id])],
        })

    def test_canonical_catalogue_seeded(self):
        codes = set(self.env['beast.tcode'].search([]).mapped('code'))
        expected = {'ZHOME', 'ZMYW01', 'ZPR01', 'ZPR04', 'ZPR05', 'ZCAT01', 'ZCAT02', 'ZCAT03',
                    'ZBUD01', 'ZFUND01', 'ZSRC01', 'ZVND01', 'ZTND01', 'ZTND02', 'ZTND03',
                    'ZBID01', 'ZEVAL01', 'ZAWD01', 'ZCTR01', 'ZPO01', 'ZDEL01', 'ZGRN01',
                    'ZSCC01', 'ZSCO01', 'ZFAST01', 'ZGDN01', 'ZEXC01', 'ZBRE01', 'ZAUD01',
                    'ZREP01', 'ZRPTB01', 'ZCFG01', 'ZUSR01', 'ZROL01', 'ZWF01', 'ZAPR01',
                    'ZSOD01', 'ZSLA01', 'ZPOL01', 'ZMOF01'}
        self.assertTrue(expected <= codes, 'Missing T-codes: %s' % (expected - codes))

    def test_unknown_code(self):
        result = self.env['beast.tcode'].with_user(self.beast_user).resolve_code('ZNOPE99')
        self.assertIn('error', result)

    def test_unbuilt_screen_answers_honestly(self):
        """Directive 9: a seeded code whose action is not yet built must answer,
        not dead-end. (All 40 canonical screens now exist, so an artificial
        unresolvable code stands in for the not-yet-built case.)"""
        self.env['beast.tcode'].create({
            'code': 'ZFUTURE9', 'name': 'Future Screen',
            'action_xmlid': 'beast_proc_core.action_does_not_exist_yet',
        })
        result = self.env['beast.tcode'].with_user(self.beast_user).resolve_code('zfuture9')
        self.assertIn('error', result)
        self.assertIn('not yet available', result['error'])

    def test_built_screen_resolves(self):
        """Counterpart: a built canonical screen resolves to its action."""
        result = self.env['beast.tcode'].with_user(self.beast_user).resolve_code('zpr01')
        self.assertIn('action', result)
        self.assertEqual(result['action']['type'], 'ir.actions.act_window')

    def test_group_gate(self):
        """A code restricted to a group the user lacks is refused."""
        gated_group = self.env['res.groups'].create({'name': 'Beast Gate Test'})
        self.env['beast.tcode'].create({
            'code': 'ZGATE99', 'name': 'Gate Test',
            'group_ids': [(6, 0, [gated_group.id])],
        })
        result = self.env['beast.tcode'].with_user(self.beast_user).resolve_code('ZGATE99')
        self.assertIn('error', result)
        self.assertIn('not authorized', result['error'])
        # merge plan 1.5: the refusal is a SECURITY EVENT — BP-SEC-001
        # named in the message, guardian-flagged audit row written
        self.assertIn('BP-SEC-001', result['error'])
        gated = self.env['beast.tcode'].sudo().search(
            [('code', '=', 'ZGATE99')], limit=1)
        audit = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'beast.tcode'), ('res_id', '=', gated.id),
            ('action_code', '=', 'BP-SEC-001')])
        self.assertTrue(audit)
        self.assertTrue(audit.guardian_flag)
        self.assertIn(self.beast_user.name, audit.reason)
        # after granting the group, resolution proceeds past the gate
        self.beast_user.groups_id = [(4, gated_group.id)]
        result = self.env['beast.tcode'].with_user(self.beast_user).resolve_code('ZGATE99')
        self.assertIn('error', result)  # no action configured
        self.assertIn('not yet available', result['error'])

    def test_non_beast_user_refused(self):
        plain_user = self.env['res.users'].create({
            'name': 'Plain User', 'login': 'beast_plain_user', 'email': 'beast_plain_user@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id])],
        })
        result = self.env['beast.tcode'].with_user(plain_user).resolve_code('ZHOME')
        self.assertIn('error', result)


@tagged('post_install', '-at_install', 'beast_proc')
class TestControlledDocuments(TransactionCase):

    def _make_attachment(self, content=b'beast test payload', name='test.txt'):
        return self.env['ir.attachment'].create({
            'name': name,
            'datas': base64.b64encode(content),
        })

    def test_hash_and_reference(self):
        att = self._make_attachment()
        doc = self.env['beast.document'].create({
            'name': 'Test Doc', 'attachment_id': att.id,
        })
        self.assertTrue(doc.reference.startswith('BDOC/'))
        import hashlib
        self.assertEqual(doc.sha256, hashlib.sha256(b'beast test payload').hexdigest())

    def test_version_chain(self):
        att1 = self._make_attachment(b'v1')
        att2 = self._make_attachment(b'v2', 'test2.txt')
        doc = self.env['beast.document'].create({'name': 'Doc', 'attachment_id': att1.id})
        new = doc.action_new_version(att2.id)
        self.assertEqual(new.version, 2)
        self.assertEqual(new.prev_version_id, doc)
        self.assertTrue(new.is_current)
        self.assertFalse(doc.is_current)

    def test_stage_lock_blocks_silent_edit(self):
        att = self._make_attachment()
        doc = self.env['beast.document'].create({
            'name': 'Locked Doc', 'attachment_id': att.id, 'stage_locked': True,
        })
        with self.assertRaises(BeastProcError):
            doc.write({'attachment_id': self._make_attachment(b'sneaky').id})
        # non-content metadata stays editable
        doc.write({'notes': 'annotation'})

    def test_access_log_append_only(self):
        att = self._make_attachment()
        doc = self.env['beast.document'].create({'name': 'Doc', 'attachment_id': att.id})
        doc.log_access('download', 'unit test')
        entry = doc.access_ids
        self.assertEqual(len(entry), 1)
        with self.assertRaises(BeastProcError):
            entry.write({'detail': 'tampered'})
        with self.assertRaises(BeastProcError):
            entry.unlink()
