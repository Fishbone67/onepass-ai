# 统一底层架构 10 项检查（Sprint 2026-12-09，分支 feature/centers-sprint-1）

> 检查方式：代码走读 + schema 核验 + 密钥扫描。未做运行时实测的项在第五阶段集成测试补齐。

| # | 检查项 | 结论 | 依据 |
|---|--------|------|------|
| 1 | 账号权限 | **PASS** | 14 表全部启用 RLS 且 `auth.uid()` 隔离（schema.sql:103-122、agent-workspace.sql 全表）；balances 仅用户可读、写入走 service role；agent_definitions 公开读为有意设计（仅静态名册，无用户数据无密钥） |
| 2 | 模型路由 | **PASS** | agents.html TIERS 三档（economy=free / standard / premium=claude-sonnet-4.5）+ `modelFor(tier,role)`；free 档不可用时自动回退 standard（agents.html:303-306） |
| 3 | 任务队列 | **PASS（前端编排）** | agent_tasks 七态（planning/running/paused/review/completed/failed/cancelled）+ agent_subtasks `depends_on` 依赖数组 + attempts 重试计数；编排由前端驱动，无服务端队列——设计约束，如实记录 |
| 4 | 额度预算 | **PASS** | budget_usd/spent_usd 绑定任务；post-call real-cost 校验、incomplete-subtask 阻断终审、终态统一释放预留（d55d352、3b3086f、f908245）；余额 check(balance_cents>=0) |
| 5 | 文件素材 | **PASS（本机优先）** | assets 表含 storage_path（支持 Supabase Storage 或 URL）；Create Studio 作品/画布存本机，与页面文案"stored on your own device"一致，无虚假上传声明 |
| 6 | 审核交付 | **PASS** | Review Agent 独立审核 + 审核失败交付标 non-final + 十步统一审核计费机制（docs/roadmap-v1.md） |
| 7 | 支付预留 | **PASS（预留完成，未接渠道）** | balance_transactions kind 含 topup/refund；refund_requests 完整审核流（auto_verdict + admin-only 决策 + history 审计）；未接支付渠道符合"不购买服务"红线 |
| 8 | 多语言 | **PASS** | 15 个 HTML 页面（en/zh/ja/ko/de/es/fr/pt/ru/ar 等）；LIC_I18N 运行时字典 + op_lang 记忆 + 新增工具均走 i18n key（WS_TOOLS 模式） |
| 9 | 错误处理 | **PASS** | 新浏览器 AbortSignal.any 合并用户取消 + AbortSignal.timeout(180s)；旧浏览器 setTimeout 兜底 abort（agents.html:689-704；c09ca36、4c8df64）；超时/取消区分 |
| 10 | 密钥管理 | **PASS** | 全仓 grep 无真实密钥（仅 placeholder "sk-or-…"）；api_keys 表设计为 key_encrypted（客户端 AES-GCM 或 pgcrypto）；masked display + 一键清除已实现（f908245） |

## 记录在案的设计权衡（不阻塞，不擅自改动）

1. **BYOK 明文本机存储**：dashboard.html:1030 将用户 key 明文存 localStorage（`plain: val`）。与 UI 声明"Stored only in this browser. Never uploaded anywhere"一致，属 BYOK 已文档化权衡；后续可升级为 WebCrypto 加密存储，本次冲刺不扩范围。
2. **前端编排无服务端队列**：关页面即暂停推进（任务可断点续跑），与 roadmap 一致；如需后台执行需服务端 worker，属后续阶段。
3. **switchWS 死代码**（见 centers-inventory-sprint.md 第三节）：为第四阶段 P0 改造点，不属于底层架构缺陷。
