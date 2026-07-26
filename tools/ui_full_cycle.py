# -*- coding: utf-8 -*-
"""Playwright + RPC FULL-CYCLE error hunt for BEAST PROC (Track E validation).

Exercises the cost-sheet-era procurement cycle and records every error or flow
that does not make sense:

  A  Backend views compile (RPC fields_view_get): the SoundStorm PR, its
     operational addendum, the tender, the evaluation and the cleaning
     category package all render their form view server-side without error.
     (The heavy /web client is not browser-driven here — the single-worker
     Windows dev server resets those connections; a server-side view compile
     is the reliable equivalent.)
  B  Cost-sheet bid (E3, browser): an invited vendor logs into the portal,
     opens the cost sheet, fills the addendum questions + priced lines and
     submits; totals must recompute (Total Quoted -> Anticipated True Cost).
  C  Reviewer portal (E5b, browser): an external reviewer opens /reviewer/beast,
     opens their evaluation and records a per-criterion score.
  D  Emergency PR wizard (Track F): its form view compiles (RPC).

Portal pages are instrumented for console errors, uncaught JS and HTTP >= 500.
Findings -> docs/uiux/full_cycle/FINDINGS.md.

Usage:  venv\\Scripts\\python.exe tools\\ui_full_cycle.py
Requires the dev server on 8069 with the SoundStorm demo loaded.
"""
import pathlib

import requests
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8069'
DB = 'beast_dev'
PORTAL_PW = 'demo1234'
ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOTS = ROOT / 'docs' / 'uiux' / 'full_cycle'
SHOTS.mkdir(parents=True, exist_ok=True)
PROFILES = SHOTS / '.profiles'

FINDINGS = []       # (severity, area, message)
STEPS = []          # (area, ok, note)


def finding(sev, area, msg):
    FINDINGS.append((sev, area, str(msg)[:300]))
    print('  !! [%s] %s: %s' % (sev, area, str(msg)[:200]))


def step(area, ok, note=''):
    STEPS.append((area, bool(ok), note))
    print('%s %s %s' % ('PASS' if ok else 'FAIL', area,
                        ('- ' + note) if note else ''))


# ------------------------------------------------------------------ RPC
def rpc_session(login, password):
    s = requests.Session()
    res = s.post(BASE + '/web/session/authenticate', json={
        'jsonrpc': '2.0', 'params': {
            'db': DB, 'login': login, 'password': password}}).json()
    uid = res.get('result', {}).get('uid')
    assert uid, 'login failed: %s' % login
    return s


def rpc(s, model, method, *args, **kwargs):
    r = s.post(BASE + '/web/dataset/call_kw/%s/%s' % (model, method),
               json={'jsonrpc': '2.0', 'method': 'call',
                     'params': {'model': model, 'method': method,
                                'args': list(args), 'kwargs': kwargs}}).json()
    if 'error' in r:
        raise RuntimeError(r['error']['data'].get('message', r['error']))
    return r['result']


def create_one(s, model, vals):
    r = rpc(s, model, 'create', [vals])
    return r[0] if isinstance(r, list) else r


def get_or_create(s, model, domain, vals):
    rows = rpc(s, model, 'search', domain, limit=1)
    return rows[0] if rows else create_one(s, model, vals)


def ref(s, xmlid):
    module, name = xmlid.split('.')
    rows = rpc(s, 'ir.model.data', 'search_read',
               [['module', '=', module], ['name', '=', name]], ['res_id'])
    return rows[0]['res_id'] if rows else False


# ------------------------------------------------------------------ seed
# Fixture identity (corrective handoff §7.3): the harness only ever
# touches records it minted itself — never an arbitrary business PR. The
# spine records (PR / sourcing case / tender) are keyed by
# ir.config_parameter markers, exactly like tools/e2e_full_cycle.py;
# children are scoped to the fixture tender. Re-running the harness
# REUSES everything (the tender model additionally enforces one active
# tender per sourcing case — a rerun can no longer mint TND duplicates).
MARK = 'UIFC-CYCLE-1'


def _mark_get(s, key):
    rows = rpc(s, 'ir.config_parameter', 'search_read',
               [['key', '=', '%s.%s' % (MARK, key)]], ['value'])
    return int(rows[0]['value']) if rows else None


def _mark_set(s, key, value):
    full = '%s.%s' % (MARK, key)
    rows = rpc(s, 'ir.config_parameter', 'search', [['key', '=', full]])
    if rows:
        rpc(s, 'ir.config_parameter', 'write', rows, {'value': str(value)})
    else:
        create_one(s, 'ir.config_parameter',
                   {'key': full, 'value': str(value)})


def _fixture(s, key, model, vals):
    """Marker-keyed get-or-create: reuse the record this harness minted on
    an earlier run; mint + mark it otherwise."""
    rid = _mark_get(s, key)
    if rid and rpc(s, model, 'search_count', [['id', '=', rid]]):
        return rid
    rid = create_one(s, model, vals)
    _mark_set(s, key, rid)
    return rid


def reset_fixture(s):
    """Deterministic cleanup of FIXTURE-OWNED records only (children of
    the marked spine, then the spine, then the markers)."""
    tender_id = _mark_get(s, 'tender')
    if tender_id:
        for model, field in (('beast.evaluation.assignment',
                              'evaluation_id.tender_id'),
                             ('beast.evaluation', 'tender_id'),
                             ('beast.vendor.invitation', 'tender_id'),
                             ('beast.tender.criterion', 'tender_id')):
            rows = rpc(s, model, 'search', [[field, '=', tender_id]])
            if rows:
                rpc(s, model, 'unlink', rows)
        rpc(s, 'beast.tender.event', 'unlink', [tender_id])
    for key, model in (('case', 'beast.sourcing.case'),
                       ('pr', 'beast.proc.request')):
        rid = _mark_get(s, key)
        if rid and rpc(s, model, 'search_count', [['id', '=', rid]]):
            rpc(s, model, 'unlink', [rid])
    marks = rpc(s, 'ir.config_parameter', 'search',
                [['key', 'like', MARK + '.%']])
    if marks:
        rpc(s, 'ir.config_parameter', 'unlink', marks)
    print('fixture reset: %s.* cleared' % MARK)


def seed_cycle(s):
    """Cost-sheet-ready tender on the harness's OWN fixture PR + an
    invited vendor (portal login whose partner carries the vendor profile,
    so the invitation's computed portal_user_id resolves) + an in-progress
    evaluation with a scoring assignment for an external-reviewer login.
    Idempotent: every artifact is marker-keyed or tender-scoped."""
    ids = {}
    ev = rpc(s, 'beast.event', 'search_read',
             [['code', '=', 'SS25']], ['id', 'operational_addendum_id'])[0]
    ids['addendum_id'] = ev['operational_addendum_id'][0]

    # the DEDICATED disposable test PR — never a business record
    ids['pr_id'] = _fixture(s, 'pr', 'beast.proc.request', {
        'context_type': 'corporate', 'org_unit_ref': 'UIFC-CYCLE',
        'line_ids': [(0, 0, {'name': 'UIFC cycle fixture line',
                             'quantity': 1.0, 'price_estimate': 1000.0})]})
    case_id = _fixture(s, 'case', 'beast.sourcing.case',
                       {'pr_id': ids['pr_id']})
    tender_id = _fixture(s, 'tender', 'beast.tender.event', {
        'name': 'UIFC Cycle Fixture Tender',
        'sourcing_case_id': case_id,
        'operational_addendum_id': ids['addendum_id']})
    ids['tender_id'] = tender_id
    # children are scoped to the fixture tender — reused, never duplicated
    ids['criterion_id'] = get_or_create(
        s, 'beast.tender.criterion', [['tender_id', '=', tender_id]],
        {'tender_id': tender_id, 'name': 'Method Statement',
         'kind': 'technical', 'weight': 100.0})

    # vendor portal user FIRST; its own partner carries the vendor profile
    portal_group = ref(s, 'base.group_portal')
    vendor_user = get_or_create(s, 'res.users', [['login', '=', 'cycle_vendor']], {
        'name': 'CycleTest Vendor User', 'login': 'cycle_vendor',
        'password': PORTAL_PW, 'email': 'cycle_vendor@beast.test',
        'groups_id': [(6, 0, [portal_group])]})
    ids['vendor_login'] = 'cycle_vendor'
    vpartner = rpc(s, 'res.users', 'read', [vendor_user], ['partner_id'])[0][
        'partner_id'][0]
    profile_id = get_or_create(s, 'beast.vendor.profile',
                               [['partner_id', '=', vpartner]],
                               {'partner_id': vpartner,
                                'qualification_status': 'qualified'})
    inv_id = get_or_create(
        s, 'beast.vendor.invitation',
        [['tender_id', '=', tender_id],
         ['vendor_profile_id', '=', profile_id]],
        {'tender_id': tender_id, 'vendor_profile_id': profile_id})
    rpc(s, 'beast.vendor.invitation', 'write', [inv_id],
        {'state': 'acknowledged'})
    ids['invitation_id'] = inv_id

    # evaluation in-progress + reviewer assignment (unique per tender)
    eval_id = get_or_create(s, 'beast.evaluation',
                            [['tender_id', '=', tender_id]],
                            {'tender_id': tender_id})
    rpc(s, 'beast.evaluation', 'write', [eval_id], {'state': 'in_progress'})
    ids['evaluation_id'] = eval_id
    reviewer_group = ref(s, 'beast_proc_core.group_role_external_reviewer')
    base_user = ref(s, 'base.group_user')
    reviewer_user = get_or_create(s, 'res.users',
                                  [['login', '=', 'cycle_reviewer']], {
        'name': 'CycleTest Reviewer', 'login': 'cycle_reviewer',
        'password': PORTAL_PW, 'email': 'cycle_reviewer@beast.test',
        'groups_id': [(6, 0, [base_user, reviewer_group])]})
    ids['reviewer_login'] = 'cycle_reviewer'
    get_or_create(
        s, 'beast.evaluation.assignment',
        [['evaluation_id', '=', eval_id],
         ['criterion_id', '=', ids['criterion_id']],
         ['evaluator_id', '=', reviewer_user]],
        {'evaluation_id': eval_id, 'criterion_id': ids['criterion_id'],
         'evaluator_id': reviewer_user, 'invitation_id': inv_id})
    return ids


# ------------------------------------------------------------------ A/D via RPC
def flow_backend(s, ids):
    area = 'A-backend'
    targets = [('beast.proc.request', 'PR'),
               ('beast.operational.addendum', 'addendum'),
               ('beast.tender.event', 'tender'),
               ('beast.evaluation', 'evaluation'),
               ('beast.category.package', 'category package'),
               ('beast.vendor.invitation', 'invitation'),
               ('beast.evaluation.score', 'score')]
    for model, label in targets:
        try:
            arch = rpc(s, model, 'fields_view_get', view_type='form')
            ok = bool(arch.get('arch'))
        except Exception as exc:
            ok = False
            finding('VIEWERR', area, '%s form: %s' % (model, exc))
        step('%s form compiles: %s' % (area, label), ok)


def flow_emergency(s):
    area = 'D-emergency'
    model = 'beast.emergency.request.wizard'
    try:
        act = rpc(s, 'ir.actions.act_window', 'search_count',
                  [['res_model', '=', model]])
        if not act:
            finding('UX', area, 'no act_window opens %s' % model)
        arch = rpc(s, model, 'fields_view_get', view_type='form')
        step('%s wizard view compiles' % area, bool(arch.get('arch')),
             '%s action(s)' % act)
    except Exception as exc:
        finding('VIEWERR', area, '%s: %s' % (model, exc))
        step('%s wizard view compiles' % area, False)


# ------------------------------------------------------------------ browser
def instrument(page, area):
    page.on('console', lambda m: (m.type == 'error'
            and 'favicon' not in m.text) and finding('CONSOLE', area, m.text))
    page.on('pageerror', lambda e: finding('JSERROR', area, e))
    page.on('response', lambda r: r.status >= 500
            and finding('HTTP%d' % r.status, area, r.url))


def login(p, persona, user, pw):
    ctx = p.chromium.launch_persistent_context(
        str(PROFILES / persona), headless=True,
        viewport={'width': 1400, 'height': 1000})
    page = ctx.pages[0]
    page.set_default_timeout(20000)
    page.set_default_navigation_timeout(30000)
    instrument(page, persona)
    page.goto(BASE + '/web/session/logout')
    page.goto(BASE + '/web/login')
    page.fill('#login', user)
    page.fill('#password', pw)
    page.click('button[type=submit]')
    page.wait_for_timeout(2500)
    return ctx, page


def shot(page, name):
    try:
        page.screenshot(path=str(SHOTS / ('%s.png' % name)), full_page=True)
    except Exception:
        pass


def flow_costsheet(p, s, ids):
    area = 'B-costsheet'
    ctx, page = login(p, 'vendor', ids['vendor_login'], PORTAL_PW)
    try:
        page.goto('%s/vendor/beast/tender/%s/costsheet'
                  % (BASE, ids['tender_id']))
        page.wait_for_timeout(2500)
        shot(page, 'B_costsheet_open')
        body = page.inner_text('body')
        if 'Cost Sheet' not in body:
            finding('RENDER', area, 'cost-sheet missing; body: %s'
                    % ' '.join(body[:250].split()))
            step('%s render' % area, False)
            return
        step('%s render' % area, True)
        for i in range(page.locator('input[name^="q_"]').count()):
            page.locator('input[name^="q_"]').nth(i).fill(
                'Riyadh base; compliant plan.')
        qty = page.locator('input[name^="l_"][name$="_qty"]')
        dur = page.locator('input[name^="l_"][name$="_dur"]')
        unit = page.locator('input[name^="l_"][name$="_unit"]')
        n = qty.count()
        if n == 0:
            finding('UX', area, 'no priced-line inputs on cost sheet')
        for i in range(n):
            qty.nth(i).fill('2')
            dur.nth(i).fill('10')
            unit.nth(i).fill('150')
        page.locator('button:has-text("Save Cost Sheet")').first.click()
        page.wait_for_timeout(2500)
        shot(page, 'B_costsheet_saved')
        step('%s submit' % area, 'saved' in page.inner_text('body').lower(),
             '%d lines' % n)
        inv = rpc(s, 'beast.vendor.invitation', 'read', [ids['invitation_id']],
                  ['total_quoted_cost', 'anticipated_true_cost',
                   'question_answers_json'])[0]
        step('%s totals recompute' % area,
             bool(inv['total_quoted_cost']) and inv['total_quoted_cost'] > 0,
             'quoted=%s true=%s' % (inv['total_quoted_cost'],
                                    inv['anticipated_true_cost']))
        if not inv.get('question_answers_json'):
            finding('DATA', area, 'question answers not stored on submit')
    finally:
        ctx.close()


def flow_reviewer(p, s, ids):
    area = 'C-reviewer'
    ctx, page = login(p, 'reviewer', ids['reviewer_login'], PORTAL_PW)
    try:
        page.goto(BASE + '/reviewer/beast')
        page.wait_for_timeout(2000)
        shot(page, 'C_home')
        if 'My Reviews' not in page.inner_text('body'):
            finding('RENDER', area, 'reviewer home missing; body: %s'
                    % ' '.join(page.inner_text('body')[:250].split()))
            step('%s home' % area, False)
            return
        step('%s home' % area, True)
        page.goto('%s/reviewer/beast/eval/%s' % (BASE, ids['evaluation_id']))
        page.wait_for_timeout(2000)
        shot(page, 'C_eval')
        if 'Score' not in page.inner_text('body'):
            finding('RENDER', area, 'reviewer scoring page missing heading')
            step('%s eval page' % area, False)
            return
        step('%s eval page' % area, True)
        sc = page.locator('input[name$="_score"]')
        if sc.count() == 0:
            finding('UX', area, 'no score inputs on reviewer eval page')
            step('%s score' % area, False)
            return
        sc.first.fill('78')
        rs = page.locator('input[name$="_reason"]')
        if rs.count():
            rs.first.fill('Solid, compliant method statement.')
        page.locator('button:has-text("Submit Scores")').first.click()
        page.wait_for_timeout(2500)
        shot(page, 'C_scored')
        recorded = 'Recorded' in page.inner_text('body')
        cnt = rpc(s, 'beast.evaluation.score', 'search_count',
                  [['evaluation_id', '=', ids['evaluation_id']]])
        step('%s score submit' % area, recorded and cnt >= 1, 'scores=%s' % cnt)
    finally:
        ctx.close()


def write_report():
    lines = ['# BEAST PROC - Playwright full-cycle findings', '',
             '## Steps', '', '| Area | Result | Note |', '|---|---|---|']
    for area, ok, note in STEPS:
        lines.append('| %s | %s | %s |' % (area, 'PASS' if ok else 'FAIL', note))
    lines += ['', '## Findings (errors / flows that do not make sense)', '']
    if not FINDINGS:
        lines.append('_No console / JS / HTTP-500 / render findings captured._')
    else:
        lines += ['| Severity | Area | Detail |', '|---|---|---|']
        for sev, area, msg in FINDINGS:
            lines.append('| %s | %s | %s |'
                         % (sev, area, msg.replace('|', '\\|')))
    (SHOTS / 'FINDINGS.md').write_text('\n'.join(lines), encoding='utf-8')
    print('\nReport: %s' % (SHOTS / 'FINDINGS.md'))


def main():
    import sys
    s = rpc_session('admin', 'admin')
    if '--reset' in sys.argv:
        reset_fixture(s)
        return
    print('seeding cycle ...')
    ids = seed_cycle(s)
    print('seeded:', ids)
    flow_backend(s, ids)
    flow_emergency(s)
    with sync_playwright() as p:
        for fn in (flow_costsheet, flow_reviewer):
            try:
                fn(p, s, ids)
            except Exception as exc:
                finding('FLOWCRASH', fn.__name__, exc)
    write_report()
    passed = sum(1 for _, ok, _ in STEPS if ok)
    print('\n%d/%d steps passed; %d findings'
          % (passed, len(STEPS), len(FINDINGS)))


if __name__ == '__main__':
    main()
