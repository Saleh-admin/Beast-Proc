# -*- coding: utf-8 -*-
"""R5.2 — quantity-driver mappings (estimation spec §6.4).

A driver maps ONE vendor fact shape to ONE proposed resource using the
safe patterns only: a count source (a typed scalar question or a table
column) times an optional day source (a table date pair, a fixed count,
or the event operational window). No formula language — the whole
derivation vocabulary is these fields.
"""
from datetime import date

from odoo import fields, models


class BeastEstimationDriver(models.Model):
    _name = 'beast.estimation.driver'
    _description = 'BEAST PROC Quantity Driver Mapping'
    _order = 'section_code, id'

    name = fields.Char(required=True)
    section_code = fields.Char(
        required=True, index=True,
        help="The addendum section whose answers this driver reads.")
    resource_id = fields.Many2one(
        'beast.operational.resource', required=True, ondelete='restrict')
    question_hint = fields.Char(
        required=True,
        help="Substring of the question prompt (scalar questions) or "
             "the table column name (repeatable rows) the COUNT comes "
             "from.")
    days_mode = fields.Selection([
        ('none', 'No day factor'),
        ('column_pair', 'Table date pair'),
        ('event_window', 'Event operational window'),
        ('fixed', 'Fixed number of days'),
    ], default='none', required=True)
    days_from_column = fields.Char(
        help="Table column holding the start date (column_pair mode).")
    days_to_column = fields.Char(
        help="Table column holding the end date (column_pair mode).")
    days_fixed = fields.Float()
    active = fields.Boolean(default=True)

    # ------------------------------------------------------------------
    def _days_for(self, row, event):
        """The day factor per mode — inclusive date ranges."""
        self.ensure_one()
        if self.days_mode == 'none':
            return 1.0, ''
        if self.days_mode == 'fixed':
            return self.days_fixed or 1.0, '%g fixed days' % (
                self.days_fixed or 1.0)
        if self.days_mode == 'column_pair' and row:
            start = self._parse_date(row.get(self.days_from_column))
            end = self._parse_date(row.get(self.days_to_column))
            if start and end and end >= start:
                days = (end - start).days + 1
                return float(days), '%s → %s = %d days' % (start, end,
                                                           days)
            return None, 'unreadable date pair'
        if self.days_mode == 'event_window' and event:
            start = event.preprod_date_start or event.live_date_start \
                or event.date_start
            end = event.loadout_date_end or event.live_date_end \
                or event.date_end
            if start and end and end >= start:
                days = (end - start).days + 1
                return float(days), 'event window %s → %s = %d days' % (
                    start, end, days)
            return None, 'event window dates incomplete'
        return None, 'day factor unresolved'

    @staticmethod
    def _parse_date(value):
        if isinstance(value, date):
            return value
        try:
            return fields.Date.to_date(str(value)[:10])
        except Exception:
            return None

    @staticmethod
    def _parse_number(value):
        try:
            return float(str(value).replace(',', '').strip())
        except (TypeError, ValueError):
            return None
