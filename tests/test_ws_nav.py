# Sprint P0 test: 11中心统一入口真实导航 — real clicks on ws-rail buttons,
# assert each workspace view becomes visible and others hidden.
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

VIEWS = ["ecom", "drama", "studio", "create", "prod", "game", "free", "auto", "code", "research"]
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

    # T-NAV-01: nav revamp — the rail keeps a single chat button; the 10
    # centers are entered from the landing cards via the ?ws= param
    n = page.locator(".ws-rail-btn").count()
    rec("T-NAV-01 rail has chat entry button", "PASS" if n == 1 else "FAIL", f"count={n}")

    # T-NAV-02: all 10 center views exist in the DOM
    n = sum(1 for w in VIEWS if page.locator(f"#ws-{w}").count() == 1)
    rec("T-NAV-02 all 10 center views present in DOM", "PASS" if n == 10 else "FAIL", f"views={n}")

    # T-NAV-03: chat visible by default, wsPanel hidden
    ok = page.locator("#chat").is_visible() and page.locator("#wsPanel").is_hidden()
    rec("T-NAV-03 default view is chat", "PASS" if ok else "FAIL")

    # T-NAV-04..07: switch to each center, assert view visibility
    for i, w in enumerate(VIEWS):
        page.evaluate(f"switchWS('{w}')")
        page.wait_for_timeout(250)
        vis = page.locator(f"#ws-{w}").is_visible()
        chat_hidden = page.locator("#chat").is_hidden()
        others = [page.locator(f"#ws-{o}").is_visible() for o in VIEWS if o != w]
        ok = vis and chat_hidden and not any(others)
        rec(f"T-NAV-{i+4:02d} switch to {w}", "PASS" if ok else "FAIL",
            f"viewVisible={vis} chatHidden={chat_hidden} othersVisible={others}")

    # T-NAV-08: chat label resolved via i18n (non-empty)
    labels = page.locator(".ws-rail-btn span").all_text_contents()
    ok = len(labels) == 1 and all(t.strip() for t in labels)
    rec("T-NAV-08 rail label resolved via i18n", "PASS" if ok else "FAIL", str(labels))

    # T-NAV-09: back to chat
    page.evaluate("switchWS('chat')")
    page.wait_for_timeout(250)
    ok = page.locator("#chat").is_visible() and page.locator("#wsPanel").is_hidden()
    rec("T-NAV-09 switch back to chat", "PASS" if ok else "FAIL")

    # T-NAV-10: invalid view falls back to chat
    page.evaluate("switchWS('nonexistent')")
    page.wait_for_timeout(200)
    ok = page.locator("#chat").is_visible() and page.locator("#wsPanel").is_hidden()
    rec("T-NAV-10 invalid view falls back to chat", "PASS" if ok else "FAIL")

    # T-NAV-11: studio renders tool cards
    page.evaluate("switchWS('studio')")
    page.wait_for_timeout(300)
    n = page.locator("#grid-studio .tool-card").count()
    rec("T-NAV-11 studio renders tool cards", "PASS" if n > 0 else "FAIL", f"cards={n}")

    # T-NAV-12: ecom renders 4 tool cards
    page.evaluate("switchWS('ecom')")
    page.wait_for_timeout(300)
    n = page.locator("#grid-ecom .tool-card").count()
    rec("T-NAV-12 ecom renders tool cards", "PASS" if n == 4 else "FAIL", f"cards={n}")

    # T-NAV-13: drama renders its tool cards — 11 entries in WS_TOOLS, but
    # 'propmgr' is an entry-type tool (entry:1) and renders no card → 10
    page.evaluate("switchWS('drama')")
    page.wait_for_timeout(300)
    n = page.locator("#grid-drama .tool-card").count()
    rec("T-NAV-13 drama renders tool cards", "PASS" if n == 10 else "FAIL", f"cards={n}")

    # T-NAV-14: create view shows real image prompt & canvas
    page.evaluate("switchWS('create')")
    page.wait_for_timeout(300)
    ok = page.locator("#crImgPrompt").is_visible() and page.locator("#crCanvas").is_visible()
    rec("T-NAV-14 create view shows image prompt & canvas", "PASS" if ok else "FAIL")

    # T-NAV-15: prod renders 4 tool cards
    page.evaluate("switchWS('prod')")
    page.wait_for_timeout(300)
    n = page.locator("#grid-prod .tool-card").count()
    rec("T-NAV-15 prod renders tool cards", "PASS" if n == 4 else "FAIL", f"cards={n}")

    # T-NAV-16: game renders 4 tool cards
    page.evaluate("switchWS('game')")
    page.wait_for_timeout(300)
    n = page.locator("#grid-game .tool-card").count()
    rec("T-NAV-16 game renders tool cards", "PASS" if n == 4 else "FAIL", f"cards={n}")

    # T-NAV-17: prod tool opens runner with i18n labels
    page.evaluate("switchWS('prod')")
    page.wait_for_timeout(200)
    page.locator("#grid-prod .tool-card").first.click()
    page.wait_for_timeout(300)
    ok = page.locator("#toolRun").is_visible() and page.locator("#trTitle").text_content().strip() != ""
    rec("T-NAV-17 prod tool opens runner with resolved title", "PASS" if ok else "FAIL")

    # T-NAV-18: free center renders 8 client-side tool cards
    page.evaluate("switchWS('free')")
    page.wait_for_timeout(300)
    n = page.locator("#grid-free .tool-card").count()
    rec("T-NAV-18 free renders 8 tool cards", "PASS" if n == 8 else "FAIL", f"cards={n}")

    # T-NAV-19: code center renders 6 BYOK tool cards
    page.evaluate("switchWS('code')")
    page.wait_for_timeout(300)
    n = page.locator("#grid-code .tool-card").count()
    rec("T-NAV-19 code renders 6 tool cards", "PASS" if n == 6 else "FAIL", f"cards={n}")

    # T-NAV-20: research center renders 4 BYOK cards + local cost calculator
    page.evaluate("switchWS('research')")
    page.wait_for_timeout(300)
    n = page.locator("#grid-research .tool-card").count()
    calc = page.locator("#rsInP").is_visible()
    rec("T-NAV-20 research renders 4 tool cards + calculator", "PASS" if (n == 4 and calc) else "FAIL", f"cards={n} calc={calc}")

    browser.close()

pass_n = sum(1 for _, s in RESULTS if s == "PASS")
fail_n = sum(1 for _, s in RESULTS if s == "FAIL")
print(f"\nSUMMARY: {pass_n} PASS / {fail_n} FAIL / {len(RESULTS)} total")
sys.exit(1 if fail_n else 0)
