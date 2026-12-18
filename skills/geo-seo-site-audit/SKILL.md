---
name: geo-seo-site-audit
description: >-
  Use when auditing or troubleshooting an existing website for indexing failures, zero search visibility, AI engine omission (Doubao, DeepSeek, Yuanbao, ChatGPT, Perplexity), SSL/301 misconfigurations, WAF/CDN bot blocking, SPA empty-shell rendering, or sitemap/canonical/schema defects. Includes a 4-layer bottom-up audit workflow, executable Python script check_site.py, and standardized client remediation table.
---

# 网站 SEO 与 GEO 全维度诊断实操技能

本技能用于对存量官网或新上线站点执行自底向上的 4 层全维度体检，定位“搜不到、不收录、AI 不引用”的根因并输出可执行整改清单。

## 1. 一键自动化体检脚本

优先运行配套标准库脚本 [check_site.py](./scripts/check_site.py) 对目标域名进行无依赖全维探测：

```bash
# 在仓库根目录执行
python3 skills/geo-seo-site-audit/scripts/check_site.py www.yourdomain.com

# 或在 geo-seo-site-audit 技能目录内执行
python3 scripts/check_site.py www.yourdomain.com
```

脚本自动核验以下 6 项核心指标：
1. **真实 SSL 证书校验与 301 单跳链路**：核查证书有效性、`http://` 与备选域名（`www` vs `non-www`）是否单跳 301 统一（识别双 200 裸跑与 302 跳转）。
2. **`robots.txt` 解析**：检查 `Sitemap:` 绝对路径声明、全局 `Disallow: /` 误杀，以及 `Baiduspider`、`Bytespider`、`Googlebot`、`Bingbot`、`OAI-SearchBot`、`PerplexityBot` 等是否被拦截。
3. **`sitemap.xml` / `<sitemapindex>` 解析**：采用完整 Host 精确比对（严防 `www.domain.com` 与 `domain.com` 漏判及测试二级域名残留），并抽检前 3 条 URL 真实状态码是否为 `200`。
4. **多 UA WAF 拦截与 SPA 空壳检测**：分别模拟浏览器、`Bytespider`、`OAI-SearchBot`、`PerplexityBot` 请求首页，识别 `403/429` 或 Cloudflare/阿里云/宝塔 JS 质询页，并统计剥离 `<script>/<style>` 后的免 JS 纯文本字数（< 200 字符告警）。
5. **On-Page 与上线红线**：不依赖属性顺序解析 `title`、`meta description`、`noindex` 误配置、`canonical`、OG 社交卡片（`og:title`/`og:description`/`og:image`）、`H1` 数量、图片 `alt` 缺失率与 JSON-LD `@graph` 提取。
6. **`/llms.txt` 探测**：核验是否存在并正确标定为“低成本加分项 / Agent 入口”。

## 2. 自底向上 4 层诊断流程（先排查基建，再查内容与生态）

### 第 1 层：技术基建、WAF 与上线红线
- 检查真实 SSL 证书、`301` 单跳规范化与 `canonical` 一致性。
- 检查是否有遗留的 `<meta name="robots" content="noindex">`、`X-Robots-Tag: noindex` 或 `robots.txt` 全局 `Disallow: /`。
- 检查 `sitemap.xml` Host 精确匹配与无非 200 URL。
- 检查 CDN/WAF（Cloudflare Bot Fight Mode / Block AI Bots、阿里云 WAF、宝塔）是否拦截了 AI 爬虫。

### 第 2 层：站长平台、主动推送与抓取收录状态
- 核查国内基础合规：是否完成 **ICP 备案**、配置境内节点、微信内置浏览器打开无风控拦截。
- 检查是否接入主动推送：百度 API 推送、头条站长提交、GSC、**Bing Webmaster Tools + IndexNow**。
- 可用命令行辅助测试头条/豆包信源收录：
  ```bash
  curl -s -A "Mozilla/5.0" "https://so.toutiao.com/search?keyword=site:www.yourdomain.com" | grep -E "未找到|抱歉"
  ```

### 第 3 层：On-Page、前端渲染与内容合规
- 审查 `Title`（25–32 汉字含品牌+业务+地域）、`Description`（50–80 汉字含定位/优势/区域/电话）、OG 卡片（注意：`meta keywords` 在 Google/Bing 无效、百度权重极弱，切忌堆词）。
- 检查核心参数表、对比维度、FAQ 是否藏进“未挂载 DOM 的折叠 Tab”、纯图片或扫描 PDF。
- 排查 Thin Content（测试假新闻、空壳案例）、假更新（仅刷日期无内容增量）、数据/专家造假及国内《广告法》极限词风险。

### 第 4 层：GEO 实体图谱、站外生态与效果拨测
- 核查首页及核心页是否注入 `@graph` + `@id` 串联的 JSON-LD（含 `LocalBusiness`/`Organization` 的 `geo`/`areaServed`/`sameAs`、`Product`/`Service` 等；知晓商业站 `FAQPage` 富媒体卡片已收紧，重在 GEO 抽取）。
- 核对《实体事实卡 SSOT》在官网、Schema、`/llms.txt` 与站外平台（抖音企业蓝V/公众号/知乎/百家号/Reddit/G2/高德百度/GBP 地图）是否 100% 一致。
- 用 **20–50 个核心 Prompt** 在豆包、DeepSeek、元宝、ChatGPT、Perplexity 拨测：品牌提及率、官网引用率、推荐顺位、事实幻觉率。

## 3. 标准诊断交付表输出规范

诊断结束必须向用户或客户输出含 **诊断维度 / 网站现状 / 严重级别（🔴致命/阻断、🟡严重/警告/加分） / 核心问题分析 / 整改落地动作** 五列的标准化表格与「前 3 步优先整改行动清单」。
