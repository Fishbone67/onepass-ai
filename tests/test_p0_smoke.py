# Sprint P0 integration smoke: image workflow validation paths (real UI),
# agents page structure (master/review chain present), dashboard structure.
# Real model calls are NOT performed (no real key) — marked NOT TESTED where applicable.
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

APP = os.path.join(os.path.dirname(__file__), "..", "app")

with sync_playwright() as p:
    browser = p.chromium.launch()

    # ---------- index.html: Create Studio image workflow validation ----------
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.goto("file://" + os.path.abspath(os.path.join(APP, "index.html")))
    page.wait_for_timeout(1000)
    page.evaluate("""() => {
      document.getElementById('hero').style.display = 'none';
      document.getElementById('app').style.display = 'flex';
    }""")
    page.wait_for_timeout(200)
    # nav revamp: the ws-rail was reduced to a single chat button; the 10
    # centers are entered via landing cards (?ws= param -> switchWS).
    # switchWS is the same function the ?ws= entry calls.
    page.evaluate("switchWS('create')")
    page.wait_for_timeout(300)

    # IMG-01: no key -> honest error, no request
    page.evaluate("localStorage.removeItem('op_key')")
    page.fill("#crImgPrompt", "a cat in neon rain")
    page.locator("#crImgGo").click()
    page.wait_for_timeout(400)
    status_txt = page.locator("#crImgStatus").text_content() or ""
    needkey = page.locator("#crImgStatus.err").count() == 1 and len(status_txt) > 0
    rec("IMG-01 crGen without key shows honest error", "PASS" if needkey else "FAIL", f"status='{status_txt[:60]}'")

    # IMG-02: with key but empty prompt -> prompt hint error
    page.evaluate("localStorage.setItem('op_key','sk-or-test-local')")
    page.fill("#crImgPrompt", "")
    page.locator("#crImgGo").click()
    page.wait_for_timeout(400)
    ok2 = page.locator("#crImgStatus.err").count() == 1
    rec("IMG-02 crGen with empty prompt shows hint", "PASS" if ok2 else "FAIL")

    # IMG-03: real generation path exists in code (crGen -> crAddWork -> crCloudSave chain)
    has_chain = page.evaluate("""() => typeof crGen==='function' && typeof crAddWork==='function' && typeof crCloudSave==='function' && typeof crCloudLoad==='function'""")
    rec("IMG-03 image workflow chain functions present", "PASS" if has_chain else "FAIL")
    rec("IMG-04 real image generation with live key", "NOT TESTED", "requires real OpenRouter key; not faked")

    # IMG-05: canvas save adds work locally (real canvas draw -> save)
    page.evaluate("""() => {
      const cv = document.getElementById('crCanvas');
      const ctx = cv.getContext('2d');
      ctx.strokeStyle = '#7c3aed'; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.moveTo(10,10); ctx.lineTo(100,80); ctx.stroke();
    }""")
    n_before = page.evaluate("crGal().length")
    page.locator("button[onclick='crSaveCanvas()']").click()
    page.wait_for_timeout(300)
    n_after = page.evaluate("crGal().length")
    kind_ok = page.evaluate("crGal()[0] && crGal()[0].kind === 'draw'")
    rec("IMG-05 canvas save adds work to gallery", "PASS" if n_after == n_before + 1 and kind_ok else "FAIL",
        f"before={n_before} after={n_after} kindDraw={kind_ok}")
    page.close()

    # ---------- agents.html: master agent chain structure ----------
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto("file://" + os.path.abspath(os.path.join(APP, "agents.html")))
    page.wait_for_timeout(1200)
    ag = page.evaluate("""() => ({
        agents: typeof AGENTS === 'object' ? Object.keys(AGENTS) : [],
        hasPlan: typeof makePlan === 'function',
        hasFinalize: typeof finalize === 'function',
        hasReview: typeof reviewWork === 'function',
        hasBudget: typeof modelFor === 'function'
    })""")
    rec("AGT-01 agent roster loaded (master+specialists)", "PASS" if "master" in ag["agents"] and len(ag["agents"]) >= 6 else "FAIL", str(ag["agents"]))
    rec("AGT-02 planning function present", "PASS" if ag["hasPlan"] else "FAIL")
    rec("AGT-03 review+finalize chain present", "PASS" if ag["hasFinalize"] and ag["hasReview"] else "FAIL")
    rec("AGT-04 tier model routing present", "PASS" if ag["hasBudget"] else "FAIL")
    rec("AGT-05 no JS errors on load", "PASS" if not errors else "FAIL", str(errors[:2]))
    rec("AGT-06 real end-to-end agent task run", "NOT TESTED", "requires Supabase session + real key; not faked")
    page.close()

    # ---------- dashboard.html: account/usage/assets structure ----------
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.goto("file://" + os.path.abspath(os.path.join(APP, "dashboard.html")))
    page.wait_for_timeout(1000)
    has_tabs = page.evaluate("""() => ['tabAssets','sec-assets','kVal','btnCsv'].every(id => document.getElementById(id) !== null)""")
    rec("DSH-01 dashboard assets/keys/export UI present", "PASS" if has_tabs else "FAIL")
    page.close()

    browser.close()

pass_n = sum(1 for _, s in RESULTS if s == "PASS")
fail_n = sum(1 for _, s in RESULTS if s == "FAIL")
nt = sum(1 for _, s in RESULTS if s == "NOT TESTED")
print(f"\nSUMMARY: {pass_n} PASS / {fail_n} FAIL / {nt} NOT TESTED / {len(RESULTS)} total")
sys.exit(1 if fail_n else 0)
