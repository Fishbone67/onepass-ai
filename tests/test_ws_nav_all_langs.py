# Verify nav fix on all 10 language pages: script syntax + 5 rail buttons + 5 tabs + guard.
import sys, os, re
from playwright.sync_api import sync_playwright

APP_DIR = os.path.join(os.path.dirname(__file__), "..", "app")
PAGES = ["index.html", "zh.html", "ja.html", "ko.html", "de.html", "fr.html", "es.html", "pt.html", "ru.html", "ar.html"]
VIEWS = ["ecom", "drama", "studio", "create"]

RESULTS = []
def rec(name, status, detail=""):
    RESULTS.append((name, status))
    print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))

with sync_playwright() as p:
    browser = p.chromium.launch()
    for pg in PAGES:
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.add_init_script("try{localStorage.setItem('op_key','sk-or-test-local')}catch(e){}")
        page.goto("file://" + os.path.abspath(os.path.join(APP_DIR, pg)))
        page.wait_for_timeout(900)
        page.evaluate("""() => {
          const h = document.getElementById('hero'); if (h) h.style.display = 'none';
          const a = document.getElementById('app'); if (a) a.style.display = 'flex';
        }""")
        page.wait_for_timeout(200)
        rail = page.locator(".ws-rail-btn").count()
        tabs = page.locator(".ws-tab").count()
        labels = page.locator(".ws-rail-btn span").all_text_contents()
        labeled_ok = len(labels) == 5 and all(t.strip() for t in labels)
        # real click-through on every page
        click_ok = True
        for w in VIEWS:
            page.locator(f'.ws-rail-btn[data-ws="{w}"]').click()
            page.wait_for_timeout(120)
            if not page.locator(f"#ws-{w}").is_visible():
                click_ok = False
        page.locator('.ws-rail-btn[data-ws="chat"]').click()
        page.wait_for_timeout(120)
        if not page.locator("#chat").is_visible():
            click_ok = False
        ok = rail == 5 and tabs == 5 and labeled_ok and click_ok and not errors
        rec(f"NAV {pg}", "PASS" if ok else "FAIL",
            f"rail={rail} tabs={tabs} labels={labels} click_ok={click_ok} js_errors={errors[:2]}")
        page.close()
    browser.close()

pass_n = sum(1 for _, s in RESULTS if s == "PASS")
fail_n = sum(1 for _, s in RESULTS if s == "FAIL")
print(f"\nSUMMARY: {pass_n} PASS / {fail_n} FAIL / {len(RESULTS)} total")
sys.exit(1 if fail_n else 0)
