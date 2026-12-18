# Website GEO + SEO Skills

面向**传统搜索引擎**（Google、Bing、百度、头条）与**生成式 AI 引擎**（豆包、DeepSeek、微信元宝、ChatGPT、Perplexity）的品牌官网 **SEO + GEO 实操 Agent Skills** 集合，配套纯 Python 3 标准库零依赖网站体检脚本。

适用场景：品牌官网、SaaS 站、工具站、出海与国内双轨站点的新建规划、存量收录排障与高引用内容生产。

## 包含的 3 套 Skill

| Skill | 适用场景 | 直达文件 |
| --- | --- | --- |
| **geo-seo-site-architecture** | 建站前置 SSOT 实体卡、关键词+Prompt 双轨映射、SSR/SSG 防坑、AI 爬虫分层与 WAF 排查、JSON-LD `@graph`、国内外推送（含 Bing/IndexNow）、上线门禁、站外跨源生态与 20–50 Prompt 拨测归因 | [SKILL.md](./skills/geo-seo-site-architecture/SKILL.md) |
| **geo-seo-site-audit** | 自底向上 4 层全维度体检流程、存量站“搜不到/不收录/AI 不引用”排障与标准化整改交付表，内置 552 行零依赖自动化脚本 `check_site.py` | [SKILL.md](./skills/geo-seo-site-audit/SKILL.md) · [check_site.py](./skills/geo-seo-site-audit/scripts/check_site.py) |
| **geo-seo-content-writing** | 官网详情页、对比页、FAQ 专题与选型指南的 E-E-A-T + GEO 写作框架、40–60 字直答块、零造假与《广告法》红线、深层页自然 CRO | [SKILL.md](./skills/geo-seo-content-writing/SKILL.md) |

## 快速使用

### 方式一：安装为 AI Agent Skills（推荐）

支持标准 Agent Skills 规范的工具（如 Claude Code、Codex、Cursor、Antigravity、Orca 等）：

```bash
npx skills add 1234-Wu/website-geo-seo-skills
```

也可以直接克隆仓库，将 `skills/` 下对应目录复制到你的全局或项目 `.agents/skills/` / `.claude/skills/` 目录中使用。

### 方式二：零依赖一键体检任意网站

`check_site.py` 仅依赖 Python 3 标准库，无需 `pip install`：

```bash
git clone https://github.com/1234-Wu/website-geo-seo-skills.git
cd website-geo-seo-skills
python3 skills/geo-seo-site-audit/scripts/check_site.py www.yourdomain.com
```

脚本会自动检测以下 6 项核心指标：
1. **真实 SSL 证书链 & 单跳 301 规范化**（揪出 `http→https` 与 `www↔non-www` 双 200 裸跑或 302 跳转）
2. **`robots.txt` 解析**（核查 `Sitemap:` 声明、全局 `Disallow: /` 误杀及主流搜索/AI 爬虫拦截）
3. **`sitemap.xml` / `<sitemapindex>` 递归校验**（精确 Host 比对防 `www` vs 裸域漏判，并抽检 URL 是否真实 `200`）
4. **多 UA WAF 拦截与 SPA 空壳检测**（模拟浏览器、`Bytespider`、`OAI-SearchBot`、`PerplexityBot`，识别 Cloudflare/阿里云 WAF/宝塔 403/429 或 JS 质询页，并统计免 JS 纯文本字数）
5. **On-Page & JSON-LD `@graph` 核验**（不依赖属性顺序解析 `title`、`meta description`、`noindex`、`canonical`、OG 卡片、`H1`、图片 `alt` 缺失率与 Schema 图谱）
6. **`/llms.txt` 探测**（按低成本结构化加分项 / Agent 入口合理定位）

## 核心方法论红线

- **建站先定 SSOT**：开工前先固化《品牌实体事实卡》（法定全称、NAP、参数、资质、社媒 URL），确保官网正文、JSON-LD、`/llms.txt` 与站外平台 100% 一致。
- **AI 爬虫分层 + 查 WAF**：区分检索引用型爬虫（`OAI-SearchBot`、`PerplexityBot`、`Claude-SearchBot`、`Bytespider` 等）与模型训练型爬虫（`GPTBot`、`ClaudeBot`、`Google-Extended`），优先排查 CDN/WAF 误拦。
- **现实权重校准**：`/llms.txt` 是加分项而非硬门槛；`meta keywords` 已基本失效；商业站 `FAQPage` 富媒体卡片已收紧，核心价值在 GEO 语义抽取。
- **严禁造假与刷鲜度**：不编造数据、专家与认证，中文站严守《广告法》极限词红线；无实质内容增量严禁修改 `dateModified`。
- **从官网走向跨源共识**：配合站外跨源生态与 20–50 核心 Prompt 定期拨测（品牌提及率、官网引用率、推荐顺位、事实幻觉率），打通 AI 流量深层页非侵入式 CRO。

## 目录结构

```text
website-geo-seo-skills/
├── README.md
├── LICENSE
└── skills/
    ├── geo-seo-site-architecture/
    │   └── SKILL.md
    ├── geo-seo-site-audit/
    │   ├── SKILL.md
    │   └── scripts/
    │       └── check_site.py
    └── geo-seo-content-writing/
        └── SKILL.md
```

## License

[MIT](./LICENSE)
