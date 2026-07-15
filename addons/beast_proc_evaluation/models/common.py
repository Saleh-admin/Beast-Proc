# -*- coding: utf-8 -*-
"""Shared guard helpers for the evaluation & committee module."""
from odoo import _


def assert_group(env, group_xmlid, what, owner, reference=None):
    """APR-001 unless the acting user carries the required role group.

    BEAST administrators and superuser (``env.su`` — test fixtures) are
    exempt, mirroring the sanctioned ``_assert_group`` pattern of
    ``beast.tender.event``.
    """
    if (env.su
            or env.user.has_group('beast_proc_core.group_beast_admin')
            or env.user.has_group(group_xmlid)):
        return
    env['beast.error.code'].raise_error(
        'APR-001',
        reason=_('%s requires the %s role.') % (what, owner),
        required_action=_('Route the action to the %s.') % owner,
        owner=owner,
        reference=reference)
