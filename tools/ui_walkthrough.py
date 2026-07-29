# -*- coding: utf-8 -*-
"""Narrated, RECORDED Playwright walkthrough of BEAST PROC — configuration
through to award — against beast_dev on :8069.

Opens a real (headed) browser, visits each surface slowly, screenshots it, and
records a video of the whole session. Writes a step-by-step narration to
docs/uiux/walkthrough/NARRATION.md.

    venv\\Scripts\\python.exe tools\\ui_walkthrough.py
"""
import pathlib
import time

import requests
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8069'
DB = 'beast_dev'
OUT = pathlib.Path(__file__).resolve().parent.parent / 'docs' / 'uiux' / 'walkthrough'
OUT.mkdir(parents=True, exist_ok=True)
STEPS = []


def rpc(s, m, method, *a, **k):
    r = s.post('%s/web/dataset/call_kw/%s/%s' % (BASE, m, method),
               json={'jsonrpc': '2.0', 'method': 'call',
                     'params': {'model': m, 'method': method,
                                'args': list(a), 'kwargs': k}}).json()
    return r.get('result')


def rid(s, model, domain):
    r = rpc(s, model, 'search', domain, limit=1)
    return r[0] if r else None


def main():
    s = requests.Session()
    s.post(BASE + '/web/session/authenticate', json={'jsonrpc': '2.0', 'params': {
        'db': DB, 'login': 'admin', 'password': 'admin'}})
    ids = {
        'event': rid(s, 'beast.event', [['code', '=', 'SS25']]),
        'addendum': rid(s, 'beast.operational.addendum', [['code', '=', 'OADD-SS-CLEAN']]),
        'pkg': rid(s, 'beast.category.package', [['name', 'like', 'Cleaning Services']]),
        'scorecard': rid(s, 'beast.evaluation.template', [['name', 'like', 'Standard Tender']]),
        'pr': rid(s, 'beast.proc.request', [['org_unit_ref', '=', 'SCEN-EVT-3M']]),
        'tender_b': rid(s, 'beast.tender.event', [['name', 'like', 'Open Tender (scenario B)']]),
        'tender_eval': rid(s, 'beast.tender.event', [['name', 'like', 'Evaluation (scenario)']]),
        'po': rid(s, 'purchase.order', []),
    }
    ids['case'] = rid(s, 'beast.sourcing.case', [['pr_id', '=', ids['pr']]]) if ids['pr'] else None
    ids['eval'] = rid(s, 'beast.evaluation', [['tender_id', '=', ids['tender_eval']]]) if ids['tender_eval'] else None
    print('resolved ids:', ids)

    # (step, model|None, id|url, wait_selector, description)
    PLAN = [
        ('CONFIG · Festival event', 'beast.event', ids['event'], '.o_form_view',
         'The festival event (SoundStorm 2025). The operational addendum is set '
         'here as the "tender template", so a tender sourced for this event '
         'inherits the cost-sheet definition automatically.'),
        ('CONFIG · Operational addendum (RFP definition)', 'beast.operational.addendum', ids['addendum'], '.o_form_view',
         'The cost-sheet-era RFP definition: qualitative QUESTIONS the vendor '
         'answers + a SPEND-CLASSIFICATION structure with expected priced line '
         'items. Versioned and immutable once published.'),
        ('CONFIG · Category package (required documents)', 'beast.category.package', ids['pkg'], '.o_form_view',
         'The configurable required-documents set for the category (CR, GOSI, '
         'H&S plan, method statement, sustainability). Config-first — resolvable '
         'by context/department.'),
        ('CONFIG · Evaluation scorecard (fixed criteria)', 'beast.evaluation.template', ids['scorecard'], '.o_form_view',
         'The policy scorecard (PP-TENDER-STD): the FIXED technical + commercial '
         'criteria (C1-C5) and committees. Internal review scores these criteria '
         '- they do not change per tender.'),
        ('INTAKE · Purchase request', 'beast.proc.request', ids['pr'], '.o_form_view',
         'A complete event-context PR: lines, spend classification, need date, '
         'department, the four required scope documents, and the policy-suggested '
         'evaluation template.'),
        ('SOURCING · Route recommendation', 'beast.sourcing.case', ids['case'], '.o_form_view',
         'The sourcing case: the engine recommends the route from the value '
         'bands (this one -> TENDER, >2M), with the minimum-vendor threshold, '
         'qualified-vendor count, and the transparent recommendation basis.'),
        ('TENDER · Released tender', 'beast.tender.event', ids['tender_b'], '.o_form_view',
         'The released tender: criteria (technical 60/40 + commercial price), '
         'the operational addendum, the submission deadline, and the invited '
         'vendors.'),
        ('BIDDING · Vendor cost sheet (portal)', 'URL',
         '%s/vendor/beast/tender/%s/costsheet' % (BASE, ids['tender_b']),
         'text=Cost Sheet',
         'LOGGED IN AS A VENDOR. The bidding page: the addendum questions + per '
         'spend-classification priced lines (Qty x Duration x Unit). Submitting '
         'rolls up to the Anticipated True Cost.'),
        ('EVALUATION · Committee scoring', 'beast.evaluation', ids['eval'], '.o_form_view',
         'BACK AS ADMIN. The evaluation: assignments, per-criterion technical '
         'scores, ranking. The committee tab no longer shows the retired survey '
         'configuration - internal review runs off the fixed criteria.'),
        ('EVALUATION · Reviewer portal (external)', 'URL',
         '%s/reviewer/beast' % BASE, 'text=My Reviews',
         'LOGGED IN AS AN EXTERNAL REVIEWER. The least-exposure scoring portal: '
         'the reviewer sees only their assigned criteria + bidder identity (no '
         'commercial cost) and records per-criterion scores.'),
        ('AWARD · Purchase order', 'purchase.order', ids['po'], '.o_form_view',
         'The resulting PO carries VAT (config-first), payment terms and the '
         'withholding-tax reference (policy 4.3.2).'),
    ]

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(headless=False, slow_mo=350)
        except Exception:
            browser = p.chromium.launch(headless=True, slow_mo=200)
        ctx = browser.new_context(viewport={'width': 1500, 'height': 950},
                                  record_video_dir=str(OUT / 'video'))
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.set_default_timeout(30000)

        def do_login(user, pw):
            page.goto(BASE + '/web/session/logout')
            page.goto(BASE + '/web/login')
            page.fill('#login', user)
            page.fill('#password', pw)
            page.click('button[type=submit]')
            page.wait_for_timeout(3000)

        do_login('admin', 'admin')
        n = 0
        for title, model, target, sel, desc in PLAN:
            n += 1
            # persona switches
            if title.startswith('BIDDING'):
                do_login('cycle_vendor', 'demo1234')
            elif title.startswith('EVALUATION · Committee'):
                do_login('admin', 'admin')
            elif title.startswith('EVALUATION · Reviewer'):
                do_login('cycle_reviewer', 'demo1234')
            if target is None:
                print('  SKIP (no id): %s' % title)
                STEPS.append((n, title, desc, 'skipped — record not found'))
                continue
            url = target if model == 'URL' else \
                '%s/web#id=%s&model=%s&view_type=form' % (BASE, target, model)
            ok = False
            for attempt in range(3):
                try:
                    page.goto('about:blank')
                    page.goto(url)
                    page.wait_for_selector(sel, timeout=25000)
                    ok = True
                    break
                except Exception:
                    page.wait_for_timeout(2000)
            page.wait_for_timeout(4500)          # dwell so it is watchable
            shot = OUT / ('%02d_%s.png' % (n, title.split('·')[0].strip().lower().replace(' ', '_')))
            try:
                page.screenshot(path=str(shot), full_page=False)
            except Exception:
                pass
            print('%s %02d %s' % ('OK ' if ok else 'DIM', n, title))
            STEPS.append((n, title, desc, 'shown' if ok else 'did not render (dev-server)'))
        page.wait_for_timeout(1500)
        ctx.close()          # finalises the video
        browser.close()

    # video file
    vids = list((OUT / 'video').glob('*.webm'))
    video = str(vids[-1]) if vids else '(none)'
    # narration
    lines = ['# BEAST PROC — recorded walkthrough (configuration → award)', '',
             time.strftime('Recorded: %Y-%m-%d %H:%M'), '',
             'Video: `%s`' % video, '',
             'Driven against beast_dev with the seeded SoundStorm scenarios.', '',
             '| # | Step | What it shows | Result |', '|---|---|---|---|']
    for nn, title, desc, res in STEPS:
        lines.append('| %d | %s | %s | %s |' % (nn, title, desc.replace('\n', ' '), res))
    (OUT / 'NARRATION.md').write_text('\n'.join(lines), encoding='utf-8')
    print('\nVIDEO:', video)
    print('NARRATION:', OUT / 'NARRATION.md')


if __name__ == '__main__':
    main()
