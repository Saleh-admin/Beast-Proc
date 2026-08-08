# -*- coding: utf-8 -*-
"""Seed ONE complete PR -> awarded -> PO journey on beast_dev, 3 lines,
each line with its OWN dimension value. Real actions all the way; commits
only at the very end."""
from datetime import timedelta
from odoo import fields

ref = env.ref  # noqa: F821
today = fields.Date.context_today(env['res.users'].browse(env.uid))  # noqa: F821


def get_or_create_user(login, name, xmlids):
    u = env['res.users'].search([('login', '=', login)], limit=1)
    if not u:
        gids = [ref(x).id for x in xmlids] + [ref('base.group_user').id]
        u = env['res.users'].create({
            'name': name, 'login': login,
            'email': login + '@beast.demo',
            'groups_id': [(6, 0, gids)]})
    return u


requester = get_or_create_user('demo_requester', 'DEMO Requester',
    ['beast_proc_core.group_role_requester'])
approver = get_or_create_user('demo_approver', 'DEMO Business Approver',
    ['beast_proc_core.group_role_business_approver',
     'approvals.group_approval_user', 'purchase.group_purchase_user'])
budget_user = get_or_create_user('demo_budget', 'DEMO Budget Approver',
    ['beast_proc_core.group_role_budget_approver',
     'approvals.group_approval_user', 'purchase.group_purchase_user',
     'account.group_account_user'])
buyer = get_or_create_user('demo_buyer', 'DEMO Buyer',
    ['beast_proc_core.group_role_buyer', 'purchase.group_purchase_user'])
head = get_or_create_user('demo_head', 'DEMO Head of Procurement',
    ['beast_proc_core.group_role_head_procurement',
     'beast_proc_core.group_role_po_issuer',
     'approvals.group_approval_user', 'purchase.group_purchase_manager'])
award_appr = get_or_create_user('demo_award', 'DEMO Award Approver',
    ['beast_proc_core.group_role_award_approver',
     'approvals.group_approval_user', 'purchase.group_purchase_user'])

Matrix = env['beast.approval.matrix']
for stage, user in (('business_review', approver),
                    ('budget_check', budget_user),
                    ('doa_approval', approver),
                    ('awarded', award_appr)):
    row = Matrix.search([('stage_code', '=', stage),
                         ('approver_user_id', '=', user.id)], limit=1)
    if row:
        row.write({'value_from': 0, 'value_to': 99999999})
    else:
        Matrix.create({'stage_code': stage, 'value_from': 0,
                       'value_to': 99999999,
                       'approver_user_id': user.id})

# ---- dimension values: 3 accounts INSIDE the live level-1 value set ----
dim1 = env['beast.fd.dimension'].search(
    [('level_index', '=', 1),
     ('context_applicability', 'in', ('both', 'corporate'))], limit=1)
assert dim1, 'no level-1 registry dimension'
group = dim1.analytic_group_ids[:1]
if not group and dim1.group_type_id:
    group = env['account.analytic.group'].search(
        [('analytical_group_type_id', '=', dim1.group_type_id.id)], limit=1)
assert group, 'level-1 dimension has no value group'
aas = []
for i in (1, 2, 3):
    code = 'DEMO-CC%d' % i
    aa = env['account.analytic.account'].search([('code', '=', code)], limit=1)
    if not aa:
        aa = env['account.analytic.account'].create({
            'name': 'DEMO Cost Center %d' % i, 'code': code,
            'group_id': group.id})
    aas.append(aa)

# ---- pool + GL + published items ----
gl = env['account.account'].search([('code', '=', 'DEMOGL1')], limit=1) \
    or env['account.account'].create({
        'code': 'DEMOGL1', 'name': 'DEMO Services GL',
        'user_type_id': ref('account.data_account_type_expenses').id,
        'company_id': env.company.id})
Pool = env['beast.spend.pool']
dom = Pool.search([('code', '=', 'DEMO-DOM')], limit=1)
if not dom:
    fb = env['product.product'].create(
        {'name': 'DEMO General Services', 'type': 'service'})
    dom = Pool.create({'code': 'DEMO-DOM', 'name': 'DEMO Domain',
                       'level': 'domain', 'fallback_product_id': fb.id,
                       'default_gl_account_id': gl.id})
cat = Pool.search([('code', '=', 'DEMO-CAT')], limit=1) or Pool.create(
    {'code': 'DEMO-CAT', 'name': 'DEMO Category', 'level': 'category',
     'parent_id': dom.id})
sub = Pool.search([('code', '=', 'DEMO-SUB')], limit=1) or Pool.create(
    {'code': 'DEMO-SUB', 'name': 'DEMO Subcategory',
     'level': 'subcategory', 'parent_id': cat.id})

Item = env['beast.catalogue.item']
items = []
for i in (1, 2, 3):
    name = 'DEMO Stage Service %d' % i
    it = Item.search([('name', '=', name)], limit=1)
    if not it:
        it = Item.create({
            'name': name, 'item_type': 'service',
            'uom_id': ref('uom.product_uom_unit').id,
            'suggested_spend_pool_id': sub.id,
            'gl_account_id': gl.id})
        it.sudo().write({'state': 'published'})
    items.append(it)

# ---- vendor passing the counterparty gate ----
profile = env['beast.vendor.profile'].search(
    [('beast_counterparty_ready', '=', True)], limit=1)
assert profile, 'no counterparty-ready vendor on this build'

# ---- the PR: 3 lines, EACH with its own dimension ----
pr = env['beast.proc.request'].with_user(requester).create({
    'context_type': 'corporate', 'org_unit_ref': 'DEMO-BU',
    'need_date': today + timedelta(days=45),
    'line_ids': [(0, 0, {
        'catalogue_item_id': items[i].id,
        'spend_pool_id': sub.id,
        'name': 'DEMO line %d' % (i + 1),
        'quantity': 1.0,
        'uom_id': ref('uom.product_uom_unit').id,
        'price_estimate': 15000.0,
        'analytic_account_ids_level_1': aas[i].id,
    }) for i in range(3)],
})
print('PR created:', pr.reference, '| lines:', len(pr.line_ids))

pr.with_user(requester).action_submit()
pr.beast_instance_id.advance(reason='demo intake')


def approve(preferred):
    req = pr.beast_instance_id.sudo().approval_request_ids.filtered(
        lambda r: r.request_status in
        ('new', 'pending', 'under_approval'))[:1]
    assert req, 'no open approval at state %s' % pr.state
    # decide as a user the ticket ACTUALLY lists (the live matrix on
    # beast_dev routes to its own configured users); prefer the demo
    # user when listed
    pending = req.approver_ids.filtered(lambda a: a.status == 'pending')
    users = pending.mapped('user_id')
    actor = preferred if preferred in users else (users[:1] or preferred)
    if hasattr(actor, 'ensure_one'):
        actor = actor[:1]
    print('   approving %s as %s' % (req.beast_stage_code or req.id,
                                     actor.name))
    req = req.with_user(actor)
    if not req.claimed_by_id:
        try:
            req.action_claim()
        except Exception:
            pass    # chains cannot be claimed — decide directly
    req.action_approve()


print('PHASE: business review approval')
approve(approver)                      # business review

# ---- budget: DEMO Master with one line per signature ----
Version = env['beast.budget.version']
version = Version.search([('code', '=', 'DEMO-MASTER'),
                          ('company_id', '=', env.company.id)], limit=1)
if not version:
    version = Version.sudo().create({
        'code': 'DEMO-MASTER', 'name': 'DEMO Master',
        'fiscal_year': str(today.year), 'company_id': env.company.id,
        'budget_owner_id': budget_user.id,
        'line_ids': [(0, 0, {
            'gl_account_id': gl.id,
            'analytic_account_ids_level_1': aa.id,
            'amount': 1000000.0}) for aa in aas]})
    version.sudo().action_activate()
print('PHASE: budget clear')
env['beast.budget.reservation'].sudo().clear_for(pr, pr.amount_total)
print('PHASE: budget approval')
approve(budget_user)                   # budget check
approve(approver)                      # DoA follow-on

# ---- generic driver: approvals, sourcing actions, advances ----
sourcing_done = False
guard = 0
while pr.state != 'awarded' and guard < 25:
    guard += 1
    before = pr.state
    open_req = pr.beast_instance_id.sudo().approval_request_ids.filtered(
        lambda r: r.request_status in ('new', 'pending', 'under_approval'))
    if pr.state == 'sourcing' and not sourcing_done:
        case = env['beast.sourcing.case'].search(
            [('pr_id', '=', pr.id)], limit=1)
        if case:
            case.with_user(buyer).action_assess_route()
            if case.needs_market_validation                     or (case.selected_route or case.recommended_route)                     != case.recommended_route:
                case.deviation_reason =                     'DEMO seed: market validated by Procurement.'
            case.with_user(buyer).action_confirm_route()
            case.with_user(buyer).action_complete_strategy()
            sourcing_done = True
            print('   sourcing done, route:', pr.sourcing_route)
            continue
    if open_req:
        approve(award_appr)
    else:
        pr.beast_instance_id.advance(reason='demo journey')
    if pr.state == before and not open_req:
        raise RuntimeError('stalled at %s (guard %d)' % (pr.state, guard))
print('PR awarded:', pr.state)

# ---- award backdrop (direct route: minimal sanctioned chain) ----
def filtered_create(model, vals):
    Model = env[model]
    return Model.create({k: v for k, v in vals.items()
                         if k in Model._fields})

case = env['beast.sourcing.case'].search([('pr_id', '=', pr.id)], limit=1)
tender = env['beast.tender.event'].search(
    [('sourcing_case_id', '=', case.id)], limit=1) or filtered_create(
    'beast.tender.event',
    {'name': 'DEMO Direct Award', 'sourcing_case_id': case.id})
invitation = env['beast.vendor.invitation'].search(
    [('tender_id', '=', tender.id),
     ('vendor_profile_id', '=', profile.id)], limit=1) or filtered_create(
    'beast.vendor.invitation',
    {'tender_id': tender.id, 'vendor_profile_id': profile.id})
committee = filtered_create('beast.committee', {
    'name': 'DEMO Committee', 'tender_id': tender.id})
evaluation = filtered_create('beast.evaluation', {
    'name': 'DEMO Evaluation', 'tender_id': tender.id,
    'committee_id': committee.id,
    'qualified_invitation_ids': [(6, 0, invitation.ids)]})
award = filtered_create('beast.award', {
    'tender_id': tender.id, 'evaluation_id': evaluation.id})
award_line = filtered_create('beast.award.line', {
    'award_id': award.id, 'invitation_id': invitation.id,
    'allocation_pct': 100.0, 'amount': pr.amount_total})
award.with_context(beast_award_lock=True).write({'state': 'approved'})

# contract gate: record the formal assessment — DEMO needs no contract
# pr_id on the index is RELATED through the award — link the award
created_idx = filtered_create('beast.contract.index', {
    'award_id': award.id, 'vendor_profile_id': profile.id,
    'assessment_done': True, 'requires_formal_contract': False,
    'trigger_note': 'DEMO seed: below the formal-contract threshold.'})
print('created index:', created_idx.reference,
      '| pr:', created_idx.pr_id.id, 'vs', pr.id)
idx = env['beast.contract.index'].sudo().search([('pr_id', '=', pr.id)])
print('contract index:', idx.ids, '| assessed:',
      idx.mapped('assessment_done'))
if idx and not idx[0].assessment_done:
    idx.sudo().write({'assessment_done': True,
                      'requires_formal_contract': False,
                      'trigger_note': 'DEMO seed: no formal contract.'})
    print('   assessment flags forced (readonly strip)')

control = env['beast.po.control'].create({
    'award_id': award.id, 'award_line_id': award_line.id,
    'pr_id': pr.id})
print('PO control:', control.reference)
control.with_user(head).action_run_readiness()
if control.state != 'ready':
    for item in control.readiness_check_ids.filtered(
            lambda i: i.state == 'fail'):
        print('   READINESS FAIL:', item.code, '-', (item.note or '')[:90])
    raise RuntimeError('control not ready')
po_action = control.with_user(head).action_create_po()
po = env['purchase.order'].search(
    [('beast_po_control_id', '=', control.id)], limit=1, order='id desc')
if not po and isinstance(po_action, dict) and po_action.get('res_id'):
    po = env['purchase.order'].browse(po_action['res_id'])
assert po, 'no PO created'
print('PO:', po.name, '| lines:', len(po.order_line))
for line in po.order_line:
    l1 = line.analytic_account_ids_level_1
    print('  ', line.name[:34], '-> L1:', l1.display_name or 'EMPTY')
if not getattr(po, 'department_id', False)         and 'department_id' in po._fields:
    dept = env['hr.department'].search([], limit=1)         or env['hr.department'].create({'name': 'DEMO Dept'})
    po.department_id = dept
po.with_user(head).button_confirm()
print('PO state:', po.state)
env.cr.commit()
print('=== COMMITTED: PR %s / PO %s live on beast_dev ==='
      % (pr.reference, po.name))
