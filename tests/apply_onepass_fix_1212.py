# -*- coding: utf-8 -*-
"""onepass fix 1212 (boss round-3 feedback), applied to all 20 language pages:
1) remove flat 20-lang chip bar; nav keeps a single globe+current-language dropdown
   (closes on outside click, scrollable, never covers content)
2) theme pill: single-line text, icon-only on narrow viewports
3) galaxy orbit animation + vendor marquee: monochrome (black silhouette) until further notice
4) hero spinning animation must not cover the capability badge / title
"""
import os, re, sys

APP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app")

PAGES = ["index.html","zh.html","ja.html","ko.html","de.html","fr.html","es.html","pt.html",
         "ru.html","ar.html","it.html","tr.html","id.html","th.html","vi.html","hi.html",
         "pl.html","nl.html","sv.html","uk.html"]

# current language native name shown in the nav dropdown control
CUR_LANG = {"index.html":"English","zh.html":"中文","ja.html":"日本語","ko.html":"한국어",
 "de.html":"Deutsch","fr.html":"Français","es.html":"Español","pt.html":"Português",
 "ru.html":"Русский","ar.html":"العربية","it.html":"Italiano","tr.html":"Türkçe",
 "id.html":"Bahasa Indonesia","th.html":"ไทย","vi.html":"Tiếng Việt","hi.html":"हिन्दी",
 "pl.html":"Polski","nl.html":"Nederlands","sv.html":"Svenska","uk.html":"Українська"}

FIX_BLOCK = """<style id="onepassFix1212">
/* 1) lang dropdown: scrollable, above content, label never overflows */
.lang-menu{max-height:70vh;overflow-y:auto;-webkit-overflow-scrolling:touch;z-index:90}
.lang-sw summary bdi{display:inline-block;vertical-align:middle;max-width:32vw;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
@media(max-width:360px){.lang-sw summary bdi{display:none}.lang-sw summary{padding:7px 11px}}
/* 2) theme pill: one line; icon-only when narrow */
.theme-pill{white-space:nowrap;flex-shrink:0}
@media(max-width:560px){.theme-pill span{display:none}.theme-pill{padding:7px 11px}}
/* 3) galaxy + marquee: monochrome black silhouette until further notice */
.galaxy .ring{border-color:rgba(0,0,0,.16)}
.galaxy .orb{background:#fff;border-color:rgba(0,0,0,.12);animation:opMonoPulse 3.8s ease-in-out infinite}
.galaxy .orb img{filter:grayscale(1) brightness(0);opacity:.88}
.galaxy .twk{background:rgba(0,0,0,.4);box-shadow:0 0 6px 1px rgba(0,0,0,.22)}
.galaxy .met{background:linear-gradient(90deg,rgba(0,0,0,.5),rgba(0,0,0,0));filter:none}
@keyframes opMonoPulse{0%,100%{box-shadow:0 5px 16px rgba(0,0,0,.10)}50%{box-shadow:0 6px 22px rgba(0,0,0,.22)}}
.mq-track img{filter:grayscale(1) brightness(0);opacity:.55}
.marquee:hover .mq-track img{filter:grayscale(1) brightness(0);opacity:.85}
html.dark .galaxy .ring{border-color:rgba(255,255,255,.18)}
html.dark .galaxy .orb{background:#1a1a24;border-color:rgba(255,255,255,.14)}
html.dark .galaxy .orb img{filter:grayscale(1) brightness(0) invert(1)}
html.dark .galaxy .twk{background:rgba(255,255,255,.5);box-shadow:0 0 6px 1px rgba(255,255,255,.28)}
html.dark .galaxy .met{background:linear-gradient(90deg,rgba(255,255,255,.55),rgba(255,255,255,0))}
html.dark .mq-track img{filter:grayscale(1) brightness(0) invert(1)}
html.dark .marquee:hover .mq-track img{filter:grayscale(1) brightness(0) invert(1);opacity:.85}
/* 4) hero: spinning animation must never cover badge/title/subtitle.
   NOTE: "#hero,#hero *{margin:0}" (universal reset) kills class-level margins,
   so orb negative margins and hero spacing must be re-established ID-scoped. */
#hero .galaxy-hero{margin:0 auto 36px}
#hero .galaxy-hero .galaxy{transform:none}
@media(max-width:420px){#hero .galaxy-hero .galaxy{transform:none}}
#hero .galaxy .orb{margin:-17px}
#hero .galaxy .orb.big{margin:-26px}
#hero .galaxy .orb.sm{margin:-14px}
@media(max-width:420px){#hero .galaxy .orb{margin:-16px}}
#hero .hero .wrap>*{position:relative;z-index:2}
</style>
<script id="onepassFix1212Js">
/* close any open language dropdown when clicking outside it */
(function(){document.addEventListener('click',function(e){var els=document.querySelectorAll('details.lang-sw[open]');for(var i=0;i<els.length;i++){if(!els[i].contains(e.target))els[i].removeAttribute('open')}})})();
</script>"""

fails = []
for page in PAGES:
    path = os.path.join(APP, page)
    with open(path, encoding="utf-8") as f:
        s = f.read()
    orig = s

    # 1a) drop the flat langbar (whole line)
    s2 = re.sub(r'\n?<div class="langbar" aria-label="Languages">.*?</div>\n?', "\n", s, flags=re.S)
    s = s2

    # 1b) drop the now-dead langbar CSS
    s2 = re.sub(r'\.langbar\{[^}]*\}\n\.langbar a\{[^}]*\}\n\.langbar a:hover\{[^}]*\}\n\.langbar a\.cur\{[^}]*\}\n', "", s)
    s = s2

    # 1c) dropdown control label -> current language native name
    m = re.search(r'<bdi>[^<]*</bdi>', s)
    if not m: fails.append("%s: lang summary bdi missing" % page)
    else: s = s[:m.start()] + "<bdi>%s</bdi>" % CUR_LANG[page] + s[m.end():]

    # 4) insert (or refresh) the fix block before </head>
    s = re.sub(r'<style id="onepassFix1212">.*?</style>\n?<script id="onepassFix1212Js">.*?</script>\n?', "", s, flags=re.S)
    s = s.replace("</head>", FIX_BLOCK + "\n</head>", 1)
    if 'id="onepassFix1212"' not in s: fails.append("%s: fix block not inserted" % page)

    if s != orig:
        with open(path, "w", encoding="utf-8") as f:
            f.write(s)

if fails:
    print("FAIL (%d):" % len(fails))
    for x in fails: print(" -", x)
    sys.exit(1)
print("APPLIED: %d pages patched" % len(PAGES))
