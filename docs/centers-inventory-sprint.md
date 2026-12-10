# OnePass 11 一级功能中心盘点（Sprint 2026-12-09，分支 feature/centers-sprint-1 @ 486787d）

> 口径红线：静态页/占位按钮/模拟接口/规划文档不得标已完成。状态仅分五档：**已完成 / 部分完成 / 未开发 / 待外部授权 / 待真实凭据测试**。
> 测试状态说明：本分支测试为 Playwright 真实浏览器 UI 操作（真实点击/输入/断言 DOM），但均为**直接访问工作区页面的内部导航与功能测试**，未覆盖"首页进入→注册/登录→权限隔离"的完整真实用户流程（见 tests/ 各文件头部边界说明）。

## 一、11 个一级功能中心盘点表

| # | 一级中心 | 现有载体 | 状态 | 差距/性质 | 测试状态 |
|---|----------|----------|------|-----------|----------|
| 1 | AI智能体与专业工作流 | agents.html + agent-workspace.sql（6表）+ Master/6专业智能体 + ws-studio 工作流链式调用（flowRun） | **已完成（v1 已上线）** | 持续完善项见 P0-主控智能体；AI Studio 的工作流能力归入本中心，不重复计数 | 真实 UI 导航/冒烟 PASS；真实模型调用 NOT TESTED（无真实 key） |
| 2 | AI视频与短剧创作（含AI无限画布、分镜、道具及道具图、视频素材资产管理） | index.html ws-drama 视图（Script/Storyboard/翻译/SRT/Video Prompts 5个真实工具）+ 独立仓库 ai-canvas-video（画布/分镜/资产库四轮，待 GPT 最终验收合并） | **部分完成** | 文本类工具真实可用；**真实视频生成通道 BLOCKED**（需外部付费 API 或用户自有 key，接通并验证前维持 coming soon） | 文本工具真实 UI PASS；视频生成 BLOCKED；画布测试见 ai-canvas-video 分支报告 |
| 3 | AI图片创作 | ws-create 视图 crGen（真实 OpenRouter 图片生成）+ Infinite Canvas 画板 + 作品集（本机存储） | **部分完成** | 生成真实可用（入口已恢复）；灵感广场社区能力依赖账号体系，未开发 | 真实 UI 工作流校验 PASS（IMG 系列）；真实图片生成 NOT TESTED（无真实 key） |
| 4 | AI游戏制作（2D、3D、3A、开放世界、3D互动影游、虚拟恋爱角色游戏） | index.html ws-game 视图（策划案/机制与关卡/可玩HTML5原型/美术提示词 4个真实BYOK工具） | **部分完成** | 文本与原型生成工具真实可用（P1冲刺接入）；真实游戏引擎开发、3A/开放世界等深度能力未开发（P2） | 真实 UI 运行 PASS（SIMULATED 模型流）；真实模型调用 NOT TESTED（无真实 key） |
| 5 | AI产品开发（网站、APP、小程序、SaaS） | index.html ws-prod 视图（PRD/技术选型/用户故事/落地页文案 4个真实BYOK工具）+ agents.html 专业智能体可部分覆盖 | **部分完成** | 规格与文案工具真实可用（P1冲刺接入）；真实代码生成/部署等深度能力未开发 | 真实 UI 运行 PASS（SIMULATED 模型流）；真实模型调用 NOT TESTED（无真实 key） |
| 6 | AI跨境电商 | index.html ws-ecom 视图 + WS_TOOLS.ecom 4个真实工具（Listing/Ad/Photo Prompts/翻译，真实 OpenRouter 调用） | **部分完成** | 工具真实可用（入口已由 4d9acb3 恢复）；选品/店铺对接等深度能力未开发 | 真实 UI 导航 PASS；真实模型调用 NOT TESTED |
| 7 | AI自动化（含AI社媒运营子中心） | index.html ws-auto 视图（批处理运行器：条目列表+{item}模板逐条BYOK调用，进度/停止/汇总输出，10语言页） | **部分完成** | 批处理真实可用（复用统一任务生命周期+逐条预算预留；真实模型调用 NOT TESTED 无真实key）；社媒子中心真实授权/排期/发布需各平台开发者授权（P2，**待外部授权**，页面如实 coming soon 无伪造按钮） | 真实 UI 导航+校验路径 PASS（test_p1_auto 7项：缺{item}拦截、空列表不运行、社媒无伪造发布按钮）；真实模型调用 NOT TESTED |
| 8 | AI编程工具 | index.html ws-code 视图（代码审查/Bug修复/代码解释/单元测试/正则生成/SQL编写 6个真实BYOK工具，10语言页） | **部分完成** | 6个工具真实可用（复用 WS_TOOLS + wsRun 统一通道）；真实IDE集成/代码库级分析等深度能力未开发 | 真实 UI 导航+6卡片渲染 PASS（10语言页，test_ws_nav 24项含 T-NAV-19）；真实模型调用 NOT TESTED（无真实 key） |
| 9 | AI研究中心 | index.html ws-research 视图（研究提纲/文献综述/方法设计/报告撰写 4个真实BYOK工具 + 纯浏览器Token成本计算器 + AI Studio intel/cost 归口入口，10语言页） | **部分完成** | 4个BYOK工具真实可用（复用 WS_TOOLS + wsRun 统一通道）；成本计算器100%本地计算（真实数值冒烟验证：$0.012/次、$0.60/天、$18/30天）；实时价格表与真实花费追踪归口 AI Studio（本中心不重复不伪造）；文献数据库对接、实验管理等深度能力未开发 | 真实 UI 导航+4卡片+计算器渲染 PASS（10语言页，test_ws_nav 26项含 T-NAV-20）；计算器数值 Node/Playwright 冒烟 PASS；真实模型调用 NOT TESTED（无真实 key） |
| 10 | 免费AI工具中心 | index.html ws-free 视图（8个纯浏览器本地工具：文本统计/大小写转换/JSON格式化/Base64编解码/URL编解码/Token估算/文本清洗/时间戳转换，10语言页） | **部分完成** | 8个工具100%客户端运行、无需密钥/账号/网络，真实可用（Node逻辑冒烟+Playwright导航回归PASS）；AI类免费能力（如免费模型驱动的工具）未开发 | 真实 UI 导航+8卡片渲染 PASS（10语言页）；工具逻辑 Node 冒烟 PASS；纯本地处理无网络调用 |
| 11 | AI社媒运营中心 | 无真实后台；PostMint 站（fishbone67.github.io/postmint-ai/）为**展示页与设计参考** | **未开发（待外部授权）** | 作为中心7（AI自动化）的独立子中心，同时在 OnePass 首页提供快捷入口，**不计为第 12 个一级中心**；多平台账号授权/内容日历/定时排期/自动发布/失败重试/数据分析等完整业务流程需各平台开发者授权后实施；PostMint 界面/设计/文案可复用，**展示页 ≠ 真实发布后台** | NOT TESTED |

## 二、非中心说明（不计入 11 个一级中心）

- **统一工作台**（workspace.html + index.html app shell）：产品统一入口，不是独立功能中心。其"已完成（第一阶段）"指入口导航真实可用（4d9acb3 修复 switchWS 死代码守卫后，ecom/drama/studio/create 四视图在 10 个语言页真实可达；486787d 修复移动端四视图不可达缺口）。
- **AI Studio**：现有真实功能（工作流链式调用归中心1；模型情报/成本追踪归中心9雏形），不单独计数。
- **灵感广场**：不属于已确认的 11 个一级中心，作为后续独立功能规划保留（index.html plaza 区块维持 Coming soon 如实标注）。

## 三、可复用资产

- **PostMint 站**：界面/设计/文案可复用；任何"发布/调度"能力不得因复用界面而标已完成。
- **统一底层**：Supabase 14 表（schema.sql 8 表 + migrations/agent-workspace.sql 6 表）、预算保护（d55d352 系）、auth.js、i18n（LIC_I18N 多语言字典）可直接复用于新中心。
- **WS_TOOLS 模式**：声明式工具定义 + 统一 wsRun 调用通道，是新增中心工具的最快路径。

## 四、需外部授权/付费项（阻塞登记）

- 真实视频生成通道（Runway/Kling/Pika 类）：需付费 API 或用户自有 key，未接通前维持 coming soon 标注（**BLOCKED**）。
- 社媒真实授权排期发布：需各平台开发者授权（**待外部授权**，需用户办理），P2。
- 支付：商业系统为支付预留（roadmap 十步审核计费机制），未接支付渠道，不购买服务；**未接渠道 ≠ 支付功能可用**。

## 五、测试状态汇总

- 本分支测试 = Playwright 真实浏览器 UI 操作（真实点击/输入/断言），覆盖内部导航、移动端响应式、图片工作流校验路径、账户面板冒烟。
- **未覆盖（如实标注 NOT TESTED）**：真实用户从首页进入→注册/登录→权限隔离的完整流程；真实 OpenRouter 图片生成；智能体完整任务执行（真实 key）；Supabase 真实会话；真实 iPhone 真机测试。
- **BLOCKED**：真实视频生成通道（需外部服务接通并验证）。
