# Sprint P0 test: 11中心统一入口真实导航 — real clicks on ws-rail buttons,
# assert each workspace view becomes visible and others hidden.
import sys, os
from playwright.sync_api import sync_playwright

RESULTS = []
def rec(name, status, detail=""):
    RESULTS.append((name, status))
    print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))

VIEWS = ["ecom", "drama", "studio", "create"]
APP = os.path.join(os.path.dirname(__file__), "..", "app", "index.html")

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    # pre-set a BYOK key so enterApp does not open the settings modal
    page.add_init_script("try{localStorage.setItem('op_key','sk-or-test-local')}catch(e){}")
    page.goto("file://" + os.path.abspath(APP))
    page.wait_for_timeout(1200)

    # enter the app shell directly (visitor-gate wraps enterApp for anonymous users;
    # gate behavior is out of scope for this nav test — we test view switching only)
    page.evaluate("""() => {
      document.getElementById('hero').style.display = 'none';
      const a = document.getElementById('app');
      a.style.display = 'flex';
      if (typeof showEmpty === 'function') showEmpty();
    }""")
    page.wait_for_timeout(300)

    # T-NAV-01: rail has 5 buttons (chat + 4 centers)
    n = page.locator(".ws-rail-btn").count()
    rec("T-NAV-01 rail has 5 buttons", "PASS" if n == 5 else "FAIL", f"count={n}")

    # T-NAV-02: tabs row has 5 buttons
    n = page.locator(".ws-tab").count()
    rec("T-NAV-02 tabs row has 5 buttons", "PASS" if n == 5 else "FAIL", f"count={n}")

    # T-NAV-03: chat visible by default, wsPanel hidden
    ok = page.locator("#chat").is_visible() and page.locator("#wsPanel").is_hidden()
    rec("T-NAV-03 default view is chat", "PASS" if ok else "FAIL")

    # T-NAV-04..07: click each rail button, assert view visibility
    for i, w in enumerate(VIEWS):
        page.locator(f'.ws-rail-btn[data-ws="{w}"]').click()
        page.wait_for_timeout(250)
        vis = page.locator(f"#ws-{w}").is_visible()
        chat_hidden = page.locator("#chat").is_hidden()
        others = [page.locator(f"#ws-{o}").is_visible() for o in VIEWS if o != w]
        ok = vis and chat_hidden and not any(others)
        rec(f"T-NAV-{i+4:02d} switch to {w}", "PASS" if ok else "FAIL",
            f"viewVisible={vis} chatHidden={chat_hidden} othersVisible={others}")

    # T-NAV-08: labels resolved via i18n (non-empty)
    labels = page.locator(".ws-rail-btn span").all_text_contents()
    ok = len(labels) == 5 and all(t.strip() for t in labels)
    rec("T-NAV-08 all rail labels resolved via i18n", "PASS" if ok else "FAIL", str(labels))

    # T-NAV-09: back to chat
    page.locator('.ws-rail-btn[data-ws="chat"]').click()
    page.wait_for_timeout(250)
    ok = page.locator("#chat").is_visible() and page.locator("#wsPanel").is_hidden()
    rec("T-NAV-09 switch back to chat", "PASS" if ok else "FAIL")

    # T-NAV-10: invalid view falls back to chat
    page.evaluate("switchWS('nonexistent')")
    page.wait_for_timeout(200)
    ok = page.locator("#chat").is_visible() and page.locator("#wsPanel").is_hidden()
    rec("T-NAV-10 invalid view falls back to chat", "PASS" if ok else "FAIL")

    # T-NAV-11: studio renders tool cards
    page.locator('.ws-rail-btn[data-ws="studio"]').click()
    page.wait_for_timeout(300)
    n = page.locator("#grid-studio .tool-card").count()
    rec("T-NAV-11 studio renders tool cards", "PASS" if n > 0 else "FAIL", f"cards={n}")

    # T-NAV-12: ecom renders 4 tool cards
    page.locator('.ws-rail-btn[data-ws="ecom"]').click()
    page.wait_for_timeout(300)
    n = page.locator("#grid-ecom .tool-card").count()
    rec("T-NAV-12 ecom renders tool cards", "PASS" if n == 4 else "FAIL", f"cards={n}")

    # T-NAV-13: drama renders 5 tool cards
    page.locator('.ws-rail-btn[data-ws="drama"]').click()
    page.wait_for_timeout(300)
    n = page.locator("#grid-drama .tool-card").count()
    rec("T-NAV-13 drama renders tool cards", "PASS" if n == 5 else "FAIL", f"cards={n}")

    # T-NAV-14: create view shows real image prompt & canvas
    page.locator('.ws-rail-btn[data-ws="create"]').click()
    page.wait_for_timeout(300)
    ok = page.locator("#crImgPrompt").is_visible() and page.locator("#crCanvas").is_visible()
    rec("T-NAV-14 create view shows image prompt & canvas", "PASS" if ok else "FAIL")

    browser.close()

pass_n = sum(1 for _, s in RESULTS if s == "PASS")
fail_n = sum(1 for _, s in RESULTS if s == "FAIL")
print(f"\nSUMMARY: {pass_n} PASS / {fail_n} FAIL / {len(RESULTS)} total")
sys.exit(1 if fail_n else 0)
