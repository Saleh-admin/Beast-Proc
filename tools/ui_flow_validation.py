# -*- coding: utf-8 -*-
"""Playwright USER-FLOW validation for BEAST PROC (user request 2026-07-16).

The screenshot sweep proves rendering; THIS harness proves the journeys:
data is seeded over JSON-RPC, then real browser sessions — one persistent
context per persona — click through the flows and assert the UX contract:

  S1  Requester UX on a draft PR: pre-submission checklist + DoA preview
      panels render; the Lines grid shows the intent columns.
  S2  Submit from the form: statusbar reaches SUBMITTED, the next-action
      banner explains the intake hand-off.
  S3  Approver journey: Advance → Business Review; the assigned approver
      sees Approve/Refuse on the PR, approves; Budget Check shows the
      FP&A pending-on banner and the journey rail's YOU ARE HERE NOW.
  S4  Claim pool (150k PR): each role member sees CLAIM APPROVAL (no
      Approve) while unassigned; after approver 2 claims, approver 1
      stops seeing the ticket and approver 2 sees Approve.
  S5  Notifications inbox: the approver has unread rows with Open.
  S6  Role workspace: tasks expose Open Record.

Usage:  venv\\Scripts\\python.exe tools\\ui_flow_validation.py
Requires the dev server on 8069 + seed v3 demo data (both approvers).
Exit code != 0 when any assertion fails; results table on stdout.
"""
import pathlib
import sys
import time

import requests
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8069'
DB = 'beast_dev'
ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOTS = ROOT / 'docs' / 'uiux' / 'flow_validation'
SHOTS.mkdir(parents=True, exist_ok=True)
PROFILES = ROOT / 'docs' / 'uiux' / '.flow_profiles'

RESULTS = []


def check(name, ok, note=''):
    RESULTS.append((name, bool(ok), note))
    print('%s %s %s' % ('PASS' if ok else 'FAIL', name,
                        ('— ' + note) if note else ''))


# ---------------------------------------------------------------- RPC seed
def rpc_session(login, password):
    s = requests.Session()
    res = s.post(BASE + '/web/session/authenticate', json={
        'jsonrpc': '2.0', 'params': {
            'db': DB, 'login': login, 'password': password}}).json()
    assert res.get('result', {}).get('uid'), 'login failed: %s' % login
    return s


def rpc(s, model, method, args, kwargs=None):
    r = s.post(BASE + '/web/dataset/call_kw/%s/%s' % (model, method),
               json={'jsonrpc': '2.0', 'method': 'call',
                     'params': {'model': model, 'method': method,
                                'args': args, 'kwargs': kwargs or {}}}).json()
    if 'error' in r:
        raise RuntimeError(r['error']['data'].get('message'))
    return r['result']


def seed_pr(s, amount_each, name):
    """A fresh corporate PR with one catalogue line (RPC — the browser
    part validates UX, not data entry plumbing)."""
    item = rpc(s, 'beast.catalogue.item', 'search_read',
               [[['state', '=', 'published']], ['id', 'name', 'uom_id']],
               {'limit': 1})[0]
    dept = rpc(s, 'hr.department', 'search_read',
               [[], ['id']], {'limit': 1})[0]
    aa = {}
    for lvl, code in ((1, 'BU-100'), (2, 'CC-2100'), (3, 'PRJ-SS26'),
                      (4, 'CAT-ITHW'), (9, 'EVT-SS26')):
        rows = rpc(s, 'account.analytic.account', 'search_read',
                   [[['code', '=', code]], ['id']], {'limit': 1})
        aa[lvl] = rows and rows[0]['id']
    vals = {
        'context_type': 'corporate',
        'department_id': dept['id'],
        'description': name,
        'need_date': time.strftime('%Y-%m-%d',
                                   time.localtime(time.time() + 45 * 86400)),
        'line_ids': [(0, 0, {
            'catalogue_item_id': item['id'],
            'name': '%s — %s' % (item['name'], name),
            'quantity': 1.0,
            'uom_id': item['uom_id'][0],
            'price_estimate': amount_each,
        })],
    }
    for lvl, aid in aa.items():
        if aid:
            vals['analytic_account_ids_level_%d' % lvl] = aid
    pr_id = rpc(s, 'beast.proc.request', 'create', [vals])
    ref = rpc(s, 'beast.proc.request', 'read',
              [[pr_id], ['reference']])[0]['reference']
    return pr_id, ref


# ---------------------------------------------------------------- browser
def make_page(p, persona, login, password):
    ctx = p.chromium.launch_persistent_context(
        str(PROFILES / persona), headless=True,
        viewport={'width': 1920, 'height': 1080})
    page = ctx.pages[0]
    page.goto(BASE + '/web/session/logout')
    page.goto(BASE + '/web/login')
    page.fill('#login', login)
    page.fill('#password', password)
    page.click('button[type=submit]')
    for _ in range(10):
        page.goto(BASE + '/web')
        try:
            page.wait_for_selector('.o_main_navbar', timeout=20000)
            break
        except Exception:
            page.wait_for_timeout(1000)
    return ctx, page


def goto_wait(page, url, selector, settle=1800):
    for attempt in range(4):
        if attempt:
            # a hash-only goto is a SAME-DOCUMENT navigation: once the
            # webclient swallowed the state (home menu race) re-goto with
            # the identical URL is a no-op — force a full boot instead
            page.goto('about:blank')
        page.goto(url)
        try:
            page.wait_for_selector(selector, timeout=60000)
            page.wait_for_timeout(settle)
            return
        except Exception:
            page.wait_for_timeout(2000)
    try:
        page.screenshot(path=str(SHOTS / 'goto_fail.png'))
        body = ' | '.join(page.inner_text('body')[:400].splitlines())
    except Exception:
        body = '?'
    raise RuntimeError('did not render: %s (%s) — body: %s'
                       % (url, selector, body))


def open_pr(page, pr_id):
    goto_wait(page,
              '%s/web#id=%s&model=beast.proc.request&view_type=form'
              % (BASE, pr_id), '.o_form_view')


def btn(page, name):
    return page.locator('button[name="%s"]:visible' % name)


def click_btn(page, name, confirm=True):
    b = btn(page, name)
    b.first.click()
    page.wait_for_timeout(800)
    if confirm:
        dlg = page.locator('.modal:visible button.btn-primary')
        if dlg.count():
            dlg.first.click()
    page.wait_for_timeout(2200)


def shot(page, name):
    page.screenshot(path=str(SHOTS / ('%s.png' % name)), full_page=False)


def main():
    admin = rpc_session('admin', 'admin')

    pr_small_id, pr_small_ref = seed_pr(admin, 40000.0, 'FlowVal small')
    pr_pool_id, pr_pool_ref = seed_pr(admin, 150000.0, 'FlowVal pool')
    print('seeded:', pr_small_ref, pr_pool_ref)

    with sync_playwright() as p:
        actx, apage = make_page(p, 'admin', 'admin', 'admin')
        c1, appr1 = make_page(p, 'appr1', 'beast_demo_approver', 'Demo!2026')
        c2, appr2 = make_page(p, 'appr2', 'beast_demo_approver2', 'Demo!2026')

        # ---- S1: requester UX on the draft
        open_pr(apage, pr_small_id)
        body = apage.content()
        check('S1 checklist panel renders', 'Ready to submit' in body)
        check('S1 DoA preview renders', 'This total' in body)
        check('S1 lines grid intent columns',
              'To Catalogue' in body and 'Subtotal' in body)
        shot(apage, 's1_draft_requester')

        # ---- S2: submit from the form
        click_btn(apage, 'action_submit')
        open_pr(apage, pr_small_id)
        body = apage.content()
        check('S2 submitted state reached', 'SUBMITTED' in body.upper())
        check('S2 banner explains intake',
              'Start Business Review' in body)
        shot(apage, 's2_submitted')

        # ---- S3: contextual hand-off (Start Business Review) + approver decides
        click_btn(apage, 'action_do_next')
        open_pr(appr1, pr_small_id)
        body1 = appr1.content()
        check('S3 assigned approver sees Approve',
              btn(appr1, 'action_approve_request').count() > 0)
        click_btn(appr1, 'action_approve_request')
        open_pr(appr1, pr_small_id)
        body1 = appr1.content()
        check('S3 budget check banner names FP&A',
              'Pending on FP' in body1 or 'budget cleared' in body1)
        check('S3 journey shows YOU ARE HERE', 'YOU ARE HERE NOW' in body1)
        shot(appr1, 's3_budget_check')

        # ---- S4: claim pool on the 150k PR (role row band 100k-500k)
        open_pr(apage, pr_pool_id)
        click_btn(apage, 'action_submit')
        open_pr(apage, pr_pool_id)
        click_btn(apage, 'action_do_next')
        open_pr(appr1, pr_pool_id)
        open_pr(appr2, pr_pool_id)
        check('S4 unassigned: approver1 sees CLAIM (no Approve)',
              btn(appr1, 'action_claim_request').count() > 0
              and btn(appr1, 'action_approve_request').count() == 0)
        check('S4 unassigned: approver2 sees CLAIM too',
              btn(appr2, 'action_claim_request').count() > 0)
        shot(appr1, 's4_pool_unclaimed')
        if btn(appr2, 'action_claim_request').count():
            click_btn(appr2, 'action_claim_request')
            open_pr(appr2, pr_pool_id)
            open_pr(appr1, pr_pool_id)
            check('S4 claimed: approver2 sees Approve',
                  btn(appr2, 'action_approve_request').count() > 0)
            check('S4 claimed: approver1 lost the ticket',
                  btn(appr1, 'action_approve_request').count() == 0
                  and btn(appr1, 'action_claim_request').count() == 0)
            shot(appr2, 's4_pool_claimed')
        else:
            check('S4 claimed: approver2 sees Approve', False,
                  'skipped — no claim button')
            check('S4 claimed: approver1 lost the ticket', False,
                  'skipped — no claim button')

        # ---- S5: notifications inbox (approver 1 has unread rows)
        appr1.goto(BASE + '/web')
        appr1.wait_for_selector('.o_main_navbar', timeout=20000)
        act = rpc(admin, 'ir.model.data', 'search_read',
                  [[['module', '=', 'beast_proc_core'],
                    ['name', '=', 'action_beast_notifications']],
                   ['res_id']])[0]['res_id']
        goto_wait(appr1, '%s/web#action=%s' % (BASE, act),
                  '.o_list_view', settle=1500)
        rows = appr1.locator('.o_list_view .o_data_row')
        check('S5 approver inbox has rows', rows.count() > 0,
              '%d rows' % rows.count())
        shot(appr1, 's5_notifications')

        # ---- S6: workspace deep-link buttons
        act = rpc(admin, 'ir.model.data', 'search_read',
                  [[['module', '=', 'beast_proc_core'],
                    ['name', '=', 'action_zmyw01']], ['res_id']])[0]['res_id']
        goto_wait(appr1, '%s/web#action=%s' % (BASE, act),
                  '.o_list_view', settle=1500)
        check('S6 workspace shows Open Record buttons',
              appr1.locator(
                  'button[name="action_open_record"]').count() > 0)
        shot(appr1, 's6_workspace')

        # ---- S7: visual workflow designer renders BEAST.PR as cards
        act = rpc(admin, 'ir.model.data', 'search_read',
                  [[['module', '=', 'beast_proc_workflow_designer'],
                    ['name', '=', 'action_workflow_designer']],
                   ['res_id']])
        if act:
            wf = rpc(admin, 'beast.workflow.definition', 'search_read',
                     [[['code', '=', 'BEAST.PR']], ['id']])[0]['id']
            goto_wait(apage, '%s/web#action=%s' % (BASE, act[0]['res_id']),
                      '.o_wfd_lane', settle=1500)
            apage.select_option('.o_wfd_selector', str(wf))
            apage.wait_for_selector('.o_wfd_stage_card', timeout=30000)
            cards = apage.locator('.o_wfd_stage_card')
            check('S7 workflow designer renders stage cards',
                  cards.count() >= 10, '%d cards' % cards.count())
            shot(apage, 's7_workflow_designer')
        else:
            check('S7 workflow designer renders stage cards', False,
                  'module not installed')

        actx.close(); c1.close(); c2.close()

    failed = [r for r in RESULTS if not r[1]]
    print('\n===== %d checks, %d failed =====' % (len(RESULTS), len(failed)))
    for name, ok, note in RESULTS:
        print('  [%s] %s %s' % ('PASS' if ok else 'FAIL', name, note))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
