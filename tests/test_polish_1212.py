# -*- coding: utf-8 -*-
"""Static self-test for polish-1212 patch across all 20 pages."""
import re, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from polish1212_data import PAGES, LANG, CARDS, HUB, THEME, PRICE, QT, LANG_CHIPS

APP = os.path.join(os.path.dirname(__file__), "..", "app")
fails = []

def check(cond, page, msg):
    if not cond:
        fails.append("%s: %s" % (page, msg))

for page in PAGES:
    lg = LANG[page]
    with open(os.path.join(APP, page), encoding="utf-8") as f:
        s = f.read()

    # 1) flat langbar removed; nav dropdown shows current language; fix block present
    check('class="langbar"' not in s, page, "flat langbar still present")
    check('id="onepassFix1212"' in s, page, "onepassFix1212 style missing")
    check('id="onepassFix1212Js"' in s, page, "onepassFix1212 js missing")
    m = re.search(r'<details class="lang-sw"><summary>.*?<bdi>([^<]*)</bdi>', s, re.S)
    check(bool(m) and m.group(1) == LANG_CHIPS[PAGES.index(page)][1], page,
          "dropdown label=%s" % (m.group(1) if m else None))
    mm = re.search(r'<details class="lang-sw">.*?</details>', s, re.S)
    if mm:
        links = re.findall(r'<a href="([^"]+)"', mm.group(0))
        check(len(links) == 20, page, "dropdown links=%d" % len(links))
        check('class="cur" href="%s"' % page in mm.group(0) or 'href="%s" class="cur"' % page in mm.group(0),
              page, "dropdown cur missing")
    else:
        check(False, page, "lang dropdown missing")

    # 2) theme pill + labels
    check('class="theme-pill" id="themeBtn"' in s, page, "theme pill missing")
    check("window.OP_TLBL={dark:" in s, page, "OP_TLBL missing")
    check("function toggleTheme(){var d=document.documentElement.classList.toggle('dark');" in s, page, "toggleTheme not rewritten")
    check("(d?L.dark:L.light)" in s, page, "theme label not used")

    # 3) 11 cards: 10 a.ccard + 1 button.cc-hub
    ncards = len(re.findall(r'<a class="ccard" href="', s))
    check(ncards == 10, page, "a.ccard=%d" % ncards)
    check('class="ccard cc-hub"' in s, page, "hub card missing")
    ht, hd = HUB[lg]
    check(ht in s and hd in s, page, "hub card text")

    # 4) card copy replaced (spot: first sentence of new copy present)
    for href, texts in CARDS.items():
        pat = re.compile(r'<a class="ccard" href="' + re.escape(href) + r'">.*?<p>(.*?)</p>', re.S)
        m = pat.search(s)
        check(bool(m) and m.group(1) == texts[lg], page, "card copy %s" % href)

    # 5) galaxy hero + marquee
    check('<div class="galaxy-hero" aria-hidden="true"><div class="galaxy" id="galaxy"></div></div>' in s, page, "galaxy hero missing")
    check('<div id="galaxy" style="display:none"></div>' not in s, page, "hidden galaxy still present")
    check('<div class="marquee" aria-hidden="true"><div class="mq-track" id="mqTrack"></div></div>' in s, page, "marquee missing")
    check("function buildGalaxy(){" in s and "buildGalaxy();" in s, page, "buildGalaxy")
    check("function mqBuild(){" in s and "mqBuild();" in s, page, "mqBuild")

    # 6) pricing
    check('<section class="sect" id="pricing">' in s, page, "pricing section missing")
    check('href="https://fyuvision.gumroad.com/l/ovygbq"' in s, page, "gumroad link missing")
    tag, h2, badge, buy, refund, note, inc = PRICE[lg]
    check(buy in s and note in s and badge in s, page, "pricing texts")
    check('<a href="#pricing">' in s, page, "nav pricing link missing")

    # 7) quota + hooks
    check('id="polish1212Quota"' in s, page, "quota script missing")
    check("window.OP_QT={paid:paid,left:left,consume:consume,gate:gate,LIMIT:LIMIT}" in s, page, "OP_QT missing")
    check("OP_QT.gate('ws_'+((WS_TOOL&&WS_TOOL.id)||'x'))" in s, page, "wsRun gate missing")
    check("OP_QT.gate('auto_batch')" in s, page, "atRun gate missing")
    check("OP_QT.gate('create_img')" in s, page, "crGen gate missing")
    check("OP_QT.gate('studio_flow')" in s, page, "flowRun gate missing")
    check("OP_QT.consume(_qid)" in s, page, "wsRun consume missing")
    check("OP_QT.consume('auto_batch')" in s, page, "atRun consume missing")
    check("OP_QT.consume('create_img')" in s, page, "crGen consume missing")
    check("OP_QT.consume('studio_flow')" in s, page, "flowRun consume missing")
    check("OP_QT_TXT.wm" in s, page, "watermark text missing")
    ex, left, wm = QT[lg]
    check(ex in s and wm in s, page, "quota texts")

    # 8) referenced functions defined
    for fn in ["enterApp", "toggleTheme", "openGate", "initThemeBtn"]:
        check(("function %s(" % fn) in s or ("window.%s=" % fn) in s, page, "fn %s undefined" % fn)

    # 9) crGallery element exists (watermark target)
    check('id="crGallery"' in s, page, "crGallery missing")

    # 10) basic structure sanity
    check(s.count("<main>") == 1 and s.count("</main>") == 1, page, "main tags")
    check(s.count("<body>") == 1 and s.count("</body>") == 1, page, "body tags")

if fails:
    print("FAIL (%d):" % len(fails))
    for f in fails:
        print(" -", f)
    sys.exit(1)
print("ALL GREEN: %d pages x %d checks" % (len(PAGES), 30))
