# OnePass 第一阶段 · 现状审计（工作包 1 产出）

审计时间：2026-12-09 17:29 起
审计分支：feature/onepass-information-architecture（基于 origin/feature/unified-task-p0-1 @ 6527dba）
审计人：phase1_audit 分身
状态依据：docs/centers-inventory-sprint.md（11 中心盘点，486787d）+ 实际代码审查

## 一、仓库现状

- main @ 03d5b47（11 中心统一入口合并版，经 GPT 验收 CONDITIONAL PASS、用户批准合并）
- 开发主线 feature/unified-task-p0-1 @ 6527dba（额度修复轮 + 深链接，未合并）
- 额度修复分支 feature/quota-round2-hardening @ 9f17f6f（第二轮修复成果，待 GPT 验收后合并）
- 本审计分支 feature/onepass-information-architecture 从 6527dba 切出
- 工作区：仅 .tmp 临时文件删除态残留，业务文件干净

## 二、真实页面结构图（现状）

```
OnePass 线上结构（app/index.html 单页应用壳）
├── 落地页 hero（enterApp 前可见）
│   ├── 品牌区 + 模型星系（470+ 口径）
│   └── CTA → 进入应用（默认进入聊天视图 ws=chat）★问题P-1
├── 应用壳（enterApp 后）
│   ├── 左侧 ws-rail 侧栏（7 个页签，与聊天框并排）★问题P-2
│   │   ├── chat（聊天）★默认选中
│   │   ├── ecom（跨境电商）
│   │   ├── drama（AI短剧）
│   │   ├── studio（AI工作室：工作流/模型情报/成本管家）
│   │   ├── create（图片创作）
│   │   ├── prod（AI产品开发）
│   │   └── game（AI游戏制作）
│   ├── 移动端 ws-tabs 顶部页签（同样 7 个，与侧栏重复）★问题P-2
│   ├── 聊天视图（默认主视觉，聊天框占主区域）★问题P-1
│   └── 各中心视图（ecom/drama/studio/create/prod/game 共 6 组真实 BYOK 工具）
├── workspace.html（统一工作台：任务/额度/成果，228 行）
├── agents.html（智能体中心：Master + 6 专业智能体，852 行）
├── dashboard.html（管理面板，1174 行）
└── 10 语言页（ar/de/es/fr/ja/ko/pt/ru/zh/index）——同一应用壳的多语言副本，支持 ?ws= 深链接
```

## 三、现有功能清单（对照 11 中心盘点）

| 中心 | 现状 | 真实性 |
|---|---|---|
| 1 智能体与工作流 | agents.html + ws-studio 工作流 | 已完成 v1 |
| 2 视频与短剧 | ws-drama 5 个文本工具真实可用；视频生成 BLOCKED；画布独立站 ai-canvas-video | 部分完成 |
| 3 图片创作 | ws-create 真实生成 + 画板 + 作品集 | 部分完成 |
| 4 游戏制作 | ws-game 4 个真实 BYOK 工具 | 部分完成 |
| 5 产品开发 | ws-prod 4 个真实 BYOK 工具 | 部分完成 |
| 6 跨境电商 | ws-ecom 4 个真实工具 | 部分完成 |
| 7 自动化 | 无独立中心 | 未开发 |
| 8 编程工具 | 无独立中心（有生态位指引） | 未开发 |
| 9 研究中心 | 无独立中心（studio intel/cost 为雏形） | 未开发 |
| 10 免费工具中心 | 无 | 未开发 |
| 11 社媒运营 | PostMint 展示页 ≠ 真实后台 | 未开发（待授权） |

## 四、问题清单（改版依据）

- **P-1 聊天占主视觉**：进入应用默认落在聊天视图，聊天框是首页主区域，与「综合 AI 生产平台」定位冲突。
- **P-2 导航重复**：桌面侧栏 7 页签 + 移动端 7 页签并存（同一套 switchWS），聊天与 6 个专业中心并排，正是指令 4.1 禁止的结构。
- **P-3 中心覆盖缺口**：11 中心中 5 个（自动化/编程/研究/免费工具/社媒）无独立入口，现有 7 页签无法表达「11 中心」主结构。
- **P-4 命名错位**：侧栏页签是「工作区」语义（ws-rail/ws-tabs），用户感知为聊天附属工具，非一级功能中心。
- **P-5 深链接已具备**：?ws= 深链接 10 语言页可用（6527dba），改版可复用，降低路由风险。

## 五、可复用资产

- switchWS + WS_TOOLS 声明式工具模式（新增中心工具最快路径）
- LIC_I18N 多语言字典（10 语言同步机制）
- workspace.html / agents.html / dashboard.html 独立页
- Supabase 14 表 + 预算保护 + auth.js
- ?ws= 深链接机制

## 六、初步改版方向（供工作包 2/3 设计）

1. 首页主视觉改为「11 中心入口区」，聊天降为辅助入口（免费工具中心内 + 首页小入口）。
2. 侧栏/页签重组为 11 中心导航（已实现的 6 个真实入口 + 5 个规划中如实标注）。
3. 聊天视图保留独立能力，移除侧栏中的中心并列，改为「探索专业功能」轻量推荐。
4. 统一工作台保持公共入口，不计为第 12 中心。
5. 10 语言页同步改（LIC_I18N 字典 + 页面副本）。
