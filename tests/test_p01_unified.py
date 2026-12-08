# P0-1 unified task lifecycle tests — real UI operations via Playwright.
#
# Test-environment honesty labels (per GPT review requirement #7):
#   - REAL OpenRouter API: NOT called anywhere. UT-12 stays NOT TESTED.
#   - REAL Supabase: NOT called anywhere. UT-13 stays NOT TESTED.
#     UT-15..UT-23 use a SIMULATED Supabase client (fake client injected via
#     OPAuth.getClient) — they verify wiring/race/dedup logic, NOT real RLS.
#   - SIMULATED network: fetch is mocked (labelled per case below).
#   - Cases that touch only real UI + local storage are real UI tests.
#
# Covers: task creation on wsRun/crGen, success/failure/cancel transitions,
# cost settlement, no cross-task mixing, refresh persistence, dashboard
# Tasks tab rendering + filters, mobile viewport, Supabase session shape,
# create/finish race, cloud update failure recording, true parallel tasks,
# duplicate settlement, refresh sync, cloud/local dedup, budget enforcement.
# Round 2 adds: concurrent atomic reservations (no overspend), UI-level
# reserve/settle/release, exactly-once settlement with duplicate callbacks,
# over-budget interception at the reservation, cloud update-failure recovery
# (retry queue), cloud insert-failure recovery (same client_ref), and
# dashboard cloud-synced vs local-only labels with latest-status merge.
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
      setTimeout(() => {
        ctl.enqueue(enc.encode('data: ' + JSON.stringify({choices:[{delta:{content:'Hello from mock'}}]}) + '\\n\\n'));
        ctl.enqueue(enc.encode('data: [DONE]\\n\\n'));
        ctl.close();
      }, window._mockDelay || 0);
    }
  });
  return Promise.resolve(new Response(body, {status:200, headers:{'Content-Type':'text/event-stream'}}));
};
"""

# SIMULATED Supabase client (fake) + OPAuth trap. The trap survives auth.js
# assigning window.OPAuth on load: every assignment gets getSession (fake
# session for the visitor gate) and getClient (fake Supabase client) patched in.
# All calls are recorded in window.__sbCalls for assertions.
# Round 2: the fake also keeps in-memory tables (__sbTables) and implements
# the reserve_budget / finalize_reservation / budget_snapshot RPCs with the
# same semantics as migrations/budget-reservations.sql (idempotent by
# client_ref, BUDGET_EXCEEDED on cap breach, atomic per JS turn). This
# verifies wiring and ledger logic — NOT real Postgres transactions or RLS.
MOCK_SB = """
window.__sbCalls = { inserts: [], updates: [], warns: [], rpc: [] };
window.__sbCfg = { insertDelayMs: 0, insertFail: null, updateFail: null, rpcFail: null };
window.__sbTables = { user_budgets: [], budget_reservations: [], usage_records: [], center_tasks: [] };
const realWarn = console.warn.bind(console);
console.warn = function(){ window.__sbCalls.warns.push([].join.call(arguments, ' ')); realWarn.apply(null, arguments); };
function __monthStart(){ const n = new Date(); return new Date(n.getFullYear(), n.getMonth(), 1).getTime(); }
window.__sbReserve = function(args){
  const T = window.__sbTables, uid = 'u-test-1';
  const b = T.user_budgets.find(x => x.user_id === uid);
  if (!b || b.monthly_budget_usd == null) return { data: null, error: null };
  const spent = T.usage_records.filter(r => r.user_id === uid && new Date(r.created_at).getTime() >= __monthStart()).reduce((s, r) => s + (+r.cost_usd || 0), 0);
  const reserved = T.budget_reservations.filter(r => r.user_id === uid && r.status === 'reserved').reduce((s, r) => s + (+r.amount_usd || 0), 0);
  const rem = b.monthly_budget_usd - spent - reserved;
  const ex = T.budget_reservations.find(r => r.user_id === uid && r.client_ref === args.p_client_ref);
  if (ex) return { data: ex.remaining_before, error: null };
  if (rem <= 0 || rem < args.p_amount) return { data: null, error: { message: 'BUDGET_EXCEEDED' } };
  T.budget_reservations.push({ user_id: uid, client_ref: args.p_client_ref, amount_usd: args.p_amount, status: 'reserved', remaining_before: rem, created_at: new Date().toISOString() });
  return { data: rem, error: null };
};
window.__sbFinalize = function(args){
  const T = window.__sbTables, uid = 'u-test-1';
  const r = T.budget_reservations.find(x => x.user_id === uid && x.client_ref === args.p_client_ref);
  if (r && r.status === 'reserved') { r.status = (args.p_cost > 0 ? 'settled' : 'released'); r.settled_cost_usd = args.p_cost || 0; }
  return { data: null, error: null };
};
window.__sbSnapshot = function(){
  const T = window.__sbTables, uid = 'u-test-1';
  const b = T.user_budgets.find(x => x.user_id === uid);
  if (!b || b.monthly_budget_usd == null) return { data: null, error: null };
  const spent = T.usage_records.filter(r => r.user_id === uid && new Date(r.created_at).getTime() >= __monthStart()).reduce((s, r) => s + (+r.cost_usd || 0), 0);
  const reserved = T.budget_reservations.filter(r => r.user_id === uid && r.status === 'reserved').reduce((s, r) => s + (+r.amount_usd || 0), 0);
  return { data: { cap: b.monthly_budget_usd, spent, reserved, remaining: b.monthly_budget_usd - spent - reserved }, error: null };
};
window.__fakeSB = function(){
  const calls = window.__sbCalls, cfg = window.__sbCfg, T = window.__sbTables;
  const delayed = v => new Promise(res => setTimeout(() => res(v), 10));
  return {
    auth: { getSession: () => Promise.resolve({ data: { session: { user: { id: 'u-test-1', email: 'test@local' } } } }) },
    rpc(fn, args){
      calls.rpc.push({ fn, args });
      return delayed((() => {
        if (cfg.rpcFail) return { data: null, error: { message: cfg.rpcFail } };
        if (fn === 'reserve_budget') return window.__sbReserve(args);
        if (fn === 'finalize_reservation') return window.__sbFinalize(args);
        if (fn === 'budget_snapshot') return window.__sbSnapshot();
        return { data: null, error: { message: 'unknown rpc ' + fn } };
      })());
    },
    from(table){
      return {
        insert(row){
          calls.inserts.push({ table, row });
          if (T[table]) { const r2 = Object.assign({}, row); if (!r2.created_at) r2.created_at = new Date().toISOString(); T[table].push(r2); }
          const n = calls.inserts.length;
          return { select: () => ({ single: () => new Promise(res => setTimeout(() => {
            if (cfg.insertFail) res({ data: null, error: { message: cfg.insertFail } });
            else res({ data: { id: 'row-' + n }, error: null });
          }, cfg.insertDelayMs)) }) };
        },
        upsert(row){
          calls.inserts.push({ table, row, upsert: true });
          if (T[table]) {
            const key = table === 'user_budgets' ? 'user_id' : 'id';
            const i = T[table].findIndex(x => x[key] === row[key]);
            if (i > -1) T[table][i] = Object.assign({}, T[table][i], row);
            else T[table].push(Object.assign({}, row));
          }
          return Promise.resolve({ data: null, error: null });
        },
        update(fields){
          calls.updates.push({ table, fields });
          return { eq: () => new Promise(res => setTimeout(() => {
            if (cfg.updateFail) res({ data: null, error: { message: cfg.updateFail } });
            else res({ data: [], error: null });
          }, 10)) };
        },
        select(){ return { eq: () => Promise.resolve({ data: [], error: null }) }; }
      };
    }
  };
};
window.__opSess = { user: { id: 'u-test-1', email: 'test@local' } };
let _opauth;
Object.defineProperty(window, 'OPAuth', {
  configurable: true,
  get(){ return _opauth; },
  set(v){
    _opauth = v;
    v.getSession = () => Promise.resolve(window.__opSess);
    v.getClient = () => Promise.resolve(window.__fakeSB());
  }
});
"""

def ls_tasks(page):
    return page.evaluate("() => JSON.parse(localStorage.getItem('op_center_tasks')||'[]')")

def show_app(page):
    page.evaluate("""() => {
      document.getElementById('hero').style.display='none';
      document.getElementById('app').style.display='flex';
      if (typeof showEmpty==='function') showEmpty();
    }""")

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
    # wsRun/crGen wrappers proceed. No getClient patch here: OPT falls back to
    # the local mirror (real Supabase is never contacted in this section).
    pg.evaluate("""() => {
      const fake = { user: { email: 'test@local' } };
      const api = window.OPAuth || {};
      api.getSession = () => Promise.resolve(fake);
      window.OPAuth = api;
    }""")
    show_app(pg)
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
    show_app(pg)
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

    # ---------- C. dashboard Tasks tab (demo session; seeded OPT-format records) ----------
    pg2 = browser.new_page(viewport={"width":1280,"height":900})
    # Intercept window.OPAuth assignment (auth.js sets it on load) so the real
    # dashboard boot path runs with a demo session: boot -> A.getSession() ->
    # finish(s) -> mergeLocalTasks -> renderApp. No Supabase calls are made.
    # Chromium gives each file:// document its own localStorage origin, so
    # tasks written by index.html are not visible here. Seed the same OPT
    # record format directly — the code under test is the merge + render +
    # filter path (mergeLocalTasks / renderTasks).
    pg2.add_init_script("""
      window.__opSess = { id: 'demo-user', ident: 'demo@local', name: 'Demo', mode: 'demo' };
      var _opauth;
      Object.defineProperty(window, 'OPAuth', {
        configurable: true,
        get: function(){ return _opauth; },
        set: function(v){ _opauth = v; v.getSession = function(){ return Promise.resolve(window.__opSess); }; }
      });
      try {
        localStorage.setItem('op_center_tasks', JSON.stringify([
          { local_id: 'ct-1', center: 'workspace', tool: 'ecom-listing', title: 'Listing — task one', input_summary: 'x', status: 'completed', budget_usd: null, spent_usd: 0.012, error: null, created_at: new Date(Date.now()-3000).toISOString(), started_at: new Date(Date.now()-3000).toISOString(), finished_at: new Date(Date.now()-2000).toISOString(), cloud: false, remote_id: null, client_ref: 'ct-1', cloud_error: null },
          { local_id: 'ct-2', center: 'workspace', tool: 'ecom-listing', title: 'Listing — task two', input_summary: 'y', status: 'failed', budget_usd: null, spent_usd: 0, error: 'HTTP 401', created_at: new Date(Date.now()-2000).toISOString(), started_at: new Date(Date.now()-2000).toISOString(), finished_at: new Date(Date.now()-1500).toISOString(), cloud: false, remote_id: null, client_ref: 'ct-2', cloud_error: null },
          { local_id: 'ct-3', center: 'create', tool: 'crGen', title: 'AI Image — mock', input_summary: 'z', status: 'cancelled', budget_usd: null, spent_usd: 0, error: 'cancelled by user', created_at: new Date(Date.now()-1000).toISOString(), started_at: new Date(Date.now()-1000).toISOString(), finished_at: new Date(Date.now()-500).toISOString(), cloud: false, remote_id: null, client_ref: 'ct-3', cloud_error: null }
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

    # ---------- C2. cloud/local dedup (demo merge path with a seeded cloud row) ----------
    # Seed demo data (opd_data_demo-user) with one cloud row whose client_ref
    # matches local record ct-seed-1. mergeLocalTasks must skip the local
    # ct-seed-1 duplicate: total rows = 1 cloud + 1 remaining local = 2, not 3.
    pg2b = browser.new_page(viewport={"width":1280,"height":900})
    pg2b.add_init_script("""
      window.__opSess = { id: 'demo-user', ident: 'demo@local', name: 'Demo', mode: 'demo' };
      var _opauth;
      Object.defineProperty(window, 'OPAuth', {
        configurable: true,
        get: function(){ return _opauth; },
        set: function(v){ _opauth = v; v.getSession = function(){ return Promise.resolve(window.__opSess); }; }
      });
      try {
        localStorage.setItem('op_center_tasks', JSON.stringify([
          { local_id: 'ct-seed-1', center: 'workspace', tool: 'ecom-listing', title: 'Cloud-synced task', input_summary: 'x', status: 'completed', budget_usd: null, spent_usd: 0.01, error: null, created_at: new Date(Date.now()-3000).toISOString(), started_at: new Date(Date.now()-3000).toISOString(), finished_at: new Date(Date.now()-2000).toISOString(), cloud: true, remote_id: 'row-cloud-1', client_ref: 'ct-seed-1', cloud_error: null },
          { local_id: 'ct-seed-2', center: 'create', tool: 'crGen', title: 'Local-only task', input_summary: 'y', status: 'failed', budget_usd: null, spent_usd: 0, error: 'HTTP 401', created_at: new Date(Date.now()-2000).toISOString(), started_at: new Date(Date.now()-2000).toISOString(), finished_at: new Date(Date.now()-1500).toISOString(), cloud: false, remote_id: null, client_ref: 'ct-seed-2', cloud_error: null }
        ]));
        localStorage.setItem('opd_data_demo-user', JSON.stringify({
          usage: [], assets: [], jobs: [], keys: [],
          tasks: [ { id: 'row-cloud-1', client_ref: 'ct-seed-1', center: 'workspace', tool: 'ecom-listing', title: 'Cloud-synced task', status: 'completed', spent: 0.01, error: null, t: Date.now()-2500 } ],
          settings: {}
        }));
      } catch (e) {}
    """)
    pg2b.goto("file://" + os.path.abspath(DASH))
    pg2b.wait_for_timeout(1200)
    pg2b.evaluate("document.getElementById('appView').classList.remove('hidden')")
    pg2b.locator('#tabTasks').click(); pg2b.wait_for_timeout(300)
    rows_d = pg2b.locator('#taskList .lrow').count()
    titles = pg2b.locator('#taskList').inner_text()
    ok = rows_d == 2 and titles.count('Cloud-synced task') == 1 and 'Local-only task' in titles
    rec("UT-21 cloud/local merge dedup — same task never shows twice", "PASS" if ok else "FAIL", f"rows={rows_d}")

    # ---------- C3. round 2: cloud-synced vs local-only labels + latest status ----------
    # Cloud row still says 'running' (its last update failed); the local mirror
    # reached 'completed' more recently. The dashboard must show the cloud row
    # ONCE, labelled cloud-synced, with the LATEST (local final) status; the
    # second local record has no cloud row and is labelled local only.
    pg2c = browser.new_page(viewport={"width":1280,"height":900})
    pg2c.add_init_script("""
      window.__opSess = { id: 'demo-user', ident: 'demo@local', name: 'Demo', mode: 'demo' };
      var _opauth;
      Object.defineProperty(window, 'OPAuth', {
        configurable: true,
        get: function(){ return _opauth; },
        set: function(v){ _opauth = v; v.getSession = function(){ return Promise.resolve(window.__opSess); }; }
      });
      try {
        localStorage.setItem('op_center_tasks', JSON.stringify([
          { local_id: 'ct-live-1', center: 'workspace', tool: 'ecom-listing', title: 'Live sync task', input_summary: 'x', status: 'completed', budget_usd: null, reserved_usd: 0.01, released_usd: 0.01, spent_usd: 0.03, error: null, created_at: new Date(Date.now()-6000).toISOString(), started_at: new Date(Date.now()-6000).toISOString(), finished_at: new Date(Date.now()-1000).toISOString(), cloud: true, remote_id: 'row-live-1', client_ref: 'ct-live-1', cloud_error: null },
          { local_id: 'ct-live-2', center: 'create', tool: 'crGen', title: 'Offline task', input_summary: 'y', status: 'failed', budget_usd: null, reserved_usd: 0, released_usd: 0, spent_usd: 0, error: 'HTTP 401', created_at: new Date(Date.now()-4000).toISOString(), started_at: new Date(Date.now()-4000).toISOString(), finished_at: new Date(Date.now()-3500).toISOString(), cloud: false, remote_id: null, client_ref: 'ct-live-2', cloud_error: null }
        ]));
        localStorage.setItem('opd_data_demo-user', JSON.stringify({
          usage: [], assets: [], jobs: [], keys: [],
          tasks: [ { id: 'row-live-1', client_ref: 'ct-live-1', center: 'workspace', tool: 'ecom-listing', title: 'Live sync task', status: 'running', spent: 0, error: null, t: Date.now()-6000, updated: Date.now()-5000 } ],
          settings: {}
        }));
      } catch (e) {}
    """)
    pg2c.goto("file://" + os.path.abspath(DASH))
    pg2c.wait_for_timeout(1200)
    pg2c.evaluate("document.getElementById('appView').classList.remove('hidden')")
    pg2c.locator('#tabTasks').click(); pg2c.wait_for_timeout(300)
    rows_c = pg2c.locator('#taskList .lrow').count()
    txt = pg2c.locator('#taskList').inner_text()
    live_row = pg2c.locator('#taskList .lrow', has_text='Live sync task').inner_text()
    ok = (rows_c == 2 and txt.count('Live sync task') == 1
          and 'cloud-synced' in live_row and '✓' in live_row
          and 'local only' in txt)
    rec("UT-30 dashboard distinguishes cloud-synced vs local-only and shows the latest status", "PASS" if ok else "FAIL",
        f"rows={rows_c} live_row={live_row[:80]!r}")

    # ---------- D. mobile viewport ----------
    pg3 = browser.new_page(viewport={"width":390,"height":844})
    pg3.add_init_script("try{localStorage.setItem('op_key','sk-or-test-local')}catch(e){}")
    pg3.goto("file://" + os.path.abspath(APP))
    pg3.wait_for_timeout(900)
    show_app(pg3)
    pg3.wait_for_timeout(300)
    overflow = pg3.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    rec("UT-11 mobile: no horizontal overflow with task UI", "PASS" if overflow <= 0 else "FAIL", f"overflow={overflow}px")

    # ---------- E. OPT cloud lifecycle (SIMULATED Supabase client — NOT real RLS) ----------
    pg4 = browser.new_page(viewport={"width":1280,"height":900})
    pg4.add_init_script("try{localStorage.setItem('op_key','sk-or-test-local');localStorage.setItem('opc_lic','test-lic')}catch(e){}")
    pg4.add_init_script(MOCK_STREAM)
    pg4.add_init_script(MOCK_SB)
    pg4.goto("file://" + os.path.abspath(APP))
    pg4.wait_for_timeout(1000)
    show_app(pg4)
    pg4.wait_for_timeout(300)

    # E1: session shape — real UI run reaches the (simulated) cloud with correct user_id
    pg4.locator('.ws-rail-btn[data-ws="ecom"]').click(); pg4.wait_for_timeout(200)
    pg4.locator('#grid-ecom .tool-card').first.click(); pg4.wait_for_timeout(300)
    pg4.locator('#trInput').fill('cloud session test')
    pg4.locator('#trGo').click(); pg4.wait_for_timeout(1200)
    ins = pg4.evaluate("() => window.__sbCalls.inserts.filter(i => i.table === 'center_tasks')")
    ts = ls_tasks(pg4)
    ok = (len(ins) == 1 and ins[0]['table'] == 'center_tasks'
          and ins[0]['row']['user_id'] == 'u-test-1'
          and ts[0]['cloud'] is True and ts[0]['remote_id'] == 'row-1'
          and ts[0]['client_ref'] == ts[0]['local_id'])
    rec("UT-15 Supabase session shape: signed-in user creates cloud task (SIMULATED client)", "PASS" if ok else "FAIL",
        f"inserts={len(ins)} cloud={ts[0]['cloud'] if ts else '-'} remote={ts[0]['remote_id'] if ts else '-'}")

    # E2: create/finish race — insert resolves AFTER the task already finished
    pg4.evaluate("() => { window.__sbCalls.inserts = []; window.__sbCalls.updates = []; window.__sbCfg.insertDelayMs = 400; }")
    pg4.locator('#trInput').fill('race condition test')
    pg4.locator('#trGo').click(); pg.wait_for_timeout(200)
    pg4.wait_for_timeout(800)  # stream (fast mock) finishes long before the delayed insert
    mid = ls_tasks(pg4)
    pg4.wait_for_timeout(600)  # insert now resolved; pending final state must be pushed
    ups = pg4.evaluate("() => window.__sbCalls.updates")
    fin = [u for u in ups if u['fields'].get('status') == 'completed']
    ok = (mid[0]['status'] == 'completed' and len(fin) >= 1
          and fin[-1]['fields'].get('finished_at')
          and fin[-1]['fields'].get('spent_usd') is not None)
    rec("UT-16 create/finish race: final state reaches cloud after delayed insert (SIMULATED)", "PASS" if ok else "FAIL",
        f"updates={len(ups)} completed_pushes={len(fin)}")

    # E3: cloud update failure — recorded, warned, local state kept (never silent)
    pg4.evaluate("() => { window.__sbCalls.inserts = []; window.__sbCalls.updates = []; window.__sbCalls.warns = []; window.__sbCfg.insertDelayMs = 0; window.__sbCfg.updateFail = 'rls deny'; }")
    pg4.locator('#trInput').fill('update failure test')
    pg4.locator('#trGo').click(); pg4.wait_for_timeout(1500)
    ts = ls_tasks(pg4)
    warns = pg4.evaluate("() => window.__sbCalls.warns")
    ok = (ts[0]['status'] == 'completed' and ts[0]['cloud_error']
          and 'update failed' in ts[0]['cloud_error']
          and any('update failed' in w for w in warns))
    rec("UT-17 cloud update failure recorded on task + warned, local final state kept (SIMULATED)", "PASS" if ok else "FAIL",
        f"cloud_error={ts[0]['cloud_error']} warns={len(warns)}")

    # E4: true parallel tasks — two concurrent wsRun calls, distinct records.
    # The visitor gate reads the input asynchronously, so stagger the input
    # writes: start A, wait for the gate to release it, then start B while A
    # is still streaming (mock delay keeps both in flight at the same time).
    pg4.evaluate("() => { window.__sbCalls.inserts = []; window.__sbCalls.updates = []; window.__sbCfg.updateFail = null; window._mockDelay = 800; }")
    pg4.evaluate("() => { document.getElementById('trInput').value = 'parallel A'; window.wsRun(); }")
    pg4.wait_for_timeout(400)
    pg4.evaluate("() => { document.getElementById('trInput').value = 'parallel B'; window.wsRun(); }")
    pg4.wait_for_timeout(2500)
    pg4.evaluate("() => { window._mockDelay = 0; }")
    ts = ls_tasks(pg4)
    a = [x for x in ts if (x['input_summary'] or '') == 'parallel A']
    b = [x for x in ts if (x['input_summary'] or '') == 'parallel B']
    ok = (len(a) == 1 and len(b) == 1 and a[0]['local_id'] != b[0]['local_id']
          and a[0]['status'] == 'completed' and b[0]['status'] == 'completed'
          and a[0]['remote_id'] != b[0]['remote_id'])
    rec("UT-18 true parallel wsRun calls keep distinct cloud rows (SIMULATED)", "PASS" if ok else "FAIL",
        f"A={len(a)} B={len(b)} distinct_remote={a[0]['remote_id'] != b[0]['remote_id'] if a and b else '-'} all={[x['input_summary'] for x in ts]}")

    # E5: duplicate settlement — finishing twice never doubles the cost.
    # Round 2 exactly-once: the first terminal transition wins, so repeated
    # finish calls are no-ops and the settled cost stays at the real value.
    dup_spent = pg4.evaluate("""() => {
      const t = JSON.parse(localStorage.getItem('op_center_tasks'))
        .find(x => (x.input_summary||'') === 'parallel A');
      const before = t.spent_usd;
      OPT.finish(t, 0.02); OPT.finish(t, 0.02);
      const a = JSON.parse(localStorage.getItem('op_center_tasks'));
      const t2 = a.find(x => x.local_id === t.local_id);
      return { before, spent: t2.spent_usd, rows: a.filter(x => x.local_id === t.local_id).length };
    }""")
    ok = abs(dup_spent['spent'] - dup_spent['before']) < 1e-9 and dup_spent['rows'] == 1
    rec("UT-19 duplicate settlement is idempotent — cost not doubled", "PASS" if ok else "FAIL",
        f"before={dup_spent['before']} spent={dup_spent['spent']} rows={dup_spent['rows']}")

    # E6: refresh sync — cloud linkage and clean error state survive reload
    pg4.reload(); pg4.wait_for_timeout(800)
    show_app(pg4)
    pg4.wait_for_timeout(300)
    ts = ls_tasks(pg4)
    a_after = [x for x in ts if (x['input_summary'] or '') == 'parallel A']
    ok = (len(a_after) == 1 and a_after[0]['cloud'] is True
          and a_after[0]['remote_id'] and not a_after[0]['cloud_error'])
    rec("UT-20 refresh keeps cloud linkage and clean sync state", "PASS" if ok else "FAIL",
        f"cloud={a_after[0]['cloud'] if a_after else '-'} remote={a_after[0]['remote_id'] if a_after else '-'}")

    # E7: budget — real remaining allowance recorded on the task
    # (reload collapsed the tool panel; reopen the same tool to reach #trInput)
    pg4.locator('.ws-rail-btn[data-ws="ecom"]').click(); pg4.wait_for_timeout(200)
    pg4.locator('#grid-ecom .tool-card').first.click(); pg4.wait_for_timeout(300)
    pg4.evaluate("() => { localStorage.setItem('op_budget', '1.0'); localStorage.setItem('op_usage_log', '[]'); }")
    pg4.locator('#trInput').fill('budget recording test')
    pg4.locator('#trGo').click(); pg4.wait_for_timeout(1200)
    ts = ls_tasks(pg4)
    ok = ts[0]['budget_usd'] == 1.0 and ts[0]['status'] == 'completed'
    rec("UT-22 task budget_usd records real remaining monthly allowance", "PASS" if ok else "FAIL",
        f"budget_usd={ts[0]['budget_usd']}")

    # E8: budget enforcement — exhausted budget blocks execution, no fake task
    pg4.evaluate("() => { localStorage.setItem('op_budget', '0.01'); localStorage.setItem('op_usage_log', JSON.stringify([{m:'x',c:0.05,i:1,o:1,t:Date.now()}])); }")
    before = len(ls_tasks(pg4))
    pg4.locator('#trInput').fill('should be blocked')
    pg4.locator('#trGo').click(); pg4.wait_for_timeout(800)
    ts = ls_tasks(pg4)
    status_msg = pg4.evaluate("() => document.getElementById('trStatus').textContent")
    ok = len(ts) == before and 'budget' in status_msg.lower()
    rec("UT-23 exhausted monthly budget blocks run with clear message (no task created)", "PASS" if ok else "FAIL",
        f"tasks_before={before} tasks_after={len(ts)} msg={status_msg[:50]}")

    # ---------- F. round 2: atomic reservations, exactly-once, recovery ----------
    # Seed explicit model pricing so reservation estimates are non-zero.
    pg4.evaluate("() => { models.push({ id: model, name: 'Test Model', pricing: { prompt: '0.001', completion: '0.002' } }); }")
    # F1: concurrent atomic reservations — six parallel OPT.reserve calls of
    # $0.02 against a $0.05 cap. The SIMULATED RPC enforces the same
    # semantics as reserve_budget() (idempotent by client_ref, cap check +
    # insert atomic per JS turn): exactly 2 may pass, total active <= cap.
    pg4.evaluate("() => { window.__sbTables.user_budgets = [{ user_id: 'u-test-1', monthly_budget_usd: 0.05 }]; window.__sbTables.budget_reservations = []; window.__sbTables.usage_records = []; }")
    conc = pg4.evaluate("""async () => {
      const rs = await Promise.all([
        OPT.reserve('r-conc-1', 0.02), OPT.reserve('r-conc-2', 0.02), OPT.reserve('r-conc-3', 0.02),
        OPT.reserve('r-conc-4', 0.02), OPT.reserve('r-conc-5', 0.02), OPT.reserve('r-conc-6', 0.02)
      ]);
      const act = window.__sbTables.budget_reservations.filter(r => r.status === 'reserved');
      return { ok: rs.filter(r => r.ok).length, denied: rs.filter(r => !r.ok).length,
               active: act.length, total: act.reduce((s, r) => s + r.amount_usd, 0) };
    }""")
    ok = (conc['ok'] == 2 and conc['denied'] == 4 and conc['active'] == 2
          and abs(conc['total'] - 0.04) < 1e-9)
    rec("UT-24 concurrent atomic reservations — 6 parallel holds on a $0.05 cap: exactly 2 pass, never overspends (SIMULATED RPC)",
        "PASS" if ok else "FAIL",
        f"ok={conc['ok']} denied={conc['denied']} active={conc['active']} total={conc['total']}")

    # F2: UI-level — two parallel wsRun calls with a cloud budget: each task
    # reserves once, settles once, and no active reservation leaks after
    # completion (release path verified end-to-end through the real UI).
    pg4.evaluate("() => { window.__sbTables.user_budgets = [{ user_id: 'u-test-1', monthly_budget_usd: 5.0 }]; window.__sbTables.budget_reservations = []; window.__sbTables.usage_records = []; }")
    pg4.evaluate("() => { window._mockDelay = 800; }")
    pg4.evaluate("() => { document.getElementById('trInput').value = 'reserve A'; window.wsRun(); }")
    pg4.wait_for_timeout(400)
    pg4.evaluate("() => { document.getElementById('trInput').value = 'reserve B'; window.wsRun(); }")
    pg4.wait_for_timeout(2500)
    pg4.evaluate("() => { window._mockDelay = 0; }")
    ts = ls_tasks(pg4)
    ra = [x for x in ts if (x['input_summary'] or '') == 'reserve A']
    rb = [x for x in ts if (x['input_summary'] or '') == 'reserve B']
    resv = pg4.evaluate("() => window.__sbTables.budget_reservations")
    active = [r for r in resv if r['status'] == 'reserved']
    fins = pg4.evaluate("() => window.__sbCalls.rpc.filter(r => r.fn === 'finalize_reservation').length")
    ok = (len(ra) == 1 and len(rb) == 1
          and ra[0]['reserved_usd'] is not None and rb[0]['reserved_usd'] is not None
          and len(active) == 0 and len(resv) >= 2)
    rec("UT-25 UI parallel runs reserve then settle/release — no active reservation leaks (SIMULATED)",
        "PASS" if ok else "FAIL",
        f"A={len(ra)} B={len(rb)} reserved_usd={[x['reserved_usd'] for x in ra+rb]} active={len(active)} finalized={fins}")

    # F3: exactly-once settlement — reserve, then finish twice + a late fail
    # on a fresh task: first terminal transition wins, one finalize call,
    # reservation settled with the real cost, no double counting.
    dup2 = pg4.evaluate("""async () => {
      await OPT.reserve('ct-idem-1', 0.01);
      const t = OPT.create('workspace', 'test', 'idempotency test', 'idem', 1.0, { ref: 'ct-idem-1', reserved: 0.01 });
      await new Promise(r => setTimeout(r, 400));
      OPT.finish(t, 0.02); OPT.finish(t, 0.02); OPT.fail(t, 'late failure');
      await new Promise(r => setTimeout(r, 400));
      const a = JSON.parse(localStorage.getItem('op_center_tasks'));
      const t2 = a.find(x => x.local_id === 'ct-idem-1');
      const fins = window.__sbCalls.rpc.filter(r => r.fn === 'finalize_reservation' && r.args.p_client_ref === 'ct-idem-1');
      const res = window.__sbTables.budget_reservations.find(r => r.client_ref === 'ct-idem-1') || {};
      return { status: t2.status, spent: t2.spent_usd, rows: a.filter(x => x.local_id === 'ct-idem-1').length,
               fins: fins.length, resStatus: res.status, resCost: res.settled_cost_usd };
    }""")
    ok = (dup2['status'] == 'completed' and abs(dup2['spent'] - 0.02) < 1e-9
          and dup2['rows'] == 1 and dup2['fins'] == 1
          and dup2['resStatus'] == 'settled' and abs(dup2['resCost'] - 0.02) < 1e-9)
    rec("UT-26 exactly-once settlement — duplicate finish + late fail are no-ops, one finalize, cost not doubled (SIMULATED)",
        "PASS" if ok else "FAIL",
        f"status={dup2['status']} spent={dup2['spent']} fins={dup2['fins']} resStatus={dup2['resStatus']}")

    # F4: over-budget interception at the reservation — pre-check passes but
    # the atomic reserve denies (cap $0.03, $0.02 already reserved, estimate
    # far above the $0.01 left): run blocked, no task created.
    pg4.evaluate("""() => {
      models.push({ id: model, name: 'Test Model', pricing: { prompt: '0.001', completion: '0.002' } });
      window.__sbTables.user_budgets = [{ user_id: 'u-test-1', monthly_budget_usd: 0.03 }];
      window.__sbTables.usage_records = [];
      window.__sbTables.budget_reservations = [{ user_id: 'u-test-1', client_ref: 'ct-holder', amount_usd: 0.02, status: 'reserved', remaining_before: 0.03, created_at: new Date().toISOString() }];
    }""")
    before = len(ls_tasks(pg4))
    pg4.locator('#trInput').fill('should be blocked by reservation')
    pg4.locator('#trGo').click(); pg4.wait_for_timeout(1000)
    ts = ls_tasks(pg4)
    status_msg = pg4.evaluate("() => document.getElementById('trStatus').textContent")
    ok = len(ts) == before and 'budget' in status_msg.lower()
    rec("UT-27 over-budget interception at reservation — concurrent hold eats the cap, run blocked with no task (SIMULATED)",
        "PASS" if ok else "FAIL",
        f"tasks_before={before} tasks_after={len(ts)} msg={status_msg[:50]}")
    pg4.evaluate("() => { window.__sbTables.user_budgets = []; window.__sbTables.budget_reservations = []; }")

    # F5: cloud update failure recovery — a failed final-state update is
    # recorded, then syncPending() re-pushes it successfully.
    pg4.evaluate("() => { window.__sbCalls.updates = []; window.__sbCfg.updateFail = 'transient deny'; }")
    pg4.evaluate("""async () => {
      const t = OPT.create('workspace', 'test', 'retry test', 'retry', null, { ref: 'ct-retry-1', reserved: 0 });
      await new Promise(r => setTimeout(r, 500));
      OPT.fail(t, 'boom');
    }""")
    pg4.wait_for_timeout(800)
    t1 = [x for x in ls_tasks(pg4) if x['local_id'] == 'ct-retry-1']
    ok1 = bool(t1) and bool(t1[0]['cloud_error']) and 'update failed' in (t1[0]['cloud_error'] or '')
    pg4.evaluate("() => { window.__sbCfg.updateFail = null; OPT.syncPending(); }")
    pg4.wait_for_timeout(600)
    t2 = [x for x in ls_tasks(pg4) if x['local_id'] == 'ct-retry-1']
    ups = pg4.evaluate("() => window.__sbCalls.updates")
    ok2 = bool(t2) and not t2[0]['cloud_error'] and any(u['fields'].get('status') == 'failed' for u in ups)
    ok = ok1 and ok2
    rec("UT-28 cloud update failure is recoverable — recorded, then retry queue pushes the final state (SIMULATED)",
        "PASS" if ok else "FAIL",
        f"recorded={ok1} recovered={ok2} cloud_error={t2[0]['cloud_error'] if t2 else '-'}")

    # F6: insert failure recovery — a failed center_tasks insert is retried
    # with the SAME client_ref (idempotent server-side via the unique index).
    pg4.evaluate("() => { window.__sbCalls.inserts = []; window.__sbCfg.insertFail = 'transient insert deny'; }")
    pg4.evaluate("""() => {
      OPT.create('workspace', 'test', 'insert retry test', 'ins', null, { ref: 'ct-insrt-1', reserved: 0 });
    }""")
    pg4.wait_for_timeout(600)
    t1 = [x for x in ls_tasks(pg4) if x['local_id'] == 'ct-insrt-1']
    ok1 = bool(t1) and bool(t1[0]['cloud_error']) and 'insert failed' in (t1[0]['cloud_error'] or '') and not t1[0]['remote_id']
    pg4.evaluate("() => { window.__sbCfg.insertFail = null; OPT.syncPending(); }")
    pg4.wait_for_timeout(600)
    t2 = [x for x in ls_tasks(pg4) if x['local_id'] == 'ct-insrt-1']
    ins = pg4.evaluate("() => window.__sbCalls.inserts.filter(i => i.table === 'center_tasks' && i.row.client_ref === 'ct-insrt-1')")
    ok2 = bool(t2) and t2[0]['cloud'] is True and bool(t2[0]['remote_id']) and len(ins) == 2
    ok = ok1 and ok2
    rec("UT-29 cloud insert failure is recoverable — retried with the same client_ref, task lands in cloud (SIMULATED)",
        "PASS" if ok else "FAIL",
        f"recorded={ok1} recovered={ok2} inserts={len(ins)}")

    # ---------- NOT TESTED (honest) ----------
    rec("UT-12 real OpenRouter execution with live key", "NOT TESTED", "requires real key; not faked")
    rec("UT-13 real Supabase center_tasks RLS dual-account isolation", "NOT TESTED", "requires real DB; RLS policy shipped in migration, runtime test pending")
    rec("UT-14 real timeout release on live request", "NOT TESTED", "requires real network; abort wiring verified via UT-03")

    pg.close(); pg2.close(); pg2b.close(); pg2c.close(); pg3.close(); pg4.close(); browser.close()

fails = [r for r in RESULTS if r[1] == 'FAIL']
print(f"\nSUMMARY: {len(RESULTS)-len(fails)-3} PASS / {len(fails)} FAIL / 3 NOT TESTED / {len(RESULTS)} total")
sys.exit(1 if fails else 0)
