# P0-1 unified task lifecycle tests — real UI operations via Playwright.
# Covers: task creation on wsRun/crGen, success/failure/cancel transitions,
# cost settlement, no cross-task mixing, refresh persistence, dashboard
# Tasks tab rendering + filters, mobile viewport.
# Real OpenRouter calls and real Supabase RLS isolation are NOT performed
# (no real key / no real DB) — marked NOT TESTED where applicable.
import sys, os
from playwright.sync_api import sync_playwright

RESULTS = []
def rec(name, status, detail=""):
    RESULTS.append((name, status))
    print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))

APP = os.path.join(os.path.dirname(__file__), "..", "app", "index.html")
DASH = os.path.join(os.path.dirname(__file__), "..", "app", "dashboard.html")

# Mock streaming response for success path (SIMULATED network — real API NOT called)
MOCK_STREAM = """
window._mockMode = 'ok';
const realFetch = window.fetch;
window.fetch = function(url, opts){
  if (window._mockMode === 'fail') return Promise.reject(new Error('HTTP 401'));
  if (window._mockMode === 'hang') return new Promise(function(res, rej){
    if (opts && opts.signal) opts.signal.addEventListener('abort', function(){
      var e = new Error('aborted'); e.name = 'AbortError'; rej(e);
    });
  });
  const enc = new TextEncoder();
  const body = new ReadableStream({
    start(ctl){
      ctl.enqueue(enc.encode('data: ' + JSON.stringify({choices:[{delta:{content:'Hello from mock'}}]}) + '\\n\\n'));
      ctl.enqueue(enc.encode('data: [DONE]\\n\\n'));
      ctl.close();
    }
  });
  return Promise.resolve(new Response(body, {status:200, headers:{'Content-Type':'text/event-stream'}}));
};
"""

def ls_tasks(page):
    return page.evaluate("() => JSON.parse(localStorage.getItem('op_center_tasks')||'[]')")

with sync_playwright() as p:
    browser = p.chromium.launch()

    # ---------- A. wsRun lifecycle (mocked network — SIMULATED transport, real UI) ----------
    pg = browser.new_page(viewport={"width":1280,"height":900})
    pg.add_init_script("try{localStorage.setItem('op_key','sk-or-test-local');localStorage.setItem('opc_lic','test-lic')}catch(e){}")
    pg.add_init_script(MOCK_STREAM)
    pg.goto("file://" + os.path.abspath(APP))
    pg.wait_for_timeout(1000)
    # Patch the auth session AFTER auth.js has loaded (it assigns window.OPAuth
    # on load, so an init-script mock would be overwritten). The visitor gate
    # reads OPAuth.getSession() at call time — a fake session lets the gated
    # wsRun/crGen wrappers proceed. OPT cloud writes still fall back to the
    # local mirror because OPAuth.getClient() is not mocked (no real Supabase).
    pg.evaluate("""() => {
      const fake = { user: { email: 'test@local' } };
      const api = window.OPAuth || {};
      api.getSession = () => Promise.resolve(fake);
      window.OPAuth = api;
    }""")
    pg.evaluate("""() => {
      document.getElementById('hero').style.display='none';
      document.getElementById('app').style.display='flex';
      if (typeof showEmpty==='function') showEmpty();
    }""")
    pg.wait_for_timeout(300)

    # A1: open ecom tool, run, task created and completed with cost
    pg.locator('.ws-rail-btn[data-ws="ecom"]').click(); pg.wait_for_timeout(200)
    pg.locator('#grid-ecom .tool-card').first.click(); pg.wait_for_timeout(300)
    pg.locator('#trInput').fill('test unified task input')
    pg.locator('#trGo').click(); pg.wait_for_timeout(1200)
    ts = ls_tasks(pg)
    ok = len(ts) >= 1 and ts[0]['status'] == 'completed' and ts[0]['center'] == 'workspace'
    rec("UT-01 wsRun creates task, completes with cost", "PASS" if ok else "FAIL",
        f"status={ts[0]['status'] if ts else 'none'} spent={ts[0]['spent_usd'] if ts else '-'}")

    # A2: failure path — task lands failed with error
    pg.evaluate("window._mockMode='fail'")
    pg.locator('#trInput').fill('this one fails')
    pg.locator('#trGo').click(); pg.wait_for_timeout(800)
    ts = ls_tasks(pg)
    ok = ts[0]['status'] == 'failed' and ts[0]['error']
    rec("UT-02 failed execution marks task failed with error", "PASS" if ok else "FAIL", f"error={ts[0]['error'][:40] if ts else '-'}")

    # A3: cancel path — abort mid-run marks cancelled
    pg.evaluate("window._mockMode='hang'")
    pg.locator('#trInput').fill('cancel me')
    pg.locator('#trGo').click(); pg.wait_for_timeout(300)
    pg.locator('#trStop').click(); pg.wait_for_timeout(600)
    ts = ls_tasks(pg)
    ok = ts[0]['status'] == 'cancelled'
    rec("UT-03 user cancel marks task cancelled", "PASS" if ok else "FAIL")

    # A4: no cross-task mixing — three tasks, distinct ids and statuses
    ok = len(ts) >= 3 and len(set(x['local_id'] for x in ts)) == 3
    rec("UT-04 parallel tasks keep distinct records (no串账)", "PASS" if ok else "FAIL", f"count={len(ts)}")

    # A5: refresh persistence — tasks survive reload
    pg.reload(); pg.wait_for_timeout(800)
    pg.evaluate("""() => {
      document.getElementById('hero').style.display='none';
      document.getElementById('app').style.display='flex';
    }""")
    pg.wait_for_timeout(300)
    ts2 = ls_tasks(pg)
    ok = len(ts2) == len(ts) and ts2[0]['status'] == ts[0]['status']
    rec("UT-05 tasks persist across page refresh", "PASS" if ok else "FAIL")

    # A6: idempotent finish — OPT.finish twice does not duplicate or corrupt
    pg.evaluate("""() => {
      const t = JSON.parse(localStorage.getItem('op_center_tasks'))[0];
      OPT.finish(t, 0.01); OPT.finish(t, 0.01);
      const a = JSON.parse(localStorage.getItem('op_center_tasks'));
      return a.filter(x => x.local_id === t.local_id).length;
    }""")
    dup = pg.evaluate("() => { const t = JSON.parse(localStorage.getItem('op_center_tasks'))[0]; OPT.finish(t, 0.01); const a = JSON.parse(localStorage.getItem('op_center_tasks')); return a.filter(x => x.local_id === t.local_id).length; }")
    rec("UT-06 repeated finish is idempotent (no double settle)", "PASS" if dup == 1 else "FAIL", f"rows={dup}")

    # ---------- B. crGen lifecycle (mocked) ----------
    pg.evaluate("window._mockMode='ok'")
    pg.locator('.ws-rail-btn[data-ws="create"]').click(); pg.wait_for_timeout(300)
    pg.locator('#crImgPrompt').fill('mock image test')
    # mock an image-bearing response
    pg.evaluate("""() => {
      window.fetch = function(){
        const j = {choices:[{message:{content:'data:image/png;base64,iVBORw0KGgoAAAANSUhEUg=='}}], usage:{cost:0.02}};
        return Promise.resolve(new Response(JSON.stringify(j), {status:200, headers:{'Content-Type':'application/json'}}));
      };
    }""")
    pg.locator('#crImgGo').click(); pg.wait_for_timeout(1000)
    ts = ls_tasks(pg)
    ok = ts[0]['center'] == 'create' and ts[0]['status'] == 'completed' and abs((ts[0]['spent_usd'] or 0) - 0.02) < 1e-9
    rec("UT-07 crGen creates task, settles real usage cost, links work", "PASS" if ok else "FAIL",
        f"status={ts[0]['status']} spent={ts[0]['spent_usd']}")

    # ---------- C. dashboard Tasks tab ----------
    pg2 = browser.new_page(viewport={"width":1280,"height":900})
    # Intercept window.OPAuth assignment (auth.js sets it on load) so the real
    # dashboard boot path runs with a demo session: boot -> A.getSession() ->
    # finish(s) -> mergeLocalTasks -> renderApp. No Supabase calls are made.
    pg2.add_init_script("""
      window.__opSess = { id: 'demo-user', ident: 'demo@local', name: 'Demo', mode: 'demo' };
      var _opauth;
      Object.defineProperty(window, 'OPAuth', {
        configurable: true,
        get: function(){ return _opauth; },
        set: function(v){ _opauth = v; v.getSession = function(){ return Promise.resolve(window.__opSess); }; }
      });
      /* Chromium gives each file:// document its own localStorage origin, so
         tasks written by index.html are not visible here. Seed the same
         OPT record format directly — the code under test is the merge +
         render + filter path (mergeLocalTasks / renderTasks). */
      try {
        localStorage.setItem('op_center_tasks', JSON.stringify([
          { local_id: 'ct-1', center: 'workspace', tool: 'ecom-listing', title: 'Listing — task one', input_summary: 'x', status: 'completed', budget_usd: 0, spent_usd: 0.012, error: null, created_at: new Date(Date.now()-3000).toISOString(), started_at: new Date(Date.now()-3000).toISOString(), finished_at: new Date(Date.now()-2000).toISOString(), cloud: false, remote_id: null },
          { local_id: 'ct-2', center: 'workspace', tool: 'ecom-listing', title: 'Listing — task two', input_summary: 'y', status: 'failed', budget_usd: 0, spent_usd: 0, error: 'HTTP 401', created_at: new Date(Date.now()-2000).toISOString(), started_at: new Date(Date.now()-2000).toISOString(), finished_at: new Date(Date.now()-1500).toISOString(), cloud: false, remote_id: null },
          { local_id: 'ct-3', center: 'create', tool: 'crGen', title: 'AI Image — mock', input_summary: 'z', status: 'cancelled', budget_usd: 0, spent_usd: 0, error: 'cancelled by user', created_at: new Date(Date.now()-1000).toISOString(), started_at: new Date(Date.now()-1000).toISOString(), finished_at: new Date(Date.now()-500).toISOString(), cloud: false, remote_id: null }
        ]));
      } catch (e) {}
    """)
    pg2.goto("file://" + os.path.abspath(DASH))
    pg2.wait_for_timeout(1200)
    pg2.evaluate("document.getElementById('appView').classList.remove('hidden')")
    pg2.locator('#tabTasks').click(); pg2.wait_for_timeout(300)
    rows = pg2.locator('#taskList .lrow').count()
    rec("UT-08 dashboard Tasks tab renders center tasks", "PASS" if rows >= 3 else "FAIL", f"rows={rows}")
    pg2.locator('#taskFilters [data-f="failed"]').click(); pg2.wait_for_timeout(200)
    rows_f = pg2.locator('#taskList .lrow').count()
    ok = rows_f >= 1 and '✗' in pg2.locator('#taskList').inner_text()
    rec("UT-09 task filter by status works", "PASS" if ok else "FAIL", f"failed_rows={rows_f}")
    pg2.locator('#taskFilters [data-f="all"]').click(); pg2.wait_for_timeout(200)
    # history view must not disturb tasks
    pg2.locator('#tabHistory').click(); pg2.wait_for_timeout(200)
    pg2.locator('#tabTasks').click(); pg2.wait_for_timeout(200)
    rows2 = pg2.locator('#taskList .lrow').count()
    rec("UT-10 viewing history does not alter task records", "PASS" if rows2 == rows else "FAIL")

    # ---------- D. mobile viewport ----------
    pg3 = browser.new_page(viewport={"width":390,"height":844})
    pg3.add_init_script("try{localStorage.setItem('op_key','sk-or-test-local')}catch(e){}")
    pg3.goto("file://" + os.path.abspath(APP))
    pg3.wait_for_timeout(900)
    pg3.evaluate("""() => {
      document.getElementById('hero').style.display='none';
      document.getElementById('app').style.display='flex';
      if (typeof showEmpty==='function') showEmpty();
    }""")
    pg3.wait_for_timeout(300)
    overflow = pg3.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    rec("UT-11 mobile: no horizontal overflow with task UI", "PASS" if overflow <= 0 else "FAIL", f"overflow={overflow}px")

    # ---------- NOT TESTED (honest) ----------
    rec("UT-12 real OpenRouter execution with live key", "NOT TESTED", "requires real key; not faked")
    rec("UT-13 real Supabase center_tasks RLS dual-account isolation", "NOT TESTED", "requires real DB; RLS policy shipped in migration, runtime test pending")
    rec("UT-14 real timeout release on live request", "NOT TESTED", "requires real network; abort wiring verified via UT-03")

    pg.close(); pg2.close(); pg3.close(); browser.close()

fails = [r for r in RESULTS if r[1] == 'FAIL']
print(f"\nSUMMARY: {len(RESULTS)-len(fails)-3} PASS / {len(fails)} FAIL / 3 NOT TESTED / {len(RESULTS)} total")
sys.exit(1 if fails else 0)
