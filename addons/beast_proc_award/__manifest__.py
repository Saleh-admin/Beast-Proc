# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Award',
    'version': '14.0.1.0.0',
    'category': 'BEAST PROC',
    'summary': 'Recommendation, BAFO, split award, DoA approval (final authority step), immutable award record (flow 9.11, ZAWD01)',
    'description': """
BEAST PROC — BEAST PROC Award
=============================

Recommendation, BAFO, split award, DoA approval (final authority step), immutable award record (flow 9.11, ZAWD01)

Part of the BEAST PROC procurement control platform for MDLBEAST
(Master Ticket V-2608 / Technical Specification v3 FINAL).
Extends the existing MDLBEAST Odoo 14 Enterprise customization landscape
additively — never forks it (Phase 0 Reconciliation Register v1.1).
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': [
        'beast_proc_core',
        'beast_proc_evaluation',   # beast.evaluation / beast.ranking.line / beast.committee (§6 interface contract)
        'beast_proc_tender',       # beast.tender.event / beast.vendor.invitation
        'beast_proc_budget',       # BUD-001 cleared-reservation re-check at recommendation
        'beast_proc_approvals',    # PR 'awarded' is_approval stage wiring + approval.request callback
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/award_data.xml',
        'views/award_views.xml',
        'views/pr_award_views.xml',
    ],
    'application': False,
    'installable': True,
    'auto_install': False,
}
