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

#: §10.3 (TOTAL_AGREED): the six responsibility states — only
#: MDLBEAST-provided (and subcontracted-on-our-account) resources enter
#: MDLBEAST operational cost; supplier-provided/included stay zero
#: (never double-counted); unresolved blocks completion.
RESPONSIBILITIES = [
    ('mdlbeast', 'MDLBEAST-provided'),
    ('vendor_included', 'Included in supplier commercial price'),
    ('vendor_separate', 'Supplier-provided'),
    ('subcontracted', 'Third-party / subcontracted'),
    ('excluded', 'Excluded from scope'),
    ('not_required', 'Not applicable'),
    ('unsure', 'Unresolved'),
]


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
    # §10.3 responsibility-aware derivation (P2.2 — retires the
    # hardcoded 'mdlbeast'): resolution order is row column → section
    # gate answer → this configured default.
    responsibility = fields.Selection(
        RESPONSIBILITIES, default='mdlbeast', required=True,
        string='Default Responsibility',
        help="Who provides the derived resource when neither a row "
             "column nor the section's responsibility gate says "
             "otherwise. Only MDLBEAST-provided / subcontracted lines "
             "carry internal cost.")
    responsibility_column_hint = fields.Char(
        help="Optional: substring of a table COLUMN whose row value "
             "states the responsibility (e.g. 'Responsibility'). "
             "Values containing 'beast' resolve MDLBEAST; 'includ' "
             "resolves included-in-price; 'vendor'/'supplier' resolve "
             "supplier-provided; anything else is UNRESOLVED and "
             "blocks completion.")
    responsibility_gate_hint = fields.Char(
        help="Optional: substring of a yes/no question in the SAME "
             "section whose answer decides responsibility (e.g. 'Will "
             "the Supplier provide'): yes = supplier-provided, "
             "no = MDLBEAST, unsure = unresolved.")

    def resolve_responsibility(self, response, row=None):
        """§10.3: the derived line's responsibility — row column first,
        then the section gate answer, then the configured default."""
        self.ensure_one()
        hint = (self.responsibility_column_hint or '').strip().lower()
        if hint and row:
            column = next((c for c in row if hint in c.lower()), None)
            if column:
                value = (row.get(column) or '').strip().lower()
                if not value:
                    return 'unsure'
                if 'beast' in value:
                    return 'mdlbeast'
                if 'includ' in value:
                    return 'vendor_included'
                if 'vendor' in value or 'supplier' in value:
                    return 'vendor_separate'
                return 'unsure'
        gate = (self.responsibility_gate_hint or '').strip().lower()
        if gate and response:
            answer = response.answer_ids.filtered(
                lambda a: a.question_id.section_id.code
                == self.section_code
                and gate in (a.question_id.name or '').lower())[:1]
            if answer:
                value = (answer.value_text or '').strip().lower()
                if value == 'yes':
                    return 'vendor_separate'
                if value == 'no':
                    return 'mdlbeast'
                return 'unsure'
        return self.responsibility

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
