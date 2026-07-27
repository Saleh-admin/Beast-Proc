# -*- coding: utf-8 -*-
"""R6.1 — RFP parent lines + vendor Commercial sub-items
(requester/vendor-lines spec; ruling N1).

Every RFP parent line traces to an APPROVED PR line and snapshots its
wording and classification at release (sealed wording never mutates).
Vendor prices exist ONLY as sub-items under a parent: qty × unit price,
inheriting the parent's classification — a vendor can never reclassify
the requirement. Blank ≠ zero: every sub-item carries an explicit
pricing status, and an unanswered parent blocks cost-sheet submission.
Parent lines are the apples-to-apples comparison group across vendors.
"""
from odoo import api, fields, models, _

PRICING_STATUSES = [
    ('not_answered', 'Not answered'),
    ('priced', 'Priced'),
    ('included_elsewhere', 'Included in another line'),
    ('excluded', 'Excluded from scope'),
]


class BeastRfpParentLine(models.Model):
    _name = 'beast.rfp.parent.line'
    _description = 'BEAST PROC RFP Parent Line'
    _order = 'tender_id, sequence, id'

    tender_id = fields.Many2one(
        'beast.tender.event', required=True, ondelete='cascade',
        index=True)
    pr_line_id = fields.Many2one(
        'beast.proc.request.line', required=True, ondelete='restrict',
        index=True,
        help="The APPROVED PR line this RFP line executes — full "
             "requester-to-vendor traceability.")
    sequence = fields.Integer(default=10)
    name = fields.Char(
        required=True, readonly=True,
        help="Sealed wording snapshot from the PR line at release — "
             "never mutates.")
    spend_pool_id = fields.Many2one(
        'beast.spend.pool', readonly=True, ondelete='restrict',
        help="Classification snapshot — sub-items inherit it and can "
             "never change it.")
    quantity = fields.Float(readonly=True)
    uom_id = fields.Many2one('uom.uom', readonly=True)
    catalogue_item_id = fields.Many2one(
        related='pr_line_id.catalogue_item_id', readonly=True,
        string='Catalogue Item',
        help="The requester's cart identity: the governed catalogue "
             "item when one was picked; empty = a free-text line "
             "classified by spend pool only (provisional).")

    _sql_constraints = [
        ('pr_line_per_tender_unique', 'unique (tender_id, pr_line_id)',
         'One RFP parent line per PR line per tender.'),
    ]


class BeastTenderEventRfpLines(models.Model):
    _inherit = 'beast.tender.event'

    rfp_parent_line_ids = fields.One2many(
        'beast.rfp.parent.line', 'tender_id', string='RFP Lines')

    def action_release(self):
        self._assert_evaluation_mode_floor()
        self._generate_rfp_parent_lines()
        return super().action_release()

    def _assert_evaluation_mode_floor(self):
        """R7/P0 — the R1.8 policy floor is CONSUMED at release: every
        classified PR line's pool must allow the tender's route.
        TOTAL_AGREED gaps #1/#2: the judgement runs PER LINE with the
        line's catalogue item (item-level modes count), and the RFQ
        pass/fail floor is enforced alongside rfp/tender."""
        for rec in self:
            pr = rec.pr_id
            route = (pr.sourcing_route or '').strip() if pr else ''
            if route not in ('rfp', 'tender', 'rfq'):
                return
            lines = (rec.sourcing_case_id.package_lines()
                     if rec.sourcing_case_id else pr.line_ids)
            for line in lines:
                if line.spend_pool_id:
                    line.spend_pool_id.assert_evaluation_mode_allowed(
                        route_code=route,
                        catalogue_item=line.catalogue_item_id or None)

    def _generate_rfp_parent_lines(self):
        """Release-time snapshot: one parent line per PACKAGE line
        (§6 — the tender executes its sourcing case's line set; an
        un-scoped case still seals the whole PR), wording and
        classification sealed. Idempotent (re-release via formal
        addendum keeps the frozen set)."""
        Parent = self.env['beast.rfp.parent.line']
        for rec in self:
            if rec.rfp_parent_line_ids or not rec.pr_id:
                continue
            lines = (rec.sourcing_case_id.package_lines()
                     if rec.sourcing_case_id else rec.pr_id.line_ids)
            for seq, line in enumerate(lines, start=1):
                Parent.create({
                    'tender_id': rec.id,
                    'pr_line_id': line.id,
                    'sequence': seq * 10,
                    'name': line.name or line.description
                    or _('PR line %s') % line.id,
                    'spend_pool_id': line.spend_pool_id.id or False,
                    'quantity': line.quantity,
                    'uom_id': line.uom_id.id or False,
                })
            rec.beast_audit(
                'TND-RFP-LINES-SEAL',
                new_value=str(len(rec.rfp_parent_line_ids)),
                reason=_('%d RFP parent line(s) sealed from the approved '
                         'PR lines at release — wording and '
                         'classification frozen.')
                % len(rec.rfp_parent_line_ids))


class BeastCostLineSubItem(models.Model):
    _inherit = 'beast.cost.line'

    parent_line_id = fields.Many2one(
        'beast.rfp.parent.line', string='RFP Line', ondelete='restrict',
        index=True,
        help="The sealed RFP parent this sub-item prices. Sub-items "
             "inherit the parent's classification.")
    pricing_status = fields.Selection(
        PRICING_STATUSES, default='not_answered', required=True,
        help="Blank is NOT zero: an unanswered parent blocks "
             "submission; 'included elsewhere' and 'excluded' are "
             "explicit vendor statements.")
    vendor_defined = fields.Boolean(
        help="The vendor added this item beyond the sealed RFP lines — "
             "it routes to a governed catalogue request after close "
             "(sealed wording never mutates).")
    catalogue_request_id = fields.Many2one(
        'beast.catalogue.request', readonly=True, copy=False,
        help="The governed request created for a vendor-defined item.")

    @api.constrains('parent_line_id', 'classification_id')
    def _check_parent_classification(self):
        for line in self:
            parent_pool = line.parent_line_id.spend_pool_id
            line_pool = line.classification_id.spend_pool_id
            if line.parent_line_id and line.classification_id \
                    and parent_pool and line_pool \
                    and line_pool != parent_pool:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('sub-item "%s" carries classification "%s" '
                             'but its RFP parent is sealed as "%s" — a '
                             'vendor can never reclassify the '
                             'requirement.')
                    % (line.name, line_pool.display_name,
                       parent_pool.display_name),
                    required_action=_('Price the parent as sealed; '
                                      'raise scope questions through '
                                      'clarifications.'),
                    owner=_('Vendor'),
                    reference=line.tender_id.reference)


class BeastVendorInvitationRfp(models.Model):
    _inherit = 'beast.vendor.invitation'

    def assert_parents_answered(self):
        """Blank ≠ zero (spec): every sealed RFP parent needs at least
        one sub-item with an explicit pricing status before the cost
        sheet submits."""
        for inv in self:
            parents = inv.tender_id.rfp_parent_line_ids
            if not parents:
                continue
            answered = inv.cost_line_ids.filtered(
                lambda l: l.parent_line_id
                and l.pricing_status != 'not_answered'
            ).mapped('parent_line_id')
            missing = parents - answered
            if missing:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('%d RFP line(s) carry no explicit answer '
                             '(blank is not zero): %s')
                    % (len(missing),
                       '; '.join(missing.mapped('name'))),
                    required_action=_('Price each RFP line, or state '
                                      '"included elsewhere" / '
                                      '"excluded" explicitly.'),
                    owner=_('Vendor'),
                    reference=inv.tender_id.reference)

    def submit_cost_sheet(self, answers=None, cost_lines=None,
                          portal_identity=None):
        res = super().submit_cost_sheet(
            answers=answers, cost_lines=cost_lines,
            portal_identity=portal_identity)
        self.assert_parents_answered()
        return res


class BeastTenderComparison(models.Model):
    _inherit = 'beast.tender.event'

    def comparison_matrix(self):
        """Apples-to-apples (spec): per sealed RFP parent line, each
        vendor's explicit answer — status and priced total. Vendors
        never combine merely to simplify the UI."""
        self.ensure_one()
        matrix = []
        invitations = self.invitation_ids.filtered(
            lambda i: i.state not in ('declined', 'cancelled'))
        for parent in self.rfp_parent_line_ids:
            row = {'parent': parent, 'vendors': {}}
            for inv in invitations:
                subs = inv.cost_line_ids.filtered(
                    lambda l: l.parent_line_id == parent)
                priced = subs.filtered(
                    lambda l: l.pricing_status == 'priced')
                statuses = set(subs.mapped('pricing_status'))
                row['vendors'][inv.id] = {
                    'total': sum(priced.mapped('overall_cost')),
                    'status': (sorted(statuses)[0] if len(statuses) == 1
                               else 'mixed') if statuses
                    else 'not_answered',
                }
            matrix.append(row)
        return matrix


class BeastTenderVendorDefined(models.Model):
    _inherit = 'beast.tender.event'

    def action_catalogue_vendor_defined(self):
        """R6.2 — vendor-defined items become GOVERNED catalogue
        requests (spec: sealed wording never mutates; the vendor's
        addition routes through the catalogue approval queue instead).
        A buyer act after submissions close; idempotent."""
        Request = self.env['beast.catalogue.request']
        created = Request.browse()
        for rec in self:
            if not rec._beast_user_in_authority(
                    'beast_proc_core.group_role_buyer',
                    param_key='tender.catalogue_vendor_defined'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Cataloguing vendor-defined items requires '
                             'the Procurement Buyer role.'),
                    required_action=_('Route to the assigned buyer.'),
                    owner=_('Procurement Buyer'),
                    reference=rec.reference)
            lines = rec.invitation_ids.mapped('cost_line_ids').filtered(
                lambda l: l.vendor_defined
                and not l.catalogue_request_id)
            for line in lines:
                request = Request.create({
                    'name': line.name,
                    'requester_id': self.env.uid,
                    'justification': _(
                        'Vendor-defined item from tender %s (vendor %s'
                        '): "%s" — priced %s %s. The sealed RFP lines '
                        'never mutate; this routes the addition '
                        'through catalogue governance.')
                    % (rec.reference,
                       line.invitation_id.vendor_profile_id
                       .partner_id.name, line.name,
                       line.overall_cost, line.currency_id.name),
                })
                line.sudo().with_context(
                    beast_costsheet_submit=True).write(
                    {'catalogue_request_id': request.id})
                created |= request
            if lines:
                rec.beast_audit(
                    'TND-VENDOR-DEFINED-CATALOGUE',
                    new_value=str(len(lines)),
                    reason=_('%d vendor-defined item(s) routed to '
                             'governed catalogue requests.')
                    % len(lines))
        return created
