#!/usr/bin/env python3
"""
网站 SEO 与 GEO 全维度自动化诊断脚本 (Version 2.0)
仅依赖 Python 3 标准库，覆盖：
1. 真实 SSL 证书校验与 HTTP/HTTPS/www 301 单跳规范化排查
2. Robots.txt 全局屏蔽与多搜索引擎/AI 爬虫精细放行检查
3. Sitemap.xml / SitemapIndex 解析、Host 精确匹配与 URL 200 抽检
4. AI 爬虫 (Bytespider / OAI-SearchBot / PerplexityBot) WAF 拦截与 SPA 免 JS 正文排查
5. On-Page TDK / noindex / Canonical / OG 卡片 / H1 / Alt / JSON-LD @graph 图谱提取
6. /llms.txt 加分项探测
"""

from html.parser import HTMLParser
import json
import re
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET


DEFAULT_BROWSER_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)

BOT_USER_AGENTS = {
    "Browser": DEFAULT_BROWSER_UA,
    "Bytespider": "Mozilla/5.0 (Linux; Android 5.0) AppleWebKit/537.36 (compatible; Bytespider; spider-feedback@bytedance.com)",
    "OAI-SearchBot": "Mozilla/5.0 AppleWebKit/537.36 (compatible; OAI-SearchBot/1.0; +https://openai.com/searchbot)",
    "PerplexityBot": "Mozilla/5.0 AppleWebKit/537.36 (compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)",
}

KEY_ROBOTS_BOTS = [
    "baiduspider",
    "bytespider",
    "sogou web spider",
    "yisouspider",
    "googlebot",
    "bingbot",
    "oai-searchbot",
    "chatgpt-user",
    "claude-searchbot",
    "perplexitybot",
    "gptbot",
    "claudebot",
    "google-extended",
]

WAF_SIGNATURES = [
    "cf-browser-verification",
    "just a moment...",
    "challenge-platform",
    "_cf_chl_opt",
    "attention required! | cloudflare",
    "安全验证",
    "访问过于频繁",
    "滑动验证",
    "人机验证",
    "aliyun waf",
]


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """禁止自动跟随重定向，用于逐跳核验 301/302 链路。"""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class _OnPageHTMLParser(HTMLParser):
    """健壮解析 HTML 页面中的 SEO/GEO 关键元素与免 JS 纯文本。"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_title = False
        self.title_parts = []
        self.in_h1 = False
        self.current_h1 = []
        self.h1_texts = []
        self.skip_depth = 0
        self.visible_parts = []
        self.description = None
        self.robots_meta = []
        self.canonical = None
        self.og = {}
        self.imgs_total = 0
        self.imgs_missing_alt = 0
        self.in_jsonld = False
        self.current_jsonld = []
        self.jsonld_blocks = []

    def handle_starttag(self, tag, attrs):
        tag_l = tag.lower()
        attr_map = {k.lower(): (v if v is not None else "") for k, v in attrs if k}

        if tag_l in ("script", "style", "noscript", "svg"):
            self.skip_depth += 1
            if tag_l == "script" and "application/ld+json" in attr_map.get("type", "").lower():
                self.in_jsonld = True
                self.current_jsonld = []
            return

        if tag_l == "title":
            self.in_title = True
            return

        if tag_l == "h1":
            self.in_h1 = True
            self.current_h1 = []
            return

        if tag_l == "meta":
            name_val = attr_map.get("name", "").strip().lower()
            prop_val = attr_map.get("property", "").strip().lower()
            content_val = attr_map.get("content", "").strip()
            if name_val == "description" and self.description is None:
                self.description = content_val
            if name_val in ("robots", "googlebot", "baiduspider", "bytespider") and content_val:
                self.robots_meta.append(f"{name_val}={content_val}")
            if prop_val in ("og:title", "og:description", "og:image") and content_val:
                self.og[prop_val] = content_val
            return

        if tag_l == "link":
            rel_tokens = [r.lower() for r in attr_map.get("rel", "").split()]
            if "canonical" in rel_tokens and self.canonical is None:
                self.canonical = attr_map.get("href", "").strip()
            return

        if tag_l == "img":
            self.imgs_total += 1
            alt_val = attr_map.get("alt", "").strip()
            if not alt_val:
                self.imgs_missing_alt += 1

    def handle_endtag(self, tag):
        tag_l = tag.lower()
        if tag_l in ("script", "style", "noscript", "svg"):
            if tag_l == "script" and self.in_jsonld:
                raw_json = "".join(self.current_jsonld).strip()
                if raw_json:
                    self.jsonld_blocks.append(raw_json)
                self.in_jsonld = False
                self.current_jsonld = []
            if self.skip_depth > 0:
                self.skip_depth -= 1
            return

        if tag_l == "title":
            self.in_title = False
            return

        if tag_l == "h1":
            self.in_h1 = False
            text = " ".join("".join(self.current_h1).split())
            if text:
                self.h1_texts.append(text)
            self.current_h1 = []

    def handle_data(self, data):
        if self.in_jsonld:
            self.current_jsonld.append(data)
        if self.in_title:
            self.title_parts.append(data)
        if self.in_h1:
            self.current_h1.append(data)
        if self.skip_depth == 0:
            self.visible_parts.append(data)


def parse_domain_input(raw: str) -> str:
    """规范化用户输入的域名或 URL，返回小写 Host（不含协议和路径）。"""
    text = raw.strip()
    if "://" in text:
        parsed = urllib.parse.urlparse(text)
        return parsed.netloc.lower()
    return text.split("/")[0].lower()


def is_same_host(loc_url: str, target_host: str) -> bool:
    """精确比对 Sitemap URL 的 Host 与目标站 Host（严格区分 www 与根域）。"""
    parsed = urllib.parse.urlparse(loc_url.strip())
    return bool(parsed.netloc) and parsed.netloc.lower() == target_host.lower()


def _extract_jsonld_types(obj, found: list):
    if isinstance(obj, dict):
        t = obj.get("@type")
        if isinstance(t, str):
            found.append(t)
        elif isinstance(t, list):
            found.extend(str(x) for x in t)
        if "@graph" in obj:
            _extract_jsonld_types(obj["@graph"], found)
    elif isinstance(obj, list):
        for item in obj:
            _extract_jsonld_types(item, found)


def parse_onpage_html(html: str) -> dict:
    """解析页面 HTML 的 TDK、noindex、Canonical、OG、H1、Alt、Schema 与免 JS 纯文本。"""
    parser = _OnPageHTMLParser()
    parser.feed(html)
    parser.close()

    title = " ".join("".join(parser.title_parts).split())
    visible_text = " ".join(" ".join(parser.visible_parts).split())
    visible_non_ws_len = len(re.sub(r"\s+", "", visible_text))

    schema_types = []
    for block in parser.jsonld_blocks:
        try:
            data = json.loads(block)
            _extract_jsonld_types(data, schema_types)
        except Exception:
            schema_types.append("InvalidJSON")

    has_noindex = any("noindex" in item.lower() for item in parser.robots_meta)

    return {
        "title": title,
        "description": parser.description,
        "robots_meta": parser.robots_meta,
        "has_noindex": has_noindex,
        "canonical": parser.canonical,
        "og": parser.og,
        "h1_texts": parser.h1_texts,
        "imgs_total": parser.imgs_total,
        "imgs_missing_alt": parser.imgs_missing_alt,
        "jsonld_count": len(parser.jsonld_blocks),
        "schema_types": schema_types,
        "visible_text": visible_text,
        "visible_non_ws_len": visible_non_ws_len,
    }


def parse_robots_txt(txt: str) -> dict:
    """解析 robots.txt：识别 Sitemap 声明、全站 Disallow: / 误杀及重点爬虫屏蔽情况。"""
    sitemaps = []
    rules_by_ua = {}
    current_uas = []
    in_rule_block = False

    for raw_line in txt.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line:
            current_uas = []
            in_rule_block = False
            continue
        if ":" not in line:
            continue
        key, val = line.split(":", 1)
        key_l = key.strip().lower()
        val_s = val.strip()

        if key_l == "sitemap":
            if val_s:
                sitemaps.append(val_s)
        elif key_l == "user-agent":
            if in_rule_block:
                current_uas = []
                in_rule_block = False
            ua_l = val_s.lower()
            current_uas.append(ua_l)
            rules_by_ua.setdefault(ua_l, {"allow": [], "disallow": []})
        elif key_l in ("allow", "disallow") and current_uas:
            in_rule_block = True
            for ua in current_uas:
                rules_by_ua[ua][key_l].append(val_s)

    star_rules = rules_by_ua.get("*", {"allow": [], "disallow": []})
    global_disallow_all = "/" in star_rules["disallow"] and "/" not in star_rules["allow"]

    blocked_bots = []
    for bot in KEY_ROBOTS_BOTS:
        if bot in rules_by_ua:
            bot_rules = rules_by_ua[bot]
            if "/" in bot_rules["disallow"] and "/" not in bot_rules["allow"]:
                blocked_bots.append(bot)
        elif global_disallow_all:
            blocked_bots.append(f"{bot}(继承*)")

    return {
        "sitemaps": sitemaps,
        "global_disallow_all": global_disallow_all,
        "blocked_bots": blocked_bots,
        "rules_by_ua": rules_by_ua,
    }


def parse_sitemap_xml(xml_text: str) -> dict:
    """解析 Sitemap XML，支持 urlset 与 sitemapindex。"""
    try:
        root = ET.fromstring(xml_text.strip())
        tag_name = root.tag.split("}")[-1].lower()
        locs = []
        for elem in root.iter():
            if elem.tag.split("}")[-1].lower() == "loc" and elem.text:
                locs.append(elem.text.strip())
        if tag_name in ("urlset", "sitemapindex"):
            return {"type": tag_name, "locs": locs, "error": None}
        return {"type": tag_name, "locs": locs, "error": None}
    except ET.ParseError as exc:
        locs = [m.strip() for m in re.findall(r"<loc>(.*?)</loc>", xml_text, re.I | re.S)]
        return {"type": "regex_fallback", "locs": locs, "error": str(exc)}


def detect_waf_challenge(status_code: int, html: str) -> list:
    """识别 WAF/CDN 拦截状态码或 JS 人机质询页特征。"""
    hits = []
    if status_code in (403, 429, 503):
        hits.append(f"HTTP {status_code}")
    lower_html = html.lower()
    for sig in WAF_SIGNATURES:
        if sig in lower_html:
            hits.append(sig)
    return hits


def _fetch_single_hop(url: str, ua: str, ctx, timeout: int = 8):
    req = urllib.request.Request(url, headers={"User-Agent": ua})
    opener = urllib.request.build_opener(_NoRedirectHandler(), urllib.request.HTTPSHandler(context=ctx))
    try:
        with opener.open(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return resp.status, dict(resp.headers), body
    except urllib.error.HTTPError as err:
        body = ""
        try:
            body = err.read().decode("utf-8", errors="replace")
        except Exception:
            pass
        return err.code, dict(err.headers), body


def check_ssl_and_redirects(target_host: str):
    """核验真实 SSL 证书有效性，并检测 http/www/non-www 跳转链。"""
    print("\n[1] SSL 证书与 301 域名规范化探测:")
    strict_ctx = ssl.create_default_context()
    active_ctx = strict_ctx
    ssl_ok = True

    try:
        status, _, _ = _fetch_single_hop(f"https://{target_host}/", DEFAULT_BROWSER_UA, strict_ctx)
        print(f"✅ SSL 证书校验通过 (HTTPS 初始状态: {status})")
    except urllib.error.URLError as exc:
        if isinstance(exc.reason, ssl.SSLError):
            ssl_ok = False
            print(f"🔴 致命警告: SSL 证书校验失败 ({exc.reason})！以下结构探测将降级使用非校验通道继续。")
            fallback_ctx = ssl.create_default_context()
            fallback_ctx.check_hostname = False
            fallback_ctx.verify_mode = ssl.CERT_NONE
            active_ctx = fallback_ctx
        else:
            print(f"❌ HTTPS 连接失败: {exc}")
    except Exception as exc:
        print(f"❌ HTTPS 探测异常: {exc}")

    alt_host = target_host[4:] if target_host.startswith("www.") else f"www.{target_host}"
    probe_urls = [
        f"http://{target_host}/",
        f"https://{alt_host}/",
        f"https://{target_host}/",
    ]
    for url in probe_urls:
        try:
            chain = []
            cur = url
            for _ in range(4):
                code, hdrs, _ = _fetch_single_hop(cur, DEFAULT_BROWSER_UA, active_ctx)
                loc = hdrs.get("Location") or hdrs.get("location")
                chain.append(f"{code}" + (f" -> {loc}" if loc else ""))
                if code in (301, 302, 307, 308) and loc:
                    cur = urllib.parse.urljoin(cur, loc)
                else:
                    break
            note = ""
            if url.startswith(f"https://{alt_host}") and chain[0].startswith("200"):
                note = " 🚨 警告: 主备域名同时返回 200 裸跑，存在权重分散！"
            elif len(chain) > 2:
                note = " 🟡 警告: 存在多跳重定向链，建议收口为单跳 301"
            elif chain[0].startswith("302"):
                note = " 🟡 警告: 使用了 302 临时跳转，应改为 301 永久重定向"
            print(f"  - {url} => {' | '.join(chain)}{note}")
        except Exception as exc:
            print(f"  - {url} => ❌ 探测异常: {exc}")

    return active_ctx, ssl_ok


def check_robots(base_url: str, ctx):
    print("\n[2] Robots.txt 探测:")
    try:
        code, _, txt = _fetch_single_hop(f"{base_url}/robots.txt", DEFAULT_BROWSER_UA, ctx)
        if code != 200:
            print(f"❌ Robots.txt 状态异常: HTTP {code}")
            return
        parsed = parse_robots_txt(txt)
        sitemap_status = f"✅ 已声明 ({len(parsed['sitemaps'])} 条)" if parsed["sitemaps"] else "❌ 缺失 Sitemap 声明"
        print(f"状态: 200 OK | Sitemap: {sitemap_status}")
        if parsed["global_disallow_all"]:
            print("🔴 致命警告: 检测到 User-agent: * 下存在 Disallow: / ，全站已被屏蔽抓取！")
        if parsed["blocked_bots"]:
            print(f"🟡 注意: 以下重点爬虫被拦截: {', '.join(parsed['blocked_bots'])}")
        else:
            print("✅ 主流搜索引擎与检索型 AI 爬虫未被 robots.txt 拦截")
    except Exception as exc:
        print(f"❌ Robots.txt 异常: {exc}")


def check_sitemap(base_url: str, target_host: str, ctx):
    print("\n[3] Sitemap.xml 探测:")
    try:
        code, _, xml_text = _fetch_single_hop(f"{base_url}/sitemap.xml", DEFAULT_BROWSER_UA, ctx)
        if code != 200:
            print(f"❌ Sitemap.xml 状态异常: HTTP {code}")
            return
        parsed = parse_sitemap_xml(xml_text)
        locs = parsed["locs"]
        print(f"状态: 200 OK | 类型: {parsed['type']} | 条目数: {len(locs)}")
        if parsed["error"]:
            print(f"🟡 XML 解析告警 (已回退正则): {parsed['error']}")

        if parsed["type"] == "sitemapindex" and locs:
            sub_url = locs[0]
            print(f"检测到嵌套索引，自动探测首个子 Sitemap: {sub_url}")
            sub_code, _, sub_xml = _fetch_single_hop(sub_url, DEFAULT_BROWSER_UA, ctx)
            if sub_code == 200:
                sub_parsed = parse_sitemap_xml(sub_xml)
                locs = sub_parsed["locs"]
                print(f"子 Sitemap 条目数: {len(locs)}")

        if not locs:
            print("❌ Sitemap 中未解析到任何 <loc> URL")
            return

        print(f"首条 URL 示例: {locs[0]}")
        mismatches = [u for u in locs[:50] if not is_same_host(u, target_host)]
        if mismatches:
            print(
                f"🔴 致命警告: 前 50 条中有 {len(mismatches)} 条 URL 的 Host 与目标站 ({target_host}) 不精确匹配！"
                f"示例: {mismatches[0]}"
            )
        else:
            print(f"✅ Host 精确校验通过 (前 {min(len(locs), 50)} 条均精确匹配 {target_host})")

        print("抽检前 3 条 Sitemap URL 真实状态码:")
        for sample in locs[:3]:
            try:
                sc, _, _ = _fetch_single_hop(sample, DEFAULT_BROWSER_UA, ctx)
                flag = "✅" if sc == 200 else "🟡"
                print(f"  {flag} {sample} => HTTP {sc}")
            except Exception as exc:
                print(f"  ❌ {sample} => 请求异常: {exc}")
    except Exception as exc:
        print(f"❌ Sitemap.xml 异常: {exc}")


def check_ai_bots_and_spa(base_url: str, ctx):
    print("\n[4] 多 UA (含 AI 爬虫) WAF 拦截与免 JS 正文探测:")
    browser_html = ""
    for label, ua in BOT_USER_AGENTS.items():
        try:
            code, _, body = _fetch_single_hop(f"{base_url}/", ua, ctx, timeout=10)
            if label == "Browser" and code == 200:
                browser_html = body
            waf_hits = detect_waf_challenge(code, body)
            parsed = parse_onpage_html(body) if body else {"visible_non_ws_len": 0}
            text_len = parsed["visible_non_ws_len"]
            if waf_hits:
                print(f"  🔴 {label}: HTTP {code} | 疑似被 WAF/CDN 拦截或质询 ({', '.join(waf_hits)})")
            elif text_len < 200:
                print(f"  🔴 {label}: HTTP {code} | 免 JS 纯文本仅 {text_len} 字符，存在 SPA 空壳站风险！")
            else:
                print(f"  ✅ {label}: HTTP {code} | 免 JS 纯文本 {text_len} 字符")
        except Exception as exc:
            print(f"  ❌ {label}: 请求异常 ({exc})")
    return browser_html


def check_onpage(base_url: str, browser_html: str, ctx):
    print("\n[5] 首页 On-Page、上线红线与 Schema 探测:")
    html = browser_html
    if not html:
        try:
            code, hdrs, body = _fetch_single_hop(f"{base_url}/", DEFAULT_BROWSER_UA, ctx, timeout=10)
            if code in (301, 302) and (hdrs.get("Location") or hdrs.get("location")):
                loc = urllib.parse.urljoin(f"{base_url}/", hdrs.get("Location") or hdrs.get("location"))
                _, _, html = _fetch_single_hop(loc, DEFAULT_BROWSER_UA, ctx, timeout=10)
            else:
                html = body
        except Exception as exc:
            print(f"❌ 首页 HTML 获取失败: {exc}")
            return

    info = parse_onpage_html(html)
    print(f"Title: {info['title'] or '❌ 无'} (长度: {len(info['title'])})")
    desc = info["description"]
    print(f"Description: {desc if desc else '❌ 无'} (长度: {len(desc) if desc else 0})")
    if info["has_noindex"]:
        print(f"🔴 致命警告: 检测到 noindex 标签 ({info['robots_meta']})，页面禁止被索引！")
    else:
        print("✅ 未检测到 noindex 误配置")
    print(f"Canonical: {info['canonical'] or '❌ 缺失'}")
    og_keys = [k for k in ("og:title", "og:description", "og:image") if k in info["og"]]
    print(f"OG 社交卡片字段: {len(og_keys)}/3 ({', '.join(og_keys) if og_keys else '缺失'})")
    h1_cnt = len(info["h1_texts"])
    h1_flag = "✅" if h1_cnt == 1 else "🟡"
    print(f"H1 数量: {h1_flag} {h1_cnt} 个")
    rate = info["imgs_missing_alt"] / max(info["imgs_total"], 1) * 100
    print(f"图片总数: {info['imgs_total']} | 缺失 Alt: {info['imgs_missing_alt']} (缺失率: {rate:.1f}%)")
    print(
        f"Schema (JSON-LD) 数量: {info['jsonld_count']} 个 | "
        f"@type: {', '.join(info['schema_types']) if info['schema_types'] else '无'}"
    )


def check_llms_txt(base_url: str, ctx):
    print("\n[6] /llms.txt 探测 (低成本加分项 / Agent 入口):")
    try:
        code, _, txt = _fetch_single_hop(f"{base_url}/llms.txt", DEFAULT_BROWSER_UA, ctx)
        if code == 200 and len(txt.strip()) > 20:
            print(f"✅ /llms.txt 存在 (200 OK, {len(txt.strip())} 字符)")
        else:
            print(f"🟡 /llms.txt 未配置或内容过短 (HTTP {code}) — 建议补充，但不影响基础收录")
    except Exception as exc:
        print(f"🟡 /llms.txt 探测失败 ({exc}) — 属于加分项，不影响基础收录")


def check_site(raw_domain: str):
    target_host = parse_domain_input(raw_domain)
    base_url = f"https://{target_host}"
    print("=" * 60)
    print(f"正在全维检测站点: {target_host}")
    print("=" * 60)

    ctx, _ = check_ssl_and_redirects(target_host)
    check_robots(base_url, ctx)
    check_sitemap(base_url, target_host, ctx)
    browser_html = check_ai_bots_and_spa(base_url, ctx)
    check_onpage(base_url, browser_html, ctx)
    check_llms_txt(base_url, ctx)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python3 check_site.py <目标域名，例如 www.example.com>")
        sys.exit(1)
    check_site(sys.argv[1])
