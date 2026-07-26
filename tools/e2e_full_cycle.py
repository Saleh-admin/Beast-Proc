# -*- coding: utf-8 -*-
"""BEAST PROC — complete request-to-PO cycle on beast_dev (joint test).

Idempotent, staged driver: every stage prints a checkpoint and the
whole run stops at the first surprise. Usage:

    venv/Scripts/python.exe tools/e2e_full_cycle.py [stage]

Stages: seed, pr, review, budget, sourcing, tender, bids, award, po,
estimate, all (default). Vendor-portal steps (typed addendum) run in
Chromium separately (tools/e2e_portal_fill.py) between 'tender' and
'bids'.
"""
import sys

sys.path.insert(0, 'odoo')
import odoo  # noqa: E402

odoo.tools.config.parse_config(['-c', 'odoo.conf'])

TAG = 'E2E-CYCLE-1'


def say(msg):
    print('>> %s' % msg, flush=True)


def get_env(cr):
    return odoo.api.Environment(cr, 1, {})


# ----------------------------------------------------------------------
def stage_seed(env):
    """The world: event, pools (GL-owned), items, framework, vendors,
    pricelist+drivers, budget lines, approval matrix, users."""
    ICP = env['ir.config_parameter'].sudo()
    ICP.set_param('beast_po.disable_legacy_approval', 'True')
    marker = env['ir.config_parameter'].sudo().get_param(TAG)
    if marker:
        say('seed already present (%s)' % marker)
        return env['beast.event'].browse(int(marker))

    gl_type = env.ref('account.data_account_type_expenses')

    def gl(code, name):
        acc = env['account.account'].search([('code', '=', code)],
                                            limit=1)
        return acc or env['account.account'].create({
            'code': code, 'name': name, 'user_type_id': gl_type.id,
            'company_id': env.company.id})

    gl_clean = gl('E2E61', 'E2E Cleaning Expense')
    gl_comms = gl('E2E62', 'E2E Comms Expense')
    gl_fuel = gl('E2E63', 'E2E Fuel Expense')

    Pool = env['beast.spend.pool']
    fb_clean = env['product.product'].create(
        {'name': 'E2E Cleaning Service', 'type': 'service'})
    fb_comms = env['product.product'].create(
        {'name': 'E2E Comms Service', 'type': 'service'})
    fb_fuel = env['product.product'].create(
        {'name': 'E2E Fuel Supply', 'type': 'service'})
    dom_clean = Pool.create({
        'code': 'E2E-CLEAN', 'name': 'E2E Cleaning Services',
        'level': 'domain', 'fallback_product_id': fb_clean.id})
    cat_clean = Pool.create({
        'code': 'E2E-CLEAN-GEN', 'name': 'E2E General Cleaning',
        'level': 'category', 'parent_id': dom_clean.id})
    dom_comms = Pool.create({
        'code': 'E2E-COMMS', 'name': 'E2E Event Communications',
        'level': 'domain', 'fallback_product_id': fb_comms.id})
    dom_fuel = Pool.create({
        'code': 'E2E-FUEL', 'name': 'E2E Fuel & Power',
        'level': 'domain', 'fallback_product_id': fb_fuel.id})
    for dom, acc in ((dom_clean, gl_clean), (dom_comms, gl_comms),
                     (dom_fuel, gl_fuel)):
        if 'default_gl_account_id' in dom._fields:
            dom.write({'default_gl_account_id': acc.id})

    profile = env['beast.event.profile'].search(
        [('code', '=', 'E2E-FEST')], limit=1) or env[
        'beast.event.profile'].create(
        {'name': 'E2E Festival', 'code': 'E2E-FEST'})
    from odoo import fields as f
    today = f.Date.context_today(env['res.users'].browse(1))
    event = env['beast.event'].create({
        'name': 'E2E SoundCheck Festival',
        'event_profile_id': profile.id,
        'date_start': f.Date.add(today, days=40),
        'date_end': f.Date.add(today, days=42),
        'preprod_date_start': f.Date.add(today, days=20),
        'preprod_date_end': f.Date.add(today, days=39),
        'live_date_start': f.Date.add(today, days=40),
        'live_date_end': f.Date.add(today, days=42),
        'loadout_date_start': f.Date.add(today, days=42),
        'loadout_date_end': f.Date.add(today, days=43)})

    Item = env['beast.catalogue.item'].sudo()
    item_radio = Item.create({
        'name': 'E2E Two-way radio',
        'suggested_spend_pool_id': dom_comms.id})
    item_crew = Item.create({
        'name': 'E2E Cleaning crew (per person-day)',
        'suggested_spend_pool_id': cat_clean.id})
    (item_radio + item_crew).write({'state': 'published'})

    # vendors: V1..V4 with portal users
    vendors = {}
    for i in (1, 2, 3, 4):
        login = 'e2e_vendor%d' % i
        user = env['res.users'].search([('login', '=', login)], limit=1)
        if not user:
            user = env['res.users'].create({
                'name': 'E2E Vendor %d' % i, 'login': login,
                'password': 'Demo!2026',
                'email': '%s@vendor.test' % login,
                'groups_id': [(6, 0, [env.ref('base.group_portal').id])]})
        partner = user.partner_id
        partner.write({'vat': '3000000000200%02d' % i})
        prof = env['beast.vendor.profile'].sudo().create({
            'partner_id': partner.id,
            'qualification_status': 'qualified'})
        vendors[i] = prof

    # framework: radios covered by V4's MSA (the call-off path)
    coverage = env['beast.framework.coverage'].create({
        'name': 'E2E Radios MSA', 'vendor_profile_id': vendors[4].id,
        'date_from': f.Date.subtract(today, days=1),
        'date_to': f.Date.add(today, days=90),
        'ceiling_amount': 500000.0,
        'item_line_ids': [(0, 0, {
            'catalogue_item_id': item_radio.id, 'unit_price': 115.0})]})
    coverage.action_activate()

    # confidential pricelist + resources + a responsibility-aware driver
    res_radio = env['beast.operational.resource'].create({
        'name': 'E2E Radio', 'code': 'E2E-RADIO',
        'section_code': 'onsite', 'uom_name': 'radio-day',
        'qty_basis': 'count_days', 'owner_team': 'event_ops'})
    pricelist = env['beast.event.pricelist'].create({
        'name': 'E2E Ops Pricelist', 'event_id': event.id,
        'line_ids': [(0, 0, {'resource_id': res_radio.id,
                             'rate': 21.44, 'source': 'E2E rate card'})]})
    pricelist.action_approve()
    env['beast.estimation.driver'].create({
        'name': 'E2E Radios', 'section_code': 'onsite',
        'resource_id': res_radio.id,
        'question_hint': 'Radio Quantity',
        'days_mode': 'event_window',
        'responsibility_gate_hint': 'will the supplier provide'})

    # budget: exact lines per signature + a fat same-GL transfer source
    version = env['beast.budget.version'].search([
        ('company_id', '=', env.company.id),
        ('state', '=', 'active')], limit=1)
    BLine = env['beast.budget.line']
    bl_clean = BLine.create({'version_id': version.id,
                             'gl_account_id': gl_clean.id,
                             'amount': 30000.0})     # SHORT on purpose
    aa_src = env['account.analytic.account'].create(
        {'name': 'E2E-CLEAN-RESERVE'})
    bl_src = BLine.create({'version_id': version.id,
                           'gl_account_id': gl_clean.id,
                           'analytic_account_ids_level_1': aa_src.id,
                           'amount': 150000.0})
    BLine.create({'version_id': version.id, 'gl_account_id': gl_comms.id,
                  'amount': 80000.0})
    BLine.create({'version_id': version.id, 'gl_account_id': gl_fuel.id,
                  'amount': 50000.0})

    # approvers + matrix rows (business review / budget / doa band)
    approver = env['res.users'].search(
        [('login', '=', 'e2e_approver')], limit=1)
    if not approver:
        approver = env['res.users'].create({
            'name': 'E2E Approver', 'login': 'e2e_approver',
            'password': 'Demo!2026', 'email': 'e2e_approver@beast.test',
            'groups_id': [(6, 0, [
                env.ref('base.group_user').id,
                env.ref('beast_proc_core.group_beast_user').id,
                env.ref('approvals.group_approval_user').id,
                env.ref('purchase.group_purchase_user').id,
                env.ref('beast_proc_core.group_role_budget_approver').id,
                env.ref(
                    'beast_proc_core.group_role_business_approver').id,
                env.ref(
                    'beast_proc_core.group_role_award_approver').id])]})
    Matrix = env['beast.approval.matrix']
    for stage in ('business_review', 'budget_check', 'doa_approval',
                  'awarded'):
        if not Matrix.search_count([('stage_code', '=', stage),
                                    ('approver_user_id', '=',
                                     approver.id)]):
            Matrix.create({'stage_code': stage, 'value_from': 0,
                           'value_to': 0,
                           'approver_user_id': approver.id})

    ICP.set_param(TAG, str(event.id))
    say('seed done: event=%s pools=%s/%s/%s vendors=%s coverage=%s '
        'budget lines=4 (+source %s)'
        % (event.name, dom_clean.code, dom_comms.code, dom_fuel.code,
           [v.partner_id.name for v in vendors.values()],
           coverage.name, bl_src.name))
    return event


def _ref(env, key):
    value = env['ir.config_parameter'].sudo().get_param(key)
    return int(value) if value else False


def _set(env, key, rec):
    env['ir.config_parameter'].sudo().set_param(key, str(rec.id))


def stage_pr(env):
    from odoo import fields as f
    pr_id = _ref(env, TAG + '.pr')
    if pr_id:
        say('pr already exists: %s' % env['beast.proc.request'].browse(
            pr_id).reference)
        return env['beast.proc.request'].browse(pr_id)
    event = env['beast.event'].browse(_ref(env, TAG))
    Pool = env['beast.spend.pool']
    dom_comms = Pool.search([('code', '=', 'E2E-COMMS')])
    cat_clean = Pool.search([('code', '=', 'E2E-CLEAN-GEN')])
    dom_fuel = Pool.search([('code', '=', 'E2E-FUEL')])

    def gl(code):
        return env['account.account'].search(
            [('code', '=', code)], limit=1)

    Item = env['beast.catalogue.item'].sudo()
    item_radio = Item.search([('name', '=', 'E2E Two-way radio')])
    item_crew = Item.search(
        [('name', '=', 'E2E Cleaning crew (per person-day)')])
    today = f.Date.context_today(env['res.users'].browse(1))
    unit = env.ref('uom.product_uom_unit').id
    pr = env['beast.proc.request'].create({
        'context_type': 'event', 'event_id': event.id,
        'event_ref': 'E2E-FEST', 'org_unit_ref': 'E2E-FEST',
        'description': 'E2E full-cycle joint test',
        'scope_of_work_file': 'RTJFIFNjb3BlIG9mIFdvcms=',
        'scope_of_work_filename': 'e2e_scope_of_work.txt',
        'specification_file': 'RTJFIFNwZWNz',
        'specification_filename': 'e2e_specs.txt',
        'schedule_file': 'RTJFIFNjaGVkdWxl',
        'schedule_filename': 'e2e_schedule.txt',
        'cost_estimate_file': 'RTJFIENvc3Rz',
        'cost_estimate_filename': 'e2e_costs.txt',
        'need_date': f.Date.add(today, days=35),
        'line_ids': [
            (0, 0, {'name': 'Two-way radios', 'quantity': 40.0, 'uom_id': unit,
                    'price_estimate': 115.0,
                    'catalogue_item_id': item_radio.id,
                    'spend_pool_id': dom_comms.id,
                    'gl_account_id': gl('E2E62').id}),
            (0, 0, {'name': 'Day-shift cleaning crew', 'quantity': 10.0, 'uom_id': unit,
                    'price_estimate': 2000.0,
                    'catalogue_item_id': item_crew.id,
                    'spend_pool_id': cat_clean.id,
                    'gl_account_id': gl('E2E61').id}),
            (0, 0, {'name': 'Vinyl-wall deep cleaning', 'quantity': 1.0, 'uom_id': unit,
                    'price_estimate': 15000.0,
                    'spend_pool_id': cat_clean.id,
                    'gl_account_id': gl('E2E61').id}),
            (0, 0, {'name': 'Radio import support', 'quantity': 1.0, 'uom_id': unit,
                    'price_estimate': 6000.0,
                    'spend_pool_id': dom_comms.id}),
            (0, 0, {'name': 'Generator fuel', 'quantity': 1.0, 'uom_id': unit,
                    'price_estimate': 8000.0,
                    'spend_pool_id': dom_fuel.id,
                    'gl_account_id': gl('E2E63').id}),
        ]})
    pr.action_submit()
    _set(env, TAG + '.pr', pr)
    say('pr %s submitted, total %s' % (pr.reference, pr.amount_total))
    for line in pr.line_ids:
        say('  line %-26s gl=%-6s chip=%s msa=%s' % (
            line.name, line.gl_account_id.code or '-',
            line.exact_budget_status, line.msa_status))
    return pr


def _approve_open(env, pr):
    request = pr.beast_instance_id.sudo().approval_request_ids.filtered(
        lambda r: r.request_status in ('new', 'pending',
                                       'under_approval'))[:1]
    assert request, 'an approval request should be open'
    # decide as whoever is actually pending (landscape chains vary)
    pending = request.approver_ids.filtered(
        lambda a: a.status == 'pending')
    while pending:
        actor = pending[0].user_id
        say('  approving "%s" [%s] as %s' % (
            request.name, request.beast_stage_code, actor.name))
        req_as = request.with_user(actor)
        try:
            if not request.claimed_by_id:
                req_as.action_claim()
        except Exception:
            pass
        req_as.action_approve()
        request.invalidate_cache()
        if request.request_status not in ('new', 'pending',
                                          'under_approval'):
            break
        pending = request.approver_ids.filtered(
            lambda a: a.status == 'pending')


def stage_review(env):
    pr = env['beast.proc.request'].browse(_ref(env, TAG + '.pr'))
    if pr.state != 'submitted':
        say('review: pr already at %s' % pr.state)
        return pr
    pr.action_advance_stage()          # intake hand-off
    say('pr at %s' % pr.state)
    _approve_open(env, pr)             # business review
    say('pr at %s (budget check expected)' % pr.state)
    return pr


def stage_budget(env):
    from odoo.addons.beast_proc_core.models.beast_error_code import (
        BeastProcError,
    )
    pr = env['beast.proc.request'].browse(_ref(env, TAG + '.pr'))
    if pr.state not in ('budget_check',):
        say('budget: pr already at %s' % pr.state)
        return pr
    Reservation = env['beast.budget.reservation']
    # 1. GL-less line blocks the WHOLE clearance by name
    try:
        with env.cr.savepoint():
            Reservation.clear_for(pr, pr.amount_total)
        say('!! unexpected: clearance passed with a GL-less line')
    except BeastProcError as exc:
        say('  blocked as designed: %s' % str(exc).split('Reason: ')[1]
            .split('Required')[0].strip()[:140])
    # 2. FP&A late-GL write-back on the import-support line
    line = pr.line_ids.filtered(
        lambda l: l.name == 'Radio import support')
    gl62 = env['account.account'].search([('code', '=', 'E2E62')])
    line.sudo().with_context(beast_budget_gl_writeback=True).write(
        {'gl_account_id': gl62.id})
    say('  FP&A set GL E2E62 on "Radio import support"')
    # 3. cleaning shortfall blocks with sibling math
    try:
        with env.cr.savepoint():
            Reservation.clear_for(pr, pr.amount_total)
        say('!! unexpected: clearance passed while E2E61 is short')
    except BeastProcError as exc:
        say('  blocked as designed: %s' % str(exc).split('Reason: ')[1]
            .split('Required')[0].strip()[:170])
    # 4. in-context same-GL transfer, recheck-wired
    version = env['beast.budget.version'].search(
        [('company_id', '=', env.company.id), ('state', '=', 'active')],
        limit=1)
    source = env['beast.budget.line'].search(
        [('version_id', '=', version.id),
         ('name', 'like', 'E2E-CLEAN-RESERVE')], limit=1)
    dest = env['beast.budget.line'].search(
        [('version_id', '=', version.id),
         ('gl_account_id.code', '=', 'E2E61'),
         ('analytic_account_ids_level_1', '=', False)], limit=1)
    approver = env['res.users'].search([('login', '=', 'e2e_approver')])
    transfer = env['beast.budget.transfer'].with_user(approver).create({
        'version_id': version.id,
        'source_line_id': source.id, 'dest_line_id': dest.id,
        'amount': 5000.0,
        'reason': 'E2E: fund the cleaning budget shortfall',
        'recheck_model': pr._name, 'recheck_res_id': pr.id,
        'recheck_amount': pr.amount_total})
    transfer.action_execute()
    say('  transfer %s executed (%s -> %s), auto-recheck ran'
        % (transfer.reference, source.name, dest.name))
    reservations = Reservation.search([
        ('model_name', '=', pr._name), ('res_id', '=', pr.id),
        ('state', '=', 'cleared')])
    say('  reservations per line: %d' % len(reservations))
    for r in reservations:
        say('    %s | %-26s | %8.2f on %s' % (
            r.reference, r.line_display or '(whole)', r.amount,
            r.budget_line_id.name))
    # 5. budget approval -> DoA follow-on -> sourcing
    _approve_open(env, pr)             # budget check approval
    say('  pr at %s (DoA follow-on expected on the same stage)'
        % pr.state)
    _approve_open(env, pr)             # the DoA band approval
    say('pr at %s (sourcing expected)' % pr.state)
    return pr


def stage_sourcing(env):
    """§6: packages from compatible lines; three routes out of one PR."""
    pr = env['beast.proc.request'].browse(_ref(env, TAG + '.pr'))
    Case = env['beast.sourcing.case']
    cases = Case.create_packages_for_pr(pr)
    say('%d execution packages:' % len(cases))
    for case in cases:
        say('  %s | %s' % (case.reference, case.line_summary))
    for case in cases:
        if case.state == 'intake':
            case.action_assess_route()
        say('  %s recommended=%s (%s)' % (
            case.reference, case.recommended_route,
            (case.recommendation_basis or '').split('.')[0][:80]))
    # the radios package executes the FRAMEWORK CALL-OFF
    radios = cases.filtered(
        lambda c: 'Two-way radios' in (c.line_summary or ''))[:1]
    if radios and radios.state == 'route_assessment':
        radios.action_confirm_route()
        radios.action_complete_strategy()
        say('  %s completed via %s' % (radios.reference,
                                       radios.selected_route))
    calloffs = env['beast.framework.calloff'].search(
        [('pr_id', '=', pr.id)])
    for co in calloffs:
        say('  call-off %s against %s (%s lines, commitment %s)' % (
            co.reference, co.coverage_id.name, len(co.line_ids),
            co.total_commitment))
    _set(env, TAG + '.cases', cases[:1])
    return cases


def stage_tender(env):
    """The cleaning package goes to TENDER: release resolves the S2
    addendum, seals parents; four vendors invited — one buyer-rejected
    pre-bid, one declines; the catalogue-response toggle goes ON."""
    from odoo import fields as f
    pr = env['beast.proc.request'].browse(_ref(env, TAG + '.pr'))
    tender_id = _ref(env, TAG + '.tender')
    if tender_id:
        say('tender already exists')
        return env['beast.tender.event'].browse(tender_id)
    Case = env['beast.sourcing.case']
    cases = Case.search([('pr_id', '=', pr.id)])
    cleaning = cases.filtered(
        lambda c: 'cleaning' in (c.line_summary or '').lower())[:1]
    if cleaning.state == 'route_assessment':
        cleaning.write({'selected_route': 'tender',
                        'deviation_reason':
                        'E2E: tender chosen for market depth'})
    tender = env['beast.tender.event'].create({
        'name': 'E2E Cleaning Tender',
        'sourcing_case_id': cleaning.id,
        'require_catalogue_response': True})
    tender.sudo().write({
        'state': 'released',
        'submission_deadline': f.Datetime.add(f.Datetime.now(), days=7)})
    tender._ensure_operational_addendum()
    tender._generate_rfp_parent_lines()
    say('tender %s released; addendum=%s; %d sealed parents'
        % (tender.reference,
           tender.operational_addendum_id.display_name,
           len(tender.rfp_parent_line_ids)))
    vendors = env['beast.vendor.profile'].search(
        [('partner_id.name', 'like', 'E2E Vendor%')], order='id')
    invitations = env['beast.vendor.invitation']
    for profile in vendors[:4]:
        invitations |= env['beast.vendor.invitation'].create({
            'tender_id': tender.id, 'vendor_profile_id': profile.id})
    inv1, inv2, inv3, inv4 = invitations
    # V3: buyer pre-bid REJECTION (E3 gate)
    inv3.sudo().write({'buyer_prebid_decision': 'rejected',
                       'buyer_prebid_reason':
                       'E2E: unresolved compliance findings'})
    # V4: declines the invitation
    inv4.sudo().write({'state': 'declined'})
    # V1 + V2 acknowledge and will bid
    (inv1 + inv2).sudo().write({'state': 'acknowledged'})
    # catalogue-response toggle: V1 confirms, V2 gets a governed waiver
    inv1.action_confirm_catalogue_response()
    admin_user = env['res.users'].search(
        [('login', '=', 'e2e_approver')])
    tadmin = env.ref('beast_proc_core.group_role_tender_admin')
    admin_user.sudo().write({'groups_id': [(4, tadmin.id)]})
    inv2.with_user(admin_user).action_waive_catalogue_response(
        'E2E: bespoke services vendor — no catalogue applies')
    say('invitations: V1 ack+catresp, V2 ack+waived, V3 prebid-rejected,'
        ' V4 declined')
    _set(env, TAG + '.tender', tender)
    return tender


def stage_bids(env):
    """V1 and V2 price the SEALED parents (V1 adds an excluded item and
    a vendor-defined one); close needs the catalogue-response gate; the
    envelopes seal."""
    tender = env['beast.tender.event'].browse(
        _ref(env, TAG + '.tender'))
    if tender.state != 'released':
        say('bids: tender already at %s' % tender.state)
        return tender
    parents = tender.rfp_parent_line_ids.sorted('sequence')
    p_crew, p_vinyl = parents[0], parents[1]
    invs = {i.vendor_profile_id.partner_id.name[-1:]: i
            for i in tender.invitation_ids}
    Line = env['beast.cost.line'].sudo().with_context(
        beast_costsheet_submit=True)

    def sub(inv, parent, name, qty, price, status='priced', **extra):
        vals = {'invitation_id': inv.id, 'line_kind': 'direct',
                'name': name, 'qty_needed': qty, 'duration_days': 1.0,
                'unit_cost': price, 'pricing_status': status,
                'parent_line_id': parent.id if parent else False}
        vals.update(extra)
        return Line.create(vals)

    inv1, inv2 = invs['1'], invs['2']
    sub(inv1, p_crew, 'Cleaning crew — supervisor + 9', 10.0, 2100.0)
    sub(inv1, p_vinyl, 'Vinyl deep clean (chemical wash)', 1.0, 14000.0)
    sub(inv1, p_vinyl, 'Wall protection film', 1.0, 900.0,
        status='excluded')
    sub(inv1, None, 'Eco cleaning chemicals pack', 1.0, 650.0,
        vendor_defined=True)
    inv1.submit_cost_sheet(portal_identity='e2e_vendor1')
    say('V1 cost sheet in: crew 21000 + vinyl 14000, 1 excluded, '
        '1 vendor-defined')
    sub(inv2, p_crew, 'Crew squad (10)', 10.0, 1900.0)
    sub(inv2, p_vinyl, 'Vinyl clean', 1.0, 16500.0)
    inv2.submit_cost_sheet(portal_identity='e2e_vendor2')
    say('V2 cost sheet in: crew 19000 + vinyl 16500')
    admin_user = env['res.users'].search(
        [('login', '=', 'e2e_approver')])
    tender.with_user(admin_user).action_close_submissions()
    say('submissions closed (catalogue-response gate satisfied: '
        'V1 confirmed, V2 waived); state=%s' % tender.state)
    return tender


def stage_award(env):
    """The award SPLITS: crew scope to V2 (cheaper), vinyl scope to V1
    — two award lines, two vendor packages."""
    if _ref(env, TAG + '.award'):
        say('award already exists')
        return env['beast.award'].browse(_ref(env, TAG + '.award'))
    tender = env['beast.tender.event'].browse(
        _ref(env, TAG + '.tender'))
    invs = {i.vendor_profile_id.partner_id.name[-1:]: i
            for i in tender.invitation_ids}
    inv1, inv2 = invs['1'], invs['2']

    def make(model, vals):
        Model = env[model].sudo()
        return Model.create({k: v for k, v in vals.items()
                             if k in Model._fields})

    committee = make('beast.committee', {
        'name': 'E2E Committee', 'tender_id': tender.id})
    evaluation = make('beast.evaluation', {
        'name': 'E2E Evaluation', 'tender_id': tender.id,
        'committee_id': committee.id,
        'qualified_invitation_ids': [(6, 0, (inv1 + inv2).ids)]})
    award = env['beast.award'].create({
        'tender_id': tender.id, 'evaluation_id': evaluation.id})
    line1 = env['beast.award.line'].create({
        'award_id': award.id, 'invitation_id': inv1.id,
        'allocation_pct': 40.0, 'amount': 14000.0,
        'scope_note': 'Vinyl-wall deep cleaning scope'})
    line2 = env['beast.award.line'].create({
        'award_id': award.id, 'invitation_id': inv2.id,
        'allocation_pct': 60.0, 'amount': 19000.0,
        'scope_note': 'Day-shift cleaning crew scope'})
    award.with_context(beast_award_lock=True).write(
        {'state': 'approved'})
    say('award %s approved: V1 vinyl 14000 (40%%), V2 crew 19000 '
        '(60%%) — split paths' % award.reference)
    _set(env, TAG + '.award', award)
    return award


def stage_po(env):
    """Two PO controls (one per vendor package): V1 DETAILED from its
    frozen sub-items; V2 CONSOLIDATED by spend domain. The call-off PO
    is the third path."""
    award = env['beast.award'].browse(_ref(env, TAG + '.award'))
    pr = env['beast.proc.request'].browse(_ref(env, TAG + '.pr'))
    Control = env['beast.po.control']
    for aline, presentation in zip(
            award.line_ids.sorted('id'), ('detailed', 'consolidated')):
        index = env['beast.contract.index'].sudo().search(
            [('award_id', '=', award.id),
             ('vendor_profile_id', '=',
              aline.vendor_profile_id.id)], limit=1)
        if not index:
            index = env['beast.contract.index'].create({
                'award_id': award.id,
                'vendor_profile_id': aline.vendor_profile_id.id})
            index.assess_requirement()
        control = Control.search(
            [('award_line_id', '=', aline.id)], limit=1)
        if not control:
            control = Control.create({
                'award_id': award.id, 'award_line_id': aline.id})
        control.write({'po_line_presentation': presentation})
        control.action_run_readiness()
        say('control %s [%s] %s: %s' % (
            control.reference, aline.vendor_profile_id.partner_id.name,
            presentation, control.state))
        if control.state == 'ready':
            control.action_create_po()
            po = control.purchase_order_id
            say('  PO %s — %d line(s), untaxed %.2f' % (
                po.name, len(po.order_line), po.amount_untaxed))
            for pol in po.order_line:
                say('    %s | qty %g | %.2f' % (
                    pol.name[:60], pol.product_qty, pol.price_unit))
    return award


def stage_estimate(env):
    """The internal operational estimate from V1's typed response —
    responsibility-aware, with the Requested Scope card."""
    tender = env['beast.tender.event'].browse(
        _ref(env, TAG + '.tender'))
    inv1 = tender.invitation_ids.filtered(
        lambda i: i.portal_user_id.login == 'e2e_vendor1')
    response = env['beast.addendum.response'].get_or_create(inv1)
    estimate = env['beast.operational.estimate'].get_or_create_for(
        response)
    estimate.action_derive()
    say('estimate %s: %d line(s), internal total %.2f' % (
        estimate.display_name, len(estimate.line_ids),
        estimate.total_estimate))
    for line in estimate.line_ids:
        say('  [%s] %-38s resp=%-16s qty=%g amount=%.2f' % (
            line.origin, (line.requirement or '')[:38],
            line.responsibility, line.quantity, line.amount))
    return estimate


STAGES = ['seed']


def main():
    wanted = sys.argv[1] if len(sys.argv) > 1 else 'all'
    registry = odoo.registry('beast_dev')
    manage = odoo.api.Environment.manage()
    manage.__enter__()
    with registry.cursor() as cr:
        env = get_env(cr)
        stages = [('seed', stage_seed), ('pr', stage_pr),
                  ('review', stage_review), ('budget', stage_budget),
                  ('sourcing', stage_sourcing),
                  ('tender', stage_tender),
                  ('bids', stage_bids), ('award', stage_award),
                  ('po', stage_po),
                  ('estimate', stage_estimate)]
        for name, fn in stages:
            if wanted in (name, 'all'):
                fn(env)
                cr.commit()
                say('-- committed after %s --' % name)
    say('done: %s' % wanted)


if __name__ == '__main__':
    main()
