# OnePass 商业化升级 · 开发前差距审计（里程碑 1）

审计时间：2026-12-12
审计分支：feature/commercial-v1（基于 main @ 371812f）
审计依据：任务书 V1 全文（第一至第十四部分）+ 仓库实际代码审查
审计范围：main、全部分支、已有提交、10 中心、数据库、支付、钱包结算、20 语言页、旧价格旧宣传

---

## 一、分支与提交现状

| 分支 | 相对 main | 结论 |
|---|---|---|
| main @ 371812f | — | 最新：语言切换收进顶栏下拉、主题 pill 单行、galaxy 动画黑色单色、动画不挡徽章。**老板已确认方向，保留不动** |
| feature/fix-main-1212 | 无领先提交 | 已完全合并，可忽略 |
| feature/i18n-20langs | 无领先提交 | 已完全合并 |
| feature/polish-1212 | 无领先提交 | 已完全合并 |
| fix/mobile-nav-1212 | 无领先提交 | 已完全合并 |

无未合并的遗留工作，本轮从 main 干净切出。

## 二、现有资产盘点（可复用，不重做）

### 2.1 数据库（Supabase，schema.sql + migrations/，共 14+ 表）
- `profiles` / `balances`（分，非负约束）/ `balance_transactions`（topup/usage/refund/adjust 四类流水）
- `usage_records`（含 billing_source: platform/byok、req_id 唯一索引防重复结算）
- `budget_reservations` + `reserve_budget()` RPC：行锁串行化的原子预留，BUDGET_EXCEEDED 拒绝
- `finalize_reservation()`：幂等 settle/release
- `settle_usage()`：用量入账 + 预留关闭单事务、恰好一次
- `user_budgets`（月度上限）、`budget_snapshot()`、`center_tasks`（reserved_usd/released_usd）
- `api_keys`（BYOK，key_encrypted bytea + key_hint）、`assets`、`generation_jobs`、`refund_requests`（用户只读+提交，审核走 service role）
- RLS 全表启用，auth.uid() 行级隔离

### 2.2 前端
- 20 语言页齐全（index + ar/de/es/fr/hi/id/it/ja/ko/nl/pl/pt/ru/sv/th/tr/uk/vi/zh），LIC_I18N / OP_QT_TXT / OP_PRICE 字典机制
- 10 中心全部有真实入口（ws-drama/create/game/prod/ecom/auto/code/research/free + agents.html），社媒运营已彻底删除（全库无社媒残留）
- 统一 wsRun 调用通道 + OPT 任务生命周期（create/reserve/finish/fail/cancel）+ opxLog 用量记录 + 结算重试队列
- workspace.html / dashboard.html（余额、消费、资产、Key 管理）/ admin.html（退款审核）/ admin-stats.html（收入占位）
- auth.js：Supabase 模式 + 本地 demo 模式

### 2.3 支付（现状）
- Gumroad 买断：`fyuvision.gumroad.com/l/ovygbq`，$10 一次性永久买断
- 前端许可证校验：`api.gumroad.com/v2/licenses/verify`，校验 refunded/chargebacked 后写 `localStorage.opc_lic`
- admin-stats.html 收入区为占位（Gumroad 未自动同步）

## 三、差距清单（按任务书逐项对照）

### A. 资金安全与账户层（任务书第一、六、八部分）

| # | 差距 | 现状 | 严重度 |
|---|---|---|---|
| A1 | **付费状态存 localStorage，纯客户端可篡改** | `opc_lic` 在浏览器本地，清掉即免费；任务书第八部分要求服务端验证 | 高 |
| A2 | **无钱包充值体系** | `balances` 表存在但无充值订单、支付确认、冻结余额、充值历史页面；balance_transactions 无 topup 来源 | 高 |
| A3 | **无订阅体系** | 无 subscriptions 表、无月/年会员、无自动续费状态、无取消订阅 | 高 |
| A4 | **无成本预留→结算的商业闭环** | 现有预留是"用户自设月度预算"语义，不是"平台先验余额再预留成本+利润"语义；无按任务成本预留对钱包的扣减 | 高 |
| A5 | **BYOK Key 加密方案未落地** | schema 注释写"encrypt client-side (AES-GCM) or via pgcrypto"，无实际加密实现；Key 明文风险 | 高 |
| A6 | **支付回调验签/幂等** | Gumroad 仅前端 verify，无服务端 ping 端点、无订单幂等表 | 高 |
| A7 | **本地 demo 账户模式与真实账户并存** | auth.js demo 模式数据在浏览器，易与真实账户混淆 | 中 |

### B. 商业化层（任务书第一、二、七部分）

| # | 差距 | 现状 | 严重度 |
|---|---|---|---|
| B1 | **定价口径与老板拍板不一致** | 现状只有 $10 买断 + 3 次免费试用；缺充值 $5/$10/$50/$100/$200、会员 $9.9/月·$79/年、团队 $29/月、超分 $0.05/次（会员免费）、短剧 $4.9/集 | 高 |
| B2 | **无成本毛利核算系统** | usage_records 记成本但无收入、毛利、毛利率字段与统计；任务书第二部分要求每笔交易记录 15+ 字段 | 高 |
| B3 | **无后台价格配置** | 价格硬编码在前端字典；无"不同模型不同价、毛利率低于目标告警、未知成本不开放收费"机制 | 高 |
| B4 | **Gumroad 收入未同步** | admin-stats 占位；无订单表对接 | 中 |
| B5 | **"Unlimited runs" 宣传** | $10 买断宣传"无限次运行"，任务书第一部分禁止未经成本证明的无限宣传（买断针对软件功能尚可，但需与 BYOK/按量口径统一说明） | 中 |

### C. 专业功能层（任务书第三、十部分）

| # | 差距 | 现状 | 严重度 |
|---|---|---|---|
| C1 | 真实视频生成通道 | BLOCKED（需外部付费 API 或用户 Key），维持 coming soon | 阻塞（外部） |
| C2 | 真实模型调用测试 | 全部 NOT TESTED（无真实 Key），工具链路真实 | 未测试 |
| C3 | AI 无限画布整合 | 独立仓库 ai-canvas-video，入口未在本仓库确认 | 待确认 |
| C4 | 深度能力（游戏引擎、部署、文献库等） | 未开发，如实标注 | 规划 |
| C5 | 免费工具中心收费模型工具 | 8 个纯本地工具真实；AI 类免费能力未开发 | 部分 |

### D. 页面与语言层（任务书第四、五、九部分）

| # | 差距 | 现状 | 严重度 |
|---|---|---|---|
| D1 | 20 语言页价格/会员文案未同步新口径 | 现有 OP_PRICE 只有 $10 买断；新增订阅/充值/按量后需 20 语言同步 | 高 |
| D2 | 货币/日期/数字本地化 | 未逐语言核查货币展示 | 中 |
| D3 | RTL（阿拉伯语）布局 | 需逐页检查 | 中 |
| D4 | 术语表统一 | LIC_I18N 存在但无统一术语表文档 | 中 |

## 四、实施顺序（按任务书第十一部分依赖序）

1. **资金安全层**：服务端付费校验（Supabase 表 + RPC）、钱包充值/冻结/结算、订阅表、BYOK Key 服务端加密存储、订单幂等
2. **商业化层**：三种模式（订阅/预充值按量/BYOK）定价落地、成本毛利核算表、后台价格配置
3. **专业功能层**：按量计费接入各中心（超分 $0.05/次、短剧 $4.9/集）、免费额度服务端化
4. **页面与语言层**：首页付费模式区改版、20 语言同步
5. **测试**：零垫资 7 项验证 + 商业测试 + 语言测试 + 安全测试，PASS/FAIL/STATIC/SIMULATED/NOT TESTED/BLOCKED 如实标注

## 五、本轮红线确认

- 只在 feature/commercial-v1 分支工作，不合并 main、不部署生产
- 不开通付费 API、不购买第三方服务、不实际扣款、不垫资
- Gumroad 现有支付先审查复用，不推倒重来
- AI 社媒运营严禁恢复（已确认全库无残留）
- 密钥不进前端/Git/日志；接不通的接口如实标 BLOCKED/SIMULATED
