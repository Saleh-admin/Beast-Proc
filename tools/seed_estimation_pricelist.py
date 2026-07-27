# -*- coding: utf-8 -*-
"""Seed the estimation layer of beast_dev: the internal operational
resource catalogue, quantity drivers wired to the OA-STD addendum
questions, and an approved CONFIDENTIAL Event Operational Pricelist per
event that runs the standard operational addendum (run via odoo shell):

    venv\\Scripts\\python.exe odoo\\odoo-bin shell -c odoo.conf -d beast_dev --no-http < tools\\seed_estimation_pricelist.py

Rates come from the SS24 Arkaz cheat sheet (docs/ARKAZ_WORKED_EXAMPLE.md
— the MDLBEAST internal rate card, ruling N1: never a universal rate
card, so the rates live on per-event pricelists). Range items on the
sheet (forklifts 135-815, boom lifts 516-3,175, scissor lifts 260-795,
cranes 1,350-10,000) are tiered by capacity within the stated band.
Items marked 'Seed estimate' are plausible fillers beyond the sheet —
validate with FP&A before relying on them.

Idempotent: resources key on code, drivers on name, pricelists on
(event, name); safe to re-run. Commits at the end.
"""
from odoo import fields

env = env  # provided by odoo shell  # noqa: F821

ARKAZ = 'SS24 Arkaz cheat sheet'
APPROX = 'Seed estimate (approx — validate with FP&A)'

# (code, name, section, uom, qty_basis, owner_team, rate, source)
CATALOGUE = [
    # ---- Catering (people x service-days) --------------------------------
    ('SSOPS-MEAL-BREAKFAST', 'Breakfast', 'catering', 'meal',
     'people_service_days', 'catering', 45.50, ARKAZ),
    ('SSOPS-MEAL-LUNCH', 'Lunch', 'catering', 'meal',
     'people_service_days', 'catering', 45.50, ARKAZ),
    ('SSOPS-MEAL-DINNER', 'Dinner', 'catering', 'meal',
     'people_service_days', 'catering', 45.50, ARKAZ),
    ('SSOPS-MEAL-OVERNIGHT', 'Overnight Meal', 'catering', 'meal',
     'people_service_days', 'catering', 45.50, ARKAZ),
    ('SSOPS-MEAL-BUYOUT', 'Meal Buy-Out Daily Allowance', 'catering',
     'person-day', 'people_service_days', 'catering', 281.25, ARKAZ),
    ('SSOPS-CAT-WATER-ICE', 'Crew Water and Ice', 'catering',
     'person-day', 'people_service_days', 'catering', 7.50, APPROX),
    ('SSOPS-MEAL-VIP', 'VIP Catering Meal', 'catering', 'meal',
     'people_service_days', 'catering', 120.00, APPROX),
    # ---- Crew (people: flights, hotels, allowances) ----------------------
    ('SSOPS-CREW-PA', 'Production Assistant', 'crew', 'person-day',
     'count_days', 'event_ops', 700.00, ARKAZ),
    ('SSOPS-FLT-AMERICAS', 'Flight RT — Americas', 'crew', 'trip',
     'trips', 'travel', 9379.00, ARKAZ),
    ('SSOPS-FLT-UK-EUR-ASIA', 'Flight RT — UK / Europe / Asia', 'crew',
     'trip', 'trips', 'travel', 5628.00, ARKAZ),
    ('SSOPS-FLT-MENA-STHASIA', 'Flight RT — MENA / South Asia', 'crew',
     'trip', 'trips', 'travel', 3376.00, ARKAZ),
    ('SSOPS-FLT-AUS-NZ', 'Flight RT — Australia / NZ', 'crew', 'trip',
     'trips', 'travel', 10505.00, ARKAZ),
    ('SSOPS-VISA-RUN', 'Visa Run Flight', 'crew', 'trip', 'trips',
     'travel', 3376.00, ARKAZ),
    ('SSOPS-HOTEL-NIGHT', 'Hotel Room-Night', 'crew', 'room-night',
     'rooms_nights', 'travel', 850.00, ARKAZ),
    # ---- Transport --------------------------------------------------------
    ('SSOPS-AIRPORT-XFER', 'Airport Transfer', 'transport', 'trip',
     'trips', 'transport', 460.00, ARKAZ),
    ('SSOPS-RENTAL-CAR', 'Rental Car', 'transport', 'car-day',
     'count_days', 'transport', 51.42, ARKAZ),
    ('SSOPS-SHUTTLE-BUS', 'Crew Shuttle Bus (50 pax, with driver)',
     'transport', 'bus-day', 'count_days', 'transport', 1400.00, APPROX),
    ('SSOPS-VAN-15', 'Van 15-Seater (with driver)', 'transport',
     'van-day', 'count_days', 'transport', 900.00, APPROX),
    ('SSOPS-WATER-TRUCK', 'Water Truck', 'transport', 'truck-day',
     'count_days', 'transport', 1100.00, APPROX),
    # ---- Onsite operations (radios, buggies, cabins) ----------------------
    ('SSOPS-RADIO', 'Radio', 'onsite', 'radio-day', 'count_days',
     'event_ops', 21.44, ARKAZ),
    ('SSOPS-RADIO-EARPIECE', 'Radio - Secret Service (earpiece)',
     'onsite', 'earpiece-day', 'count_days', 'event_ops', 2.68, ARKAZ),
    ('SSOPS-RADIO-SPKMIC', 'Radio Speaker-Mic', 'onsite', 'unit-day',
     'count_days', 'event_ops', 5.36, APPROX),
    ('SSOPS-RADIO-CHGBANK', 'Radio Battery Charging Bank', 'onsite',
     'bank-day', 'count_days', 'event_ops', 12.50, APPROX),
    ('SSOPS-BUGGY-2PAX', 'Buggy - 2pax Utility', 'onsite', 'buggy-day',
     'count_days', 'event_ops', 210.00, ARKAZ),
    ('SSOPS-BUGGY-FLATBED', 'Buggy - Flatbed', 'onsite', 'buggy-day',
     'count_days', 'event_ops', 230.00, ARKAZ),
    ('SSOPS-BUGGY-4PAX', 'Buggy - 4pax Passenger', 'onsite',
     'buggy-day', 'count_days', 'event_ops', 250.00, ARKAZ),
    ('SSOPS-BUGGY-6PAX', 'Buggy - 6pax Passenger', 'onsite',
     'buggy-day', 'count_days', 'event_ops', 250.00, ARKAZ),
    ('SSOPS-BUGGY-8PAX', 'Buggy - 8pax Passenger', 'onsite',
     'buggy-day', 'count_days', 'event_ops', 250.00, ARKAZ),
    ('SSOPS-GATOR', 'Gator Utility Vehicle', 'onsite', 'gator-day',
     'count_days', 'event_ops', 262.00, ARKAZ),
    ('SSOPS-SCOOTER', 'Scooter / Bike', 'onsite', 'bike-day',
     'count_days', 'event_ops', 10.00, ARKAZ),
    ('SSOPS-PERIMETER-KIT', 'Perimeter Kit', 'onsite', 'kit-day',
     'count_days', 'site_ops', 75.00, ARKAZ),
    ('SSOPS-CABIN-OFFICE', 'Office Cabin 6m (furnished, AC)', 'onsite',
     'cabin-day', 'count_days', 'site_ops', 220.00, APPROX),
    ('SSOPS-CABIN-WC', 'Ablution / WC Cabin', 'onsite', 'cabin-day',
     'count_days', 'site_ops', 180.00, APPROX),
    ('SSOPS-DESK-KIT', 'Workspace Desk Kit (desk, chair, power)',
     'onsite', 'desk-day', 'count_days', 'site_ops', 35.00, APPROX),
    # ---- Plant and heavy equipment ----------------------------------------
    ('SSOPS-TELEHANDLER', 'Telehandler', 'plant', 'machine-day',
     'count_days', 'site_ops', 650.00, ARKAZ),
    ('SSOPS-FORKLIFT-3T', 'Forklift 3t', 'plant', 'machine-day',
     'count_days', 'site_ops', 135.00, ARKAZ + ' (band 135-815)'),
    ('SSOPS-FORKLIFT-5T', 'Forklift 5t', 'plant', 'machine-day',
     'count_days', 'site_ops', 320.00, ARKAZ + ' (band 135-815)'),
    ('SSOPS-FORKLIFT-8T', 'Forklift 8t', 'plant', 'machine-day',
     'count_days', 'site_ops', 545.00, ARKAZ + ' (band 135-815)'),
    ('SSOPS-FORKLIFT-12T', 'Forklift 12t', 'plant', 'machine-day',
     'count_days', 'site_ops', 815.00, ARKAZ + ' (band 135-815)'),
    ('SSOPS-BOOMLIFT-20M', 'Boom Lift 20m', 'plant', 'machine-day',
     'count_days', 'site_ops', 516.00, ARKAZ + ' (band 516-3175)'),
    ('SSOPS-BOOMLIFT-26M', 'Boom Lift 26m', 'plant', 'machine-day',
     'count_days', 'site_ops', 1100.00, ARKAZ + ' (band 516-3175)'),
    ('SSOPS-BOOMLIFT-34M', 'Boom Lift 34m', 'plant', 'machine-day',
     'count_days', 'site_ops', 2050.00, ARKAZ + ' (band 516-3175)'),
    ('SSOPS-BOOMLIFT-43M', 'Boom Lift 43m', 'plant', 'machine-day',
     'count_days', 'site_ops', 3175.00, ARKAZ + ' (band 516-3175)'),
    ('SSOPS-SCISSOR-10M', 'Scissor Lift 10m', 'plant', 'machine-day',
     'count_days', 'site_ops', 260.00, ARKAZ + ' (band 260-795)'),
    ('SSOPS-SCISSOR-14M', 'Scissor Lift 14m', 'plant', 'machine-day',
     'count_days', 'site_ops', 495.00, ARKAZ + ' (band 260-795)'),
    ('SSOPS-SCISSOR-18M', 'Scissor Lift 18m', 'plant', 'machine-day',
     'count_days', 'site_ops', 795.00, ARKAZ + ' (band 260-795)'),
    ('SSOPS-CRANE-25T', 'Crane 25t (with operator)', 'plant',
     'machine-day', 'count_days', 'site_ops', 1350.00,
     ARKAZ + ' (band 1350-10000)'),
    ('SSOPS-CRANE-50T', 'Crane 50t (with operator)', 'plant',
     'machine-day', 'count_days', 'site_ops', 2600.00,
     ARKAZ + ' (band 1350-10000)'),
    ('SSOPS-CRANE-100T', 'Crane 100t (with operator)', 'plant',
     'machine-day', 'count_days', 'site_ops', 5400.00,
     ARKAZ + ' (band 1350-10000)'),
    ('SSOPS-CRANE-250T', 'Crane 250t (with operator)', 'plant',
     'machine-day', 'count_days', 'site_ops', 10000.00,
     ARKAZ + ' (band 1350-10000)'),
    ('SSOPS-PALLET-JACK', 'Pallet Jack', 'plant', 'unit-day',
     'count_days', 'site_ops', 20.00, ARKAZ),
    ('SSOPS-TOWER-LIGHT', 'Diesel Tower Light', 'plant', 'unit-day',
     'count_days', 'site_ops', 115.00, ARKAZ),
    ('SSOPS-GENSET-100', 'Generator 100kVA (with fuel)', 'plant',
     'genset-day', 'count_days', 'site_ops', 950.00, APPROX),
    ('SSOPS-GENSET-250', 'Generator 250kVA (with fuel)', 'plant',
     'genset-day', 'count_days', 'site_ops', 1650.00, APPROX),
    # ---- Storage -----------------------------------------------------------
    ('SSOPS-REEFER-TRUCK', 'Reefer Truck (cold chain)', 'storage',
     'truck-day', 'count_days', 'logistics', 275.00, ARKAZ),
    ('SSOPS-CONTAINER-20', 'Storage Container 20ft', 'storage',
     'container-day', 'count_days', 'logistics', 40.00, APPROX),
    ('SSOPS-CONTAINER-40', 'Storage Container 40ft', 'storage',
     'container-day', 'count_days', 'logistics', 65.00, APPROX),
    ('SSOPS-WAREHOUSE-M2', 'Warehouse Space', 'storage', 'm2-day',
     'area_days', 'logistics', 4.50, APPROX),
    # ---- Shipping (MDLBEAST-arranged) --------------------------------------
    ('SSOPS-TRUCK-LOCAL', 'Local Truck Movement (12m flatbed)',
     'shipping_mdlbeast', 'trip', 'trips', 'logistics', 1150.00, APPROX),
    ('SSOPS-VAN-LASTMILE', 'Last-Mile Van 3.5t', 'shipping_mdlbeast',
     'trip', 'trips', 'logistics', 420.00, APPROX),
    ('SSOPS-CUSTOMS-CLEAR', 'Customs Clearance', 'shipping_mdlbeast',
     'shipment', 'count', 'logistics', 2750.00, APPROX),
    ('SSOPS-SEAFREIGHT-40', 'Sea Freight 40ft Container',
     'shipping_mdlbeast', 'container', 'trips', 'logistics', 9800.00,
     APPROX),
    ('SSOPS-AIRFREIGHT-100', 'Air Freight (per 100kg)',
     'shipping_mdlbeast', '100kg', 'weight', 'logistics', 950.00, APPROX),
    # ---- HSE ----------------------------------------------------------------
    ('SSOPS-SAFETY-OFFICER', 'Safety Officer', 'hse', 'person-day',
     'count_days', 'hse', 850.00, APPROX),
    ('SSOPS-FIRST-AIDER', 'First Aider', 'hse', 'person-day',
     'count_days', 'hse', 400.00, APPROX),
    ('SSOPS-MEDIC-CABIN', 'Medic Cabin (equipped)', 'hse', 'cabin-day',
     'count_days', 'hse', 600.00, APPROX),
    ('SSOPS-FIRE-EXT', 'Fire Extinguisher', 'hse', 'unit',
     'count', 'hse', 45.00, APPROX),
    # ---- Additional / general -----------------------------------------------
    ('SSOPS-LABOURER', 'General Labourer', 'additional', 'person-day',
     'count_days', 'site_ops', 260.00, APPROX),
    ('SSOPS-TECHNICIAN', 'Skilled Technician', 'additional',
     'person-day', 'count_days', 'site_ops', 480.00, APPROX),
    ('SSOPS-WASTE-SKIP', 'Waste Skip Exchange', 'additional',
     'exchange', 'count', 'site_ops', 350.00, APPROX),
]

# Drivers wired to the OA-STD (oa_std_v2) question names — same shapes
# the Arkaz reconciliation test proves. Default responsibility stays
# 'mdlbeast' (the sheet's semantics: these are OUR support costs).
# (name, section, resource_code, question_hint, days_mode, from, to)
DRIVERS = [
    ('Catering: lunch meals', 'catering', 'SSOPS-MEAL-LUNCH',
     'Estimated Lunch Meals Per Day', 'column_pair',
     'Onsite Start Date', 'Onsite End Date'),
    ('Catering: dinner meals', 'catering', 'SSOPS-MEAL-DINNER',
     'Estimated Dinner Meals Per Day', 'column_pair',
     'Onsite Start Date', 'Onsite End Date'),
    ('Onsite: radios', 'onsite', 'SSOPS-RADIO',
     'Radio Quantity', 'event_window', None, None),
    ('Onsite: radio earpieces', 'onsite', 'SSOPS-RADIO-EARPIECE',
     'Radio Earpiece Quantity', 'event_window', None, None),
    ('Onsite: radio speaker-mics', 'onsite', 'SSOPS-RADIO-SPKMIC',
     'Radio Speaker-Mic Quantity', 'event_window', None, None),
    ('Onsite: radio charging banks', 'onsite', 'SSOPS-RADIO-CHGBANK',
     'Radio Battery-Charging-Bank Quantity', 'event_window', None, None),
    ('Onsite: workspace desks', 'onsite', 'SSOPS-DESK-KIT',
     'Workspace / Desk Quantity', 'event_window', None, None),
    ('Onsite: bikes', 'onsite', 'SSOPS-SCOOTER',
     'Bike Quantity', 'event_window', None, None),
]

PRICELIST_NAME = 'Event Operational Pricelist (SS24 rate card)'

Resource = env['beast.operational.resource']
Driver = env['beast.estimation.driver']
Pricelist = env['beast.event.pricelist']

# ---- 1. resource catalogue (idempotent on code) ---------------------------
resources = {}
created_res = 0
for code, name, section, uom, basis, team, _rate, _src in CATALOGUE:
    rec = Resource.with_context(active_test=False).search(
        [('code', '=', code)], limit=1)
    if not rec:
        rec = Resource.create({
            'name': name, 'code': code, 'section_code': section,
            'uom_name': uom, 'qty_basis': basis, 'owner_team': team})
        created_res += 1
    resources[code] = rec
print('resources: %d created, %d total in catalogue'
      % (created_res, len(resources)))

# ---- 2. quantity drivers (idempotent on name) ------------------------------
created_drv = 0
for name, section, res_code, hint, mode, col_from, col_to in DRIVERS:
    if Driver.with_context(active_test=False).search_count(
            [('name', '=', name)]):
        continue
    Driver.create({
        'name': name, 'section_code': section,
        'resource_id': resources[res_code].id,
        'question_hint': hint, 'days_mode': mode,
        'days_from_column': col_from or False,
        'days_to_column': col_to or False})
    created_drv += 1
print('drivers: %d created' % created_drv)

# ---- 3. one approved pricelist per standard-addendum event ------------------
events = env['beast.event'].search(
    [('operational_addendum_id', '!=', False)])
for event in events:
    existing = Pricelist.search([('event_id', '=', event.id),
                                 ('name', '=', PRICELIST_NAME)])
    if existing:
        print('pricelist exists for %s — skipped' % event.code)
        continue
    pricelist = Pricelist.create({
        'name': PRICELIST_NAME,
        'event_id': event.id,
        'date_from': event.preprod_date_start or event.date_start,
        'date_to': event.loadout_date_end or event.date_end,
        'line_ids': [
            (0, 0, {'resource_id': resources[code].id, 'rate': rate,
                    'source': src})
            for code, _n, _s, _u, _b, _t, rate, src in CATALOGUE],
    })
    pricelist.sudo().action_approve()
    print('pricelist %s: %d rates, approved for %s (%s)'
          % (pricelist.display_name, len(pricelist.line_ids),
             event.code, event.name))

env.cr.commit()
print('SEED DONE')
