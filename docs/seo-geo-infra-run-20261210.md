# OnePass SEO+GEO 基础设施线（2026-12-10 03:15 接续）

## 本轮完成（分支 feature/seo-geo-infra，提交 91ebd1f）
- 核对基础设施现状：sitemap 30 个 URL（10 语言页+16 篇博客+索引+privacy/terms/refund）全覆盖；robots.txt 四个 AI 搜索爬虫允许、GPTBot 维持 Disallow 待用户拍板；llms.txt 口径一致；canonical 全公开页覆盖；私有页 noindex 齐全（agents.html 为公开产品页属预期）。
- 新增 2 篇 GEO 文章（keywords.json pending 池）：pay-per-use-ai-models、ai-aggregator-with-free-tier，均含直接答案段+FAQ schema+真实口径（470+/$10 一次性/BYOK/免费层 $0）。
- IndexNow 提交 2 个新 URL 成功（api.indexnow.org 返回 200，key 文件 indexnow.txt）。
- 增长中心方案 docs/seo-geo-growth-center-spec.md 已存在且完整（四阶段），本轮按其红线执行。

## 重要教训（防复发）
- tools/generate_articles.py 无参运行会用 blog/content/*.md 源稿重建全部 HTML——旧文章的 GEO 增强（Short answer 段）只存在于 HTML、未回写 md 源稿，无参重建会丢失。**以后只能带 slug 参数重建指定新文章，禁止无参全量重建**，除非先把 md 源稿补齐。本轮曾误重建 12 篇旧文章，已 revert 并只保留 2 篇新文章的干净提交。

## 待办
- 合并 main 需 GPT 验收通过（用户约定）；分支已推送。
- GPTBot 训练授权待用户拍板（维持 Disallow）。
- 每日发文继续：pending 池还有 33 个关键词。
