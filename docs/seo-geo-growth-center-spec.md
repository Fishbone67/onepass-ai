# OnePass AI — SEO & GEO 智能增长中心规格（第一阶段方案）

> 状态：规划文档（第一阶段交付物）。本文件描述未来 OnePass 后台「SEO & GEO 智能增长中心」的完整规格与当前已落地的免费自动化基础。
> 更新：2026-12-09

## 一、当前已落地（本阶段完成）

| 项目 | 状态 | 说明 |
|---|---|---|
| sitemap.xml | ✅ 已有并扩充 | 26 个公开 URL（10语言页+12篇博客+博客索引+privacy/terms/refund） |
| robots.txt | ✅ 已更新 | 允许 OAI-SearchBot / PerplexityBot / ClaudeBot / Google-Extended；GPTBot（训练爬虫）单独 Disallow，待用户拍板 |
| llms.txt | ✅ 新建 | 向 AI 系统提供产品事实、关键页面、口径说明 |
| canonical | ✅ 已补齐 | privacy/terms/refund 补充；全站公开页面均有 |
| 私有页面防护 | ✅ 已核验 | admin/admin-stats/dashboard/workspace 均 noindex（agents.html 为公开产品页，无 noindex 属预期） |
| hreflang | ✅ 已核验 | 10 语言 + x-default 完整 |
| 12篇文章 GEO 增强 | ✅ 已完成 | 每篇开头直接答案段 + 可见 FAQ + 上下文相关内链 |

## 二、自动提交机制（第二阶段实施）

统一 URL 发布事件队列设计：

```
页面发布/更新/删除
   ↓
build-queue（记录 URL + 事件类型 + 时间戳）
   ↓ 去重（同一 URL 24h 内只推一次，除非内容变更）
IndexNow 推送（Bing/Seznam/Naver，单次≤10000条，失败重试3次指数退避）
   ↓
Google 路线：sitemap lastmod 更新 + GSC URL Inspection API（重要页面按需）
   ↓
日志（每次推送记录：URL、状态码、响应、时间）
```

约束：
- 只用真实官方机制，不伪造提交接口
- 频率限制：每小时最多 1 次批量推送
- 密钥（IndexNow key 文件）不进前端代码仓库历史
- 不重复推送无变化页面

## 三、SEO & GEO 智能增长中心（第四阶段，后台页面规格）

位置：OnePass 用户后台独立页面（仅登录用户可见，noindex）

功能模块：
1. **收录状态监测**：各搜索引擎已收录 URL 数（数据源：GSC API / Bing API，有官方数据才显示）
2. **Sitemap 状态**：URL 数量、最后更新时间、各 URL lastmod
3. **robots.txt 检查**：当前规则快照 + 各爬虫允许状态一览
4. **爬虫访问记录**：服务端日志分析（GitHub Pages 无服务端日志，需迁移后启用；当前标记 NOT AVAILABLE）
5. **页面 SEO 健康检查**：canonical/OG/Schema/hreflang 逐页扫描（可复用本阶段检查脚本）
6. **GEO 内容质量检查**：每篇是否有直接答案段、FAQ、事实来源
7. **URL 提交记录**：IndexNow 推送日志（成功/失败/重试）
8. **关键词排名**：仅接入 GSC 官方 API 后显示，不使用第三方估算数据
9. **AI 引用监测**：仅记录可验证的引用（如 Perplexity 引用页脚），不做不可验证的声称
10. **问题诊断**：自动扫描并给出修复建议
11. **每周增长报告**：自动生成简洁周报

## 四、验收红线（长期有效）

- 不得把「已配置」说成「已收录」
- 不得把「爬虫可访问」说成「已被 AI 引用」
- 模拟数据一律标 SIMULATED，不与真实数据混排
- 私有页面（账户、任务、账单、成果）永不入搜索引擎

## 五、待用户拍板

1. **GPTBot**（OpenAI 模型训练爬虫）：当前 Disallow。放开 = 允许 ChatGPT 训练数据包含 OnePass 公开内容。
2. **GSC/Bing API 接入**：需要用户在 Google/Bing 后台生成 API 凭据（助手不碰凭据）。
3. **自有域名**：若未来启用自定义域名，需同步更新 sitemap/canonical/robots/51.LA 后台。
