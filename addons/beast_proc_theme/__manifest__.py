# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Theme (Timeline Widget & T-Code Palette)',
    'version': '14.0.1.0.0',
    'category': 'BEAST PROC',
    'summary': 'YOU ARE HERE NOW timeline widget, T-code command palette, '
               'standard validation dialogs (D6-reduced UI layer)',
    'description': """
BEAST PROC — Theme
==================

Per client decision D6 the platform uses the standard Odoo Enterprise UI.
This module carries the only custom UI elements:

* T-code command palette (systray quick-navigation over the beast.tcode
  registry, group-gated) — Phase 1.
* YOU ARE HERE NOW vertical timeline widget on every transaction form —
  Phase 2 (renders the beast timeline projection).
* Standard-format validation dialogs.

Part of the BEAST PROC procurement control platform for MDLBEAST.
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': ['web', 'beast_proc_core'],
    'data': [
        'views/assets.xml',
    ],
    'qweb': [
        'static/src/xml/tcode_palette.xml',
    ],
    'application': False,
    'installable': True,
    'auto_install': False,
}
