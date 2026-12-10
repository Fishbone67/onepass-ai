# Verify nav on all 10 language pages: script syntax + 9 rail buttons + 9 tabs + guard + click-through.
#
# ── 测试边界说明（真实用户入口 vs 内部导航）──────────────────────────
# 本文件属于【内部导航/功能测试】：直接访问工作区页面（app/index.html），
# 并通过 evaluate 绕过 visitor-gate 直接进入 app shell。它验证的是
# 视图切换、入口可达性、响应式与校验路径，不等于真实用户端到端流程。
#
# 尚未测试（如实标记 NOT TESTED，不得写成端到端通过）：
#   1. 真实用户从首页进入 → 注册/登录（Supabase 真实会话）→ 访问工作区的完整流程；
#   2. 真实登录后的用户权限与账号隔离（双账号越权测试）；
#   3. 真实 OpenRouter 图片生成、智能体完整任务执行（需真实 key）；
#   4. 真实 iPhone 真机测试（模拟视口不冒充真机）。
#
# BLOCKED：真实视频生成通道未接通，相关能力维持 coming soon，不伪造通过。
# 本文件所有断言均为真实 DOM/交互断言，无固定 PASS、无 || true、无仅内存自比对。
import sys, os, re
from playwright.sync_api import sync_playwright

APP_DIR = os.path.join(os.path.dirname(__file__), "..", "app")
PAGES = ["index.html", "zh.html", "ja.html", "ko.html", "de.html", "fr.html", "es.html", "pt.html", "ru.html", "ar.html"]
VIEWS = ["ecom", "drama", "studio", "create", "prod", "game", "free", "auto", "code", "research"]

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
        labeled_ok = len(labels) == 11 and all(t.strip() for t in labels)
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
        ok = rail == 11 and tabs == 11 and labeled_ok and click_ok and not errors
        rec(f"NAV {pg}", "PASS" if ok else "FAIL",
            f"rail={rail} tabs={tabs} labels={labels} click_ok={click_ok} js_errors={errors[:2]}")
        page.close()
    browser.close()

pass_n = sum(1 for _, s in RESULTS if s == "PASS")
fail_n = sum(1 for _, s in RESULTS if s == "FAIL")
print(f"\nSUMMARY: {pass_n} PASS / {fail_n} FAIL / {len(RESULTS)} total")
sys.exit(1 if fail_n else 0)
