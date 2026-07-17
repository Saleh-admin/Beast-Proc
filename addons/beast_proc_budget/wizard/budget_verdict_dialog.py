# -*- coding: utf-8 -*-
"""Readable budget popups.

``beast.budget.verdict.dialog`` replaces the plain-text toast the Budget
Validation Engine used to answer with: a real modal with a color-coded
banner, one row per check (status chip + message), and the amount line.
The full machine detail stays on the transaction's Budget Validation tab —
this dialog is the human-readable verdict.
"""
from odoo import api, fields, models, _
from odoo.tools import html_escape as esc

#: status → (chip background, chip text, banner background, banner border)
STATUS_COLORS = {
    'pass':     ('#d4edda', '#155724'),
    'skipped':  ('#e2e3e5', '#41464b'),
    'info':     ('#cce5ff', '#004085'),
    'warning':  ('#fff3cd', '#856404'),
    'rebudget': ('#f8d7da', '#721c24'),
    'fail':     ('#f8d7da', '#721c24'),
}

STATUS_LABELS = {
    'pass': 'PASS', 'skipped': 'SKIPPED', 'info': 'INFO',
    'warning': 'WARNING', 'rebudget': 'REBUDGET', 'fail': 'FAIL',
}


def status_chip(status, label=None):
    """A small inline-styled status chip — inline styles only, so the HTML
    reads well anywhere (dialog, tab, mail) without external CSS."""
    bg, fg = STATUS_COLORS.get(status, STATUS_COLORS['skipped'])
    return ('<span style="display:inline-block;padding:1px 10px;'
            'border-radius:10px;font-size:11px;font-weight:600;'
            'letter-spacing:.4px;background:%s;color:%s;white-space:nowrap;">'
            '%s</span>') % (bg, fg, esc(label or STATUS_LABELS.get(
                status, status.upper())))


class BeastBudgetVerdictDialog(models.TransientModel):
    _name = 'beast.budget.verdict.dialog'
    _description = 'BEAST PROC Budget Verdict Dialog'

    status = fields.Selection([
        ('pass', 'Pass'), ('info', 'Info'), ('warning', 'Warning'),
        ('rebudget', 'Rebudget Required'), ('fail', 'Fail')], readonly=True)
    verdict_html = fields.Html(readonly=True, sanitize=False)

    @api.model
    def open_for(self, result, reference=None):
        """Build the dialog from a Budget Validation Engine result dict
        ({'status', 'amount', 'currency', 'checks': [{'name', 'status',
        'message'}, ...]}) and return the window action."""
        status = result.get('status') or 'info'
        bg, fg = STATUS_COLORS.get(status, STATUS_COLORS['info'])
        headline = {
            'pass': _('All checks passed — the amount is validated against '
                      'the located budget.'),
            'info': _('Validated with remarks — read the notes below.'),
            'warning': _('Validated with warnings — FP&A attention needed.'),
            'rebudget': _('Budget does not cover this request — rebudget '
                          'or transfer before it can proceed.'),
            'fail': _('Validation failed — the blocking checks below must '
                      'be resolved.'),
        }.get(status, '')
        rows = []
        for check in result.get('checks') or []:
            rows.append(
                '<tr>'
                '<td style="padding:6px 10px;white-space:nowrap;'
                'vertical-align:top;">%s</td>'
                '<td style="padding:6px 10px;font-weight:600;'
                'vertical-align:top;white-space:nowrap;">%s</td>'
                '<td style="padding:6px 10px;color:#374151;">%s</td>'
                '</tr>' % (status_chip(check.get('status') or 'skipped'),
                           esc(check.get('name') or ''),
                           esc(check.get('message') or '')))
        html = (
            '<div style="border-left:5px solid %(fg)s;background:%(bg)s;'
            'padding:12px 16px;border-radius:4px;margin-bottom:12px;">'
            '<div style="font-size:15px;font-weight:700;color:%(fg)s;">'
            'Budget Validation — %(status)s</div>'
            '<div style="color:%(fg)s;margin-top:2px;">%(headline)s</div>'
            '<div style="margin-top:6px;color:%(fg)s;">'
            '%(ref)sAmount checked: <b>%(currency)s %(amount)s</b></div>'
            '</div>'
            '<table style="width:100%%;border-collapse:collapse;'
            'background:#fff;border:1px solid #e5e7eb;border-radius:4px;">'
            '<tbody>%(rows)s</tbody></table>'
        ) % {
            'fg': fg, 'bg': bg,
            'status': esc(STATUS_LABELS.get(status, status.upper())),
            'headline': esc(headline),
            'ref': reference and ('%s &nbsp;·&nbsp; ' % esc(reference)) or '',
            'currency': esc(result.get('currency') or ''),
            'amount': '{:,.2f}'.format(result.get('amount') or 0.0),
            'rows': ''.join(rows) or (
                '<tr><td style="padding:10px;color:#6b7280;">%s</td></tr>'
                % esc(_('No checks ran for this checkpoint.'))),
        }
        dialog = self.create({'status': status
                              if status in dict(self._fields['status']
                                                .selection) else 'info',
                              'verdict_html': html})
        return {
            'type': 'ir.actions.act_window',
            'name': _('Budget Validation'),
            'res_model': self._name,
            'res_id': dialog.id,
            'view_mode': 'form',
            'target': 'new',
        }
