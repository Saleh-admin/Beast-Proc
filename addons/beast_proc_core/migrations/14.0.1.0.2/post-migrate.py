# -*- coding: utf-8 -*-
"""Repoint the competitive procurement playbooks to the policy-compliant
scorecard PP-TENDER-STD (Batch E2 default-wiring, user decision "B").

The example playbooks shipped pointing the 100k–1M and >1M bands at the
system-generated EVT-MEDIUM / EVT-HIGH templates (70/30, few criteria). The
Procurement-Policy §3.4 scorecard (PP-TENDER-STD: 60/40, min-70, T1–T9 / C1–C5,
C1 auto-priced) is now the default for competitive tenders. The seed data
(noupdate) does not overwrite existing records, so this migration repoints them
on already-installed databases. Playbook rows an admin has since re-pointed to
some other template are left untouched.
"""


def migrate(cr, version):
    cr.execute("""
        UPDATE beast_procurement_playbook
           SET evaluation_template_code = 'PP-TENDER-STD'
         WHERE evaluation_template_code IN ('EVT-MEDIUM', 'EVT-HIGH')
    """)
