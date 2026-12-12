#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""OnePass brand upgrade: Pearl White Premium AI Platform.

Applies the unified color system (white / #F6F8FA / #E7ECF1 / #26364A / #7B8794 /
ice-blue #A9DDF0 / halo #C5D6E5) across every page, replaces the old purple
gradient logo with the new silver-halo + graphite-orbit mark, and harmonizes
dark-mode fallbacks. Idempotent: running twice must not change results.
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------- color map
# Single-pass alternation so no value is remapped twice.
HEX_MAP = {
    # purples -> graphite / deep ice-blue family
    '7c3aed': '26364A', '6d28d9': '1E2E40', '8b5cf6': '3E5A75', 'a78bfa': '4E93BD',
    'c4b5fd': 'A9DDF0', '4f46e5': '2E6E96', '6366f1': '3E7CA6', '3b82f6': '3E86B4',
    '1d4ed8': '2A6285', '2563eb': '2E7BA6', '5b8cff': '3E86B4', '7c5cff': '3E86B4',
    '5b21b6': '2A4A66', '3b6ef6': '3E7CA6',
    # purple-tinted neutrals -> neutral graphite grays
    '8f8aa8': '7B8794', '6f6a86': '7B8794', '9b95b3': '8A94A0', '1b1730': '26364A',
    '9ca3af': '8A94A0', '6b7280': '7B8794', '52525b': '5F6B79',
    # light tints -> pearl / ice tints
    'f6f5fb': 'F6F8FA', 'f1eefb': 'EEF4F8', 'e3dff0': 'E2EBF2', 'e9e4ff': 'E1F0F8',
    'f1ebff': 'EAF4FA', 'f6f7fb': 'F6F8FA', 'e4e7f0': 'E7ECF1', 'e8e8ee': 'E7ECF1',
    # dark surfaces -> harmonized graphite night palette
    '0f0f14': '0F1620', '1a1a24': '1A2430', '2a2a35': '2A3644', '0f0f17': '0F1620',
    '2a2a38': '2A3644', '0b0a12': '0C1118', '15131f': '141C26', '1c1930': '1A2430',
    '2a2540': '2A3644', 'eceaf4': 'E8EEF4', '0b0f1a': '0F1620', '131a2b': '16202E',
    '26304a': '2A3644', 'e8eef7': 'E8EEF4', '8b96ad': '7B8794', '0f1220': '0F1620',
    '181c2e': '1A2430', 'eef1ff': 'E8EEF4', '9aa3c7': '8A94A0', '070b16': '0F1620',
    '0a1022': '121A26', 'eef1f8': 'E8EEF4', '9aa4b8': '7B8794', '6b7488': '6B7684',
    '1e1b3a': '1A2430', '3b2a6b': '2A3644', '4c1d95': '1E2E40', '171c2b': '1A2430',
    '5c6577': '5F6B79', '141a2a': '26364A', '5a6478': '7B8794', '8a93a6': '8A94A0',
    '14141d': '1A2430', '101018': '10161E', '3d4658': '4E5A68', 'f0f0f5': 'E8EEF4',
}
RGBA_MAP = {
    'rgba(139,92,246': 'rgba(62,124,166',
    'rgba(124,58,237': 'rgba(38,54,74',
    'rgba(196,181,253': 'rgba(169,221,240',
    'rgba(109,40,217': 'rgba(30,46,64',
    'rgba(99,102,241': 'rgba(62,124,166',
    'rgba(37,99,235': 'rgba(62,134,180',
    'rgba(29,78,216': 'rgba(42,98,133',
    'rgba(91,140,255': 'rgba(62,134,180',
    'rgba(124,92,255': 'rgba(62,134,180',
}

_hex_re = re.compile('#(' + '|'.join(HEX_MAP.keys()) + ')', re.IGNORECASE)
_rgba_re = re.compile('(' + '|'.join(re.escape(k) for k in RGBA_MAP) + ')', re.IGNORECASE)

def apply_colors(s):
    s = _hex_re.sub(lambda m: '#' + HEX_MAP[m.group(1).lower()], s)
    s = _rgba_re.sub(lambda m: RGBA_MAP[m.group(1).lower()], s)
    return s

# ---------------------------------------------------------------- logo
LOGO_RE = re.compile(r'<svg[^>]*viewBox="0 0 48 48"[^>]*>(?:(?!</svg>).)*?rx="13"(?:(?!</svg>).)*?</svg>', re.S)

def build_logo(open_tag, gid):
    w = re.search(r'width="([^"]+)"', open_tag)
    h = re.search(r'height="([^"]+)"', open_tag)
    aria = ' aria-hidden="true"' if 'aria-hidden' in open_tag else ''
    w = w.group(1) if w else '28'
    h = h.group(1) if h else w
    return (f'<svg viewBox="0 0 48 48" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg"{aria}>'
            f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="#B9CFE0"/><stop offset="1" stop-color="#9FD2EA"/>'
            f'</linearGradient></defs>'
            f'<rect width="48" height="48" rx="13" fill="#FFFFFF" stroke="#D9E4EC" stroke-width="1.6"/>'
            f'<circle cx="24" cy="24" r="9.2" fill="none" stroke="url(#{gid})" stroke-width="3.2"/>'
            f'<ellipse cx="24" cy="24" rx="16.5" ry="6.8" fill="none" stroke="#26364A" stroke-width="2.2" transform="rotate(-22 24 24)"/>'
            f'<circle cx="37.6" cy="16.4" r="2.7" fill="#4E93BD"/></svg>')

_logo_counter = {'n': 0}

def replace_logos(s):
    def _sub(m):
        _logo_counter['n'] += 1
        open_tag = m.group(0).split('>', 1)[0] + '>'
        return build_logo(open_tag, 'opHalo%d' % _logo_counter['n'])
    return LOGO_RE.sub(_sub, s)

# ---------------------------------------------------------------- targeted fixes
# Written against POST-MAP text. Exact-string replaces; each must match once.
TARGETED = {
    # app chat/workbench + 20 language pages: light :root to spec values
    ':root{--purple:#26364A;--purple-dark:#1E2E40;--ink:#0F1620;--gray:#7B8794;--line:#E7ECF1;--bg:#fff;--soft:#F6F8FA}':
        ':root{--purple:#26364A;--purple-dark:#1E2E40;--ink:#26364A;--gray:#7B8794;--line:#E7ECF1;--bg:#FFFFFF;--soft:#F6F8FA}',
    # dashboard: default (was dark) -> pearl white light
    ':root{--purple:#26364A;--purple-dark:#1E2E40;--ink:#E8EEF4;--gray:#8A94A0;--line:#2A3644;--bg:#0F1620;--soft:#1A2430;--ok:#34d399;--bad:#f87171;--warn:#fbbf24}':
        ':root{--purple:#26364A;--purple-dark:#1E2E40;--ink:#26364A;--gray:#7B8794;--line:#E7ECF1;--bg:#FFFFFF;--soft:#F6F8FA;--ok:#059669;--bad:#DC2626;--warn:#B45309}',
    'html.light{--ink:#0F1620;--gray:#7B8794;--line:#E7ECF1;--bg:#fff;--soft:#F6F8FA}':
        'html.light{--ink:#26364A;--gray:#7B8794;--line:#E7ECF1;--bg:#FFFFFF;--soft:#F6F8FA}',
    # agents / workspace: light override to spec values (page white, panels pearl)
    'html:not(.dark){--bg:#F6F8FA;--soft:#ffffff;--line:#E7ECF1;--ink:#1A2430;--gray:#5F6B79;--ok:#059669;--warn:#b45309;--bad:#dc2626;color-scheme:light}':
        'html:not(.dark){--bg:#FFFFFF;--soft:#F6F8FA;--line:#E7ECF1;--ink:#26364A;--gray:#7B8794;--ok:#059669;--warn:#B45309;--bad:#DC2626;color-scheme:light}',
    # privacy / refund / terms light theme
    'html:not(.dark){--bg:#F6F8FA;--panel:#ffffff;--line:#E7ECF1;--txt:#1A2430;--dim:#5F6B79;--acc:#3E7CA6;color-scheme:light}':
        'html:not(.dark){--bg:#FFFFFF;--panel:#F6F8FA;--line:#E7ECF1;--txt:#26364A;--dim:#7B8794;--acc:#3E7CA6;color-scheme:light}',
    # root homepage light theme: main bg white, secondary pearl
    '--bg:#F6F8FA;--bg2:#ffffff;--ink:#26364A;--muted:#7B8794;--faint:#8A94A0;':
        '--bg:#FFFFFF;--bg2:#F6F8FA;--ink:#26364A;--muted:#7B8794;--faint:#8A94A0;',
    # admin: default (was dark) -> pearl white light
    ':root{--bg:#0C1118;--card:#141C26;--card2:#1A2430;--line:#2A3644;--ink:#E8EEF4;--muted:#8A94A0;--purple:#3E5A75;--ok:#34d399;--bad:#f87171;--warn:#fbbf24}':
        ':root{--bg:#F6F8FA;--card:#FFFFFF;--card2:#F6F8FA;--line:#E7ECF1;--ink:#26364A;--muted:#7B8794;--purple:#26364A;--ok:#059669;--bad:#DC2626;--warn:#B45309}',
    'html.light{--bg:#F6F8FA;--card:#fff;--card2:#EEF4F8;--line:#E2EBF2;--ink:#26364A;--muted:#7B8794}':
        'html.light{--bg:#F6F8FA;--card:#FFFFFF;--card2:#F6F8FA;--line:#E7ECF1;--ink:#26364A;--muted:#7B8794}',
    # sandbox: flip to light
    ':root{--bg:#0F1620;--card:#1A2430;--ink:#E8EEF4;--mut:#8A94A0;--acc:#3E86B4;--ok:#2c8a5b;--warn:#c07f2f;--bad:#c04a4a;}':
        ':root{--bg:#F6F8FA;--card:#FFFFFF;--ink:#26364A;--mut:#7B8794;--acc:#3E7CA6;--ok:#059669;--warn:#B45309;--bad:#DC2626;}',
}

SANDBOX_FIXES = [
    ('#3a2e10', '#FBF3E0'), ('#46380f', '#F3E5C0'), ('#6b5a1e', '#D9C48E'),
    ('#ffd76b', '#8A6A1F'), ('#8ef0b6', '#059669'), ('#7fe0a8', '#059669'),
    ('#f0b96b', '#B45309'), ('#b9a8ff', '#3E7CA6'), ('#3a4166', '#D9E2EA'),
    ('#2a3054', '#E7ECF1'), ('#232848', '#FFFFFF'), ('#10142a', '#F6F8FA'),
    ('#9db4ff', '#3E7CA6'),
    ('rgba(6,8,18,.72)', 'rgba(15,23,36,.45)'),
    ('rgba(44,138,91,.2)', 'rgba(5,150,105,.12)'),
    ('rgba(192,127,47,.2)', 'rgba(180,83,9,.12)'),
    ('rgba(62,134,180,.2)', 'rgba(62,124,166,.12)'),
]

def targeted(s, fname):
    for old, new in TARGETED.items():
        if old in s:
            s = s.replace(old, new)
    if fname.endswith('sandbox.html'):
        for old, new in SANDBOX_FIXES:
            s = s.replace(old, new)
    # theme-color -> white (brand surface)
    s = re.sub(r'(<meta\s+name="theme-color"\s+content=")[^"]*(")', r'\1#FFFFFF\2', s, count=1)
    return s

# ---------------------------------------------------------------- files
HTML_FILES = ['index.html', 'about.html', 'privacy.html', 'refund.html', 'terms.html'] + \
             sorted('app/' + f for f in os.listdir(os.path.join(ROOT, 'app')) if f.endswith('.html'))

def main():
    check_fail = []
    for rel in HTML_FILES:
        p = os.path.join(ROOT, rel)
        s = open(p, encoding='utf-8').read()
        orig = s
        n_logo_before = len(re.findall(r'rx="13"', s))
        s = apply_colors(s)
        s = replace_logos(s)
        s = targeted(s, rel)
        n_logo_after = len(re.findall(r'rx="13"', s))
        if n_logo_before != n_logo_after:
            check_fail.append((rel, 'logo count %d -> %d' % (n_logo_before, n_logo_after)))
        if s != orig:
            open(p, 'w', encoding='utf-8').write(s)
            print('updated', rel)
        else:
            print('unchanged', rel)
    # webmanifest theme color
    wm = os.path.join(ROOT, 'app', 'site.webmanifest')
    s = open(wm, encoding='utf-8').read().replace('"theme_color": "#26364A"', '"theme_color": "#FFFFFF"')
    open(wm, 'w', encoding='utf-8').write(s)
    print('updated app/site.webmanifest')
    # service worker cache bump
    sw = os.path.join(ROOT, 'app', 'sw.js')
    s = open(sw, encoding='utf-8').read()
    s = re.sub(r"const CACHE = 'onepass-v[^']+';", "const CACHE = 'onepass-v20261212-brand1';", s)
    open(sw, 'w', encoding='utf-8').write(s)
    print('updated app/sw.js')
    if check_fail:
        print('CHECK FAILURES:', check_fail)
        sys.exit(1)
    print('done')

if __name__ == '__main__':
    main()
