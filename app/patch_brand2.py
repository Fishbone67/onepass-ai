#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Brand upgrade step 2: convert the scoped dark landing shell (#hero) inside
app/index.html + all 20 language pages to the Pearl White light theme.
Idempotent."""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REPLACES = [
    # scoped palette: dark island -> pearl white
    ('''  --bg:#0F1620;--bg2:#121A26;--ink:#E8EEF4;--muted:#7B8794;--faint:#6B7684;
  --line:rgba(255,255,255,.08);--line2:rgba(255,255,255,.13);
  --glass:rgba(255,255,255,.035);--glass2:rgba(255,255,255,.06);''',
     '''  --bg:#FFFFFF;--bg2:#F6F8FA;--ink:#26364A;--muted:#7B8794;--faint:#8A94A0;
  --line:rgba(15,23,42,.09);--line2:rgba(15,23,42,.15);
  --glass:rgba(255,255,255,.78);--glass2:rgba(255,255,255,.95);'''),
    ('  --ok:#34d399;--okbg:rgba(52,211,153,.12);--part:#fbbf24;--partbg:rgba(251,191,36,.12);\n  --r:16px;--r-lg:22px;\n}\n#hero,#hero *{margin:0;padding:0;box-sizing:border-box}',
     '  --ok:#059669;--okbg:rgba(5,150,105,.10);--part:#B45309;--partbg:rgba(217,119,6,.12);\n  --r:16px;--r-lg:22px;\n}\n#hero,#hero *{margin:0;padding:0;box-sizing:border-box}'),
    # ambient orbs: subtle ice/silver on white
    ('#hero .lxorb{position:fixed;border-radius:50%;filter:blur(90px);pointer-events:none;z-index:0;opacity:.5}',
     '#hero .lxorb{position:fixed;border-radius:50%;filter:blur(90px);pointer-events:none;z-index:0;opacity:.35}'),
    ('#hero .lxorb-a{width:560px;height:560px;top:-180px;left:-120px;background:radial-gradient(circle,rgba(30,46,64,.55),transparent 70%)}',
     '#hero .lxorb-a{width:560px;height:560px;top:-180px;left:-120px;background:radial-gradient(circle,rgba(62,134,180,.20),transparent 70%)}'),
    ('#hero .lxorb-b{width:480px;height:480px;top:30vh;right:-160px;background:radial-gradient(circle,rgba(62,134,180,.4),transparent 70%)}',
     '#hero .lxorb-b{width:480px;height:480px;top:30vh;right:-160px;background:radial-gradient(circle,rgba(169,221,240,.30),transparent 70%)}'),
    ('#hero .lxorb-c{width:420px;height:420px;bottom:-140px;left:22vw;background:radial-gradient(circle,rgba(62,124,166,.28),transparent 70%)}',
     '#hero .lxorb-c{width:420px;height:420px;bottom:-140px;left:22vw;background:radial-gradient(circle,rgba(62,124,166,.14),transparent 70%)}'),
    # nav glass: dark -> light
    ('#hero header.nav{position:sticky;top:0;z-index:60;background:rgba(7,11,22,.72);',
     '#hero header.nav{position:sticky;top:0;z-index:60;background:rgba(255,255,255,.85);'),
    ('background:rgba(7,11,22,.96)}\n#hero .nav-mob a{',
     'background:rgba(255,255,255,.97)}\n#hero .nav-mob a{'),
    # kicker: ice-on-dark -> graphite-on-light
    ('text-transform:uppercase;color:#A9DDF0;background:rgba(62,124,166,.12);border:1px solid rgba(62,124,166,.3);',
     'text-transform:uppercase;color:#1E2E40;background:rgba(62,124,166,.08);border:1px solid rgba(62,124,166,.25);'),
    # card hover shadow: heavy black -> light
    ('box-shadow:0 14px 40px rgba(0,0,0,.4)}', 'box-shadow:0 14px 40px rgba(15,23,42,.12)}'),
    # fcard go link + workflow rows
    ('#hero .fcard .go{font-size:13px;font-weight:700;color:#A9DDF0;margin-top:6px}',
     '#hero .fcard .go{font-size:13px;font-weight:700;color:#4E93BD;margin-top:6px}'),
    ('#hero .wf{background:rgba(255,255,255,.04);', '#hero .wf{background:rgba(255,255,255,.75);'),
    # pricing badge text
    ('background:rgba(62,124,166,.16);color:#A9DDF0}', 'background:rgba(62,124,166,.16);color:#26364A}'),
    # galaxy orbs: keep white chips readable on white
    ('.galaxy .ring{border-color:rgba(120,130,255,.22)}', '.galaxy .ring{border-color:rgba(90,110,140,.22)}'),
    ('.galaxy .orb{background:#fff;border-color:rgba(120,130,255,.18);', '.galaxy .orb{background:#fff;border-color:rgba(90,110,140,.20);'),
]

FILES = ['app/index.html'] + sorted(
    'app/' + f for f in os.listdir(os.path.join(ROOT, 'app'))
    if f.endswith('.html') and re.fullmatch(r'[a-z]{2}\.html', f))

fail = []
for rel in FILES:
    p = os.path.join(ROOT, rel)
    s = open(p, encoding='utf-8').read()
    orig = s
    for old, new in REPLACES:
        if old in s:
            s = s.replace(old, new)
        elif new not in s:
            fail.append((rel, old[:60]))
    if s != orig:
        open(p, 'w', encoding='utf-8').write(s)
        print('updated', rel)
    else:
        print('unchanged', rel)
if fail:
    print('MISS:', fail[:10])
    sys.exit(1)
print('done')
