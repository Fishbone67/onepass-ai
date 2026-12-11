#!/usr/bin/env python3
"""Inject the commercial pricing section + scripts into all 20 language pages.
Idempotent: skips pages already carrying the markers."""
import glob, os, re, sys

APP = os.path.join(os.path.dirname(__file__), '..', 'app')
SECTION = '<section class="sect" id="pricing-commercial"></section>'
SCRIPTS = '<script src="assets/op-comm-i18n.js?v=cv1"></script><script src="assets/op-commercial.js?v=cv1" defer></script>'

pages = sorted(glob.glob(os.path.join(APP, '*.html')))
changed = []
for p in pages:
    if p.endswith(('admin.html', 'admin-stats.html', 'dashboard.html', 'workspace.html', 'agents.html', 'sandbox.html')):
        continue
    s = open(p, encoding='utf-8').read()
    orig = s
    if 'id="pricing-commercial"' not in s:
        # insert right after the closing </section> of the #pricing section
        m = re.search(r'<section class="sect" id="pricing">.*?</section>', s, re.S)
        if m:
            s = s[:m.end()] + SECTION + s[m.end():]
        else:
            print(f'WARN {p}: no #pricing section found', file=sys.stderr)
    if 'op-commercial.js' not in s:
        # load before the closing </head> fallback: attach after model-count script or before </body>
        if '<script src="assets/model-count.js' in s:
            s = re.sub(r'(<script src="assets/model-count\.js[^>]*></script>)', r'\1' + SCRIPTS, s, count=1)
        else:
            s = s.replace('</body>', SCRIPTS + '</body>')
    if s != orig:
        open(p, 'w', encoding='utf-8').write(s)
        changed.append(os.path.basename(p))
print('changed:', ', '.join(changed) if changed else 'none')
