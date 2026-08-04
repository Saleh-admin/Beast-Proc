# -*- coding: utf-8 -*-
"""Dummy TEST data for beast_dev (NOT module seed data).

Creates directly in the database, idempotently:
- 8 dummy expense GL accounts (61xxxx range);
- a default GL on EVERY Level-1 spend domain that lacks one;
- ~30 published catalogue items across existing subcategories, with
  varied types/contexts and different GL overrides on half of them;
- budget lines for every dummy GL on the ACTIVE budget version
  (wildcard coding, generous amounts — immediately clearable), plus
  two DRAFT versions for scenario testing: "Ample" and "Tight"
  (activating a version supersedes the current active one — switch
  deliberately).

Run:
    venv\\Scripts\\python.exe odoo\\odoo-bin shell -c odoo.conf \\
        -d beast_dev --no-http < tools\\seed_dummy_test_data.py
"""
env = env  # noqa: F821 — provided by odoo shell

# ----------------------------------------------------------------------
# 1. Dummy GL accounts
# ----------------------------------------------------------------------
GLS = {
    '610100': 'Site Services (DUMMY)',
    '610200': 'Equipment Rental (DUMMY)',
    '610300': 'Professional Services (DUMMY)',
    '610400': 'IT & Software (DUMMY)',
    '610500': 'Marketing & Media (DUMMY)',
    '610600': 'Catering & Hospitality (DUMMY)',
    '610700': 'Security Services (DUMMY)',
    '610800': 'Transport & Logistics (DUMMY)',
}
Account = env['account.account'].sudo()
expense_type = env.ref('account.data_account_type_expenses')
gl = {}
created_gl = 0
for code, name in GLS.items():
    acc = Account.search([('code', '=', code),
                          ('company_id', '=', env.company.id)], limit=1)
    if not acc:
        acc = Account.create({
            'code': code, 'name': name,
            'user_type_id': expense_type.id,
            'company_id': env.company.id})
        created_gl += 1
    gl[code] = acc
print('GL accounts: %d created, %d total dummy' % (created_gl, len(gl)))

# ----------------------------------------------------------------------
# 2. Every Level-1 domain gets a default GL
# ----------------------------------------------------------------------
KEY2GL = [
    (('production', 'technical', 'staging', 'equipment'), '610200'),
    (('artist', 'talent', 'content'), '610300'),
    (('technology', 'telecom', 'it '), '610400'),
    (('marketing', 'media', 'brand'), '610500'),
    (('catering', 'hospitality', 'food'), '610600'),
    (('security', 'safety'), '610700'),
    (('transport', 'logistic', 'travel'), '610800'),
    (('service', 'site', 'clean', 'event'), '610100'),
]
Pool = env['beast.spend.pool'].sudo()
domains = Pool.with_context(active_test=False).search(
    [('level', '=', 'domain')])
codes = list(GLS)
set_gl = 0
for i, dom in enumerate(domains):
    if dom.default_gl_account_id:
        continue
    low = (dom.name or '').lower()
    code = next((c for keys, c in KEY2GL
                 if any(k in low for k in keys)), codes[i % len(codes)])
    dom.default_gl_account_id = gl[code]
    set_gl += 1
have = domains.filtered('default_gl_account_id')
print('L1 domains: %d, GL newly set on %d, all covered: %s'
      % (len(domains), set_gl, len(have) == len(domains)))

# Financial readiness needs BOTH the default GL and an L1 fallback
# product (used as the PO line product) — create a dummy service
# product per domain that lacks one, expensed to the domain's GL.
Product = env['product.product'].sudo()
set_fb = 0
for dom in domains:
    if dom.fallback_product_id:
        continue
    pname = 'Procured — %s (DUMMY)' % (dom.name or dom.code)
    prod = Product.search([('name', '=', pname)], limit=1)
    if not prod:
        prod = Product.create({
            'name': pname, 'type': 'service', 'purchase_ok': True,
            'sale_ok': False,
            'property_account_expense_id':
                dom.default_gl_account_id.id or False})
    dom.fallback_product_id = prod
    set_fb += 1
ready = domains.filtered(
    lambda d: d.default_gl_account_id and d.fallback_product_id)
print('L1 fallback products: %d newly set, financially ready: %d/%d'
      % (set_fb, len(ready), len(domains)))

# ----------------------------------------------------------------------
# 3. Catalogue items (varied GLs; half inherit the domain default)
# ----------------------------------------------------------------------
Item = env['beast.catalogue.item'].sudo()
Uom = env['uom.uom'].sudo()
uom_unit = Uom.search([('name', '=', 'Units')], limit=1)
uom_day = Uom.search([('name', '=', 'Days')], limit=1)
subs = Pool.search([('level', '=', 'subcategory'),
                    ('selectable', '=', True)]) or \
    Pool.search([('level', '=', 'subcategory')])

# (name, type, context, uom, gl code or None, description)
ITEMS = [
    ('Business laptop 14" (DUMMY)', 'goods', 'both', uom_unit, '610400',
     'Standard 14-inch business laptop with dock.'),
    ('27" monitor (DUMMY)', 'goods', 'both', uom_unit, '610400',
     'Office monitor, 27 inch, height adjustable.'),
    ('Printer toner pack (DUMMY)', 'goods', 'corporate', uom_unit,
     '610400', 'Toner set for the office printer fleet.'),
    ('Ergonomic office chair (DUMMY)', 'goods', 'corporate', uom_unit,
     None, 'Task chair with lumbar support.'),
    ('Cloud hosting - monthly (DUMMY)', 'subscription', 'corporate',
     uom_unit, '610400', 'Monthly cloud infrastructure subscription.'),
    ('Design software licence (DUMMY)', 'subscription', 'corporate',
     uom_unit, '610400', 'Annual licence, per seat.'),
    ('Stage deck 2x1m (DUMMY)', 'rental', 'event', uom_day, '610200',
     'Modular stage platform, per deck per day.'),
    ('Line array speaker set (DUMMY)', 'rental', 'event', uom_day,
     '610200', 'Concert PA line array, per set per day.'),
    ('LED wall panel sqm (DUMMY)', 'rental', 'event', uom_day, '610200',
     'Outdoor LED screen, per square metre per day.'),
    ('Moving-head light (DUMMY)', 'rental', 'event', uom_day, '610200',
     'Intelligent stage light, per unit per day.'),
    ('Two-way radio (DUMMY)', 'rental', 'event', uom_day, None,
     'UHF handheld radio with charger, per radio-day.'),
    ('Generator 100kVA (DUMMY)', 'rental', 'event', uom_day, '610200',
     'Diesel generator incl. fuel management, per day.'),
    ('Forklift with operator (DUMMY)', 'rental', 'event', uom_day,
     '610800', 'Site forklift, operated, per day.'),
    ('Golf buggy (DUMMY)', 'rental', 'event', uom_day, '610800',
     'Site buggy, per unit per day.'),
    ('Crew catering day shift (DUMMY)', 'service', 'event', uom_day,
     '610600', 'Meals for crew, per person-day.'),
    ('VIP hospitality package (DUMMY)', 'service', 'event', uom_unit,
     '610600', 'Hospitality service per VIP guest.'),
    ('Security guard 12h shift (DUMMY)', 'service', 'event', uom_day,
     '610700', 'Licensed guard, 12-hour shift.'),
    ('Crowd barrier metre (DUMMY)', 'rental', 'event', uom_day,
     '610700', 'Mojo barrier, per metre per day.'),
    ('Night cleaning crew (DUMMY)', 'service', 'event', uom_day,
     '610100', 'Cleaning operative, night shift.'),
    ('Waste skip exchange (DUMMY)', 'service', 'event', uom_unit,
     '610100', 'Skip delivery, exchange and disposal.'),
    ('Portable toilet unit (DUMMY)', 'rental', 'event', uom_day, None,
     'Standard portable toilet, serviced daily.'),
    ('HVAC unit 50kW (DUMMY)', 'rental', 'event', uom_day, None,
     'Mobile air handling unit, per day.'),
    ('Network switch 48p (DUMMY)', 'rental', 'event', uom_day, '610400',
     'Managed switch for site network, per day.'),
    ('Site Wi-Fi access point (DUMMY)', 'rental', 'event', uom_day,
     '610400', 'Deployed AP incl. cabling, per day.'),
    ('Shuttle bus with driver (DUMMY)', 'service', 'event', uom_day,
     '610800', '50-seat shuttle, driver included, per day.'),
    ('Artist ground transport (DUMMY)', 'service', 'event', uom_unit,
     '610300', 'Luxury vehicle transfer, per trip.'),
    ('Signage print sqm (DUMMY)', 'goods', 'both', uom_unit, '610500',
     'Printed site signage, per square metre.'),
    ('RFID wristband (DUMMY)', 'goods', 'event', uom_unit, '610500',
     'Access wristband, per unit.'),
    ('Staff uniform set (DUMMY)', 'goods', 'both', uom_unit, None,
     'Branded uniform: shirt, cap, lanyard.'),
    ('Legal advisory retainer (DUMMY)', 'service', 'corporate',
     uom_unit, '610300', 'External counsel, monthly retainer.'),
    ('Translation services (DUMMY)', 'service', 'both', uom_unit,
     '610300', 'Certified translation, per document.'),
    ('Social media campaign (DUMMY)', 'service', 'both', uom_unit,
     '610500', 'Managed campaign, per campaign.'),
]


def pick_pool(gl_code, name):
    """A subcategory whose branch fits the item; fallback round-robin."""
    low = name.lower()
    for pool in subs:
        chain = ' '.join(filter(None, [
            pool.complete_name or pool.name or ''])).lower()
        for word in ('laptop', 'stage', 'light', 'radio', 'clean',
                     'security', 'cater', 'transport', 'artist',
                     'network', 'market'):
            if word in low and word in chain:
                return pool
    return subs[hash(name) % len(subs)]


created_items = 0
for name, itype, ctx, uom, gl_code, desc in ITEMS:
    if Item.with_context(active_test=False).search_count(
            [('name', '=', name)]):
        continue
    vals = {
        'name': name, 'item_type': itype,
        'context_applicability': ctx,
        'description': desc, 'state': 'published',
        'suggested_spend_pool_id': pick_pool(gl_code, name).id,
    }
    if uom:
        vals['uom_id'] = uom.id
    if gl_code:
        vals['gl_account_id'] = gl[gl_code].id
    Item.create(vals)
    created_items += 1
print('Catalogue items: %d created (target %d)' % (created_items,
                                                   len(ITEMS)))

# ----------------------------------------------------------------------
# 4. Budgets
# ----------------------------------------------------------------------
Version = env['beast.budget.version'].sudo()
Line = env['beast.budget.line'].sudo()
active = Version.search([('state', '=', 'active'),
                         ('company_id', '=', env.company.id)], limit=1)
AMOUNTS = {'610100': 2000000, '610200': 3500000, '610300': 1200000,
           '610400': 800000, '610500': 600000, '610600': 450000,
           '610700': 700000, '610800': 300000}
added_active = 0
if active:
    for code, amount in AMOUNTS.items():
        if Line.search_count([('version_id', '=', active.id),
                              ('gl_account_id', '=', gl[code].id)]):
            continue
        Line.create({'version_id': active.id,
                     'gl_account_id': gl[code].id, 'amount': amount})
        added_active += 1
    print('Active version "%s": %d wildcard lines added'
          % (active.display_name, added_active))
else:
    print('WARNING: no active budget version found — draft ones only.')

DRAFTS = [
    ('FY2026-DUMMY-AMPLE', 'FY2026 Test — Ample budgets', 10000000),
    ('FY2026-DUMMY-TIGHT', 'FY2026 Test — Tight budgets', 3000),
]
for vcode, vname, amount in DRAFTS:
    version = Version.search([('code', '=', vcode)], limit=1)
    if not version:
        version = Version.create({
            'code': vcode, 'name': vname, 'fiscal_year': '2026',
            'company_id': env.company.id,
            'notes': 'Dummy data for testing. Activating a version '
                     'SUPERSEDES the currently active one — switch '
                     'deliberately.'})
        for code in GLS:
            Line.create({'version_id': version.id,
                         'gl_account_id': gl[code].id,
                         'amount': amount})
        print('Draft version %s created with %d lines @ %s'
              % (vcode, len(GLS), amount))
    else:
        print('Draft version %s already present' % vcode)

env.cr.commit()
print('DUMMY DATA DONE.')
