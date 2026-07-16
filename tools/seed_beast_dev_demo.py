# -*- coding: utf-8 -*-
"""Seed beast_dev with demo records across the PR flow (Part D context walk).

Run:  Get-Content tools/seed_beast_dev_demo.py |
      venv\\Scripts\\python.exe odoo\\odoo-bin shell -c odoo.conf -d beast_dev --no-http

Idempotent: guarded by the ``beast_demo.seed_version`` system parameter —
bump SEED_VERSION to re-seed additional content. Everything goes through the
SANCTIONED actions (submit, engine advance, approval requests, budget
clearance, sourcing assessment) so audit chains/timelines are real.
"""
from datetime import timedelta

from odoo import fields

SEED_VERSION = '5'  # v5: budget cleared by the approver (SOD-08)

ICP = env['ir.config_parameter'].sudo()
if ICP.get_param('beast_demo.seed_version') == SEED_VERSION:
    print('Demo seed v%s already applied — nothing to do.' % SEED_VERSION)
else:
    admin = env.ref('base.user_admin')
    env = env(user=admin.id)
    today = fields.Date.context_today(admin)

    def get_or_create(model, domain, vals):
        rec = env[model].search(domain, limit=1)
        return rec or env[model].create(vals)

    # ------------------------------------------------------------- registry
    # Event is a FINANCIAL DIMENSION (level 9) since the second walk — the
    # beast.event registry model no longer exists; every PR below carries
    # the level-9 value (aa[9]), which auto-fills event_ref.
    dept_tech = get_or_create('hr.department', [('name', '=', 'Technology')],
                              {'name': 'Technology'})
    dept_events = get_or_create('hr.department',
                                [('name', '=', 'Events Production')],
                                {'name': 'Events Production'})

    # analytic accounts for the enabled dimensions (1-4) + event (9)
    aa = {}
    for level, (code, name) in {
            1: ('BU-100', 'BU Technology'),
            2: ('CC-2100', 'Cost Center IT Ops'),
            3: ('PRJ-SS26', 'Project Soundstorm 26'),
            4: ('CAT-ITHW', 'Category IT Hardware'),
            9: ('EVT-SS26', 'Event Soundstorm 26')}.items():
        aa[level] = get_or_create('account.analytic.account',
                                  [('code', '=', code)],
                                  {'name': name, 'code': code})

    items = env['beast.catalogue.item'].search([('state', '=', 'published')])
    laptop = items[:1]
    extra = get_or_create(
        'beast.catalogue.item', [('name', '=', 'Stage Barricade Rental')],
        {'name': 'Stage Barricade Rental', 'item_type': 'service',
         'uom_id': env.ref('uom.product_uom_unit').id,
         'context_applicability': 'both'})
    if extra.state != 'published':
        try:
            extra.action_publish()
        except Exception:
            pass  # role-gated — demo item stays draft, harmless

    # two qualified vendors
    for vname in ('Desert Sound Systems LLC', 'Riyadh Stage Works Co'):
        partner = get_or_create('res.partner', [('name', '=', vname)],
                                {'name': vname})
        profile = get_or_create('beast.vendor.profile',
                                [('partner_id', '=', partner.id)],
                                {'partner_id': partner.id})
        if profile.qualification_status != 'qualified':
            profile.action_start_qualification()
            profile.action_mark_qualified()

    # a second actor: SOD-01 forbids the requester (admin) approving their
    # own request — the demo approver decides every approval stage.
    # Login: beast_demo_approver / Demo!2026
    approver = env['res.users'].search(
        [('login', '=', 'beast_demo_approver')], limit=1)
    if not approver:
        # no_reset_password: block the auth_signup invitation mail — a real
        # SMTP send from the shell hangs on this box
        approver = env['res.users'].with_context(
            no_reset_password=True).create({
                'name': 'Demo Approver', 'login': 'beast_demo_approver',
                'email': 'demo.approver@beast.test', 'password': 'Demo!2026',
                'notification_type': 'inbox',
                'groups_id': [(6, 0, [
                    env.ref('base.group_user').id,
                    env.ref('approvals.group_approval_user').id,
                    env.ref('purchase.group_purchase_user').id,
                    env.ref('beast_proc_core.group_role_business_approver').id,
                    env.ref('beast_proc_core.group_role_budget_approver').id,
                    env.ref('beast_proc_core.group_role_award_approver').id,
                ])]})

    # approval matrix rows (the demo approver decides every stage).
    # v4: rows created before the mode-default change carry 'sequential' —
    # normalize the named demo rows to 'single' (assigned semantics).
    for stage in ('business_review', 'budget_check', 'doa_approval',
                  'awarded'):
        row = get_or_create('beast.approval.matrix',
                            [('stage_code', '=', stage),
                             ('approver_user_id', '=', approver.id)],
                            {'stage_code': stage,
                             'value_from': 0, 'value_to': 0,
                             'mode': 'single',
                             'approver_user_id': approver.id})
        if row.mode != 'single':
            row.write({'mode': 'single'})

    # seed v3 — the three approver semantics, testable live:
    # small PRs (<100k): single named approver (assigned, as before);
    # 100k-500k business review: ROLE CLAIM POOL (either demo approver
    # claims, the other stops seeing it);
    # 500k+ business review: genuine SEQUENTIAL CHAIN (approver then
    # approver 2, in order). Login: beast_demo_approver2 / Demo!2026
    approver2 = env['res.users'].search(
        [('login', '=', 'beast_demo_approver2')], limit=1)
    if not approver2:
        approver2 = env['res.users'].with_context(
            no_reset_password=True).create({
                'name': 'Demo Approver 2', 'login': 'beast_demo_approver2',
                'email': 'demo.approver2@beast.test', 'password': 'Demo!2026',
                'notification_type': 'inbox',
                'groups_id': [(6, 0, [
                    env.ref('base.group_user').id,
                    env.ref('approvals.group_approval_user').id,
                    env.ref('purchase.group_purchase_user').id,
                    env.ref('beast_proc_core.group_role_business_approver').id,
                ])]})
    pool_role = env.ref('beast_proc_core.group_role_business_approver')
    for user in (approver, approver2):
        get_or_create('beast.role.assignment',
                      [('user_id', '=', user.id),
                       ('role_group_id', '=', pool_role.id)],
                      {'user_id': user.id, 'role_group_id': pool_role.id})
    get_or_create('beast.approval.matrix',
                  [('stage_code', '=', 'business_review'),
                   ('approver_group_id', '=', pool_role.id)],
                  {'stage_code': 'business_review',
                   'value_from': 100000, 'value_to': 500000,
                   'mode': 'single', 'approver_group_id': pool_role.id})
    for seq, user in ((10, approver), (20, approver2)):
        get_or_create('beast.approval.matrix',
                      [('stage_code', '=', 'business_review'),
                       ('approver_user_id', '=', user.id),
                       ('value_from', '=', 500000)],
                      {'stage_code': 'business_review',
                       'value_from': 500000, 'value_to': 0,
                       'sequence': seq, 'mode': 'sequential',
                       'approver_user_id': user.id})

    # role assignments: admin wears the demo hats (ZROL01 sanctioned path)
    for role_xmlid in ('group_role_requester', 'group_role_buyer',
                       'group_role_head_procurement'):
        group = env.ref('beast_proc_core.%s' % role_xmlid)
        get_or_create('beast.role.assignment',
                      [('user_id', '=', admin.id),
                       ('role_group_id', '=', group.id)],
                      {'user_id': admin.id, 'role_group_id': group.id})

    # ------------------------------------------------------------- PR flow
    def make_pr(name_suffix, amount, context='corporate', free_line=False):
        line_vals = [{
            'catalogue_item_id': laptop.id,
            'name': '%s — %s' % (laptop.name, name_suffix),
            'quantity': 2.0,
            'uom_id': laptop.uom_id.id,
            'price_estimate': amount / 2.0,
        }]
        if free_line:
            line_vals.append({
                'name': 'Custom rigging works — nature TBD (%s)' % name_suffix,
                'quantity': 1.0,
                'uom_id': env.ref('uom.product_uom_unit').id,
                'price_estimate': 15000.0,
            })
        vals = {
            'context_type': context,
            'need_date': today + timedelta(days=45),
            'description': 'Demo record — %s' % name_suffix,
            'analytic_account_ids_level_1': aa[1].id,
            'analytic_account_ids_level_2': aa[2].id,
            'analytic_account_ids_level_3': aa[3].id,
            'analytic_account_ids_level_4': aa[4].id,
            'analytic_account_ids_level_9': aa[9].id,
            'line_ids': [(0, 0, v) for v in line_vals],
        }
        if context == 'event':
            # sourcing-pack documents are MANDATORY at submission for the
            # Event context (ATT-001) — seed all four slots
            blob = b'ZGVtbyBzb3VyY2luZy1wYWNrIGV2aWRlbmNl'
            vals.update({
                'scope_of_work_file': blob,
                'specification_file': blob,
                'schedule_file': blob,
                'cost_estimate_file': blob,
            })
        else:
            vals['department_id'] = (dept_events if 'Event' in name_suffix
                                     else dept_tech).id
        return env['beast.proc.request'].create(vals)

    def approve_open(pr):
        request = pr.beast_instance_id.sudo().approval_request_ids.filtered(
            lambda r: r.request_status in ('new', 'pending',
                                           'under_approval'))[:1]
        request.with_user(approver).action_approve()

    def clear_budget(pr):
        # SOD-08: the submitter (admin) never clears own budget — the demo
        # approver (FP&A role) clears
        # mode-aware: internal mode needs a matching budget line (a fully
        # wildcard demo line matches any coordinates); external mode keeps
        # the attestation path. Never flips the configured mode.
        mode = ICP.get_param('beast_budget.mode', 'external')
        if mode == 'internal':
            fy = str(today.year)
            version = env['beast.budget.version'].search(
                [('fiscal_year', '=', fy), ('state', '=', 'active')],
                limit=1)
            if not version:
                version = env['beast.budget.version'].create(
                    {'fiscal_year': fy, 'state': 'active'})
            get_or_create('beast.budget.line',
                          [('version_id', '=', version.id),
                           ('name', '=', 'Demo wildcard budget line')],
                          {'version_id': version.id,
                           'name': 'Demo wildcard budget line',
                           'amount': 5000000.0})
            env['beast.budget.reservation'].with_user(
                approver).clear_for(pr, pr.amount_total)
        else:
            env['beast.budget.reservation'].with_user(approver).clear_for(
                pr, pr.amount_total,
                external_reference='DEMO-BUD-%d' % pr.id,
                attestation='Demo: external budget confirmation.')

    made = []

    pr = make_pr('stays in Draft', 20000.0, free_line=True)
    made.append((pr.reference, 'draft'))

    pr = make_pr('Event context, Submitted', 30000.0, context='event')
    pr.action_submit()
    made.append((pr.reference, pr.state))

    pr = make_pr('waiting Business Review approval', 40000.0)
    pr.action_submit()
    pr.beast_instance_id.advance(reason='Demo: intake complete')
    made.append((pr.reference, pr.state))

    pr = make_pr('waiting Budget Check approval', 60000.0)
    pr.action_submit()
    pr.beast_instance_id.advance(reason='Demo: intake complete')
    approve_open(pr)
    made.append((pr.reference, pr.state))

    pr = make_pr('fully Approved', 80000.0)
    pr.action_submit()
    pr.beast_instance_id.advance(reason='Demo: intake complete')
    approve_open(pr)
    clear_budget(pr)
    approve_open(pr)
    made.append((pr.reference, pr.state))

    pr = make_pr('in Sourcing (direct-low route assessed)', 90000.0,
                 free_line=False)  # catalogue-only policy: submitted PRs
                                    # carry approved items (the DRAFT PR
                                    # above keeps the free-line demo)
    pr.action_submit()
    pr.beast_instance_id.advance(reason='Demo: intake complete')
    approve_open(pr)
    clear_budget(pr)
    approve_open(pr)
    pr.beast_instance_id.advance(reason='Demo: to sourcing')
    case = env['beast.sourcing.case'].search([('pr_id', '=', pr.id)], limit=1)
    if case:
        try:
            case.action_assess_route()
        except Exception as e:
            print('route assessment skipped:', e)
    made.append((pr.reference, pr.state))

    ICP.set_param('beast_demo.seed_version', SEED_VERSION)
    env.cr.commit()
    print('Seeded demo records:')
    for ref, state in made:
        print('  %-14s -> %s' % (ref, state))
