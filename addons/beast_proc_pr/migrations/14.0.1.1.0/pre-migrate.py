# -*- coding: utf-8 -*-
"""Emergency redesign — retire beast.emergency.request.wizard.

The transient model is gone from the code; its DB metadata must be cleared
BEFORE the registry loads, because Odoo 14's module-data garbage collector
crashes on ir.model.fields.selection rows whose model is no longer
registered (same wart as the C1 survey retirement). Fresh installs never
run this (no prior version)."""

RETIRED_MODELS = ('beast.emergency.request.wizard',)
RETIRED_TABLES = ('beast_emergency_request_wizard',)


def migrate(cr, version):
    cr.execute(
        "DELETE FROM ir_model_fields_selection WHERE field_id IN "
        "(SELECT id FROM ir_model_fields WHERE model IN %s)",
        (RETIRED_MODELS,))
    cr.execute(
        "DELETE FROM ir_model_access WHERE model_id IN "
        "(SELECT id FROM ir_model WHERE model IN %s)", (RETIRED_MODELS,))
    cr.execute("DELETE FROM ir_model_fields WHERE model IN %s "
               "OR relation IN %s", (RETIRED_MODELS, RETIRED_MODELS))
    cr.execute("DELETE FROM ir_model WHERE model IN %s", (RETIRED_MODELS,))
    cr.execute("""
        DELETE FROM ir_model_data
        WHERE (model = 'ir.model'
               AND res_id NOT IN (SELECT id FROM ir_model))
           OR (model = 'ir.model.fields'
               AND res_id NOT IN (SELECT id FROM ir_model_fields))
           OR (model = 'ir.model.fields.selection'
               AND res_id NOT IN (SELECT id FROM ir_model_fields_selection))
           OR (model = 'ir.model.access'
               AND res_id NOT IN (SELECT id FROM ir_model_access))
    """)
    for table in RETIRED_TABLES:
        cr.execute('DROP TABLE IF EXISTS "%s" CASCADE' % table)
