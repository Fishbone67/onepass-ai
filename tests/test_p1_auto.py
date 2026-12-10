# Sprint P1 test: AI Automation center (#7) — batch runner UI, honest social coming-soon.
#
# ── 测试边界说明（真实用户入口 vs 内部导航）──────────────────────────
# 本文件属于【内部导航/功能测试】：直接访问工作区页面并绕过 visitor-gate。
# 批处理的真实模型调用需真实 OpenRouter key — 如实 NOT TESTED，不伪造。
# 本文件所有断言均为真实 DOM/交互断言，无固定 PASS。
import sys, os
from playwright.sync_api import sync_playwright

RESULTS = []
def rec(name, status, detail=""):
    RESULTS.append((name, status))
    print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))

APP = os.path.join(os.path.dirname(__file__), "..", "app", "index.html")

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.add_init_script("try{localStorage.setItem('op_key','sk-or-test-local');localStorage.setItem('opc_lic','1')}catch(e){}")
    page.goto("file://" + os.path.abspath(APP))
    page.wait_for_timeout(1200)
    page.evaluate("""() => {
      document.getElementById('hero').style.display = 'none';
      document.getElementById('app').style.display = 'flex';
    }""")
    page.wait_for_timeout(300)

    # AT-01: switch to auto view
    page.locator('.ws-rail-btn[data-ws="auto"]').click()
    page.wait_for_timeout(300)
    ok = page.locator("#ws-auto").is_visible()
    rec("AT-01 auto view visible", "PASS" if ok else "FAIL")

    # AT-02: batch runner inputs present and placeholders resolved
    items_ph = page.locator("#atItems").get_attribute("placeholder") or ""
    tpl_ph = page.locator("#atTpl").get_attribute("placeholder") or ""
    ok = items_ph.strip() != "" and "{item}" in tpl_ph
    rec("AT-02 placeholders resolved via i18n", "PASS" if ok else "FAIL", f"items='{items_ph[:30]}' tpl='{tpl_ph[:40]}'")

    # AT-03: run button label resolved
    go_txt = page.locator("#atGo").text_content() or ""
    rec("AT-03 run button label resolved", "PASS" if go_txt.strip() != "" else "FAIL", f"label='{go_txt}'")

    # AT-04: template without {item} → honest validation error, no network call
    page.fill("#atItems", "apple\nbanana")
    page.fill("#atTpl", "no placeholder here")
    page.locator("#atGo").click()
    page.wait_for_timeout(400)
    status = page.locator("#atStatus").text_content() or ""
    req_made = page.evaluate("window.__at_probe === true")
    ok = "{item}" in status and not req_made
    rec("AT-04 missing {item} blocked with honest error", "PASS" if ok else "FAIL", f"status='{status[:60]}'")

    # AT-05: empty items → no run, focus returns (no status error about budget)
    page.fill("#atItems", "")
    page.locator("#atGo").click()
    page.wait_for_timeout(300)
    out_txt = page.locator("#atOut").text_content() or ""
    rec("AT-05 empty list does not run", "PASS" if out_txt.strip() == "" else "FAIL")

    # AT-06: social sub-center honestly marked coming soon (no fake publish buttons)
    soc = page.locator("#ws-auto .cr-soon")
    soc_visible = soc.count() > 0 and soc.first.is_visible()
    soc_text = soc.text_content() if soc.count() else ""
    has_publish_btn = page.locator("#ws-auto button", has_text="Publish").count() > 0 or page.locator("#ws-auto button", has_text="发布").count() > 0
    ok = soc_visible and not has_publish_btn
    rec("AT-06 social sub-center coming-soon, no fake publish action", "PASS" if ok else "FAIL", f"text='{(soc_text or '')[:50]}'")

    # AT-07: no JS errors during the whole flow
    rec("AT-07 no JS errors", "PASS" if not errors else "FAIL", str(errors[:2]))

    browser.close()

pass_n = sum(1 for _, s in RESULTS if s == "PASS")
fail_n = sum(1 for _, s in RESULTS if s == "FAIL")
print(f"\nSUMMARY: {pass_n} PASS / {fail_n} FAIL / {len(RESULTS)} total")
sys.exit(1 if fail_n else 0)
