#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ux-fix 6/10: feature-center links were dead — ?ws= was only consumed inside
enterApp(), which never ran on a fresh page load, so clicking a center card just
reloaded the hero. Auto-enter the app (and switch to the requested workspace)
whenever the page is opened with ?ws=… or #ws-…. Applied to all 20 lang pages."""
import io, os

SNIPPET = (
    '<script>/* ux-fix: open feature center directly (?ws= / #ws-) */'
    '(function(){var m=(location.search||"").match(/[?&]ws=([a-z]+)/)||'
    '(location.hash||"").match(/^#ws-([a-z]+)$/);if(!m)return;'
    'var go=function(){try{enterApp()}catch(e){}};'
    'if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",go);else go();})();</script>'
)

PAGES = ["index","zh","ja","ko","de","fr","es","pt","ru","ar","it","tr","id","th","vi","hi","pl","nl","sv","uk"]

for name in PAGES:
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".html")
    with io.open(p, encoding="utf-8") as f:
        s = f.read()
    if "open feature center directly" in s:
        print("skip (already patched):", name)
        continue
    if "</body>" not in s:
        print("WARN no </body>:", name)
        continue
    s = s.replace("</body>", SNIPPET + "\n</body>", 1)
    with io.open(p, "w", encoding="utf-8") as f:
        f.write(s)
    print("patched:", name)
print("done")
