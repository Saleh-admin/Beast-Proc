# -*- coding: utf-8 -*-
"""Seed sourcing/tendering test scenarios into beast_dev (run via odoo shell).

    venv\\Scripts\\python.exe odoo\\odoo-bin shell -c odoo.conf -d beast_dev --no-http < tools\\seed_sourcing_scenarios.py

Part A — five EVENT-context PRs across the value bands (spend classification set,
policy-suggested evaluation template), moved to the SOURCING stage so each shows
its recommended route (direct_low / rfq / rfp / tender).

Part B — one tender at the TENDERING stage with three invited vendors who have
each submitted a cost-sheet bid, plus a Technical committee 'self' survey (the
committee's technical scoring instrument; per Track E6 vendors bid via the cost
sheet, not surveys).

Idempotent by org_unit_ref / tender name — safe to re-run.
"""
from datetime import timedelta
from odoo import fields

env = env  # provided by odoo shell  # noqa: F821


def line_vals(item, uom, amount):
    return [(0, 0, {'name': '%s' % item.name, 'catalogue_item_id': item.id,
                    'quantity': 1.0, 'uom_id': uom.id,
                    'price_estimate': amount})]


# ---- shared references -------------------------------------------------
wf = env.ref('beast_proc_pr.workflow_beast_pr')
event = env['beast.event'].search([('code', '=', 'SS25')], limit=1)
addendum = event.operational_addendum_id
uom = env.ref('uom.product_uom_unit')
cleaning_item = env['beast.catalogue.item'].search(
    [('name', 'like', 'Cleaning')], limit=1) \
    or env['beast.catalogue.item'].search([('state', '=', 'published')], limit=1)
# a spend classification (prefer a cleaning/venue-services pool)
spend_pool = env['beast.spend.pool'].search(
    ['|', '|', ('name', 'ilike', 'clean'), ('name', 'ilike', 'facility'),
     ('name', 'ilike', 'venue'), ('level', '=', 'category')], limit=1) \
    or env['beast.spend.pool'].search([('level', '=', 'category')], limit=1)
print('event=%s addendum=%s item=%s spend_pool=%s'
      % (event.code, addendum.name, cleaning_item.name, spend_pool.display_name))


def make_pr(amount, org_ref, need_days=75):
    existing = env['beast.proc.request'].search(
        [('org_unit_ref', '=', org_ref)], limit=1)
    if existing:
        return existing
    pr = env['beast.proc.request'].create({
        'context_type': 'event',
        'event_id': event.id,
        'org_unit_ref': org_ref,
        'spend_pool_id': spend_pool.id,
        'need_date': fields.Date.context_today(env.user)
        + timedelta(days=need_days),
        'description': 'Cleaning services scenario (%s)' % org_ref,
        'line_ids': line_vals(cleaning_item, uom, amount),
    })
    pr.write({'submitted_at': fields.Datetime.now()})
    inst = env['beast.workflow.instance'].create({
        'workflow_id': wf.id, 'model_name': pr._name, 'res_id': pr.id})
    inst._enter_stage(wf.get_stage('sourcing'))
    return pr


def ensure_assessed(pr):
    """Auto-intake opens the case; the ROUTE is assessed by an explicit buyer
    action — trigger it (idempotent: skip if already recommended)."""
    case = env['beast.sourcing.case'].search([('pr_id', '=', pr.id)], limit=1)
    if case and not case.recommended_route:
        case.action_assess_route()
    return case


#: policy-suggested evaluation template per route band.
ROUTE_TEMPLATE = {
    'direct_low': 'Low Value Procurement',
    'rfq': 'Medium Value Procurement',
    'rfp': 'High Value Procurement',
    'tender': 'Standard Tender Scorecard (Policy §3.4)',
}


def suggest_template(pr, case):
    """Set the policy-suggested tender template for the assessed route,
    honouring the route's allowed-template restriction."""
    if pr.suggested_evaluation_template_id:
        return pr.suggested_evaluation_template_id
    want = ROUTE_TEMPLATE.get(case.recommended_route)
    tmpl = env['beast.evaluation.template'].search(
        [('name', '=', want)], limit=1) if want else False
    allowed = pr.route_allowed_template_ids
    if not tmpl or (allowed and tmpl not in allowed):
        tmpl = allowed[:1]
    if tmpl:
        pr.suggested_evaluation_template_id = tmpl.id
    return pr.suggested_evaluation_template_id


# ---- Part A: sourcing-phase spread across the bands --------------------
print('\n=== Part A: sourcing-phase PRs across value bands ===')
BANDS = [(50000.0, 'SCEN-SRC-050K'), (300000.0, 'SCEN-SRC-300K'),
         (1200000.0, 'SCEN-SRC-1M2'), (3000000.0, 'SCEN-SRC-3M'),
         (5000000.0, 'SCEN-SRC-5M')]
for amount, ref in BANDS:
    pr = make_pr(amount, ref)
    case = ensure_assessed(pr)
    suggest_template(pr, case)
    tmpl = pr.suggested_evaluation_template_id.name or '-'
    print('  %-14s SAR %11.0f -> route=%-11s min_vendors=%s qualified=%s '
          'suggested_template=%s'
          % (ref, amount, case.recommended_route, case.min_vendor_threshold,
             case.qualified_vendor_count, tmpl))


# ---- Part B: tendering-stage tender with 3 vendors bidding -------------
print('\n=== Part B: tendering-stage tender, 3 vendors bidding ===')
pr_t = make_pr(3000000.0, 'SCEN-TND-MULTI', need_days=90)
case_t = ensure_assessed(pr_t)
suggest_template(pr_t, case_t)

TNAME = 'SoundStorm Cleaning — Open Tender (scenario)'
tender = env['beast.tender.event'].search([('name', '=', TNAME)], limit=1)
if not tender:
    resp_tmpl = env['beast.response.template'].search(
        [('state', '=', 'published'), ('name', 'like', 'Tender')], limit=1)
    tender = env['beast.tender.event'].create({
        'name': TNAME,
        'sourcing_case_id': case_t.id,
        'operational_addendum_id': addendum.id,
        'template_id': resp_tmpl.id if resp_tmpl else False,
        'criteria_ids': [
            (0, 0, {'name': 'Method Statement', 'kind': 'technical',
                    'weight': 60.0, 'sequence': 1}),
            (0, 0, {'name': 'HSE Plan', 'kind': 'technical',
                    'weight': 40.0, 'sequence': 2}),
            (0, 0, {'name': 'Price Competitiveness', 'kind': 'commercial',
                    'weight': 100.0, 'is_price': True, 'sequence': 3}),
        ],
    })

# invite three qualified vendors + submit a cost-sheet bid for each
vendors = env['beast.vendor.profile'].search(
    [('qualification_status', '=', 'qualified')], limit=3)
if len(vendors) < 3:
    for i in range(3 - len(vendors)):
        p = env['res.partner'].create({'name': 'Scenario Cleaning Co %s' % (i + 1)})
        vendors |= env['beast.vendor.profile'].create(
            {'partner_id': p.id, 'qualification_status': 'qualified'})

classes = addendum.classification_ids
for idx, vp in enumerate(vendors):
    inv = env['beast.vendor.invitation'].search(
        [('tender_id', '=', tender.id), ('vendor_profile_id', '=', vp.id)],
        limit=1)
    if not inv:
        inv = env['beast.vendor.invitation'].create(
            {'tender_id': tender.id, 'vendor_profile_id': vp.id})
    inv.write({'state': 'acknowledged'})
    # build a cost sheet from the addendum's expected lines (bids differ)
    unit = 120.0 + idx * 25.0
    cost_lines = []
    for cls in classes:
        for ln in cls.line_ids:
            cost_lines.append({
                'classification_id': cls.id, 'name': ln.name,
                'qty_needed': 2.0, 'duration_days': 10.0, 'unit_cost': unit})
    answers = {str(q.id): 'Vendor %s response for %s'
               % (idx + 1, q.name) for q in addendum.question_ids}
    inv.submit_cost_sheet(answers=answers, cost_lines=cost_lines)

# release the tender so it reads as live/tendering
if tender.state == 'draft':
    tender.write({'state': 'released'})

# a Technical committee + 'self' survey (committee scoring instrument)
committee = env['beast.committee'].search(
    [('tender_id', '=', tender.id), ('committee_type', '=', 'Technical')],
    limit=1)
if not committee:
    committee = env['beast.committee'].create(
        {'tender_id': tender.id, 'name': 'Technical', 'committee_type': 'Technical'})
survey = env['survey.survey'].search(
    [('title', '=', 'Cleaning Technical Evaluation')], limit=1) \
    or env['survey.survey'].create(
        {'title': 'Cleaning Technical Evaluation', 'scoring_success_min': 60.0})
if not committee.survey_line_ids:
    env['beast.committee.survey'].create(
        {'committee_id': committee.id, 'survey_id': survey.id,
         'kind': 'self', 'weight': 100.0})

# move the PR to the TENDERING stage
inst_t = env['beast.workflow.instance'].search(
    [('res_id', '=', pr_t.id), ('model_name', '=', pr_t._name)], limit=1)
if inst_t and inst_t.current_stage_id.code != 'tendering':
    inst_t._enter_stage(wf.get_stage('tendering'))

env.cr.commit()
invs = env['beast.vendor.invitation'].search([('tender_id', '=', tender.id)])
print('  tender=%s state=%s vendors=%s' % (tender.reference, tender.state, len(invs)))
for inv in invs:
    print('    - %-28s quoted=%s true=%s answered=%s'
          % (inv.vendor_profile_id.partner_id.name, inv.total_quoted_cost,
             inv.anticipated_true_cost, bool(inv.question_answers_json)))
print('  committee=%s surveys=%s | PR %s at stage %s'
      % (committee.name, len(committee.survey_line_ids), pr_t.reference,
         (inst_t.current_stage_id.code if inst_t else '?')))
print('\nDONE — scenarios committed to beast_dev.')
