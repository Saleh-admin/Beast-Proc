# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Estimation Engine',
    'version': '14.0.1.0.0',
    'category': 'BEAST PROC',
    'summary': 'Internal operational estimation: resource catalogue, '
               'confidential Event Operational Pricelist, quantity-driver '
               'derivation, estimator workspace (estimation spec §5/§6)',
    'description': """
BEAST PROC — Estimation Engine
==============================
Vendor FACTS from the typed Operational Addendum derive INTERNAL
estimate lines priced from the confidential Event Operational Pricelist
(ruling N1). Rates are invisible to vendors and technical evaluators.

Part of the BEAST PROC procurement control platform for MDLBEAST.
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': ['beast_proc_tender', 'beast_proc_po'],
    'data': [
        'security/ir.model.access.csv',
        'security/estimation_security.xml',
        'views/estimation_views.xml',
    ],
    'application': False,
    'installable': True,
    'auto_install': False,
}
