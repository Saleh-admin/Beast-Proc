# -*- coding: utf-8 -*-
"""Dimension refresh semantics (live finding: 'change the default,
click refresh, whatever I set should apply'): a level whose current
value still EQUALS the previous snapshot's rule default is derived
state and follows the changed GL Account Defaults; a value the user
picked (different from the old default) is never touched."""
import json
from unittest.mock import patch

from odoo.tests.common import TransactionCase, tagged

FIELD = 'analytic_account_ids_level_1'


@tagged('post_install', '-at_install', 'beast_proc')
class TestDimensionRefresh(TransactionCase):

    def setUp(self):
        super().setUp()
        env = self.env
        AA = env['account.analytic.account'].sudo()
        self.aa_old = AA.create({'name': 'FD Old Default'})
        self.aa_new = AA.create({'name': 'FD New Default'})
        self.aa_user = AA.create({'name': 'FD User Choice'})
        self.pr = env['beast.proc.request'].sudo().create(
            {'context_type': 'corporate'})
        self.line = env['beast.proc.request.line'].sudo().create({
            'request_id': self.pr.id, 'name': 'refresh line',
            'quantity': 1.0, 'price_estimate': 10.0})

    def _spec(self, default):
        return {1: {'label': 'Dept', 'field': FIELD, 'visible': True,
                    'mandatory': False, 'default': default,
                    'domain': None, 'applicable': True}}

    def _snapshot(self, default):
        self.line.sudo().write({'dimension_rules_snapshot': json.dumps(
            self._spec(default), default=str)})

    def _refresh(self, new_default):
        Rule = type(self.env['beast.fd.rule'])
        with patch.object(Rule, 'resolve_line',
                          return_value=self._spec(new_default)):
            self.line._resolve_and_apply_dimensions(
                'corporate', None, refresh_defaults=True)

    def test_derived_value_follows_changed_default(self):
        self.line.sudo().write({FIELD: self.aa_old.id})
        self._snapshot(self.aa_old.id)
        self._refresh(self.aa_new.id)
        self.assertEqual(self.line[FIELD], self.aa_new,
                         'a value still equal to the OLD default is '
                         'derived state — it follows the new default')

    def test_user_choice_never_touched(self):
        self.line.sudo().write({FIELD: self.aa_user.id})
        self._snapshot(self.aa_old.id)
        self._refresh(self.aa_new.id)
        self.assertEqual(self.line[FIELD], self.aa_user,
                         'a user-picked value never silently changes')

    def test_without_refresh_flag_defaults_stay_fill_empty(self):
        self.line.sudo().write({FIELD: self.aa_old.id})
        self._snapshot(self.aa_old.id)
        Rule = type(self.env['beast.fd.rule'])
        with patch.object(Rule, 'resolve_line',
                          return_value=self._spec(self.aa_new.id)):
            self.line._resolve_and_apply_dimensions('corporate', None)
        self.assertEqual(self.line[FIELD], self.aa_old,
                         'the plain path stays fill-empty only')
