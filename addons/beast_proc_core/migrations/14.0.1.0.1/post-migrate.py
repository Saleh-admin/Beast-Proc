# -*- coding: utf-8 -*-
"""Re-engineering batch 1: reshape the transitional spend-pool anchors
(LOW/MEDIUM/HIGH) into the new classification hierarchy on upgrade.

These records predate the hierarchy and were created under noupdate="1", so
their ``ir_model_data.noupdate`` flag is sticky and the (now updatable) data
file will not rewrite them. Set their level + parent explicitly here so
existing databases match a fresh install."""
from odoo import api, SUPERUSER_ID


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    ref = env.ref
    dom = ref('beast_proc_core.spend_domain_transitional',
              raise_if_not_found=False)
    cat = ref('beast_proc_core.spend_cat_transitional',
              raise_if_not_found=False)
    if dom:
        dom.write({'level': 'domain', 'parent_id': False})
    if cat and dom:
        cat.write({'level': 'category', 'parent_id': dom.id})
    if cat:
        for xmlid in ('spend_pool_low', 'spend_pool_medium',
                      'spend_pool_high'):
            rec = ref('beast_proc_core.%s' % xmlid,
                      raise_if_not_found=False)
            if rec:
                rec.write({'level': 'subcategory', 'parent_id': cat.id})
