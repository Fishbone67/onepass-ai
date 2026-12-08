# Sprint P1 responsive smoke: mobile viewport (390x844) — nav rail collapses to tabs,
# all views still reachable, no horizontal overflow on key views.
import sys, os
from playwright.sync_api import sync_playwright

RESULTS = []
def rec(name, status, detail=""):
    RESULTS.append((name, status))
    print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))

APP = os.path.join(os.path.dirname(__file__), "..", "app", "index.html")
VIEWS = ["ecom", "drama", "studio", "create"]

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 390, "height": 844})
    page.add_init_script("try{localStorage.setItem('op_key','sk-or-test-local')}catch(e){}")
    page.goto("file://" + os.path.abspath(APP))
    page.wait_for_timeout(1000)
    page.evaluate("""() => {
      document.getElementById('hero').style.display = 'none';
      document.getElementById('app').style.display = 'flex';
    }""")
    page.wait_for_timeout(300)

    # RSP-01: tabs row visible on mobile (rail hidden by CSS)
    tabs_visible = page.locator("#wsTabs").is_visible()
    rec("RSP-01 mobile shows tab bar", "PASS" if tabs_visible else "FAIL")

    # RSP-02: all 4 views reachable via tabs
    ok = True
    for w in VIEWS:
        page.locator(f'.ws-tab[data-ws="{w}"]').click()
        page.wait_for_timeout(150)
        if not page.locator(f"#ws-{w}").is_visible():
            ok = False
    rec("RSP-02 all views reachable via mobile tabs", "PASS" if ok else "FAIL")

    # RSP-03: no horizontal overflow on create view
    page.locator('.ws-tab[data-ws="create"]').click()
    page.wait_for_timeout(300)
    overflow = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    rec("RSP-03 no horizontal overflow (create)", "PASS" if overflow <= 2 else "FAIL", f"overflow={overflow}px")

    # RSP-04: no horizontal overflow on chat view
    page.locator('.ws-tab[data-ws="chat"]').click()
    page.wait_for_timeout(300)
    overflow = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    rec("RSP-04 no horizontal overflow (chat)", "PASS" if overflow <= 2 else "FAIL", f"overflow={overflow}px")

    browser.close()

pass_n = sum(1 for _, s in RESULTS if s == "PASS")
fail_n = sum(1 for _, s in RESULTS if s == "FAIL")
print(f"\nSUMMARY: {pass_n} PASS / {fail_n} FAIL / {len(RESULTS)} total")
sys.exit(1 if fail_n else 0)
