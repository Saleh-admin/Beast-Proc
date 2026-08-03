# -*- coding: utf-8 -*-
"""Generate the SVG figures for the BEAST PROC role guide pack.

Brand palette sampled from BeastProc-fav.png (see the pack's coverage
report): purple #952DEA, deep purple #6219A6, lavender #F3EBFC, ink
#141418. Figures stay readable in grayscale (borders + labels carry the
meaning, never color alone).

Run:
    venv\\Scripts\\python.exe tools\\make_role_guide_figures.py

Writes: docs/user_guides/roles/published/assets/figures/*.svg
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'user_guides', 'roles', 'published',
                   'assets', 'figures')

PURPLE = '#952DEA'
DEEP = '#6219A6'
LAV = '#F3EBFC'
LAVB = '#D9CCF2'
INK = '#141418'
GREY = '#8C8996'
GREYB = '#D5D2DD'
WHITE = '#FFFFFF'
FONT = 'font-family="Segoe UI, Arial, sans-serif"'

STAGES = ['Draft', 'Submitted', 'Business Review', 'Budget Check',
          'Approved', 'Sourcing', 'Tendering', 'Bidding', 'Evaluation',
          'Award', 'Contract', 'Purchase Order', 'Delivery', 'Closed']

# ROLE_MAP below still uses the workflow codes; translate for display.
HUMAN = {
    'draft': 'Draft', 'submitted': 'Submitted',
    'business_review': 'Business Review',
    'budget_check': 'Budget Check', 'approved': 'Approved',
    'sourcing': 'Sourcing', 'tendering': 'Tendering',
    'bidding': 'Bidding', 'evaluation': 'Evaluation',
    'awarded': 'Award', 'contracted': 'Contract',
    'po_issued': 'Purchase Order', 'delivered': 'Delivery',
    'closed': 'Closed',
}


def esc(t):
    return (t.replace('&', '&amp;').replace('<', '&lt;')
            .replace('>', '&gt;'))


def svg(w, h, body, title):
    return (u'<svg xmlns="http://www.w3.org/2000/svg" '
            u'viewBox="0 0 %d %d" role="img" aria-label="%s">\n'
            u'<title>%s</title>\n'
            u'<rect width="%d" height="%d" fill="%s"/>\n%s</svg>\n'
            % (w, h, esc(title), esc(title), w, h, WHITE, body))


def box(x, y, w, h, fill, stroke, text, tfill, fs=12, bold=False,
        dash='', rx=7):
    weight = ' font-weight="600"' if bold else ''
    dash = ' stroke-dasharray="%s"' % dash if dash else ''
    lines = text.split('\n')
    out = (u'<rect x="%g" y="%g" width="%g" height="%g" rx="%d" '
           u'fill="%s" stroke="%s" stroke-width="1.4"%s/>\n'
           % (x, y, w, h, rx, fill, stroke, dash))
    ty = y + h / 2.0 - (len(lines) - 1) * (fs * 0.62)
    for line in lines:
        out += (u'<text x="%g" y="%g" text-anchor="middle" '
                u'dominant-baseline="middle" %s font-size="%d" '
                u'fill="%s"%s>%s</text>\n'
                % (x + w / 2.0, ty, FONT, fs, tfill, weight, esc(line)))
        ty += fs * 1.25
    return out


def arrow(x1, y1, x2, y2, color=GREY, dash=''):
    dash = ' stroke-dasharray="%s"' % dash if dash else ''
    if x1 == x2:  # vertical
        head = (u'<path d="M %g %g l -4 -7 l 8 0 z" fill="%s"/>'
                % (x2, y2, color))
    else:
        sgn = 1 if x2 > x1 else -1
        head = (u'<path d="M %g %g l %g -4 l 0 8 z" fill="%s"/>'
                % (x2, y2, -7 * sgn, color))
    return (u'<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" '
            u'stroke-width="1.6"%s/>%s\n'
            % (x1, y1, x2, y2, color, dash, head))


def label(x, y, text, fill=GREY, fs=11, anchor='middle', bold=False):
    weight = ' font-weight="600"' if bold else ''
    return (u'<text x="%g" y="%g" text-anchor="%s" %s font-size="%d" '
            u'fill="%s"%s>%s</text>\n'
            % (x, y, anchor, FONT, fs, fill, weight, esc(text)))


# ----------------------------------------------------------------------
# Per-role lifecycle map
# ----------------------------------------------------------------------
def lifecycle(act, watch, caption):
    act = [HUMAN.get(s, s) for s in act]
    watch = [HUMAN.get(s, s) for s in watch]
    W, BH, GAP = 116, 40, 16
    per_row = 7
    row_w = per_row * W + (per_row - 1) * GAP
    x0 = 24
    body = u''
    for i, stage in enumerate(STAGES):
        row, col = divmod(i, per_row)
        x = x0 + col * (W + GAP)
        y = 30 + row * 78
        if stage in act:
            body += box(x, y, W, BH, PURPLE, DEEP, stage, WHITE, 11.5,
                        bold=True)
        elif stage in watch:
            body += box(x, y, W, BH, LAV, DEEP, stage, DEEP, 11.5)
        else:
            body += box(x, y, W, BH, WHITE, GREYB, stage, GREY, 11.5)
        if col < per_row - 1 and i < len(STAGES) - 1:
            body += arrow(x + W + 2, y + BH / 2, x + W + GAP - 2,
                          y + BH / 2)
    # connector row 1 -> row 2
    body += (u'<path d="M %g %g v 14 H %g v 14" fill="none" stroke="%s" '
             u'stroke-width="1.6"/>' % (
                 x0 + row_w - W / 2, 30 + BH, x0 + W / 2, GREY))
    body += arrow(x0 + W / 2, 30 + BH + 26, x0 + W / 2, 108 - 2)
    # loops
    ly = 186
    body += arrow(x0 + 2 * (W + GAP) + W / 2, ly - 20,
                  x0 + 2 * (W + GAP) + W / 2, ly, GREY, '4,3')
    body += label(x0 + 2 * (W + GAP) + W / 2, ly + 14,
                  'Returned or rejected? It goes back to the Requester',
                  GREY, 11)
    # legend
    lx = x0 + row_w - 330
    body += box(lx, ly - 26, 16, 16, PURPLE, DEEP, '', WHITE, rx=4)
    body += label(lx + 22, ly - 14, 'you act here', INK, 11, 'start')
    body += box(lx + 110, ly - 26, 16, 16, LAV, DEEP, '', DEEP, rx=4)
    body += label(lx + 132, ly - 14, 'you watch / are consulted', INK,
                  11, 'start')
    body += box(lx + 290, ly - 26, 16, 16, WHITE, GREYB, '', GREY, rx=4)
    body += label(lx + 312, ly - 14, 'others', INK, 11, 'start')
    body += label(x0, 16, caption, INK, 12.5, 'start', bold=True)
    return svg(x0 * 2 + row_w, 216, body, caption)


ROLE_MAP = {
    '00': ([], STAGES,
           'The BEAST PROC journey - one controlled record from need '
           'to closure'),
    '01': (['draft'], ['submitted', 'business_review', 'budget_check',
                       'po_issued', 'delivered'],
           'Requester - you start the journey and answer every return'),
    '02': (['submitted', 'business_review', 'budget_check'],
           ['draft', 'po_issued'],
           'Business Approver & Department Head - the business gate'),
    '03': (['budget_check'], ['awarded', 'po_issued', 'closed'],
           'Budget Approver (FP&A) - funding clears here, releases at '
           'closure'),
    '04': (['submitted', 'sourcing', 'awarded', 'po_issued'],
           ['approved', 'tendering', 'bidding', 'evaluation',
            'delivered', 'closed'],
           'Procurement Buyer - the execution engine of the case'),
    '05': (['draft', 'sourcing', 'bidding'], ['tendering'],
           'Category Manager - master data feeding intake and sourcing'),
    '06': (['submitted', 'sourcing', 'tendering', 'awarded'],
           ['business_review', 'budget_check', 'evaluation',
            'contracted', 'po_issued', 'delivered', 'closed'],
           'Head of Procurement - governance across the whole chain'),
    '07': (['tendering', 'bidding', 'evaluation'],
           ['sourcing', 'awarded'],
           'Tender Administrator - authors and runs the competition'),
    '08': (['evaluation'], ['tendering', 'bidding'],
           'Bid Opener - the sealed-bid ceremony inside evaluation'),
    '09': (['draft'], ['sourcing', 'po_issued'],
           'Fast-Track User - the emergency lane runs beside this '
           'chain, gates intact'),
    '10': (['evaluation'], ['awarded'],
           'Technical Evaluator - quality scoring, never prices'),
    '11': (['evaluation'], ['awarded'],
           'Commercial Evaluator - price and terms, after the '
           'technical lock'),
    '12': (['evaluation'], ['awarded'],
           'Committee Member - constituted, conflict-cleared, voting'),
    '13': (['evaluation', 'awarded'], ['tendering'],
           'Committee Chair - moderates, endorses, never rewrites '
           'scores'),
    '14': (['evaluation'], ['awarded'],
           'Committee Secretary - organises the committee and its '
           'record'),
    '15': (['evaluation'], [],
           'External Reviewer - technical scoring via the portal only'),
    '16': (['awarded'], ['evaluation', 'contracted'],
           'Award Approver & Procurement Committees - the award gate'),
    '17': (['contracted'], ['awarded', 'po_issued'],
           'Legal / Contract Manager - contract before commitment'),
    '18': (['po_issued'], ['contracted', 'delivered'],
           'PO Issuer - the only role that confirms a BEAST PO'),
    '19': (['delivered', 'closed'], ['po_issued'],
           'Goods Receiver & Closeout - receive, certify, close'),
    '20': (['delivered', 'closed'], [],
           'Vendor Performance Owner - performance and scorecards'),
    '21': (['bidding', 'po_issued', 'delivered'],
           ['tendering', 'awarded'],
           'Vendor - invited, bids sealed, acknowledges, delivers'),
    '22': ([], STAGES,
           'Exception Authority - acts only when a governed override '
           'is recorded, at any stage'),
    '23': ([], ['sourcing', 'evaluation', 'awarded', 'closed'],
           'Guardian - alerted on fast-tracks, overrides and '
           'deviations'),
    '24': ([], STAGES,
           'Auditor - reads everything, touches nothing'),
    '25': ([], STAGES,
           'System Administrator - configures every stage, acts '
           'operationally in none'),
}


# ----------------------------------------------------------------------
# Topic figures
# ----------------------------------------------------------------------
def fig_routes():
    routes = [
        ('Framework call-off', 'competition already held', 'none'),
        ('Direct - low value', 'configured low band', 'none'),
        ('Direct - urgent', 'justified urgency', 'none'),
        ('RFQ', 'price-led quotes', 'pass/fail floor'),
        ('RFP', 'quality + price', 'full evaluation'),
        ('Formal tender', 'high value / high risk', 'full evaluation'),
    ]
    body = label(24, 20, 'Six sourcing routes - competition rises to '
                 'the right; your settings may be stricter than '
                 'policy, never weaker', INK, 12.5, 'start', bold=True)
    x = 24
    for i, (name, why, floor) in enumerate(routes):
        shade = [WHITE, WHITE, WHITE, LAV, LAV, PURPLE][i]
        tcol = [INK, INK, INK, DEEP, DEEP, WHITE][i]
        border = [GREYB, GREYB, GREYB, DEEP, DEEP, DEEP][i]
        body += box(x, 40, 138, 64, shade, border,
                    '%s\n%s' % (name, why), tcol, 10.5,
                    bold=(i == 5))
        body += label(x + 69, 122, 'floor: %s' % floor, GREY, 10)
        if i < 5:
            body += arrow(x + 140, 72, x + 152, 72)
        x += 154
    body += label(24, 148, 'The route floor is policy: released tenders '
                  're-check it (evaluation strength can never drop '
                  'below the floor).', GREY, 11, 'start')
    return svg(972, 162, body, 'BEAST PROC sourcing routes')


def fig_envelopes():
    body = label(24, 20, 'Sealed envelopes - technical is judged blind; '
                 'commercial stays sealed until the ceremony', INK,
                 12.5, 'start', bold=True)
    body += box(24, 44, 150, 96, LAV, DEEP,
                'Vendor bid\n(sealed the moment\nit is submitted)',
                DEEP, 11)
    for i, (name, note, y) in enumerate([
            ('Administrative', 'documents, licences', 44),
            ('Technical', 'method, team, HSE', 82),
            ('Commercial', 'prices, terms', 120)]):
        body += arrow(176, 92, 208, y + 9)
        sealed = i == 2
        body += box(210, y - 8, 168, 34,
                    WHITE if not sealed else INK,
                    GREYB if not sealed else INK,
                    '%s - %s' % (name, note),
                    INK if not sealed else WHITE, 10.5)
    body += arrow(380, 91, 420, 91)
    body += box(422, 58, 178, 66, WHITE, DEEP,
                'Technical scoring\n(prices invisible,\npass mark '
                '70/100)', DEEP, 11)
    body += arrow(602, 91, 640, 91)
    body += box(642, 58, 178, 66, PURPLE, DEEP,
                'Technical result locked,\nqualified list confirmed',
                WHITE, 11, bold=True)
    body += arrow(731, 126, 731, 152)
    body += box(602, 154, 258, 60, LAV, DEEP,
                'Commercial opening ceremony\ntwo people: one '
                'authorizes, a different\none opens - permanently '
                'recorded', DEEP, 10.5)
    body += arrow(600, 184, 560, 184)
    body += box(380, 154, 178, 60, WHITE, GREYB,
                'Ranking + committee\nvote (qualified bids\nonly)', INK,
                10.5)
    body += label(24, 236, 'A bid that fails the technical floor keeps '
                  'its commercial envelope sealed forever.', GREY, 11,
                  'start')
    return svg(884, 250, body, 'Sealed envelopes and the opening '
               'ceremony')


def fig_budget_match():
    body = label(24, 20, 'Budget clearance - the request line must find '
                 'a budget line with the exact same financial '
                 'signature', INK, 12.5, 'start', bold=True)
    body += box(24, 44, 240, 92, WHITE, DEEP,
                'Your request line\nexpense account\n+ required cost '
                'tags\n(department, event, ...)', DEEP, 11)
    body += arrow(266, 90, 330, 90)
    body += label(298, 78, 'match', GREY, 10.5)
    body += box(332, 44, 240, 92, LAV, DEEP,
                'A budget line\nsame account\n+ same cost tags\n'
                '+ enough money left', DEEP, 11)
    body += arrow(574, 90, 634, 90)
    body += box(636, 32, 220, 34, WHITE, '#1E7A3C',
                'CLEARED - amount reserved', '#14532D', 11, bold=True)
    body += box(636, 74, 220, 34, WHITE, '#B27A00',
                'SHORTFALL - governed transfer', '#7A5200', 11)
    body += box(636, 116, 220, 34, WHITE, '#B3261E',
                'NO MATCH - fix the coding', '#9A1C15', 11)
    body += label(24, 158, 'Clearance is all-or-nothing per request and '
                  'reserves the money - two requests can never spend '
                  'the same riyal. You never clear your own request '
                  '(SoD).', GREY, 11, 'start')
    return svg(884, 172, body, 'Budget signature matching')


def fig_committee():
    body = label(24, 20, 'Evaluation committee - constituted per '
                 'tender, conflict-cleared before anyone sees a bid',
                 INK, 12.5, 'start', bold=True)
    body += box(24, 44, 180, 44, LAV, DEEP,
                'Conflict-of-interest check\neveryone declares first',
                DEEP, 11)
    body += arrow(206, 66, 244, 66)
    body += box(246, 36, 560, 130, WHITE, GREYB, '', INK, rx=10)
    body += box(266, 48, 160, 40, PURPLE, DEEP,
                'Chair (exactly 1)\nmoderates + endorses', WHITE, 10.5)
    body += box(266, 96, 160, 40, WHITE, DEEP,
                'Secretary (<= 1)\norganises, no vote', DEEP, 10.5)
    body += box(446, 48, 160, 40, LAV, DEEP,
                'Voting members\nat least 3', DEEP, 10.5, bold=True)
    body += box(446, 96, 160, 40, WHITE, GREYB,
                'External members\ntechnical only', INK, 10.5)
    body += box(626, 48, 160, 88, WHITE, GREYB,
                'Conflicted member?\nreplaced by alternate\n'
                '(membership is\nappend-only)', GREY, 10.5, dash='4,3')
    body += label(526, 186, 'The requester can never sit on the '
                  'committee. Chairs request moderation - only the '
                  'original scorer edits a score.', GREY, 11)
    return svg(884, 200, body, 'Committee structure')


def fig_approval():
    body = label(24, 20, 'How an approval finds its approver - '
                 'resolved from configuration at decision time, '
                 'nothing hard-coded', INK, 12.5, 'start', bold=True)
    body += box(24, 44, 150, 60, WHITE, DEEP,
                'PR reaches an\napproval stage', DEEP, 11)
    body += arrow(176, 74, 214, 74)
    body += box(216, 44, 210, 60, LAV, DEEP,
                'Approval Matrix row\nstage x value band x\ncontext x '
                'department', DEEP, 10.5)
    body += arrow(428, 74, 466, 74)
    body += box(468, 30, 190, 40, WHITE, GREYB,
                'role pool members', INK, 10.5)
    body += box(468, 76, 190, 40, WHITE, GREYB,
                'named approver + alternate', INK, 10.5)
    body += box(468, 122, 190, 40, WHITE, GREYB,
                'department head\n(walks up the org tree)', INK, 10)
    body += arrow(660, 96, 698, 96)
    body += box(700, 66, 160, 60, PURPLE, DEEP,
                'No-conflict check:\nnever the requester\n-> decision',
                WHITE, 10.5, bold=True)
    body += label(24, 186, 'Named stand-ins cover absences. If the '
                  'no-conflict check leaves nobody, the approval '
                  'escalates - it never stalls silently. Until your '
                  'administrator fills in the approval table, requests '
                  'pause at approval steps.', GREY, 10.5, 'start')
    return svg(884, 200, body, 'Approval resolution')


def fig_event_context():
    rows = [
        ('Journey', 'the standard 14-step journey',
         'a shorter event journey (set by your site)'),
        ('Cost coding', 'department, cost centre',
         '+ an event tag on every line (always attributable)'),
        ('Documents', 'standard set',
         '+ four event document slots'),
        ('Tender content', 'standard packages',
         'the event requirements form is mandatory'),
        ('Urgency', 'standard lead times',
         'emergency window near show dates'),
    ]
    body = label(24, 20, 'Corporate/BU vs event procurement - same '
                 'controls, different context', INK, 12.5, 'start',
                 bold=True)
    body += box(214, 36, 300, 30, WHITE, GREYB, 'Corporate / BU', INK,
                11.5, bold=True)
    body += box(524, 36, 320, 30, PURPLE, DEEP, 'Event', WHITE, 11.5,
                bold=True)
    y = 72
    for name, corp, event in rows:
        body += box(24, y, 184, 34, LAV, LAVB, name, DEEP, 10.5,
                    bold=True)
        body += box(214, y, 300, 34, WHITE, GREYB, corp, INK, 10.5)
        body += box(524, y, 320, 34, WHITE, DEEP, event, DEEP, 10.5)
        y += 40
    return svg(884, y + 12, body, 'Corporate vs event context')


def fig_vendor_journey():
    steps = [
        ('Invitation', 'qualified vendors only'),
        ('Acknowledge', 'confirm participation'),
        ('Q&A', 'ask - askers stay anonymous'),
        ('Addendum ack', 'deadline extensions'),
        ('Sealed bid', 'envelopes + cost sheet'),
        ('Outcome', 'award or regret'),
        ('PO acknowledge', 'accept the order'),
        ('Deliver', 'receipts + performance'),
    ]
    body = label(24, 20, 'The vendor journey - everything happens in '
                 'the portal, under your own login', INK, 12.5,
                 'start', bold=True)
    x = 24
    for i, (name, note) in enumerate(steps):
        hot = i in (4, 6)
        body += box(x, 44, 118, 56,
                    PURPLE if hot else (LAV if i < 5 else WHITE),
                    DEEP if i < 7 else GREYB,
                    '%s\n%s' % (name, note),
                    WHITE if hot else (DEEP if i < 5 else INK), 9.5,
                    bold=hot)
        if i < 7:
            body += arrow(x + 120, 72, x + 130, 72)
        x += 132
    body += label(24, 122, 'Your bid seals on submission - MDLBEAST '
                  'cannot read the commercial envelope until the '
                  'governed opening ceremony after the technical lock.',
                  GREY, 11, 'start')
    return svg(1080, 136, body, 'Vendor portal journey')


def fig_delivery_close():
    body = label(24, 20, 'From PO to closed file - receive, certify '
                 '(different person), fix non-conformances, then close '
                 'once', INK, 12.5, 'start', bold=True)
    seq = [('Issued PO', WHITE, INK, GREYB),
           ('Goods receipt /\nservice entry', LAV, DEEP, DEEP),
           ('Certify\n(a second person checks)', PURPLE, WHITE, DEEP),
           ('Closure checklist\nnothing left open', LAV, DEEP, DEEP),
           ('Close the file\nrecord frozen forever', WHITE, DEEP,
            DEEP)]
    x = 24
    for i, (text, fill, tcol, bcol) in enumerate(seq):
        body += box(x, 44, 158, 56, fill, bcol, text, tcol, 10.5,
                    bold=(i == 2))
        if i < 4:
            body += arrow(x + 160, 72, x + 170, 72)
        x += 172
    body += arrow(24 + 172 * 1 + 79, 102, 24 + 172 * 1 + 79, 128, GREY,
                  '4,3')
    body += box(24 + 96, 130, 330, 38, WHITE, '#B27A00',
                'Problem with a delivery? document it -> vendor fixes '
                '-> evidence -> close', '#7A5200', 10.5)
    body += label(24, 190, 'Closing releases remaining budget '
                  'reservations and freezes the record. Final closure '
                  'authority sits with the Closeout Approver.', GREY,
                  11, 'start')
    return svg(920, 204, body, 'Delivery to closeout')


def fig_oversight():
    body = label(24, 20, 'The exception & oversight lane - fast, but '
                 'never dark', INK, 12.5, 'start', bold=True)
    for i, (text, y) in enumerate([
            ('Fast-track (emergency)', 40),
            ('Governed override (reason required)', 84),
            ('Route / weights deviation', 128)]):
        body += box(24, y, 250, 36, LAV, DEEP, text, DEEP, 10.5)
        body += arrow(276, y + 18, 330, y + 18)
    body += box(332, 62, 200, 80, PURPLE, DEEP,
                'Guardian\nalerted, acknowledges,\nreviews after the '
                'event', WHITE, 11, bold=True)
    body += arrow(534, 102, 588, 102)
    body += box(590, 62, 220, 80, WHITE, GREYB,
                'Permanent audit trail\nevery act recorded,\nnothing '
                'can be erased', INK, 10.5)
    body += label(24, 186, 'Speed never removes evidence: each '
                  'exception writes a guardian-flagged audit event the '
                  'moment it happens.', GREY, 11, 'start')
    return svg(884, 200, body, 'Exception and oversight lane')


TOPICS = {
    'fig_routes.svg': fig_routes,
    'fig_envelopes.svg': fig_envelopes,
    'fig_budget_match.svg': fig_budget_match,
    'fig_committee.svg': fig_committee,
    'fig_approval_resolution.svg': fig_approval,
    'fig_event_context.svg': fig_event_context,
    'fig_vendor_journey.svg': fig_vendor_journey,
    'fig_delivery_close.svg': fig_delivery_close,
    'fig_oversight.svg': fig_oversight,
}


def main():
    os.makedirs(OUT, exist_ok=True)
    written = []
    for num, (act, watch, caption) in sorted(ROLE_MAP.items()):
        name = 'lifecycle_%s.svg' % num
        with io.open(os.path.join(OUT, name), 'w',
                     encoding='utf-8') as handle:
            handle.write(lifecycle(act, watch, caption))
        written.append(name)
    for name, fn in TOPICS.items():
        with io.open(os.path.join(OUT, name), 'w',
                     encoding='utf-8') as handle:
            handle.write(fn())
        written.append(name)
    print('WROTE %d figures -> %s' % (len(written), OUT))


if __name__ == '__main__':
    main()
