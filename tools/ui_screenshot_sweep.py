# -*- coding: utf-8 -*-
"""UI screenshot sweep for the BEAST PROC visual remediation project.

Captures the critical screens at a consistent desktop resolution into
docs/uiux/<label>/ so before/after comparisons and regression baselines
use identical framing.

Usage:  venv\\Scripts\\python.exe tools\\ui_screenshot_sweep.py <label>
        (label: 'before', 'after', 'baseline', ...)
"""
import pathlib
import sys

import requests
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8069'
DB = 'beast_dev'
ROOT = pathlib.Path(__file__).resolve().parent.parent
LABEL = sys.argv[1] if len(sys.argv) > 1 else 'shot'
OUT = ROOT / 'docs' / 'uiux' / LABEL
OUT.mkdir(parents=True, exist_ok=True)
PROFILE = str(ROOT / 'docs' / 'uiux' / '.chrome_profile')

#: (name, action xmlid or None, model/id for form views)
SCREENS = [
    ('launchpad', 'beast_proc_core.action_my_launchpad', None),
    ('pr_list_zpr04', 'beast_proc_pr.action_zpr04', None),
    ('pr_form_inflight', None, ('beast.proc.request', 'in_flight')),
    ('workspace_zmyw01', 'beast_proc_core.action_zmyw01', None),
    ('approval_matrix_zapr01', 'beast_proc_approvals.action_zapr01', None),
    ('budget_lines', 'beast_proc_budget.action_beast_budget_line_availability', None),
    ('budget_periods_zbud01', 'beast_proc_budget.action_zbud01', None),
    ('reservations', 'beast_proc_budget.action_beast_budget_reservation_all', None),
    ('catalogue_zcat01', 'beast_proc_catalogue.action_zcat01', None),
    ('sourcing_zsrc01', 'beast_proc_sourcing.action_zsrc01', None),
    ('audit_center', 'beast_proc_core.action_zaud01', None),
    ('zhome', 'beast_proc_reporting.action_zhome', None),
]


def rpc(session, model, method, args, kwargs=None):
    r = session.post(
        BASE + '/web/dataset/call_kw/%s/%s' % (model, method),
        json={'jsonrpc': '2.0', 'method': 'call',
              'params': {'model': model, 'method': method,
                         'args': args, 'kwargs': kwargs or {}}}).json()
    if 'error' in r:
        raise RuntimeError(r['error']['data'].get('message'))
    return r['result']


s = requests.Session()
assert s.post(BASE + '/web/session/authenticate', json={
    'jsonrpc': '2.0', 'params': {
        'db': DB, 'login': 'admin', 'password': 'admin'}}
).json()['result']['uid']

# resolve action xmlids -> ids; pick an in-flight PR for the form shot
action_ids = {}
for name, xmlid, _rec in SCREENS:
    if not xmlid:
        continue
    module, xid = xmlid.split('.', 1)
    rows = rpc(s, 'ir.model.data', 'search_read',
               [[['module', '=', module], ['name', '=', xid]],
                ['res_id', 'model']])
    if rows:
        action_ids[name] = (rows[0]['model'], rows[0]['res_id'])
    else:
        print('SKIP (no action):', name, xmlid)
pr = rpc(s, 'beast.proc.request', 'search_read',
         [[['state', 'in', ['business_review', 'budget_check', 'sourcing']]],
          ['id']], {'limit': 1})
pr_id = pr and pr[0]['id']

with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(
        PROFILE, headless=True, viewport={'width': 1920, 'height': 1080})
    page = ctx.pages[0]
    # warm login/boot
    page.goto(BASE + '/web/login')
    if page.url.endswith('/web/login'):
        page.fill('#login', 'admin')
        page.fill('#password', 'admin')
        page.click('button[type=submit]')
        page.wait_for_load_state('networkidle', timeout=60000)
    for attempt in range(8):
        page.goto(BASE + '/web')
        try:
            page.wait_for_selector('.o_main_navbar', timeout=30000)
            break
        except Exception:
            page.wait_for_timeout(1200)

    for name, xmlid, rec in SCREENS:
        if rec:
            if not pr_id:
                print('SKIP (no record):', name)
                continue
            url = '%s/web#id=%s&model=beast.proc.request&view_type=form' % (
                BASE, pr_id)
        elif name in action_ids:
            url = '%s/web#action=%s' % (BASE, action_ids[name][1])
        else:
            continue
        page.goto(url)
        try:
            page.wait_for_selector(
                '.o_form_view, .o_list_view, .o_kanban_view, .o_action',
                timeout=30000)
        except Exception:
            pass
        page.wait_for_timeout(2500)
        page.screenshot(path=str(OUT / ('%s.png' % name)), full_page=False)
        print('captured', name)
    ctx.close()
print('DONE ->', OUT)
