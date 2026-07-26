# -*- coding: utf-8 -*-
"""Dimension reconciliation report (Spec v3 §5.5 — THE Finance control).

Compares the ten analytic dimension levels
(``analytic_account_ids_level_1..10`` — Many2one despite the plural
naming, R-001) between confirmed BEAST purchase order lines and their
posted vendor-bill journal lines (``account.move.line.purchase_line_id``,
standard purchase link). Every divergence becomes one result line; a
clean run produces ZERO rows (E2E assertion T-DIM-1). Each run is
audited ``FD-RECONCILE`` with the counts.
"""
from odoo import api, fields, models, _

DIMENSION_LEVELS = list(range(1, 11))


class BeastDimensionReconciliationWizard(models.TransientModel):
    _name = 'beast.dimension.reconciliation.wizard'
    _description = 'BEAST Dimension Reconciliation (PO vs JE)'

    date_from = fields.Date(
        help="Only purchase orders confirmed on/after this date.")
    date_to = fields.Date(
        help="Only purchase orders confirmed on/before this date.")
    company_id = fields.Many2one(
        'res.company', required=True,
        default=lambda self: self.env.company)
    po_filter_id = fields.Many2one(
        'purchase.order', string='Single Purchase Order',
        help="Optional: reconcile one purchase order only.")
    line_ids = fields.One2many(
        'beast.dimension.reconciliation.line', 'wizard_id',
        string='Divergences', readonly=True)
    executed = fields.Boolean(readonly=True)
    po_line_count = fields.Integer(
        string='PO Lines Compared', readonly=True)
    move_line_count = fields.Integer(
        string='JE Lines Compared', readonly=True)
    divergence_count = fields.Integer(
        string='Divergences', readonly=True)

    # ------------------------------------------------------------------
    # Compare helper (unit-testable with new() records)
    # ------------------------------------------------------------------
    @api.model
    def _applicable_levels(self, po_line):
        """The levels the canonical schema makes APPLICABLE for the PO
        line's approved GL (corrective handoff B4) — comparing
        non-applicable levels only produces noise. Without an approved
        GL (or the resolver), all 10 levels compare as before."""
        gl = getattr(po_line, 'beast_gl_account_id', False)
        if not gl or 'beast.fd.rule' not in self.env:
            return DIMENSION_LEVELS
        schema = self.env['beast.fd.rule'].resolve_schema(
            company=po_line.company_id, gl_account=gl)
        applicable = [lvl for lvl, spec in schema['dimensions'].items()
                      if spec['applicable']]
        return applicable or DIMENSION_LEVELS

    @api.model
    def _compare_lines(self, po_line, move_lines):
        """Compare the schema-applicable dimension levels of one PO line
        against each of its journal entry lines.

        :return: list of dicts {move_line, level_index, po_value, je_value}
                 — one per divergent level per move line.
        """
        diffs = []
        levels = self._applicable_levels(po_line)
        for move_line in move_lines:
            for level in levels:
                fname = 'analytic_account_ids_level_%d' % level
                po_val = getattr(po_line, fname, False)
                je_val = getattr(move_line, fname, False)
                po_id = po_val.id if po_val else False
                je_id = je_val.id if je_val else False
                if po_id != je_id:
                    diffs.append({
                        'move_line': move_line,
                        'level_index': level,
                        'po_value': po_val.display_name if po_val else '',
                        'je_value': je_val.display_name if je_val else '',
                    })
        return diffs

    # ------------------------------------------------------------------
    # Run
    # ------------------------------------------------------------------
    def _candidate_orders(self):
        self.ensure_one()
        if self.po_filter_id:
            return self.po_filter_id
        Order = self.env['purchase.order']
        base_domain = [('state', 'in', ('purchase', 'done')),
                       ('company_id', '=', self.company_id.id)]
        if self.date_from:
            base_domain.append(('date_order', '>=',
                                fields.Datetime.to_string(
                                    fields.Datetime.to_datetime(
                                        self.date_from))))
        if self.date_to:
            base_domain.append(('date_order', '<=', '%s 23:59:59'
                                % fields.Date.to_string(self.date_to)))
        orders = Order.search(
            base_domain + [('beast_po_control_id', '!=', False)])
        if not orders:
            # No BEAST-governed POs (fresh landscape) — reconcile all
            # confirmed POs so Finance still gets the control.
            orders = Order.search(base_domain)
        return orders

    def action_run(self):
        self.ensure_one()
        self.line_ids.unlink()
        MoveLine = self.env['account.move.line']
        po_lines = self._candidate_orders().mapped('order_line')
        vals_list = []
        po_line_count = move_line_count = 0
        for po_line in po_lines:
            move_lines = MoveLine.search([
                ('purchase_line_id', '=', po_line.id),
                ('move_id.state', '=', 'posted'),
                ('move_id.move_type', 'in', ('in_invoice', 'in_refund')),
            ])
            if not move_lines:
                continue
            po_line_count += 1
            move_line_count += len(move_lines)
            for diff in self._compare_lines(po_line, move_lines):
                move_line = diff['move_line']
                vals_list.append({
                    'wizard_id': self.id,
                    'po_line_ref': '%s / %s' % (
                        po_line.order_id.name,
                        (po_line.name or '')[:64]),
                    'move_line_ref': '%s / %s' % (
                        move_line.move_id.name,
                        (move_line.name or '')[:64]),
                    'level_index': diff['level_index'],
                    'po_value': diff['po_value'],
                    'je_value': diff['je_value'],
                })
        if vals_list:
            self.env['beast.dimension.reconciliation.line'].create(vals_list)
        self.write({
            'executed': True,
            'po_line_count': po_line_count,
            'move_line_count': move_line_count,
            'divergence_count': len(vals_list),
        })
        self.env['beast.audit.event'].log(
            self._name, self.id, 'FD-RECONCILE',
            reason=_('Dimension reconciliation: %d PO lines vs %d JE lines '
                     'compared, %d divergence(s).')
                   % (po_line_count, move_line_count, len(vals_list)),
            new_value='divergences=%d' % len(vals_list),
            guardian_flag=bool(vals_list))
        return {
            'type': 'ir.actions.act_window',
            'name': _('Dimension Reconciliation Result'),
            'res_model': self._name,
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }


class BeastDimensionReconciliationLine(models.TransientModel):
    _name = 'beast.dimension.reconciliation.line'
    _description = 'BEAST Dimension Reconciliation Divergence'
    _order = 'po_line_ref, level_index'

    wizard_id = fields.Many2one(
        'beast.dimension.reconciliation.wizard', required=True,
        ondelete='cascade', index=True)
    po_line_ref = fields.Char(string='PO Line', readonly=True)
    move_line_ref = fields.Char(string='JE Line', readonly=True)
    level_index = fields.Integer(string='Dimension Level', readonly=True)
    po_value = fields.Char(string='PO Dimension', readonly=True)
    je_value = fields.Char(string='JE Dimension', readonly=True)
