# -*- coding: utf-8 -*-
"""Record a video of the BEAST PROC PORTAL pages that render under automation:
the vendor cost-sheet bid (E3) and the external-reviewer scoring portal (E5b).

    venv\\Scripts\\python.exe tools\\ui_portal_record.py

Video -> docs/uiux/walkthrough/video/*.webm
"""
import pathlib
import sys

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ui_full_cycle import rpc_session, seed_cycle, BASE, PORTAL_PW  # noqa: E402

OUT = HERE.parent / 'docs' / 'uiux' / 'walkthrough'
VID = OUT / 'video'
VID.mkdir(parents=True, exist_ok=True)


def main():
    s = rpc_session('admin', 'admin')
    ids = seed_cycle(s)
    print('seeded portal ids:', ids)
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(headless=False, slow_mo=250)
        except Exception:
            browser = p.chromium.launch(headless=True, slow_mo=150)
        ctx = browser.new_context(viewport={'width': 1400, 'height': 950},
                                  record_video_dir=str(VID))
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.set_default_timeout(25000)

        def login(user, pw):
            page.goto(BASE + '/web/session/logout')
            page.goto(BASE + '/web/login')
            page.fill('#login', user)
            page.fill('#password', pw)
            page.click('button[type=submit]')
            page.wait_for_timeout(2500)

        # 1 — vendor cost-sheet bid
        login(ids['vendor_login'], PORTAL_PW)
        page.goto('%s/vendor/beast/tender/%s/costsheet' % (BASE, ids['tender_id']))
        page.wait_for_timeout(2500)
        # fill the questions + first few priced lines so the recording shows a real bid
        for i in range(page.locator('input[name^="q_"]').count()):
            page.locator('input[name^="q_"]').nth(i).fill('Riyadh base; compliant plan.')
            page.wait_for_timeout(200)
        qty = page.locator('input[name^="l_"][name$="_qty"]')
        dur = page.locator('input[name^="l_"][name$="_dur"]')
        unit = page.locator('input[name^="l_"][name$="_unit"]')
        for i in range(min(qty.count(), 6)):
            qty.nth(i).fill('2'); dur.nth(i).fill('10'); unit.nth(i).fill('150')
            page.wait_for_timeout(200)
        page.wait_for_timeout(1500)
        page.locator('button:has-text("Save Cost Sheet")').first.click()
        page.wait_for_timeout(3500)          # dwell on the saved confirmation + totals

        # 2 — external-reviewer scoring portal
        login(ids['reviewer_login'], PORTAL_PW)
        page.goto(BASE + '/reviewer/beast')
        page.wait_for_timeout(3000)
        page.goto('%s/reviewer/beast/eval/%s' % (BASE, ids['evaluation_id']))
        page.wait_for_timeout(2500)
        sc = page.locator('input[name$="_score"]')
        if sc.count():
            sc.first.fill('82')
            rs = page.locator('input[name$="_reason"]')
            if rs.count():
                rs.first.fill('Strong, compliant method statement.')
            page.wait_for_timeout(1200)
            page.locator('button:has-text("Submit Scores")').first.click()
            page.wait_for_timeout(3500)      # dwell on the recorded score
        ctx.close()                          # finalise video
        browser.close()

    vids = sorted(VID.glob('*.webm'))
    print('VIDEO:', vids[-1] if vids else '(none)')


if __name__ == '__main__':
    main()
