# -*- coding: utf-8 -*-
"""R8 — the grand financial reconciliation (master plan: request =
allocations = award/call-off = PO; exit: end-to-end totals reconcile).

One resolver reads every stage's authoritative figure and names each
difference in plain language. Closure and audit consume THIS — no
screen re-derives its own totals.
"""
from odoo import _, models


class BeastProcRequestReconciliation(models.Model):
    _inherit = 'beast.proc.request'

    def financial_reconciliation(self):
        """The end-to-end money trail of one request:

        request total → active allocation ledger → executable value
        (approved award lines + confirmed call-off commitments) →
        committed PO value. Returns the figures plus the named
        differences (empty = reconciled). Stages that do not exist yet
        (no ledger, nothing sourced) are reported, never treated as
        drift."""
        self.ensure_one()
        env = self.env
        out = {'request_total': self.amount_total, 'differences': []}

        # 1. the allocation ledger (R1) — active funding
        Allocation = env.get('beast.budget.allocation')
        if Allocation is not None:
            allocations = Allocation.search([
                ('request_id', '=', self.id),
                ('state', 'in', ('reserved', 'consumed'))])
            out['allocated'] = sum(allocations.mapped('amount'))
            out['consumed'] = sum(allocations.mapped('consumed_amount'))
            if allocations and abs(out['allocated']
                                   - self.amount_total) > 0.005:
                out['differences'].append(_(
                    'active allocations (%.2f) differ from the request '
                    'total (%.2f)') % (out['allocated'],
                                       self.amount_total))
        else:
            out['allocated'] = out['consumed'] = 0.0

        # 2. the executable value — approved awards + confirmed
        #    call-offs (both may exist on a mixed request)
        executable = 0.0
        Award = env.get('beast.award')
        if Award is not None:
            awards = Award.search([('pr_id', '=', self.id),
                                   ('state', '=', 'approved')])
            out['awarded'] = sum(
                awards.mapped('line_ids.amount')) if awards else 0.0
            executable += out['awarded']
        Calloff = env.get('beast.framework.calloff')
        if Calloff is not None:
            calloffs = Calloff.search([
                ('pr_id', '=', self.id),
                ('state', 'in', ('confirmed', 'po_created'))])
            out['calloff_committed'] = sum(
                calloffs.mapped('total_commitment'))
            executable += out['calloff_committed']
        out['executable'] = executable

        # 3. the committed PO value (the shared C3 definition)
        Control = env.get('beast.po.control')
        out['po_committed'] = (Control.committed_spend(
            [('pr_id', '=', self.id)]) if Control is not None else 0.0)
        if executable and out['po_committed']:
            tolerance = float(env['ir.config_parameter'].sudo().get_param(
                'beast_po.price_tolerance_pct', '0'))
            drift = abs(out['po_committed'] - executable) \
                / executable * 100.0
            if drift > tolerance + 1e-9:
                out['differences'].append(_(
                    'committed PO value (%.2f) drifts %.2f%% from the '
                    'executable value (%.2f) — tolerance %.2f%%')
                    % (out['po_committed'], drift, executable,
                       tolerance))

        out['reconciled'] = not out['differences']
        return out

    def action_assert_reconciled(self):
        """The closure-side gate: named differences block; a clean
        trail records the reconciliation on the audit trail."""
        for rec in self:
            result = rec.financial_reconciliation()
            if not result['reconciled']:
                self.env['beast.error.code'].raise_error(
                    'THR-001',
                    reason=_('the financial trail of %s does not '
                             'reconcile: %s')
                    % (rec.reference, '; '.join(result['differences'])),
                    required_action=_('Resolve each named difference '
                                      '(amendment, release or change '
                                      'control), then close.'),
                    owner=_('Procurement / FP&A'),
                    reference=rec.reference)
            rec.beast_audit(
                'PR-FIN-RECONCILED',
                new_value='%.2f' % result['request_total'],
                reason=_('End-to-end reconciliation clean: request '
                         '%.2f = allocations %.2f; executable %.2f; '
                         'PO committed %.2f.')
                % (result['request_total'], result['allocated'],
                   result['executable'], result['po_committed']))
        return True
