# -*- coding: utf-8 -*-
"""T-code registry (Ticket §18.1, Spec v3 D6/§3).

Canonical transaction codes (ZHOME … ZMOF01) mapping to window actions with
group-gated access. Surfaced by the command palette in ``beast_proc_theme``.
Access is enforced at the route level: resolving a code the user's groups do
not allow is refused (and, from Phase 2 on, audit-logged).

Actions are referenced by XML id and resolved lazily: codes whose screens are
built in later phases resolve to an honest "not yet available in this build"
message (Build Prompt directive 9: every button real or labeled).
"""
from odoo import api, fields, models, _


class BeastTcode(models.Model):
    _name = 'beast.tcode'
    _description = 'BEAST PROC Transaction Code'
    _order = 'sequence, code'

    code = fields.Char(required=True, index=True)
    name = fields.Char(required=True, help="Screen / workbench name.")
    description = fields.Text()
    sequence = fields.Integer(default=10)
    action_xmlid = fields.Char(
        string='Action XML ID',
        help="XML id of the ir.actions.* record this code opens. Resolved lazily so codes "
             "for later-phase screens can be seeded up front.")
    group_ids = fields.Many2many(
        'res.groups', 'beast_tcode_group_rel', 'tcode_id', 'group_id',
        string='Allowed Groups',
        help="Groups allowed to execute this code. Empty = any BEAST PROC user.")
    active = fields.Boolean(default=True)

    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'T-code must be unique.'),
    ]

    @api.model
    def create(self, vals):
        if vals.get('code'):
            vals['code'] = vals['code'].strip().upper()
        return super().create(vals)

    def write(self, vals):
        if vals.get('code'):
            vals['code'] = vals['code'].strip().upper()
        return super().write(vals)

    def _user_allowed(self, user=None):
        self.ensure_one()
        user = user or self.env.user
        if not self.group_ids:
            return user.has_group('beast_proc_core.group_beast_user')
        return bool(self.group_ids & user.groups_id)

    @api.model
    def resolve_code(self, code):
        """Resolve a typed T-code for the command palette.

        Returns ``{'action': <action dict>}`` or ``{'error': <message>}``.
        Never raises: the palette shows the message as a notification.
        The registry lookup runs as sudo — the rows are not sensitive and
        access is enforced by ``_user_allowed`` (group gate), so even users
        without model read rights get the honest refusal message instead of
        an AccessError.
        """
        code = (code or '').strip().upper()
        tcode = self.sudo().search([('code', '=', code)], limit=1)
        if not tcode:
            return {'error': _('Unknown T-code %s.') % code}
        if not tcode._user_allowed():
            tcode._log_security_refusal()
            return {'error': _(
                'BEAST PROC Error BP-SEC-001 — you are not authorized to '
                'execute %s — %s. The attempt has been security-audited. '
                'Ask an administrator for the role that grants this screen '
                '(ZROL01).') % (tcode.code, tcode.name)}
        action = tcode.action_xmlid and self.env.ref(tcode.action_xmlid, raise_if_not_found=False)
        if not action:
            return {'error': _('%s — %s is not yet available in this build.') % (tcode.code, tcode.name)}
        return {'action': action.sudo().read()[0]}

    def _log_security_refusal(self):
        """BP-SEC-001 (merge plan 1.5): every refused screen access leaves
        a SEC audit event — savepoint-wrapped so the refusal message never
        turns into a crash of its own."""
        self.ensure_one()
        try:
            with self.env.cr.savepoint():
                self.env['beast.audit.event'].sudo().log(
                    self._name, self.id, 'BP-SEC-001',
                    reason=_('Unauthorized access attempt: %s (%s) by %s '
                             '[uid %s]') % (self.code, self.name,
                                            self.env.user.name,
                                            self.env.uid),
                    guardian_flag=True)
        except Exception:  # noqa: BLE001 — auditing must never mask the
            pass           # refusal itself

    def action_open(self):
        """Launchpad card click: open the screen behind this T-code (same
        server-side gating as the palette)."""
        self.ensure_one()
        result = self.resolve_code(self.code)
        if result.get('error'):
            self.env['beast.error.code'].raise_error(
                'APR-001', reason=result['error'],
                required_action=_('Ask an administrator for the role that '
                                  'grants this screen (ZROL01).'))
        return result['action']

    @api.model
    def open_my_launchpad(self):
        """One page per user: every screen their roles allow, as cards."""
        allowed = self.sudo().search([]).filtered(
            lambda t: t._user_allowed() and t.action_xmlid
            and self.env.ref(t.action_xmlid, raise_if_not_found=False))
        return {
            'type': 'ir.actions.act_window',
            'name': _('My Launchpad'),
            'res_model': 'beast.tcode',
            'view_mode': 'kanban',
            'domain': [('id', 'in', allowed.ids)],
            'context': {'create': False, 'edit': False, 'delete': False},
            'help': _('<p class="o_view_nocontent_smiling_face">No screens '
                      'yet</p><p>Ask an administrator for a role assignment '
                      '(ZROL01) — every screen your roles allow appears '
                      'here.</p>'),
        }

    @api.model
    def search_codes(self, term, limit=8):
        """Type-ahead search for the palette (code or name). Sudo lookup,
        per-row group filtering — same access model as resolve_code."""
        domain = ['|', ('code', 'ilike', term or ''), ('name', 'ilike', term or '')]
        return [
            {'code': t.code, 'name': t.name}
            for t in self.sudo().search(domain, limit=limit)
            if t._user_allowed()
        ]
