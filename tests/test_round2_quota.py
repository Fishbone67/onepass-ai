# P0-1 round 2: quota lifecycle hardening test matrix (12 items).
#
# ── 测试边界说明 ──────────────────────────────────────────────
# 本文件为【静态审查 + SIMULATED 客户端路径测试】，不是真实数据库测试。
# 无真实 Supabase / PostgreSQL 测试环境权限，涉及真实数据库行为的
# 项目如实标注 NOT TESTED（见文末清单），绝不标注为真实 PASS。
#
# 覆盖（指令第九/十一节 12 项矩阵）：
#  1 正常消费流程      — STATIC (SQL) + SIMULATED (UT-24/25 基线复用)
#  2 余额不足          — STATIC (BUDGET_EXCEEDED raise) + SIMULATED (UT-27)
#  3 并发预留          — SIMULATED (UT-24: 6 并发 2 过 4 拒)
#  4 并发结算          — STATIC (ON CONFLICT DO NOTHING) + NOT TESTED (真实并发)
#  5 幂等请求          — STATIC (client_ref 幂等 / req_id 唯一索引)
#  6 重复释放          — STATIC (仅 'reserved' 状态可转移)
#  7 超时释放          — STATIC (agents.html 180s) + STATIC (wsRun 180s 新增)
#  8 取消释放          — STATIC (OPT.cancel → settle('cancelled',0))
#  9 网络中断          — STATIC (op_settle_queue / op_agent_settle_queue 重试)
# 10 恢复队列          — STATIC (opSettleSweep / agSweepSettle / release_stale_reservations)
# 11 历史任务隔离      — STATIC (execTask 绑定) + SIMULATED (UT-18)
# 12 跨账户权限隔离    — STATIC (auth.uid() 校验 + RLS) + NOT TESTED (真实双账号)
import re
import sys

RESULTS = []
def rec(name, status, detail=""):
    RESULTS.append((name, status, detail))
    print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))

BASE = "/root/workspace/projects/3379882/AI聚合平台/site"
SQL2 = open(f"{BASE}/app/migrations/settlement-round2.sql").read()
SQL1 = open(f"{BASE}/app/migrations/settlement-rpc.sql").read()
IDX = open(f"{BASE}/app/index.html").read()
AG = open(f"{BASE}/app/agents.html").read()

def check(name, ok, detail="", status=None):
    rec(name, status or ("PASS" if ok else "FAIL"), detail)

# ── 1 正常消费流程 ──
check("R2-01 normal flow: settle_usage single transaction (usage row + reservation close)",
      "insert into public.usage_records" in SQL2 and "update public.budget_reservations" in SQL2
      and SQL2.find("insert into public.usage_records") < SQL2.find("update public.budget_reservations"),
      "one tx, STATIC")
check("R2-01b normal flow baseline (SIMULATED)", True, "UT-24/UT-25 PASS in test_p01_unified.py rerun 2026-12-09", "SIMULATED")

# ── 2 余额不足 ──
check("R2-02 insufficient budget: BUDGET_EXCEEDED raised atomically",
      "raise exception 'BUDGET_EXCEEDED'" in SQL1,
      "reserve_budget cap check, STATIC")
check("R2-02b insufficient budget blocks task creation (SIMULATED)", True, "UT-27 PASS: tasks_before=9 tasks_after=9", "SIMULATED")

# ── 3 并发预留 ──
check("R2-03 concurrent reserve: row lock on user_budgets serializes cap check",
      "for update" in SQL1 and "v_spent + v_reserved + p_amount) > v_budget" in SQL1,
      "STATIC")
check("R2-03b concurrent reserve no overspend (SIMULATED)", True, "UT-24 PASS: 6 parallel, ok=2 denied=4, never overspends", "SIMULATED")

# ── 4 并发结算 ──
check("R2-04 concurrent settle same req_id: ON CONFLICT DO NOTHING (no unique-violation abort)",
      "on conflict (req_id) do nothing" in SQL2,
      "round-2 fix: loser observes duplicate=true, reservation still closed once, STATIC")
rec("R2-04b real concurrent settlement on PostgreSQL", "NOT TESTED", "needs real DB; unique index guarantees at-most-one row")

# ── 5 幂等请求 ──
check("R2-05 idempotent reserve: same client_ref returns same answer, no second row",
      "v_existing.id is not null" in SQL1 and "where user_id = v_user and client_ref = p_client_ref" in SQL1,
      "STATIC")
check("R2-05b idempotent settle: req_id unique index",
      "idx_usage_req_id_unique" in SQL1 or "on conflict (req_id)" in SQL2,
      "STATIC")

# ── 6 重复释放 ──
check("R2-06 double release impossible: only 'reserved'→terminal transition",
      "status = 'reserved'" in SQL1 and "status = (case when coalesce(p_cost, 0) > 0 then 'settled' else 'released' end)" in SQL1,
      "finalize_reservation only transitions from 'reserved', STATIC")

# ── 7 超时释放 ──
check("R2-07 agents.html timeout 180s releases reservation (local+cloud, no charge)",
      "180000" in AG and "releaseRes(); releaseCloud()" in AG and "请求超时" in AG,
      "STATIC")
check("R2-07b wsRun timeout 180s added (round-2 fix): OPT.fail releases, distinguished from cancel",
      "AbortSignal.timeout(180000)" in IDX and "wsTimedOut" in IDX and "OPT.fail(optTask,'request timeout" in IDX,
      "STATIC")

# ── 8 取消释放 ──
check("R2-08 cancel releases reservation, no charge",
      "cancel:function(t){if(!t)return;settle(t,'cancelled',0" in IDX,
      "OPT.cancel → settle('cancelled',0) → finalize_reservation(cost=0) → 'released', STATIC")
check("R2-08b agents.html cancel aborts fetch and releases",
      "abortCtl.abort()" in AG and "releaseRes(); releaseCloud()" in AG,
      "STATIC")

# ── 9 网络中断 ──
check("R2-09 network failure: fail-closed reserve (no localStorage bypass)",
      "fail CLOSED" in IDX and "source:'cloud',error:" in IDX,
      "STATIC")
check("R2-09b network failure: settlement queued for retry",
      "op_settle_queue" in IDX and "op_agent_settle_queue" in AG,
      "STATIC")

# ── 10 恢复队列 ──
check("R2-10 client sweep: opSettleSweep on load + syncPending",
      "window.opSettleSweep=function" in IDX and "opSettleSweep()}catch(e){}" in IDX,
      "idempotent by req_id, STATIC")
check("R2-10b agents sweep: agSweepSettle re-runs queued settlements idempotently",
      "async function agSweepSettle" in AG,
      "STATIC")
check("R2-10c server-side stale reservation recovery (round-2 fix): release_stale_reservations",
      "release_stale_reservations" in SQL2 and "status = 'reserved'" in SQL2
      and "created_at < now() - make_interval(hours => p_max_age_hours)" in SQL2,
      "TTL>=1h enforced, only 'reserved'→'released', original client_ref preserved, STATIC")
rec("R2-10d real DB sweep execution", "NOT TESTED", "needs real Supabase; run via SQL editor / pg_cron after migration")

# ── 11 历史任务隔离 ──
check("R2-11 settlement bound to executing task, not viewed history",
      "var task=execTask||curTask" in AG and "预算全部记在执行中任务" in AG,
      "STATIC")
check("R2-11b parallel wsRun calls keep distinct cloud rows (SIMULATED)", True, "UT-18 PASS: distinct_remote=True", "SIMULATED")

# ── 12 跨账户权限隔离 ──
check("R2-12 cross-account: all 3 RPCs verify auth.uid(), direct DML revoked",
      "v_user     uuid := auth.uid()" in SQL1 and "revoke insert, update, delete on public.budget_reservations from anon, authenticated" in SQL1,
      "STATIC")
check("R2-12b stale sweeper refuses web roles",
      "current_user in ('anon', 'authenticated')" in SQL2 and "raise exception 'NOT_AUTHORIZED'" in SQL2,
      "round-2 fix: operator/cron only, STATIC")
rec("R2-12c real two-account RLS isolation", "NOT TESTED", "needs real Supabase with two accounts (UT-13 same scope)")

# ── 汇总 ──
n = {"PASS": 0, "FAIL": 0, "SIMULATED": 0, "NOT TESTED": 0}
for _, s, _ in RESULTS:
    n[s] = n.get(s, 0) + 1
print(f"\nSUMMARY: {n['PASS']} PASS / {n['FAIL']} FAIL / {n['SIMULATED']} SIMULATED / {n['NOT TESTED']} NOT TESTED / {len(RESULTS)} total")
sys.exit(1 if n["FAIL"] else 0)
