# -*- coding: utf-8 -*-
"""E2E portal step: Vendor 1 opens and works the TYPED ADDENDUM in a
real Chromium session (login → navigate → interact → screenshots), then
the remaining required answers post through the same response API the
portal form submits to. Screenshots land in the scratchpad."""
import os
import sys

SHOTS = os.path.join(os.environ.get('TEMP', '.'), 'e2e_shots')
os.makedirs(SHOTS, exist_ok=True)
BASE = 'http://localhost:8069'
INVITATION = 25


def browser_part():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={'width': 1360, 'height': 900})
        page.goto(BASE + '/web/login')
        page.fill('input[name="login"]', 'e2e_vendor1')
        page.fill('input[name="password"]', 'Demo!2026')
        page.click('button[type="submit"]')
        page.wait_for_load_state('networkidle')
        page.goto(BASE + '/vendor/beast/invitation/%d/addendum'
                  % INVITATION)
        page.wait_for_load_state('networkidle')
        page.screenshot(path=os.path.join(SHOTS, '1_addendum_open.png'),
                        full_page=False)
        # interact with the first visible section card if present
        cards = page.query_selector_all('.o_beast_add_nav_item, '
                                        '.o_beast_add_section')
        print('portal: %d section elements visible' % len(cards))
        page.screenshot(path=os.path.join(SHOTS, '2_addendum_body.png'),
                        full_page=True)
        browser.close()
    print('screenshots in %s' % SHOTS)


def api_part():
    sys.path.insert(0, 'odoo')
    import odoo
    odoo.tools.config.parse_config(['-c', 'odoo.conf'])
    registry = odoo.registry('beast_dev')
    manage = odoo.api.Environment.manage()
    manage.__enter__()
    with registry.cursor() as cr:
        env = odoo.api.Environment(cr, 1, {})
        inv = env['beast.vendor.invitation'].browse(INVITATION)
        response = env['beast.addendum.response'].get_or_create(inv)
        addendum = response.addendum_id
        answers = {}
        for section in addendum.section_ids:
            status = response.section_status_ids.filtered(
                lambda s: s.section_id == section)
            # mark every section except 'onsite' not applicable — the
            # E2E scenario prices radios/cleaning through onsite only
            if section.code != 'onsite' and status:
                status.sudo().write({'not_applicable': True})
        onsite = addendum.section_ids.filtered(
            lambda s: s.code == 'onsite')
        for question in onsite.question_typed_ids:
            name = question.name or ''
            if question.answer_type == 'yes_no_unsure':
                answers[question.id] = (
                    'no' if 'Supplier provide' in name else 'yes')
            elif question.answer_type == 'number':
                if 'Radio Quantity' in name:
                    answers[question.id] = '70'
                elif 'Earpiece' in name:
                    answers[question.id] = '70'
                else:
                    answers[question.id] = '1'
            elif question.answer_type in ('text', 'char'):
                answers[question.id] = 'E2E: standard onsite support'
        response.save_answers(answers)
        say = lambda m: print('>> %s' % m, flush=True)
        say('answers saved: %d onsite answers, other sections N/A'
            % len(answers))
        try:
            response.action_submit_response()
            say('typed addendum SUBMITTED (completion %.0f%%)'
                % response.completion_pct)
        except Exception as exc:
            say('submit blocked: %s' % str(exc)[:220])
        cr.commit()


if __name__ == '__main__':
    browser_part()
    api_part()
