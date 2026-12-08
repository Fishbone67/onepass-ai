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

1. **BYOK 明文本机存储**：dashboard.html:1030 将用户 key 明文存 localStorage（`plain: val`）。与 UI 声明"Stored only in this browser. Never uploaded anywhere"一致，属 BYOK 已文档化权衡；**列为后续安全加固事项（升级 WebCrypto 加密存储），本次冲刺未解决，不得声称已解决**。
2. **前端编排无服务端队列**：关页面即暂停推进（任务可断点续跑），与 roadmap 一致；如需后台执行需服务端 worker，属后续阶段。**前端任务编排 ≠ 真正的服务端任务队列，两者不得混同表述**。
3. **switchWS 死代码**（见 centers-inventory-sprint.md 第三节）：为第四阶段 P0 改造点，不属于底层架构缺陷。

## 安全验收边界（明确区分，防验收误读）

1. **14 表 RLS：静态核验 ≠ 真实越权测试**。上表第 1 项为 schema 静态核验（RLS 启用 + `auth.uid()` 隔离策略存在）；**真实双账号越权测试未执行（NOT TESTED）**，需在集成测试阶段以两个真实账号互访对方数据验证。
2. **BYOK 明文 localStorage**：见权衡第 1 条，属**后续安全加固事项**，当前未解决。
3. **任务队列**：当前为前端编排（见权衡第 2 条），无服务端队列；关页面即暂停是已知行为而非缺陷修复。
4. **支付**：商业系统仅完成支付**预留**（balance_transactions/refund_requests 表结构与审核流），**未接任何支付渠道，支付功能不真实可用**；接入前不得宣传支持支付。
5. **爬虫规则**：GPTBot 维持 Disallow（训练爬虫禁止，用户拍板）；OAI-SearchBot、PerplexityBot、ClaudeBot、Google-Extended 按已确认配置放行。**爬虫允许访问 ≠ 已收录，已收录 ≠ 已被 AI 引用**，验收表述不得越界。
6. **密钥扫描**：本分支全仓扫描无真实 API 密钥、访问令牌或敏感凭据（仅 placeholder "sk-or-…"；扫描方法与结果见下方"密钥扫描记录"）。

## 密钥扫描记录（2026-12-09，分支 feature/centers-sprint-1）

- 扫描方式：`git grep` 全分支 + 提交历史 diff 关键词扫描（sk-、api_key、token、secret、password 等模式）。
- 结果：无真实密钥入库；api_keys 表设计为 key_encrypted（客户端 AES-GCM 或 pgcrypto），masked display + 一键清除已实现（f908245）。
- 遗留风险：见上方安全验收边界第 1、2 条（真实越权测试未执行、BYOK 明文存储待加固）。
