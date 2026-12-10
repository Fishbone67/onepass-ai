# OnePass AI — 自动提交通道方案（IndexNow / Ping 现状与建议）

> 状态：方案文档（seo-geo-infra 分支，不动 main、不部署）。更新：2026-12-10。

## 一、现状核查（2026-12-10 实查）

| 项目 | 现状 | 结论 |
|---|---|---|
| IndexNow 密钥文件 | 根目录 `indexnow.txt` 已部署（key: fca416d3…c55，32位hex，符合 Bing 规范） | ✅ 就绪 |
| IndexNow 实际提交 | 全仓库无任何脚本/工作流调用 `api.indexnow.org` | ❌ 有钥匙没开门：URL 发布后 Bing/Seznam/Naver 靠自然爬取发现 |
| sitemap.xml | 已维护，新文章随发布更新 lastmod | ✅ 就绪（Google 靠 GSC/自然爬取读取） |
| Google sitemap ping | `google.com/ping?sitemap=` 已于 2023-06 被 Google 弃用 | 不建议再调用，属无效动作 |
| robots.txt | 已允许 OAI-SearchBot/PerplexityBot/ClaudeBot/Google-Extended；GPTBot（训练）Disallow 待用户拍板 | ✅ 维持现状 |
| llms.txt | 已上线并向 AI 系统声明产品事实与关键页面（本日随 OP_VER 20261210-72 补充 3 篇新文章） | ✅ 维持现状 |
| GSC（Google Search Console） | 未接入（需用户本人 Google 账号验证域名） | ⏳ 待用户操作 |

## 二、建议方案：GitHub Actions 驱动的 IndexNow 自动提交

### 触发与流程
```
push 到 main（blog/*.html、sitemap.xml、llms.txt 变更）
   ↓
workflow 内 git diff 上一次提交，提取新增/变更的公开 URL（blog 文章 + 主页）
   ↓ 去重：同一 URL 24h 内只推一次（用 workflow cache 或提交一个 .indexnow-state 文件记录）
POST https://api.indexnow.org/indexnow
     { host, key, keyLocation, urlList }   # 单次 ≤10000 条，本站单次通常 1~5 条
   ↓
失败重试 3 次（指数退避 10s/30s/90s），结果写入 workflow 日志
```

### 关键约束（沿用既有铁律）
- 只用真实官方机制：IndexNow 是 Bing/Seznam/Naver 官方协议；不伪造提交接口、不买提交服务。
- 零成本：GitHub Actions public 仓库免费额度内运行（每次约 1 分钟，远低于编译消耗）。
- 密钥安全：IndexNow key 本身设计为公开验证文件（`indexnow.txt` 即 key 本体），无泄密风险；不引入任何需要保密的 API key。
- 不重复推送：无变化页面不推；同一 URL 24h 限一次。
- 频率：每日文章发布节奏 1~3 篇，天然低于 IndexNow 限额，无需节流。

### 覆盖范围说明
- IndexNow 覆盖 Bing 及其合作伙伴（Seznam、Naver 等）——必应系收录从「等爬虫」变「发布即通知」。
- Google 不参与 IndexNow。Google 路线 = sitemap lastmod（已就绪）+ GSC 主动提交。GSC URL Inspection API 需要服务账号且配额有限，建议先用 GSC 网页界面手动提交新文章（用户操作，每次 30 秒），接入自动化待 GSC 验证完成后再评估。
- AI 爬虫（GPTBot 等）不走提交通道，靠 robots.txt 授权 + llms.txt 内容声明，现状已就绪。

## 三、实施清单（待批准后在 seo-geo-infra 分支实现，验收后再并 main）
1. `.github/workflows/indexnow-submit.yml`：push main 触发，diff 提取 URL，POST IndexNow，带重试与去重。
2. 首次手动补推一次全量公开 URL（约 40 条），让 Bing 建立基线索引。
3. 效果观察 2 周：Bing 收录数（site:fishbone67.github.io/onepass-ai 在 Bing 查询）对比推送前后。

## 四、需要用户本人操作的事项（不阻塞本方案）
- GSC 域名验证（Google 账号本人操作）→ 解锁 Google 线主动提交与收录数据看板。
- GPTBot 训练爬虫授权与否（维持 Disallow 待拍板）。
