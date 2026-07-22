# -*- coding: utf-8 -*-
"""Seed a VARIED, fully-populated set of sourcing/tendering scenarios into
beast_dev (run via odoo shell):

    venv\\Scripts\\python.exe odoo\\odoo-bin shell -c odoo.conf -d beast_dev --no-http < tools\\seed_sourcing_scenarios.py

Coverage: value bands (direct_low/rfq/rfp/tender), urgency (direct_urgent),
active framework (framework_calloff), emergency (business continuity),
event vs corporate context (event fills the 4 required scope documents),
multi-category PR, a TENDERING-stage tender (3 vendors, cost-sheet bids +
answered addendum questions) and an EVALUATION-stage tender (committee
scoring in progress).

Every PR carries department, spend classification, need date, justification,
required scope documents (event) and a policy-suggested evaluation template.
Resilient + idempotent: commits per scenario; Part B/C isolated so a failure
never loses earlier work; safe to re-run.
"""
import base64
from datetime import timedelta
from odoo import fields

env = env  # provided by odoo shell  # noqa: F821

wf = env.ref('beast_proc_pr.workflow_beast_pr')
event = env['beast.event'].search([('code', '=', 'SS25')], limit=1)
addendum = event.operational_addendum_id
uom = env.ref('uom.product_uom_unit')


def item(name):
    return env['beast.catalogue.item'].search([('name', 'like', name)], limit=1) \
        or env['beast.catalogue.item'].search([('state', '=', 'published')], limit=1)


def pool(hint):
    return env['beast.spend.pool'].search(
        [('name', 'ilike', hint), ('level', 'in', ('category', 'subcategory'))],
        limit=1) or env['beast.spend.pool'].search([('level', '=', 'category')], limit=1)


def dept(name):
    return env['hr.department'].search([('name', '=', name)], limit=1)


def dummy(label):
    return base64.b64encode(('%s -- BEAST PROC sample.' % label).encode()).decode()


ROUTE_TEMPLATE = {
    'direct_low': 'Low Value Procurement', 'direct_urgent': 'Low Value Procurement',
    'framework_calloff': 'Low Value Procurement', 'rfq': 'Medium Value Procurement',
    'rfp': 'High Value Procurement',
    'tender': 'Standard Tender Scorecard (Policy §3.4)',
}


def suggest_template(pr, case):
    if pr.suggested_evaluation_template_id:
        return
    want = ROUTE_TEMPLATE.get(case.recommended_route)
    tmpl = env['beast.evaluation.template'].search([('name', '=', want)], limit=1) \
        if want else env['beast.evaluation.template']
    allowed = pr.route_allowed_template_ids
    if not tmpl or (allowed and tmpl not in allowed):
        tmpl = allowed[:1]
    if tmpl:
        pr.suggested_evaluation_template_id = tmpl.id


def build_pr(sc):
    pr = env['beast.proc.request'].search([('org_unit_ref', '=', sc['ref'])], limit=1)
    is_event = sc.get('event', sc['ctx'] == 'event')
    lines = [(0, 0, {'name': it.name, 'catalogue_item_id': it.id, 'quantity': 1.0,
                     'uom_id': uom.id, 'price_estimate': amt})
             for it, _p, amt in sc['lines']]
    vals = {
        'context_type': sc['ctx'], 'org_unit_ref': sc['ref'],
        'department_id': dept(sc['dept']).id, 'spend_pool_id': sc['lines'][0][1].id,
        'need_date': fields.Date.context_today(env.user) + timedelta(days=sc.get('need', 75)),
        'description': sc.get('desc', 'Sample request (%s)' % sc['ref']),
        'business_continuity': sc.get('business_continuity', False),
        'line_ids': lines,
    }
    if is_event:
        vals.update({
            'event_id': event.id,
            'scope_of_work_file': dummy('Scope of Work'), 'scope_of_work_filename': 'scope_of_work.txt',
            'specification_file': dummy('Specification'), 'specification_filename': 'specification.txt',
            'schedule_file': dummy('Schedule'), 'schedule_filename': 'schedule.txt',
            'cost_estimate_file': dummy('Cost Estimate'), 'cost_estimate_filename': 'cost_estimate.txt',
        })
    if not pr:
        pr = env['beast.proc.request'].create(vals)
        pr.write({'submitted_at': fields.Datetime.now()})
        inst = env['beast.workflow.instance'].create(
            {'workflow_id': wf.id, 'model_name': pr._name, 'res_id': pr.id})
        # always enter SOURCING first (auto-creates the case); the caller
        # advances further stages after the tender is built.
        inst._enter_stage(wf.get_stage('sourcing'))
    case = env['beast.sourcing.case'].search([('pr_id', '=', pr.id)], limit=1)
    if not case:                         # heal a PR advanced without a case
        env['beast.sourcing.case'].sudo().create_for_pr(pr)
        case = env['beast.sourcing.case'].search([('pr_id', '=', pr.id)], limit=1)
    if case and not case.recommended_route:
        case.action_assess_route()
    if case:
        suggest_template(pr, case)
    return pr, case


def build_tender(case, name, n_vendors, target_state='released'):
    tender = env['beast.tender.event'].search([('name', '=', name)], limit=1)
    if not tender:
        resp = env['beast.response.template'].search(
            [('state', '=', 'published'), ('name', 'like', 'Tender')], limit=1)
        tender = env['beast.tender.event'].create({
            'name': name, 'sourcing_case_id': case.id,
            'operational_addendum_id': addendum.id,
            'template_id': resp.id if resp else False,
            'submission_deadline': fields.Datetime.now() + timedelta(days=14),
            'criteria_ids': [
                (0, 0, {'name': 'Method Statement', 'kind': 'technical', 'weight': 60.0, 'sequence': 1}),
                (0, 0, {'name': 'HSE Plan', 'kind': 'technical', 'weight': 40.0, 'sequence': 2}),
                (0, 0, {'name': 'Price Competitiveness', 'kind': 'commercial', 'weight': 100.0, 'is_price': True, 'sequence': 3}),
            ]})
    if not tender.submission_deadline:
        tender.write({'submission_deadline': fields.Datetime.now() + timedelta(days=14)})
    vendors = env['beast.vendor.profile'].search(
        [('qualification_status', '=', 'qualified')], limit=n_vendors)
    classes = addendum.classification_ids
    for idx, vp in enumerate(vendors):
        inv = env['beast.vendor.invitation'].search(
            [('tender_id', '=', tender.id), ('vendor_profile_id', '=', vp.id)], limit=1)
        if not inv:
            inv = env['beast.vendor.invitation'].create(
                {'tender_id': tender.id, 'vendor_profile_id': vp.id})
        inv.write({'state': 'acknowledged'})
        if not inv.cost_line_ids:
            unit = 120.0 + idx * 25.0
            cl = [{'classification_id': c.id, 'name': ln.name, 'qty_needed': 2.0,
                   'duration_days': 10.0, 'unit_cost': unit}
                  for c in classes for ln in c.line_ids]
            ans = {str(q.id): 'Vendor %s: %s' % (idx + 1, q.name)
                   for q in addendum.question_ids}
            inv.submit_cost_sheet(answers=ans, cost_lines=cl)
    if tender.state == 'draft' and target_state != 'draft':
        tender.write({'state': target_state})
    return tender, vendors


# ---- Part A: sourcing-phase matrix -------------------------------------
clean = item('Cleaning')
SCEN = [
    dict(ref='SCEN-EVT-050K', ctx='event', dept='Events Production', need=75,
         lines=[(clean, pool('clean'), 50000.0)], desc='Cleaning — small BOH scope'),
    dict(ref='SCEN-EVT-300K', ctx='event', dept='Events Production', need=75,
         lines=[(clean, pool('clean'), 300000.0)], desc='Cleaning — main arena'),
    dict(ref='SCEN-EVT-1M2', ctx='event', dept='Events Production', need=75,
         lines=[(clean, pool('clean'), 1200000.0)], desc='Cleaning — full-site'),
    dict(ref='SCEN-EVT-3M', ctx='event', dept='Events Production', need=75,
         lines=[(clean, pool('clean'), 3000000.0)], desc='Cleaning — multi-zone'),
    dict(ref='SCEN-EVT-5M', ctx='event', dept='Events Production', need=90,
         lines=[(clean, pool('clean'), 5000000.0)], desc='Cleaning — festival-wide'),
    dict(ref='SCEN-COR-IT-080K', ctx='corporate', dept='Technology', need=60,
         lines=[(item('IT Consulting'), pool('technology'), 80000.0)],
         desc='Corporate IT advisory retainer'),
    dict(ref='SCEN-COR-AV-900K', ctx='corporate', dept='Events Production', need=60,
         lines=[(item('AV Production'), pool('audio'), 900000.0)],
         desc='Corporate AV production package'),
    dict(ref='SCEN-URG-060K', ctx='event', dept='Events Production', need=3,
         lines=[(item('Generator'), pool('power'), 60000.0)],
         desc='Urgent generator rental — short lead'),
    dict(ref='SCEN-FWK-IT-120K', ctx='corporate', dept='Technology', need=45,
         lines=[(item('Laptop'), pool('technology'), 120000.0)],
         desc='Laptop refresh — framework call-off'),
    dict(ref='SCEN-EMG-250K', ctx='event', dept='Events Production', need=2,
         business_continuity=True, lines=[(item('Security'), pool('security'), 250000.0)],
         desc='Emergency crowd-safety cover'),
    dict(ref='SCEN-MULTI-1M5', ctx='event', dept='Events Production', need=70,
         lines=[(item('Stage & Rigging'), pool('production'), 900000.0),
                (item('AV Production'), pool('audio'), 600000.0)],
         desc='Combined staging + AV package'),
]

print('=== Part A: sourcing-phase scenarios ===')
print('%-18s %-10s %5s %11s  %-17s %-4s %-4s %s'
      % ('ref', 'context', 'lines', 'amount', 'route', 'min', 'qual', 'template'))
for sc in SCEN:
    try:
        pr, case = build_pr(sc)
        print('%-18s %-10s %5d %11.0f  %-17s %-4s %-4s %s'
              % (sc['ref'], sc['ctx'], len(pr.line_ids), pr.amount_total,
                 case.recommended_route if case else '-',
                 case.min_vendor_threshold if case else '-',
                 case.qualified_vendor_count if case else '-',
                 pr.suggested_evaluation_template_id.name or '-'))
        env.cr.commit()
    except Exception as _e:
        env.cr.rollback()
        print('  %s FAILED: %s' % (sc['ref'], str(_e)[:100]))


# ---- Part B: tendering-stage tender ------------------------------------
print('\n=== Part B: TENDERING stage (3 vendors bidding) ===')
try:
    pr_b, case_b = build_pr(dict(
        ref='SCEN-TND-B', ctx='event', dept='Events Production', need=90,
        stage='tendering', lines=[(clean, pool('clean'), 3000000.0)],
        desc='Cleaning open tender — live bidding'))
    tender_b, _vb = build_tender(case_b, 'SoundStorm Cleaning — Open Tender (scenario B)', 3)
    inst_b = env['beast.workflow.instance'].search(
        [('res_id', '=', pr_b.id), ('model_name', '=', pr_b._name)], limit=1)
    if inst_b and inst_b.current_stage_id.code != 'tendering':
        inst_b._enter_stage(wf.get_stage('tendering'))
    env.cr.commit()
    for inv in tender_b.invitation_ids:
        print('  %-26s quoted=%.0f answered=%s'
              % (inv.vendor_profile_id.partner_id.name, inv.total_quoted_cost,
                 bool(inv.question_answers_json)))
    print('  tender=%s state=%s deadline=%s PR-stage=%s'
          % (tender_b.reference, tender_b.state, tender_b.submission_deadline,
             inst_b.current_stage_id.code if inst_b else '?'))
except Exception as _e:
    env.cr.rollback()
    print('  Part B FAILED: %s' % str(_e)[:140])


# ---- Part C: evaluation-stage tender -----------------------------------
print('\n=== Part C: EVALUATION stage (committee scoring in progress) ===')
try:
    pr_c, case_c = build_pr(dict(
        ref='SCEN-EVAL-4M', ctx='event', dept='Events Production', need=120,
        stage='evaluation', lines=[(clean, pool('clean'), 4000000.0)],
        desc='Cleaning tender under committee evaluation'))
    tender_c, _vc = build_tender(case_c, 'SoundStorm Cleaning — Evaluation (scenario)', 3,
                                 target_state='submission_closed')
    ev = env['beast.evaluation'].search([('tender_id', '=', tender_c.id)], limit=1) \
        or env['beast.evaluation'].create({'tender_id': tender_c.id})
    if ev.state != 'in_progress':
        ev.write({'state': 'in_progress'})
    committee = env['beast.committee'].search(
        [('tender_id', '=', tender_c.id), ('committee_type', '=', 'Technical')], limit=1) \
        or env['beast.committee'].create(
            {'tender_id': tender_c.id, 'name': 'Technical',
             'committee_type': 'Technical', 'evaluation_id': ev.id})
    if not ev.committee_id:                     # link the main committee
        ev.write({'committee_id': committee.id})
    scorer = env['res.users'].search([('login', '=', 'cycle_reviewer')], limit=1) \
        or env.ref('base.user_admin')
    if not env['beast.evaluation.assignment'].search([('evaluation_id', '=', ev.id)]):
        for crit in tender_c.criteria_ids.filtered(lambda c: c.kind == 'technical'):
            asg = env['beast.evaluation.assignment'].create({
                'evaluation_id': ev.id, 'criterion_id': crit.id, 'evaluator_id': scorer.id})
            for i, inv in enumerate(tender_c.invitation_ids):
                env['beast.evaluation.score'].create({
                    'assignment_id': asg.id, 'invitation_id': inv.id,
                    'score': 70.0 + i * 5.0,
                    'reason': 'Committee assessment of %s'
                    % inv.vendor_profile_id.partner_id.name})
    inst_c = env['beast.workflow.instance'].search(
        [('res_id', '=', pr_c.id), ('model_name', '=', pr_c._name)], limit=1)
    if inst_c and inst_c.current_stage_id.code != 'evaluation':
        inst_c._enter_stage(wf.get_stage('evaluation'))
    env.cr.commit()
    scores = env['beast.evaluation.score'].search_count([('evaluation_id', '=', ev.id)])
    print('  tender=%s state=%s evaluation=%s scores=%s PR-stage=%s'
          % (tender_c.reference, tender_c.state, ev.state, scores,
             inst_c.current_stage_id.code if inst_c else '?'))
except Exception as _e:
    env.cr.rollback()
    print('  Part C FAILED: %s' % str(_e)[:140])

print('\nDONE — varied scenarios committed to beast_dev.')
