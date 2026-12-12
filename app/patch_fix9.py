#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ux-fix 9/10: bigger, mobile-friendly topbar buttons.
- chat pages (20 langs): app-topbar icon buttons 38→46px, homepage nav pill
  buttons (theme/lang) taller with larger tap area, wider gaps
- dashboard: home/user buttons and icon buttons enlarged (min 44px touch target)
"""
import io, os

PAGES = ["index","zh","ja","ko","de","fr","es","pt","ru","ar","it","tr","id","th","vi","hi","pl","nl","sv","uk"]

REPL = [
  # app topbar action buttons (chat page)
  (".tb-actions{margin-left:auto;display:flex;gap:6px}",
   ".tb-actions{margin-left:auto;display:flex;gap:9px}"),
  (".tb-actions .icon-btn{width:38px;height:38px;display:flex;align-items:center;justify-content:center}",
   ".tb-actions .icon-btn{width:46px;height:46px;display:flex;align-items:center;justify-content:center}"),
  (".icon-btn{width:40px;height:40px;border-radius:11px;",
   ".icon-btn{width:46px;height:46px;border-radius:12px;"),
  # homepage nav-right pills: theme + language
  (".theme-pill{display:inline-flex;align-items:center;gap:6px;background:#fff;border:1px solid var(--line);border-radius:99px;padding:7px 14px;font-size:13px;",
   ".theme-pill{display:inline-flex;align-items:center;gap:6px;background:#fff;border:1px solid var(--line);border-radius:99px;padding:10px 16px;font-size:14px;min-height:44px;"),
  (".lang-sw summary{list-style:none;cursor:pointer;background:#fff;border:1px solid var(--line);border-radius:99px;padding:7px 14px;font-size:13px;",
   ".lang-sw summary{list-style:none;cursor:pointer;background:#fff;border:1px solid var(--line);border-radius:99px;padding:10px 16px;font-size:14px;min-height:44px;"),
  (".nav-right{margin-left:auto;display:flex;align-items:center;gap:10px}",
   ".nav-right{margin-left:auto;display:flex;align-items:center;gap:12px}"),
  ("@media(max-width:420px){.nav-in{gap:9px;padding:0 12px}.nav-right{gap:7px}}",
   "@media(max-width:420px){.nav-in{gap:9px;padding:0 12px}.nav-right{gap:8px}.theme-pill,.lang-sw summary{padding:9px 12px;min-height:42px}}"),
  ("@media(max-width:560px){.theme-pill span{display:none}.theme-pill{padding:7px 11px}}",
   "@media(max-width:560px){.theme-pill span{display:none}.theme-pill{padding:9px 12px;min-height:42px}}"),
  ("#hero .nav-burger{display:none;margin-left:auto;background:none;border:1px solid var(--line2);border-radius:10px;padding:8px 10px;cursor:pointer}",
   "#hero .nav-burger{display:none;margin-left:auto;background:none;border:1px solid var(--line2);border-radius:10px;padding:11px 13px;cursor:pointer;min-height:44px;min-width:44px;align-items:center;justify-content:center}"),
]

for name in PAGES:
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".html")
    s = io.open(p, encoding="utf-8").read()
    n = 0
    for a, b in REPL:
        if a in s:
            s = s.replace(a, b); n += 1
        elif b in s:
            n += 1  # already patched
        else:
            print("MISS", name, a[:50])
    io.open(p, "w", encoding="utf-8").write(s)
    print("patched", name, n, "/", len(REPL))

# dashboard.html
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard.html")
s = io.open(p, encoding="utf-8").read()
DREPL = [
  (".homebtn{border:1px solid var(--line);background:var(--soft);color:var(--ink);border-radius:10px;padding:7px 12px;font-size:13px;font-weight:700;white-space:nowrap}",
   ".homebtn{border:1px solid var(--line);background:var(--soft);color:var(--ink);border-radius:11px;padding:11px 16px;font-size:14px;font-weight:700;white-space:nowrap;min-height:44px;display:inline-flex;align-items:center}"),
  ("@media(max-width:560px){.userchip .uname{display:none}.homebtn{padding:7px 9px}}",
   "@media(max-width:560px){.userchip .uname{display:none}.homebtn{padding:10px 12px;min-height:42px}}"),
  (".iconbtn{width:36px;height:36px;border-radius:10px;",
   ".iconbtn{width:44px;height:44px;border-radius:11px;font-size:17px;"),
  (".topbar{display:flex;align-items:center;gap:10px;padding:14px 0;",
   ".topbar{display:flex;align-items:center;gap:12px;padding:14px 0;"),
]
n = 0
for a, b in DREPL:
    if a in s:
        s = s.replace(a, b); n += 1
    elif b in s:
        n += 1
    else:
        print("MISS dashboard", a[:50])
io.open(p, "w", encoding="utf-8").write(s)
print("patched dashboard", n, "/", len(DREPL))
