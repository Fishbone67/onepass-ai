# P1 centers functional test: AI Product Development (prod) + AI Game
# Development (game) — real UI run through the wsRun channel with a SIMULATED
# OpenRouter stream (no real API call), asserting output render and the
# unified center_tasks lifecycle (P0-1).
#
# ── 测试边界说明 ──────────────────────────────────────────────
# 本文件为【内部功能测试】：直接访问工作区页面并 mock 模型响应（SIMULATED）。
# 验证的是新中心工具的真实 UI 运行路径、统一任务记录与 i18n 占位符解析，
# 不等于真实模型调用（真实 key 执行 NOT TESTED）。
import sys, os
from playwright.sync_api import sync_playwright

RESULTS = []
def rec(name, status, detail=""):
    RESULTS.append((name, status))
    print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))

APP = os.path.join(os.path.dirname(__file__), "..", "app", "index.html")

MOCK_STREAM = """
window.fetch = function(url, opts){
  const enc = new TextEncoder();
  const body = new ReadableStream({
    start(ctl){
      setTimeout(() => {
        ctl.enqueue(enc.encode('data: ' + JSON.stringify({choices:[{delta:{content:'P1 mock output'}}]}) + '\\n\\n'));
        ctl.enqueue(enc.encode('data: [DONE]\\n\\n'));
        ctl.close();
      }, 0);
    }
  });
  return Promise.resolve(new Response(body, {status:200, headers:{'Content-Type':'text/event-stream'}}));
};
"""

def run_tool(page, view, tool_index, text):
    page.locator(f'.ws-rail-btn[data-ws="{view}"]').click()
    page.wait_for_timeout(250)
    page.locator(f"#grid-{view} .tool-card").nth(tool_index).click()
    page.wait_for_timeout(250)
    page.locator("#trInput").fill(text)
    page.locator("#trGo").click()
    page.wait_for_timeout(2500)

def patch_session(page):
    """Visitor-gate wraps wsRun and requires a session; inject a fake one
    (same approach as the unified suite's patch_not_signed_in helper)."""
    page.evaluate("""() => {
      const api = window.OPAuth || {};
      api.getSession = () => Promise.resolve({ user: { email: 'test@local' } });
      api.getClient = () => Promise.resolve({ auth: { getSession: () => Promise.resolve({ data: { session: null } }) } });
      window.OPAuth = api;
    }""")

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.add_init_script("try{localStorage.setItem('op_key','sk-or-test-local');localStorage.setItem('opc_lic','test-lic')}catch(e){}")
    page.add_init_script(MOCK_STREAM)
    page.goto("file://" + os.path.abspath(APP))
    page.wait_for_timeout(1200)
    page.evaluate("""() => {
      document.getElementById('hero').style.display = 'none';
      const a = document.getElementById('app'); a.style.display = 'flex';
      if (typeof showEmpty === 'function') showEmpty();
    }""")
    page.wait_for_timeout(300)
    patch_session(page)

    # P1-01: prod PRD tool runs end-to-end (SIMULATED stream), output rendered
    run_tool(page, "prod", 0, "一个面向独立开发者的 AI 代码审查助手")
    out = page.locator("#trOut").text_content()
    ok = "P1 mock output" in out
    rec("P1-01 prod PRD tool runs via wsRun (SIMULATED stream)", "PASS" if ok else "FAIL", f"out={out[:40]!r}")

    # P1-02: unified task lifecycle records the prod run as completed
    tasks = page.evaluate("() => JSON.parse(localStorage.getItem('op_center_tasks')||'[]')")
    ok = len(tasks) >= 1 and tasks[0]["status"] == "completed" and tasks[0]["center"] == "workspace"
    rec("P1-02 prod run recorded in unified center_tasks lifecycle", "PASS" if ok else "FAIL",
        f"n={len(tasks)} status={tasks[0]['status'] if tasks else None}")

    # P1-03: game GDD tool runs end-to-end (SIMULATED stream)
    run_tool(page, "game", 0, "一个 2D 平台跳跃游戏，主角是一只猫")
    out = page.locator("#trOut").text_content()
    ok = "P1 mock output" in out
    rec("P1-03 game GDD tool runs via wsRun (SIMULATED stream)", "PASS" if ok else "FAIL", f"out={out[:40]!r}")

    # P1-04: game playable-prototype tool opens and runs (SIMULATED stream)
    run_tool(page, "game", 2, "打砖块游戏，带计分和重开")
    out = page.locator("#trOut").text_content()
    ok = "P1 mock output" in out
    rec("P1-04 game prototype tool runs via wsRun (SIMULATED stream)", "PASS" if ok else "FAIL", f"out={out[:40]!r}")

    # P1-05: i18n placeholders resolved on zh page (non-empty input placeholder)
    page2 = browser.new_page(viewport={"width": 1280, "height": 900})
    page2.add_init_script("try{localStorage.setItem('op_key','sk-or-test-local');localStorage.setItem('opc_lic','test-lic')}catch(e){}")
    page2.goto("file://" + os.path.abspath(os.path.join(os.path.dirname(APP), "zh.html")))
    page2.wait_for_timeout(1200)
    page2.evaluate("""() => {
      document.getElementById('hero').style.display = 'none';
      const a = document.getElementById('app'); a.style.display = 'flex';
    }""")
    page2.wait_for_timeout(300)
    patch_session(page2)
    page2.locator('.ws-rail-btn[data-ws="game"]').click()
    page2.wait_for_timeout(250)
    page2.locator("#grid-game .tool-card").first.click()
    page2.wait_for_timeout(250)
    ph = page2.locator("#trInput").get_attribute("placeholder") or ""
    title = page2.locator("#trTitle").text_content() or ""
    ok = ph.strip() != "" and title.strip() != "" and "游戏" in title
    rec("P1-05 zh page i18n resolved for game tools", "PASS" if ok else "FAIL", f"title={title!r} ph={ph[:20]!r}")
    page2.close()

    ok = not errors
    rec("P1-06 no JS errors during prod/game runs", "PASS" if ok else "FAIL", f"errors={errors[:2]}")

    # P1-07: deep link ?ws=game opens the game workspace view (enterApp parses
    # location.search -> switchWS), chat view hidden
    page3 = browser.new_page(viewport={"width": 1280, "height": 900})
    page3.add_init_script("try{localStorage.setItem('op_key','sk-or-test-local');localStorage.setItem('opc_lic','test-lic')}catch(e){}")
    page3.goto("file://" + os.path.abspath(APP) + "?ws=game")
    page3.wait_for_timeout(1200)
    patch_session(page3)
    page3.evaluate("() => { if (typeof enterApp === 'function') enterApp(); }")
    page3.wait_for_timeout(400)
    game_visible = page3.evaluate("() => { const g=document.getElementById('ws-game'); return g && !g.hidden && g.offsetParent !== null; }")
    chat_hidden = page3.evaluate("() => { const c=document.getElementById('chat'); return c && c.style.display === 'none'; }")
    ok = game_visible and chat_hidden
    rec("P1-07 deep link ?ws=game opens game workspace view", "PASS" if ok else "FAIL",
        f"game_visible={game_visible} chat_hidden={chat_hidden}")
    page3.close()

    # P1-08: workspace.html priority cards link to valid ws deep links and
    # cover the five live centers (ecom, drama, create, prod, game)
    ws_path = os.path.join(os.path.dirname(APP), "workspace.html")
    with open(ws_path, encoding="utf-8") as f:
        ws_src = f.read()
    import re
    links = set(re.findall(r'index\.html\?ws=([a-z]+)', ws_src))
    valid = {"ecom", "drama", "studio", "create", "prod", "game"}
    required = {"drama", "create", "game", "prod", "ecom"}
    ok = links.issubset(valid) and required.issubset(links)
    rec("P1-08 workspace cards deep-link to valid live centers", "PASS" if ok else "FAIL",
        f"links={sorted(links)}")

    browser.close()

pass_n = sum(1 for _, s in RESULTS if s == "PASS")
fail_n = sum(1 for _, s in RESULTS if s == "FAIL")
print(f"\nSUMMARY: {pass_n} PASS / {fail_n} FAIL / {len(RESULTS)} total")
sys.exit(1 if fail_n else 0)
