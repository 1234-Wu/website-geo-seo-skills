# Website GEO + SEO Skills

10 秒查出为什么你的官网在 Google、Bing、ChatGPT 和豆包里搜不到。自带 1 个纯 Python 3 零依赖网站体检脚本，以及 3 套给 AI 编程助手用的建站、排障与写作 Skill。

*Zero-dependency Python SEO/GEO audit script + 3 practical Agent Skills for Claude Code, Cursor, Codex, and AI coding assistants.*

![check_site.py 实测诊断输出](./assets/preview-audit-terminal.png)

## 快速上手

### 10 秒体检你的域名（免克隆、零依赖）

把下面命令里的 `vercel.com` 换成你的域名，直接跑一遍（无需 `git clone` 或 `pip install`）：

```bash
curl -sL https://raw.githubusercontent.com/1234-Wu/website-geo-seo-skills/main/skills/geo-seo-site-audit/scripts/check_site.py | python3 - vercel.com
```

### 给 AI 编程助手装上这 3 套 Skill

支持 Claude Code、Codex、Cursor、Antigravity、Orca 等标准 Agent Skills 工具：

```bash
npx skills add 1234-Wu/website-geo-seo-skills
```

<details>
<summary>展开查看本地克隆运行方式</summary>

```bash
git clone https://github.com/1234-Wu/website-geo-seo-skills.git
cd website-geo-seo-skills
python3 skills/geo-seo-site-audit/scripts/check_site.py www.yourdomain.com
```

也可以将 `skills/` 下对应目录直接复制到全局或项目的 `.agents/skills/`、`.claude/skills/` 中使用。

</details>

---

## 包含的 3 套 Skill

| Skill | 帮你解决什么问题 | 直达文件 |
| --- | --- | --- |
| **geo-seo-site-audit** | 排查存量官网“搜不到 / 不收录 / AI 不引用”的 4 层体检流程与整改表，内置 552 行零依赖脚本 `check_site.py` | [SKILL.md](./skills/geo-seo-site-audit/SKILL.md) · [check_site.py](./skills/geo-seo-site-audit/scripts/check_site.py) |
| **geo-seo-site-architecture** | 建站前的品牌事实卡统一、关键词与 Prompt 双轨映射、SSR/SSG 防坑、AI 爬虫分层与 WAF 排查、JSON-LD 图谱、Bing IndexNow 推送、上线门禁与 20–50 Prompt 拨测归因 | [SKILL.md](./skills/geo-seo-site-architecture/SKILL.md) |
| **geo-seo-content-writing** | 官网详情页、对比页、FAQ 专题与选型指南的写作框架、40–60 字直答块、防造假与《广告法》红线、深层页自然转化 | [SKILL.md](./skills/geo-seo-content-writing/SKILL.md) |

## `check_site.py` 自动检测的 6 项指标

1. **SSL 证书链与 301 域名规范化**：揪出 `http→https` 与 `www↔non-www` 双 200 裸跑或 302 跳转。
2. **`robots.txt` 解析**：检查 `Sitemap:` 声明、全局 `Disallow: /` 误杀及主流搜索与检索型 AI 爬虫拦截。
3. **`sitemap.xml` / `<sitemapindex>` 递归校验**：精确比对 Host，防止 `www` 与裸域漏判，并抽检 URL 是否真实返回 `200`。
4. **多 UA WAF 拦截与免 JS 正文检测**：模拟浏览器、`Bytespider`、`OAI-SearchBot`、`PerplexityBot`，识别 Cloudflare / 阿里云 WAF / 宝塔 403/429 或 JS 质询页，并统计免 JS 纯文本字数。
5. **On-Page 与 JSON-LD 图谱核验**：解析 `title`、`meta description`、`noindex`、`canonical`、OG 卡片、`H1`、图片 `alt` 缺失率与 Schema 类型。
6. **`/llms.txt` 探测**：按低成本结构化加分项和 Agent 入口合理定位。

## 核心方法论红线

- **先统一品牌事实**：开工前先定好《品牌实体事实卡》（法定全称、NAP、参数、资质、社媒 URL），确保官网正文、JSON-LD、`/llms.txt` 与站外平台口径一致。
- **AI 爬虫分层 + 查 WAF**：区分检索引用型爬虫（`OAI-SearchBot`、`PerplexityBot`、`Claude-SearchBot`、`Bytespider` 等）与模型训练型爬虫（`GPTBot`、`ClaudeBot`、`Google-Extended`），优先排查 CDN/WAF 误拦。
- **校准现实权重**：`/llms.txt` 是加分项而非硬门槛；`meta keywords` 已基本失效；商业站 `FAQPage` 富媒体卡片已收紧，核心价值在方便 AI 检索抽取语义。
- **禁造假与刷鲜度**：不编造数据、专家与认证，中文站严守《广告法》极限词红线；没有实质内容增量时不改 `dateModified`。
- **从站内走向跨源共识**：配合站外平台口碑与 20–50 核心 Prompt 定期拨测（品牌提及率、官网引用率、推荐顺位、事实幻觉率），打通 AI 来访的转化路径。

## 目录结构

```text
website-geo-seo-skills/
├── assets/
│   └── preview-audit-terminal.png
├── skills/
│   ├── geo-seo-site-architecture/SKILL.md
│   ├── geo-seo-site-audit/
│   │   ├── SKILL.md
│   │   └── scripts/check_site.py
│   └── geo-seo-content-writing/SKILL.md
├── LICENSE
└── README.md
```

## 作者与许可

由 **花卷（[@huajuan_dev](https://x.com/huajuan_dev)）** 在搭建生产级 GEO 系统过程中提炼开源，更多全栈实战与 GEO 实测记录见 X 主页。

协议：[MIT](./LICENSE)
