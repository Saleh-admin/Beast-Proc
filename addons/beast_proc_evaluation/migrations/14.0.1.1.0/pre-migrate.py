# -*- coding: utf-8 -*-
"""Track C1 — retire the committee-survey scoring layer.

The three survey-layer models are gone from the code; their DB metadata must
be cleared BEFORE the registry loads, because Odoo 14's module-data garbage
collector crashes on ir.model.fields.selection rows whose model is no longer
registered (KeyError in _process_ondelete). Fresh installs never run this
(no prior version), so it only fires on upgrading databases.

The DATA is preserved: recorded survey scores / engagements are historical
procurement evidence, so the tables are RENAMED to legacy_* (inert, outside
the ORM, queryable for retention/audit) rather than dropped (hardening,
external review 2026-07-23).
"""

RETIRED_MODELS = (
    'beast.committee.survey',
    'beast.evaluation.template.survey',
    'beast.vendor.engagement',
)
RETIRED_TABLES = (
    'beast_committee_survey',
    'beast_evaluation_template_survey',
    'beast_vendor_engagement',
)


def migrate(cr, version):
    # selection rows of fields on the retired models (the GC crash point)
    cr.execute(
        "DELETE FROM ir_model_fields_selection WHERE field_id IN "
        "(SELECT id FROM ir_model_fields WHERE model IN %s)",
        (RETIRED_MODELS,))
    cr.execute(
        "DELETE FROM ir_model_constraint WHERE model IN "
        "(SELECT id FROM ir_model WHERE model IN %s)", (RETIRED_MODELS,))
    cr.execute(
        "DELETE FROM ir_model_access WHERE model_id IN "
        "(SELECT id FROM ir_model WHERE model IN %s)", (RETIRED_MODELS,))
    # field rows OF the retired models + relation fields pointing AT them
    # (e.g. committee.survey_line_ids, vendor_profile.engagement_ids)
    cr.execute("DELETE FROM ir_model_fields WHERE model IN %s "
               "OR relation IN %s", (RETIRED_MODELS, RETIRED_MODELS))
    cr.execute("DELETE FROM ir_model WHERE model IN %s", (RETIRED_MODELS,))
    # metadata pointers left dangling by the deletes above — remove them so
    # _process_end has nothing stale to unlink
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
        # archive, never destroy: completed evaluation evidence stays
        # queryable under legacy_* for the retention period
        cr.execute("SELECT 1 FROM information_schema.tables "
                   "WHERE table_name = %s", (table,))
        if cr.fetchone():
            cr.execute('ALTER TABLE "%s" RENAME TO "legacy_%s"'
                       % (table, table))
