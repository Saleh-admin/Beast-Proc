# -*- coding: utf-8 -*-
"""BEAST PROC error-message standard (Ticket §18.3, Spec v3 §3).

Every blocking validation raised by BEAST PROC uses the fixed format:

    BEAST PROC Error <Domain-Code> — <Title>
    Reason: ...
    Required Action: ...
    Owner: ...
    Reference: ...

Codes are configuration (seeded, extensible by administrators) — never
hardcoded strings scattered through the code. Errors subclass ``UserError``
so they remain catchable by the existing ``wt_crash_manager`` (register
R-015: no bare exceptions).
"""
from odoo import api, fields, models, _
from odoo.exceptions import UserError


class BeastProcError(UserError):
    """Standard-format BEAST PROC validation error (catchable, R-015)."""

    def __init__(self, msg, code=None):
        self.beast_code = code
        super().__init__(msg)


class BeastErrorCode(models.Model):
    _name = 'beast.error.code'
    _description = 'BEAST PROC Error Code'
    _order = 'code'

    code = fields.Char(required=True, index=True,
                       help="Domain-code, e.g. FD-001. Domain prefix groups related validations.")
    name = fields.Char(string='Title', required=True,
                       help="Short statement of what cannot be completed.")
    domain = fields.Char(string='Domain', compute='_compute_domain', store=True,
                         help="Prefix before the dash (BUD, COST, AA, FD, ...).")
    reason_template = fields.Text(
        string='Default Reason',
        help="Default reason text; callers may override or format with context values.")
    required_action = fields.Text(
        string='Default Required Action',
        help="What the user must do to proceed.")
    owner_role = fields.Char(
        string='Owner (Role)',
        help="The canonical role responsible for resolution. A role name, never a named user "
             "(Ticket §11.5: no named user hardcoded).")
    active = fields.Boolean(default=True)

    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'Error code must be unique.'),
    ]

    @api.depends('code')
    def _compute_domain(self):
        for rec in self:
            rec.domain = (rec.code or '').split('-')[0]

    @api.model
    def raise_error(self, code, reason=None, required_action=None, owner=None,
                    reference=None, **fmt):
        """Raise a standard-format BEAST PROC error.

        :param code: seeded domain-code (e.g. ``'FD-001'``)
        :param reason: override the seeded default reason
        :param required_action: override the seeded default action
        :param owner: override the seeded owner role
        :param reference: record/task/config-version reference shown to the user
        :param fmt: str.format() context applied to the (default) reason text
        """
        rec = self.with_context(active_test=False).search([('code', '=', code)], limit=1)
        title = rec.name or _('Action cannot be completed')
        reason = reason or rec.reason_template or ''
        if fmt:
            try:
                reason = reason.format(**fmt)
            except (KeyError, IndexError):
                pass  # keep the unformatted reason rather than masking the real error
        parts = [
            _('BEAST PROC Error %s — %s') % (code, title),
            _('Reason: %s') % reason,
            _('Required Action: %s') % (required_action or rec.required_action or ''),
            _('Owner: %s') % (owner or rec.owner_role or ''),
        ]
        if reference:
            parts.append(_('Reference: %s') % reference)
        raise BeastProcError('\n'.join(parts), code=code)
