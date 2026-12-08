# OnePass 11 中心盘点（Sprint 2026-12-09，分支 feature/centers-sprint-1 @ 528c8e6）

> 口径：状态标注遵循红线——静态页/占位按钮/假接口不得标已完成。测试状态为本分支静态核验（代码走读 + DOM/入口追踪），未做浏览器端到端实测的项如实标注。

## 一、中心级盘点表

| # | 中心 | 现有载体 | 状态 | 差距/性质 | 测试状态 |
|---|------|----------|------|-----------|----------|
| 1 | AI 智能体工作平台（板块1） | agents.html + agent-workspace.sql（6表）+ Master/6专业智能体 | **已完成（v1 已上线）** | 持续完善项见 P0-主控智能体 | 静态核验 PASS；端到端 NOT TESTED |
| 2 | 统一工作台入口 | workspace.html（Master 已上线卡 + 4优先入口 + 6中心卡，规划中如实标注） | **已完成（第一阶段）** | 无虚假入口，符合红线 | 静态核验 PASS |
| 3 | 跨境电商中心 | index.html 内 ws-ecom 视图 + WS_TOOLS.ecom 4个真实工具（Listing/Ad/Photo Prompts/翻译，真实 OpenRouter 调用） | **部分完成（代码真实但 UI 入口被移除）** | 6ddcc1f 有意移除 ecom/drama 标签，switchWS 强制回 chat，视图成死代码 | 静态核验：代码真实 PASS；UI 不可达 |
| 4 | 视频短剧中心 | index.html 内 ws-drama 视图 + WS_TOOLS.drama 5个真实工具（Script/Storyboard/翻译/SRT/Video Prompts） | **部分完成（同上）** | 同上；真实视频生成通道未接（cr_vid 标 coming soon） | 同上 |
| 5 | 图片创作中心 | ws-create 视图 crGen（真实图片生成）+ Infinite Canvas 画板 + 作品集/灵感广场（本机存储） | **部分完成** | 生成真实但入口不可达（同 switchWS 问题）；灵感广场待账号体系 | 静态核验 PASS；UI 不可达 |
| 6 | AI Studio（工作流/模型情报/成本优化） | ws-studio 视图：flowRun 工作流链式调用、intel 模型情报、cost 预算追踪 | **部分完成（代码真实，入口不可达）** | 同 switchWS 问题 | 同上 |
| 7 | 游戏中心 | 无 | **未开发** | 需新开发（P2） | NOT TESTED |
| 8 | 产品开发中心 | 无独立中心（agents.html 专业智能体可部分覆盖） | **未开发（可部分复用智能体平台）** | 需新开发（P1） | NOT TESTED |
| 9 | 编程工具中心 | 无独立中心；Agent Ecosystem 区块提供外部编码智能体接入指引 | **未开发（有生态位）** | 需新开发（P1） | NOT TESTED |
| 10 | 研究中心 | 无 | **未开发** | 需新开发（P1） | NOT TESTED |
| 11 | 免费工具中心 | 无 | **未开发** | 需新开发（P1） | NOT TESTED |
| 12 | 自动化中心（含社媒运营子中心） | 无；社媒运营为自动化子中心+首页快捷入口规划位 | **未开发** | 需新开发；社媒真实发布需外部平台授权（P2，需用户授权） | NOT TESTED |
| 13 | 灵感广场（社区） | index.html plaza 区块，标 Coming soon | **未开发（如实标注）** | 依赖账号体系 | NOT TESTED |

## 二、可复用资产

- **PostMint 站**（https://fishbone67.github.io/postmint-ai/）：界面/设计/文案可复用；展示页 ≠ 真实后台，任何"发布/调度"能力不得因复用界面而标已完成。
- **统一底层**：Supabase 14 表（schema.sql 8 表 + migrations/agent-workspace.sql 6 表）、预算保护（d55d352 系）、auth.js、i18n（LIC_I18N 多语言字典）可直接复用于新中心。
- **WS_TOOLS 模式**：声明式工具定义（prompt+placeholder+i18n key）+ 统一 wsRun 调用通道，是新增中心工具的最快路径。

## 三、关键发现（P0 依据）

1. **switchWS 死代码问题**：`function switchWS(w){ if(w!=='chat')w='chat'; ...}`（index.html:1407-1408）强制所有非 chat 视图回退 chat；侧栏/标签栏仅剩 chat 按钮。ecom/drama/studio/create 四个真实功能视图当前 UI 不可达。这是"11中心统一入口真实导航"（P0）的核心改造点：需恢复/重建真实入口，且不得违背 6ddcc1f 的产品决策（移除 ecom/drama 顶层标签）——方案应是把各中心能力以真实导航挂回统一入口，逐中心如实标注状态。
2. **无虚假入口红线现状良好**：workspace.html 规划中标注如实；agents.html 已上线真实。
3. **视频中心与画布整合**（P0）：cr_vid 为 coming soon 占位（合规），真实视频生成需外部生成通道（需外部授权/付费，阻塞项如实记录）。

## 四、需外部授权/付费项（阻塞登记）

- 真实视频生成通道（Runway/Kling/Pika 类）：需付费 API 或用户自有 key，未接通前维持 coming soon 标注。
- 社媒真实授权排期发布：需各平台开发者授权，P2，需用户授权后实施。
- 支付：商业系统为支付预留（roadmap 十步审核计费机制），未接支付渠道，不购买服务。

## 五、测试状态汇总

- 本阶段为静态盘点：PASS = 代码走读确认真实逻辑存在且与 BYOK/预算机制一致；UI 不可达项单独标注。
- 端到端浏览器实测：NOT TESTED（留待第五阶段集成测试）。
