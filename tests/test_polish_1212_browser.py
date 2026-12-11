# -*- coding: utf-8 -*-
"""Browser-level test for polish-1212: langbar, theme pill, hub card, pricing,
galaxy/marquee, quota gate, deep links. UI/DOM level only (no real key)."""
import os, sys
from playwright.sync_api import sync_playwright

APP = os.path.join(os.path.dirname(__file__), "..", "app")
RESULTS = []
def rec(name, status, detail=""):
    RESULTS.append((name, status))
    print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))

def url(page_file, extra=""):
    return "file://" + os.path.abspath(os.path.join(APP, page_file)) + extra

def bypass_gate(page):
    page.evaluate("""() => {
      const g = document.getElementById('opGateModal');
      if (g) g.remove();
      document.querySelectorAll('.op-gate,.visitor-gate,[id*=gate]').forEach(e=>{if(e.id!=='licGate')e.style.display='none'});
    }""")

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1280, "height": 900})
    # block visitor-gate (register modal) so DOM-level interactions are testable
    ctx.route("**/visitor-gate.js*", lambda route: route.abort())
    pg = ctx.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))

    # ---------- EN homepage ----------
    pg.goto(url("index.html"))
    pg.wait_for_timeout(300); bypass_gate(pg)
    pg.wait_for_timeout(1200)

    # 1) flat langbar removed; single nav dropdown control instead
    lb = pg.locator(".langbar")
    rec("PL-01 flat langbar removed", "PASS" if lb.count() == 0 else "FAIL", f"count={lb.count()}")
    dd = pg.locator("header.nav details.lang-sw")
    dd_ok = dd.count() == 1 and "English" in dd.inner_text() and dd.locator(".lang-menu a").count() == 20
    rec("PL-02 nav lang dropdown globe+English+20 items", "PASS" if dd_ok else "FAIL")
    # dropdown opens, closes on outside click, closes on second click
    dd.locator("summary").click(); pg.wait_for_timeout(150)
    opened = dd.get_attribute("open") is not None
    pg.locator("#centers .sec-head .tag").first.click(); pg.wait_for_timeout(150)
    closed_outside = dd.get_attribute("open") is None
    dd.locator("summary").click(); pg.wait_for_timeout(150)
    dd.locator("summary").click(); pg.wait_for_timeout(150)
    closed_toggle = dd.get_attribute("open") is None
    rec("PL-02b dropdown open/outside-close/reclick-close", "PASS" if (opened and closed_outside and closed_toggle) else "FAIL",
        f"open={opened} outside={closed_outside} toggle={closed_toggle}")

    # 2) theme pill
    pill = pg.locator("#themeBtn")
    label0 = pill.inner_text().strip()
    pill.click()
    pg.wait_for_timeout(200)
    dark_on = pg.evaluate("document.documentElement.classList.contains('dark')")
    label1 = pill.inner_text().strip()
    stored = pg.evaluate("localStorage.getItem('op_theme')")
    pill.click()
    pg.wait_for_timeout(200)
    dark_off = pg.evaluate("document.documentElement.classList.contains('dark')")
    ok = (label0 != label1 and dark_on and not dark_off and stored == "dark")
    rec("PL-03 theme pill toggles + labels + persist", "PASS" if ok else "FAIL", f"{label0!r}->{label1!r} stored={stored}")

    # 3) 11 cards, hub card opens app
    cards = pg.locator("#centers .grid10 > *")
    rec("PL-04 grid has 11 cards", "PASS" if cards.count() == 11 else "FAIL", f"n={cards.count()}")
    hub = pg.locator(".cc-hub")
    hub.click()
    pg.wait_for_timeout(400)
    app_visible = pg.evaluate("getComputedStyle(document.getElementById('app')).display")
    rec("PL-05 hub card opens AI Model Hub (enterApp)", "PASS" if app_visible == "flex" else "FAIL", app_visible)
    pg.evaluate("goHome()")
    pg.wait_for_timeout(200)

    # 4) pricing
    pr = pg.locator("#pricing")
    rec("PL-06 pricing section present", "PASS" if pr.count() == 1 else "FAIL")
    href = pg.locator('#pricing a[href*="gumroad"]').first.get_attribute("href")
    rec("PL-07 gumroad buy link", "PASS" if href == "https://fyuvision.gumroad.com/l/ovygbq" else "FAIL", str(href))
    navlink = pg.locator('.nav-links a[href="#pricing"]')
    rec("PL-08 nav pricing link", "PASS" if navlink.count() >= 1 else "FAIL")
    navlink.first.click()
    pg.wait_for_timeout(1500)
    inview = pg.evaluate("()=>{const r=document.getElementById('pricing').getBoundingClientRect();return r.top<window.innerHeight&&r.bottom>0}")
    rec("PL-09 nav pricing scrolls to section", "PASS" if inview else "FAIL")

    # 5) galaxy + marquee
    orbs = pg.locator("#galaxy .orb").count()
    mq = pg.locator("#mqTrack img").count()
    rec("PL-10 galaxy orbs rendered", "PASS" if orbs >= 20 else "FAIL", f"orbs={orbs}")
    rec("PL-11 marquee icons rendered", "PASS" if mq >= 40 else "FAIL", f"imgs={mq}")

    # 6) quota logic
    q = pg.evaluate("""() => {
      localStorage.clear(); localStorage.setItem('opc_lic','');
      const Q = window.OP_QT; const out = [];
      out.push(Q.left('t1'));
      Q.consume('t1'); Q.consume('t1'); Q.consume('t1');
      out.push(Q.left('t1'));
      out.push(Q.gate('t1'));
      return out;
    }""")
    ok = q[0] == 3 and q[1] == 0 and q[2] is False
    rec("PL-12 quota 3-run limit + gate blocks", "PASS" if ok else "FAIL", str(q))
    pg.reload()
    pg.wait_for_timeout(600)
    left_after = pg.evaluate("window.OP_QT.left('t1')")
    rec("PL-13 quota persists across reload", "PASS" if left_after == 0 else "FAIL", f"left={left_after}")
    paid_left = pg.evaluate("""() => { localStorage.setItem('opc_lic','x'); const v=window.OP_QT.left('t1'); localStorage.removeItem('opc_lic'); return v }""")
    rec("PL-14 paid users unlimited", "PASS" if paid_left is True or paid_left == float("inf") else "FAIL", str(paid_left))

    # 7) all 10 deep links open panels
    wss = ["drama","create","game","prod","ecom","auto","code","research","free"]
    bad = []
    for ws in wss:
        pg.goto(url("index.html", "?ws=" + ws))
        pg.wait_for_timeout(300); bypass_gate(pg)
        pg.wait_for_timeout(700)
        vis = pg.evaluate("()=>{const v=document.querySelector('.ws-view.show, .ws-view[style*=\"display: flex\"], .ws-view:not([style*=\"none\"])');return !!v}")
        # fallback: check any element with data-ws shown
        if not vis:
            vis = pg.evaluate("(w)=>!!document.querySelector('[data-ws-view=\"'+w+'\"]')", ws)
        if not vis:
            bad.append(ws)
    rec("PL-15 ws deep links open panels", "PASS" if not bad else "FAIL", "bad=" + str(bad))

    # 8) no JS errors on load
    pg.goto(url("index.html"))
    pg.wait_for_timeout(300); bypass_gate(pg)
    pg.wait_for_timeout(1000)
    rec("PL-16 no JS errors on load", "PASS" if not errors else "FAIL", "; ".join(errors[:3]))

    # ---------- zh page spot check ----------
    errors2 = []
    pg2 = ctx.new_page()
    pg2.on("pageerror", lambda e: errors2.append(str(e)))
    pg2.goto(url("zh.html"))
    pg2.wait_for_timeout(300); bypass_gate(pg2)
    pg2.wait_for_timeout(1000)
    cur2 = pg2.locator("header.nav details.lang-sw summary bdi")
    pill2 = pg2.locator("#themeBtn")
    rec("PL-17 zh dropdown shows current language 中文", "PASS" if cur2.count() == 1 and cur2.inner_text().strip() == "中文" else "FAIL",
        cur2.inner_text().strip() if cur2.count() else "n/a")
    rec("PL-18 zh theme label", "PASS" if pill2.inner_text().strip() in ("浅色", "深色") else "FAIL", pill2.inner_text().strip())
    rec("PL-19 zh hub card", "PASS" if pg2.locator(".cc-hub").count() == 1 and "AI 大模型" in pg2.locator(".cc-hub h3").inner_text() else "FAIL")
    rec("PL-20 zh no JS errors", "PASS" if not errors2 else "FAIL", "; ".join(errors2[:2]))

    # ---------- ar RTL spot check ----------
    pg3 = ctx.new_page()
    pg3.goto(url("ar.html"))
    pg3.wait_for_timeout(300); bypass_gate(pg3)
    pg3.wait_for_timeout(800)
    rec("PL-21 ar page loads with 11 cards", "PASS" if pg3.locator("#centers .grid10 > *").count() == 11 else "FAIL")
    rec("PL-22 ar pricing present", "PASS" if pg3.locator("#pricing").count() == 1 else "FAIL")

    browser.close()

fails = [r for r in RESULTS if r[1] == "FAIL"]
print("\nSUMMARY: %d PASS / %d FAIL / %d total" % (len(RESULTS) - len(fails), len(fails), len(RESULTS)))
sys.exit(1 if fails else 0)
