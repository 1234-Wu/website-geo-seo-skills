---
name: geo-seo-site-architecture
description: >-
  Use when designing, building, or refactoring brand websites, SaaS/tool sites, or content sites for dual-engine SEO and GEO visibility across Google, Bing, Baidu, Toutiao, Doubao, DeepSeek, Yuanbao, ChatGPT, and Perplexity. Covers SSOT entity cards, keyword + prompt mapping, SSR/SSG rendering, AI crawler stratification and WAF checks, JSON-LD @graph schemas, domestic/global submission pipelines, launch checklists, offsite GEO authority ecosystems, AI prompt probing, and non-intrusive deep-page CRO.
---

# 品牌官网 SEO + GEO 全站架构与双引擎交付指南

本技能沉淀面向传统搜索引擎与生成式 AI 引擎的全站级架构设计、技术基盘、上线门禁、站外信源生态与效果归因 SOP，可直接作为品牌官网、SaaS 站与内容站新建/重构的执行基准。

## 1. 建站前置：SSOT 实体卡与双轨映射（先于写代码与写文案）

1. **固化《品牌实体事实卡 (SSOT)》**
   - 在任何页面落稿前，与客户确认唯一事实源：营业执照全称、品牌简称/英文名、成立年份、统一 NAP（详细门牌地址、热线、官方邮箱、服务区域）、资质/专利编号、官方社媒 URL、核心产品参数与标准价格带。
   - **硬性铁律**：官网正文、JSON-LD、`sameAs`、`/llms.txt` 与站外百科/媒体/地图信息必须 100% 一致，杜绝 AI 交叉校验冲突。
2. **“传统关键词 + AI Prompt”双轨映射（防站内抢词）**
   - 梳理 4 类核心 Prompt 词库：`认知科普` / `场景选型` / `竞品对比` / `品牌核验`。
   - **一意图 → 一唯一落地页**：首页只承接品牌词与总枢纽入口；集合页、详情页、工具+内容 4 屏混合页、持久结果页、FAQ 专题页、A vs B 对比页各司其职，禁止多页争抢同一主词。

## 2. 技术底座与前端防坑规范

1. **免 JS 源码直出**：优先 SSG/ISR，强动态页用 SSR + 边缘 CDN（TTFB < 300ms）。爬虫禁用 JS 时必须完整读到 `title`、`H1-H3`、正文、对比表格、FAQ 与导航链接。
2. **前端三大禁区**：
   - 严禁把核心参数表、对比维度、FAQ 放进“点击后才异步挂载 DOM”的折叠 Tab/Accordion（必须源码直出，仅 CSS 控制视觉展开）。
   - 严禁核心参数/报价/规格仅以纯图片或未文本化的扫描版 PDF 展示。
   - 正文使用 `<main>`、`<article>`、`<time datetime>`、`<figure><figcaption>` 语义切分；视频配转录文本/字幕。
3. **URL 与内链**：全小写中划线、统一尾部斜杠、全站页面带自指向 `<link rel="canonical">`；301 单跳收敛 `http→https` 与 `www↔non-www`；任意深层页点击深度 ≤ 3–4 跳，面包屑向上溯源，参数筛选页用 canonical 或 `noindex, follow` 防稀释。
4. **Core Web Vitals 目标**：`TTFB < 300ms`、`LCP < 2.5s`（首屏大图禁 lazy-load，设 `fetchpriority="high"`）、`INP < 200ms`、`CLS < 0.1`（预留图片/容器宽高比）。

## 3. AI 爬虫分层治理、WAF 放行与技术文件

1. **区分检索引用型与模型训练型爬虫**：
   - **检索引用型（默认放行）**：`Googlebot`、`Bingbot`、`Baiduspider`、`Bytespider`、`Sogou web spider`、`YisouSpider`、`OAI-SearchBot`、`ChatGPT-User`、`Claude-SearchBot`、`Claude-User`、`PerplexityBot`、`Perplexity-User`。
   - **模型训练型（按客户版权/隐私意愿放行或限制）**：`GPTBot`、`ClaudeBot`、`Google-Extended`。
2. **CDN / WAF 防误拦截**：核查 Cloudflare（Bot Fight Mode / Block AI Bots）、阿里云 WAF、宝塔防火墙是否对 AI Bot 返回 `403 / 429` 或 JS 挑战页。
3. **技术文件定位**：
   - `robots.txt`：声明 `Sitemap` 绝对地址，体现分层放行规则。
   - `sitemap.xml`：仅放 200 状态码规范 URL，Host 与验证主域严格一致（大站使用 `<sitemapindex>`）。
   - `/llms.txt`（可选 `/llms-full.txt`）：**定位为低成本加分项 / Agent 入口**，绝不能替代 HTML 正文直出与站外权威信源。

## 4. JSON-LD `@graph` 图谱与国内外混合推送

1. **图谱化 Schema**：优先使用 `@graph` + `@id` 串联同页的 `Organization`/`LocalBusiness`（含 `geo`、`areaServed`、`openingHoursSpecification`、`sameAs`）、`WebSite`、`WebPage`、`BreadcrumbList`、`Product`/`Service`、`Article`、`FAQPage`、`Review`/`AggregateRating`、`VideoObject`。
   - **预期管理**：Google 已大幅收紧商业站 `FAQPage`/`HowTo` 富媒体折叠展示；其主要价值在 GEO 语义抽取，切勿对客户承诺必出 SERP 折叠卡。
2. **国内外基建与主动推送闭环**：
   - 国内站点：核验 **ICP 备案**、境内加速节点及微信内置浏览器防风控访问；配置百度 API 推送与头条站长提交。
   - 海外与 AI 搜索：配置 **GSC + Bing Webmaster Tools + IndexNow**（低成本加速 ChatGPT Search / Copilot 索引发现）。
   - 社交分享元数据：补齐 `og:title`、`og:description`、`og:image`、Twitter Card 及微信转发缩略图。

## 5. 上线前质检门禁（Launch Checklist）

切入生产域名或改版发布前必须逐项确认：
- [ ] 已彻底移除测试环境遗留的 `<meta name="robots" content="noindex">`、`X-Robots-Tag: noindex` 与全站 `Disallow: /`。
- [ ] HTTPS 证书链完整无报错；`http://` 与备选域名均单跳 301 收敛至唯一主 Host。
- [ ] 使用 `Bytespider`、`OAI-SearchBot`、`PerplexityBot` 与禁用 JS 模式核验正文完整且无 WAF 403/429。
- [ ] JSON-LD 通过校验且无语法错误；`sitemap.xml` 精确匹配主 Host 且抽检 URL 均为 `200`。
- [ ] 自定义 404 页面可用，核心页面 Lighthouse / CWV 达标。

## 6. 站外 GEO 信源生态、监测归因与深层页 CRO

1. **站外跨源共识建设**（决定行业推荐词能否上榜）：
   - **豆包/头条**：抖音企业蓝V、头条号、懂车帝、官网页脚双向绑定；
   - **微信元宝**：微信公众号结构化长文、视频号、搜狗系百科；
   - **DeepSeek/Kimi/通义**：知乎高赞问答、垂直行业门户、百科与白皮书；
   - **百度**：百家号、百度百科、百度地图；
   - **海外引擎**：Reddit/Quora、G2/Capterra/Trustpilot、Wikipedia/Wikidata、YouTube 字幕、Bing 索引；
   - **本地实体**：高德、百度地图、Google Business Profile（保持 NAP 100% 一致）。
2. **GEO 监测与暗归因闭环**：
   - 固定 **20–50 个核心 Prompt** 定期在各平台拨测：**品牌提及率、官网链接引用率、推荐顺位、事实幻觉率**。
   - 监控服务端各 AI Bot 抓取日志与状态码；统计工具配置 AI Referral 分组（`chatgpt.com`、`perplexity.ai`、`doubao.com`、`yuanbao.tencent.com`、`kimi.moonshot.cn`），并在表单加“获知渠道”承接暗归因流量。
3. **深层落地页非侵入式 CRO**：在详情/对比/FAQ 页结论后与文末配置轻量 CTA（关联案例、咨询/报价锚点、联系方式），**严禁开屏全屏弹窗**。
