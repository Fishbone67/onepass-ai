# OnePass 支付回调部署手册（零成本）

> 面向老板的一次性操作清单。全程 $0：Supabase Edge Functions 免费档、Gumroad ping 免费、不产生任何付费服务。
> 代码已就绪并通过本地 PostgreSQL 16 真实 SQL 测试（webhook 19 项、商业 13 项、BYOK 5 项全 PASS）。
> **部署需要老板本人操作**（涉及 Supabase 后台与 Gumroad 后台登录，凭据不经过助手）。

## 一、本轮修复内容（相对上一版）

对照 Gumroad 官方规范核实后修复 5 个问题：

| # | 问题 | 修复 |
|---|------|------|
| 1 | 旧代码从表单字段读共享密钥，但 Gumroad ping 不会发送自定义表单字段——回调永远验证失败 | 密钥改从 ping URL 查询参数读取（`?op_ping=` 或 `?token=`），计时安全比较 |
| 2 | 幂等键 `unique(provider,event_id)` 会把退款 ping 当重复事件吞掉（Gumroad 退款与销售共用同一 sale_id） | 幂等键改为 `(provider, event_id, event_type)` |
| 3 | Gumroad 不保证送达顺序：退款先到、销售后到时，旧逻辑会照常入账（退款买家拿余额） | 退款先到则锁定订单为 refunded；销售后到时检测到退款记录拒绝入账 |
| 4 | 未校验金额与币种 | ping 金额（美分）必须与订单金额一致，否则 `AMOUNT_MISMATCH` 拒绝；非 USD 拒绝 |
| 5 | Gumroad「Send test ping」复用真实销售数据（test=true），旧逻辑会照常入账 | test ping 只记录不入账 |

另外：可选配置 `GUMROAD_ACCESS_TOKEN` 后，每条 ping 会回查 Gumroad API `/v2/sales/{sale_id}`（官方建议：ping 当触发器不当数据源）；充值下单后现在会打开 Gumroad 结账页并预填 `order_no` 自定义字段（需老板配置商品后填入 `auth-config.js` 的 `topup_permalink`）。

## 二、部署步骤（按序执行）

### 第 1 步：备份数据库（修改生产库前必做）

Supabase Dashboard → Database → Backups。免费档无自动快照，改用 SQL 导出：

```sql
-- 在 SQL Editor 运行，把结果保存到本地文件（现有数据量小）
select table_name, column_name, data_type from information_schema.columns
  where table_schema = 'public' order by table_name;
select count(*) as profiles_n from public.profiles;
select count(*) as balances_n from public.balances;
select * from public.balances;
```

### 第 2 步：应用数据库迁移（SQL Editor 粘贴运行）

依次运行仓库中两个文件的全部内容：
1. `app/migrations/commercial-v1.sql`
2. `app/migrations/commercial-v1-webhook.sql`

两者都是幂等的（IF NOT EXISTS / CREATE OR REPLACE），重复运行安全。

**回滚方案**（如需撤销，SQL Editor 运行）：

```sql
-- 回滚 webhook 层（新表新函数，直接删除即可，不影响既有数据）
drop function if exists public.gumroad_ping_process(text,text,text,text,text,text,jsonb,text,text,bigint,text,boolean);
drop table if exists public.webhook_events;
-- 回滚商业层新增对象
drop function if exists public.topup_confirm(text,text);
drop function if exists public.wallet_reserve(text,bigint);
drop function if exists public.wallet_settle(text,bigint);
drop function if exists public.wallet_release(text);
drop function if exists public.subscription_cancel(uuid);
drop function if exists public.get_entitlement();
drop table if exists public.commercial_transactions;
drop table if exists public.price_config;
drop table if exists public.licenses;
drop table if exists public.subscriptions;
drop table if exists public.topup_orders;
drop table if exists public.wallet_reservations;
-- 回滚对既有表的唯一结构改动（balances 加列）
alter table public.balances drop column if exists frozen_cents;
-- 恢复被收紧的授权（如需回到旧状态）
grant update, delete on public.balances to anon, authenticated;
grant insert, update, delete on public.balance_transactions to anon, authenticated;
```

注意：`balances` 加列 `frozen_cents` 是对既有表的唯一结构改动，默认值 0，不影响现有行；其余全部是新对象。

### 第 3 步：部署 Edge Function

方式 A（推荐，命令行）：本地安装 Supabase CLI 后：

```bash
export SUPABASE_ACCESS_TOKEN=<老板在 supabase.com/dashboard/account/tokens 生成的 token>
supabase functions deploy gumroad-ping --project-ref omdhokzimsgthmyfruek
```

方式 B（无命令行）：Supabase Dashboard → Edge Functions → Create → 手动粘贴 `supabase/functions/gumroad-ping/index.ts` 内容。

### 第 4 步：配置函数密钥（值由老板生成，不经过助手）

```bash
supabase secrets set GUMROAD_PING_SECRET=<openssl rand -hex 32 生成>
supabase secrets set GUMROAD_SELLER_ID=<Gumroad 后台 ping 测试或 API 里看到的 seller_id>
supabase secrets set GUMROAD_PRODUCT_ID=<充值商品的 product id>
# 可选但推荐：
supabase secrets set GUMROAD_ACCESS_TOKEN=<Gumroad Settings → API 的 access token>
```

`SUPABASE_URL` / `SUPABASE_SERVICE_ROLE_KEY` 由运行时自动注入，无需设置。

### 第 5 步：Gumroad 后台配置（老板本人）

1. 创建（或复用）充值商品，价格 $5/$10/$50/$100/$200（可用一个商品加价格档位/变体）。
2. 给商品添加**自定义字段，名称必须是 `order_no`**（前端结账链接按此名预填）。
3. Settings → Advanced → Ping 填入：
   `https://omdhokzimsgthmyfruek.supabase.co/functions/v1/gumroad-ping?op_ping=<第4步的GUMROAD_PING_SECRET>`
4. 把商品链接（如 `fyuvision.gumroad.com/l/xxxx`）填入仓库 `app/auth-config.js` 的 `gumroad.topup_permalink`，提交推送后 GitHub Pages 自动生效。
5. 点击「Send test ping to URL」做第一次端到端验证（test ping 只记录不入账，属预期）。

### 第 6 步：验证清单

- [ ] Supabase Dashboard → Edge Functions → gumroad-ping → Logs：test ping 到达且返回 200
- [ ] `webhook_events` 表出现一条 `event_type=sale`、`accepted=true`、`reject_reason=null` 的记录（test ping 不入账为预期）
- [ ] 真实首单：小额充值 → 钱包入账一次 → 重复回调不再重复入账（`DUPLICATE_EVENT`）
- [ ] 退款：Gumroad 后台退款 → 余额扣回、订单标记 refunded

## 三、费用与风险

- 费用：$0（Supabase 免费档 + Gumroad ping 免费；Gumroad 按成交抽成，无固定费用）。
- 风险：免费档 Supabase 项目一周无活动会暂停（已有 keep-alive 共识）；ping 丢失时 Gumroad 重试 4 次/约 1 小时后放弃，未入账订单保持 pending（零垫资原则，不会多入账）。
