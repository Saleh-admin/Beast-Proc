# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Purchase Orders',
    'version': '14.0.1.0.0',
    'category': 'BEAST PROC',
    'summary': 'PO readiness checklist, merged confirm guard (no PO approval cycle, D9), issue/acknowledge, amendments via purchase_order_revision, closeout (flow 9.13, ZPO01)',
    'description': """
BEAST PROC — BEAST PROC Purchase Orders
=======================================

PO readiness checklist, merged confirm guard (no PO approval cycle, D9), issue/acknowledge, amendments via purchase_order_revision, closeout (flow 9.13, ZPO01)

Part of the BEAST PROC procurement control platform for MDLBEAST
(Master Ticket V-2608 / Technical Specification v3 FINAL).
Extends the existing MDLBEAST Odoo 14 Enterprise customization landscape
additively — never forks it (Phase 0 Reconciliation Register v1.1).
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    # ORDERING NOTE (merged confirm guard): 'purchase_approvals_flow' is a
    # HARD dependency — its button_confirm requirement is exactly what the
    # beast_po.disable_legacy_approval flag neutralizes (R-003), and its
    # required department_id shapes BEAST PO creation. Together with
    # 'purchase_order_revision' this guarantees the BEAST override loads
    # LAST (outermost) in the button_confirm MRO. 'portal' is transitive
    # but listed explicitly: this module inherits portal.CustomerPortal
    # and portal QWeb templates.
    'depends': [
        'beast_proc_core',
        'beast_proc_contract',      # check_po_gate (signature gate, CTR-001)
        'beast_proc_budget',        # reservation consume at PO creation
        'beast_proc_sourcing',      # R3.2: framework call-off anchor
        'purchase',
        'purchase_approvals_flow',  # legacy PO approval being decommissioned (R-003)
        'purchase_order_revision',  # amendment mechanism (flow 9.15, R-003)
        'portal',
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/po_security.xml',
        'data/po_data.xml',
        'views/po_views.xml',
        'views/po_calloff_views.xml',
        'views/po_change_views.xml',
        'views/pr_postaward_views.xml',
        'views/portal_templates.xml',
        'views/spend_pool_ext_views.xml',
    ],
    'application': False,
    'installable': True,
    'auto_install': False,
}
