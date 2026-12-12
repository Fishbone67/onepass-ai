# Sprint P1 responsive smoke: mobile viewport (390x844) — nav rail collapses to tabs,
# all views still reachable, no horizontal overflow on key views.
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

    # RSP-02: all 4 views reachable (nav revamp: centers are entered via the
    # landing cards' ?ws= param, which calls switchWS — same entry function)
    ok = True
    for w in VIEWS:
        page.evaluate(f"switchWS('{w}')")
        page.wait_for_timeout(150)
        if not page.locator(f"#ws-{w}").is_visible():
            ok = False
    rec("RSP-02 all views reachable via workspace switch", "PASS" if ok else "FAIL")

    # RSP-03: no horizontal overflow on create view
    page.evaluate("switchWS('create')")
    page.wait_for_timeout(300)
    overflow = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    rec("RSP-03 no horizontal overflow (create)", "PASS" if overflow <= 2 else "FAIL", f"overflow={overflow}px")

    # RSP-04: no horizontal overflow on chat view
    page.evaluate("switchWS('chat')")
    page.wait_for_timeout(300)
    overflow = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    rec("RSP-04 no horizontal overflow (chat)", "PASS" if overflow <= 2 else "FAIL", f"overflow={overflow}px")

    browser.close()

pass_n = sum(1 for _, s in RESULTS if s == "PASS")
fail_n = sum(1 for _, s in RESULTS if s == "FAIL")
print(f"\nSUMMARY: {pass_n} PASS / {fail_n} FAIL / {len(RESULTS)} total")
sys.exit(1 if fail_n else 0)
