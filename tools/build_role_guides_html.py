# -*- coding: utf-8 -*-
"""Build the published HTML for the BEAST PROC role guide pack.

Markdown under docs/user_guides/roles/ is the governed source; this
script renders each file to docs/user_guides/roles/published/*.html
using the shared BEAST PROC theme (assets/beastproc.css, palette
sampled from BeastProc-fav.png). Published output carries the same
business content — no rewriting happens here.

Run:
    venv\\Scripts\\python.exe tools\\build_role_guides_html.py
"""
import io
import os
import re

import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'docs', 'user_guides', 'roles')
OUT = os.path.join(SRC, 'published')
AS_OF = '2026-08-02'

PAGE = u'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — BEAST PROC</title>
<link rel="stylesheet" href="assets/beastproc.css">
<link rel="icon" href="assets/BeastProc-fav.png">
</head>
<body>
<div class="bp-page">
  <header class="bp-cover">
    <img class="bp-logo" src="assets/BeastProc-fav.png" alt="BEAST PROC logo">
    <div class="bp-doc-kicker">BEAST PROC · Role-Based User Guide Pack</div>
    <h1>{title}</h1>
    <div class="bp-cover-meta">
      <strong>{doctype}</strong> · Current-state as of {asof} ·
      Internal — MDLBEAST confidential · Examples are fictional
    </div>
  </header>
  <main class="bp-card">
{body}
  </main>
  <nav class="bp-nav">
    <strong>Guide pack:</strong>
    <a href="index.html">Index</a> ·
    <a href="00_ROLE_AND_STAGE_MATRIX.html">Role &amp; Stage Matrix</a> ·
    <a href="90_CROSS_ROLE_SCENARIOS.html">Cross-Role Scenarios</a> ·
    <a href="91_GLOSSARY_AND_STATUS_REFERENCE.html">Glossary</a> ·
    <a href="99_COVERAGE_AND_EVIDENCE_REPORT.html">Coverage &amp; Evidence</a>
    <div class="bp-footer">BEAST PROC · {title} · current-state {asof}</div>
  </nav>
</div>
</body>
</html>
'''

SPECIMEN = u'''
<hr>
<h2 id="style-specimen">Visual-style specimen</h2>
<p>The shared components every published guide uses (palette sampled from
<code>BeastProc-fav.png</code> — see the
<a href="99_COVERAGE_AND_EVIDENCE_REPORT.html">Coverage &amp; Evidence Report</a>).</p>
<h3>Stage flow</h3>
<div class="bp-flow">
  <span class="bp-step">draft</span><span class="bp-arrow">&rarr;</span>
  <span class="bp-step">submitted</span><span class="bp-arrow">&rarr;</span>
  <span class="bp-step">business_review</span><span class="bp-arrow">&rarr;</span>
  <span class="bp-step">budget_check</span><span class="bp-arrow">&rarr;</span>
  <span class="bp-step">&hellip;</span><span class="bp-arrow">&rarr;</span>
  <span class="bp-step">closed</span>
</div>
<h3>Status chips</h3>
<p>
  <span class="bp-chip bp-chip-stage">STAGE &middot; evaluation</span>
  <span class="bp-chip bp-chip-done">DONE &middot; cleared</span>
  <span class="bp-chip bp-chip-waiting">WAITING &middot; approval</span>
  <span class="bp-chip bp-chip-blocked">BLOCKED &middot; APR-001</span>
  <span class="bp-tag">[Current]</span>
  <span class="bp-tag">[Configuration-dependent]</span>
</p>
<h3>Callouts</h3>
<blockquote class="bp-callout"><p><strong>Control note:</strong> lavender callouts
carry BEAST PROC control statements.</p></blockquote>
<blockquote class="bp-callout bp-warning"><p><strong>Warning:</strong> semantic
colors are reserved for meaning, with icons/labels for grayscale.</p></blockquote>
<h3>Handoff table</h3>
<div class="bp-tablewrap"><table>
<thead><tr><th>From</th><th>Action / evidence</th><th>To</th><th>Resulting state</th></tr></thead>
<tbody><tr><td>Buyer</td><td>Strategy approved</td><td>Tender Administrator</td><td>Draft tender spawned</td></tr>
<tr><td>Bid Opener</td><td>Sealed opening (dual control)</td><td>Evaluators</td><td>Scoring open</td></tr></tbody>
</table></div>
<h3>Checklist</h3>
<ul class="bp-check"><li>Before approving: identity, band, evidence.</li>
<li>After deciding: next owner is notified in-app.</li></ul>
'''

CALLOUT_KINDS = {
    'control note': '',
    'confidentiality': '',
    'sod': '',
    'warning': ' bp-warning',
    'caution': ' bp-warning',
    'never': ' bp-error',
    'done when': ' bp-success',
}


def doctype_for(name):
    if name.startswith('00'):
        return 'Reference — Role & Stage Matrix'
    if name.startswith('90'):
        return 'Reference — Cross-Role Scenarios'
    if name.startswith('91'):
        return 'Reference — Glossary & Status'
    if name.startswith('99'):
        return 'Assurance — Coverage & Evidence'
    if name == 'README':
        return 'Guide Pack Index'
    return 'Role Guide'


def render(md_text):
    html = markdown.markdown(
        md_text,
        extensions=['tables', 'fenced_code', 'sane_lists', 'toc'],
        output_format='html5')
    # tables scroll inside their own container
    html = html.replace('<table>', '<div class="bp-tablewrap"><table>')
    html = html.replace('</table>', '</table></div>')
    # blockquote callouts keep semantic classes from their bold lead-in
    def classify(match):
        inner = match.group(1)
        lead = re.sub(r'<[^>]+>', '', inner)[:40].lower()
        cls = ''
        for key, extra in CALLOUT_KINDS.items():
            if lead.startswith(key):
                cls = extra
                break
        return '<blockquote class="bp-callout%s">%s' % (cls, inner)
    html = re.sub(r'<blockquote>\s*(<p>.*?)', classify, html,
                  flags=re.DOTALL)
    # checkbox lists -> styled checklist
    html = html.replace('<li>[ ] ', '<li>')
    html = re.sub(r'<ul>(\s*<li>\[ \])', r'<ul class="bp-check">\1', html)
    html = html.replace('[ ] ', '')
    # inside published/, links/images into published/ are local
    html = html.replace('href="published/', 'href="')
    html = html.replace('src="published/', 'src="')
    # markdown links -> html links inside the pack
    html = re.sub(r'href="([0-9A-Za-z_]+)\.md(#[^"]*)?"',
                  lambda m: 'href="%s.html%s"' % (
                      'index' if m.group(1) == 'README' else m.group(1),
                      m.group(2) or ''),
                  html)
    return html


def build():
    written = []
    for fname in sorted(os.listdir(SRC)):
        if not fname.endswith('.md'):
            continue
        path = os.path.join(SRC, fname)
        with io.open(path, encoding='utf-8') as handle:
            text = handle.read()
        m = re.search(r'^#\s+(.+)$', text, re.M)
        title = m.group(1).strip() if m else fname[:-3]
        title = re.sub(r'^BEAST PROC Role Guide\s+—\s+', '', title)
        # cover already carries the title: drop the first H1 from the body
        if m:
            text = text.replace(m.group(0), '', 1)
        stem = fname[:-3]
        out_name = 'index' if stem == 'README' else stem
        body = render(text)
        if out_name == 'index':
            body += SPECIMEN
        page = PAGE.format(title=title, body=body, asof=AS_OF,
                           doctype=doctype_for(stem))
        out_path = os.path.join(OUT, out_name + '.html')
        with io.open(out_path, 'w', encoding='utf-8') as handle:
            handle.write(page)
        written.append(out_name + '.html')
    print('WROTE %d pages -> %s' % (len(written), OUT))
    return written


if __name__ == '__main__':
    build()
