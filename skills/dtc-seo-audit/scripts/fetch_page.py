#!/usr/bin/env python3
"""
Deterministic single-page SEO, DTC storefront, and GEO signal extractor.
Uses 100% Python 3 standard library (zero external pip dependencies).
"""

import argparse
import gzip
import ipaddress
import json
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from typing import Any, Dict, List, Optional, Tuple

VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}

IGNORED_TEXT_TAGS = {"script", "style", "noscript", "svg", "template"}

FACET_PARAM_PATTERNS = [
    r"^filter\.", r"^pf_", r"^facet", r"^sort_by$", r"^orderby$",
    r"^price_", r"^color$", r"^size$", r"^material$", r"^page$",
    r"^utm_", r"^fbclid$", r"^gclid$", r"^variant$",
]

THIRD_PARTY_SCRIPT_HINTS = {
    "klaviyo": "Klaviyo (Email/Popups)",
    "yotpo": "Yotpo (Reviews)",
    "judgeme": "Judge.me (Reviews)",
    "judge.me": "Judge.me (Reviews)",
    "loox": "Loox (Reviews)",
    "okendo": "Okendo (Reviews)",
    "stamped": "Stamped.io (Reviews)",
    "gorgias": "Gorgias (Chat)",
    "zendesk": "Zendesk (Chat)",
    "intercom": "Intercom (Chat)",
    "tidio": "Tidio (Chat)",
    "hotjar": "Hotjar (Heatmaps)",
    "clarity.ms": "Microsoft Clarity",
    "googletagmanager": "Google Tag Manager",
    "connect.facebook.net": "Meta Pixel",
    "analytics.tiktok.com": "TikTok Pixel",
    "privy": "Privy (Popups)",
    "attentive": "Attentive (SMS)",
}


def is_safe_host(hostname: str, allow_local: bool = False) -> Tuple[bool, str]:
    if not hostname:
        return False, "Missing hostname"
    if allow_local:
        return True, "ok"
    lowered = hostname.lower()
    if lowered in {"localhost", "127.0.0.1", "::1", "0.0.0.0"} or lowered.endswith(".local"):
        return False, f"Blocked local host '{hostname}' (pass --allow-local for local dev servers)"
    fake_ip_net = ipaddress.ip_network("198.18.0.0/15")
    try:
        infos = socket.getaddrinfo(hostname, None)
        for info in infos:
            ip_str = info[4][0]
            ip_obj = ipaddress.ip_address(ip_str)
            if ip_obj in fake_ip_net:
                # Allow RFC 2544 198.18.0.0/15 used by Clash/Surge/Mihomo TUN Fake-IP DNS on developer machines
                continue
            if ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local or ip_obj.is_reserved:
                return False, f"Blocked private/internal IP {ip_str} for '{hostname}' (pass --allow-local if intended)"
    except socket.gaierror as exc:
        return False, f"DNS resolution failed for '{hostname}': {exc}"
    return True, "ok"


class NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch_with_redirects(
    url: str,
    user_agent: str = "Mozilla/5.0 (compatible; DTC-SEO-Audit/1.0; +https://github.com/Lee-NG915/dtc-seo-skill)",
    timeout: int = 15,
    max_redirects: int = 8,
    allow_local: bool = False,
    insecure: bool = False,
) -> Dict[str, Any]:
    chain: List[Dict[str, Any]] = []
    current_url = url
    ctx = ssl._create_unverified_context() if insecure else ssl.create_default_context()
    opener = urllib.request.build_opener(NoRedirectHandler(), urllib.request.HTTPSHandler(context=ctx))

    start_total = time.monotonic()
    for _ in range(max_redirects + 1):
        parsed = urllib.parse.urlparse(current_url)
        if parsed.scheme not in {"http", "https"}:
            return {
                "ok": False,
                "error": f"Unsupported URL scheme: {parsed.scheme}",
                "redirect_chain": chain,
            }
        safe, reason = is_safe_host(parsed.hostname or "", allow_local=allow_local)
        if not safe:
            return {"ok": False, "error": reason, "redirect_chain": chain}

        req = urllib.request.Request(
            current_url,
            headers={
                "User-Agent": user_agent,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Encoding": "gzip, identity",
                "Accept-Language": "en-US,en;q=0.9,zh-CN;q=0.8",
            },
        )
        hop_start = time.monotonic()
        last_exc: Optional[Exception] = None
        resp = None
        status = 0
        headers: Dict[str, str] = {}
        raw_bytes = b""
        for attempt in range(2):
            try:
                resp = opener.open(req, timeout=timeout)
                status = resp.getcode()
                headers = {k.lower(): v for k, v in resp.info().items()}
                raw_bytes = resp.read(4 * 1024 * 1024)  # cap at 4MB
                last_exc = None
                break
            except urllib.error.HTTPError as err:
                status = err.code
                headers = {k.lower(): v for k, v in err.headers.items()} if err.headers else {}
                raw_bytes = err.read(1024 * 1024) if err.fp else b""
                last_exc = None
                break
            except Exception as exc:
                last_exc = exc
                if attempt == 0:
                    time.sleep(0.35)
        if last_exc is not None:
            return {
                "ok": False,
                "error": str(last_exc),
                "failed_url": current_url,
                "redirect_chain": chain,
            }

        hop_ms = round((time.monotonic() - hop_start) * 1000, 1)

        if status in {301, 302, 303, 307, 308} and "location" in headers:
            next_url = urllib.parse.urljoin(current_url, headers["location"])
            chain.append({
                "url": current_url,
                "status": status,
                "location": next_url,
                "duration_ms": hop_ms,
            })
            current_url = next_url
            continue

        if headers.get("content-encoding", "").lower() == "gzip" or raw_bytes[:2] == b"\x1f\x8b":
            try:
                raw_bytes = gzip.decompress(raw_bytes)
            except Exception:
                pass

        charset = "utf-8"
        ctype = headers.get("content-type", "")
        m_char = re.search(r"charset=([\w\-]+)", ctype, re.I)
        if m_char:
            charset = m_char.group(1)
        try:
            html_text = raw_bytes.decode(charset, errors="replace")
        except LookupError:
            html_text = raw_bytes.decode("utf-8", errors="replace")

        return {
            "ok": True,
            "initial_url": url,
            "final_url": current_url,
            "status_code": status,
            "redirect_hops": len(chain),
            "redirect_chain": chain,
            "ttfb_ms": hop_ms,
            "total_ms": round((time.monotonic() - start_total) * 1000, 1),
            "html_bytes": len(raw_bytes),
            "headers": {
                "content_type": headers.get("content-type"),
                "x_robots_tag": headers.get("x-robots-tag"),
                "cache_control": headers.get("cache-control"),
                "server": headers.get("server"),
                "x_powered_by": headers.get("x-powered-by"),
            },
            "html": html_text,
        }

    return {
        "ok": False,
        "error": f"Exceeded max redirects ({max_redirects})",
        "redirect_chain": chain,
    }


class SEOHTMLParser(HTMLParser):
    def __init__(self, base_url: str):
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.html_lang: Optional[str] = None
        self.in_title = False
        self.title_parts: List[str] = []
        self.metas: List[Dict[str, str]] = []
        self.links_head: List[Dict[str, str]] = []
        self.headings: List[Dict[str, str]] = []
        self._current_heading: Optional[str] = None
        self._heading_parts: List[str] = []
        self.ignored_depth = 0
        self.in_nav_or_footer = 0
        self.visible_chunks: List[str] = []
        self.paragraphs: List[str] = []
        self._in_p = False
        self._p_parts: List[str] = []
        self.images: List[Dict[str, Any]] = []
        self.anchors: List[Dict[str, Any]] = []
        self._current_a: Optional[Dict[str, Any]] = None
        self._a_parts: List[str] = []
        self.json_ld_raw: List[str] = []
        self._in_json_ld = False
        self._json_ld_parts: List[str] = []
        self.script_srcs: List[str] = []
        self.table_count = 0
        self.list_count = 0

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]):
        t = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs if k}

        if t == "html" and not self.html_lang:
            self.html_lang = attr_map.get("lang") or None
        elif t == "title":
            self.in_title = True
        elif t == "meta":
            self.metas.append(attr_map)
        elif t == "link":
            self.links_head.append(attr_map)
        elif t == "script":
            src = attr_map.get("src", "").strip()
            if src:
                self.script_srcs.append(urllib.parse.urljoin(self.base_url, src))
            if "application/ld+json" in attr_map.get("type", "").lower():
                self._in_json_ld = True
                self._json_ld_parts = []
            self.ignored_depth += 1
        elif t in IGNORED_TEXT_TAGS:
            self.ignored_depth += 1
        elif t in {"nav", "footer", "header"}:
            self.in_nav_or_footer += 1

        if self.ignored_depth == 0:
            if t in {"h1", "h2", "h3", "h4", "h5", "h6"}:
                self._current_heading = t
                self._heading_parts = []
            elif t == "p":
                self._in_p = True
                self._p_parts = []
            elif t == "table":
                self.table_count += 1
            elif t in {"ul", "ol"}:
                self.list_count += 1
            elif t == "img":
                src = attr_map.get("src") or attr_map.get("data-src") or attr_map.get("srcset", "").split(" ")[0]
                self.images.append({
                    "src": urllib.parse.urljoin(self.base_url, src) if src else "",
                    "has_alt_attr": "alt" in attr_map,
                    "alt": attr_map.get("alt", "").strip(),
                    "loading": attr_map.get("loading", "").lower(),
                    "fetchpriority": attr_map.get("fetchpriority", "").lower(),
                    "width": attr_map.get("width", ""),
                    "height": attr_map.get("height", ""),
                })
            elif t == "a" and "href" in attr_map:
                self._current_a = {
                    "href": attr_map.get("href", "").strip(),
                    "rel": attr_map.get("rel", "").lower(),
                    "in_chrome": self.in_nav_or_footer > 0,
                }
                self._a_parts = []

    def handle_endtag(self, tag: str):
        t = tag.lower()
        if t == "title":
            self.in_title = False
        elif t == "script":
            if self._in_json_ld:
                raw = "".join(self._json_ld_parts).strip()
                if raw:
                    self.json_ld_raw.append(raw)
                self._in_json_ld = False
            if self.ignored_depth > 0:
                self.ignored_depth -= 1
        elif t in IGNORED_TEXT_TAGS:
            if self.ignored_depth > 0:
                self.ignored_depth -= 1
        elif t in {"nav", "footer", "header"}:
            if self.in_nav_or_footer > 0:
                self.in_nav_or_footer -= 1

        if self.ignored_depth == 0:
            if self._current_heading == t:
                txt = re.sub(r"\s+", " ", "".join(self._heading_parts)).strip()
                self.headings.append({"level": t, "text": txt})
                self._current_heading = None
            elif t == "p" and self._in_p:
                ptxt = re.sub(r"\s+", " ", "".join(self._p_parts)).strip()
                if ptxt:
                    self.paragraphs.append(ptxt)
                self._in_p = False
            elif t == "a" and self._current_a is not None:
                anchor_txt = re.sub(r"\s+", " ", "".join(self._a_parts)).strip()
                self._current_a["anchor"] = anchor_txt
                self.anchors.append(self._current_a)
                self._current_a = None

    def handle_data(self, data: str):
        if self.in_title:
            self.title_parts.append(data)
        if self._in_json_ld:
            self._json_ld_parts.append(data)
        if self.ignored_depth == 0:
            if self._current_heading:
                self._heading_parts.append(data)
            if self._in_p:
                self._p_parts.append(data)
            if self._current_a is not None:
                self._a_parts.append(data)
            if self.in_nav_or_footer == 0:
                cleaned = data.strip()
                if cleaned:
                    self.visible_chunks.append(cleaned)


def detect_platform(html: str, headers: Dict[str, Any], script_srcs: List[str]) -> List[str]:
    found = []
    low = html.lower()
    if "cdn.shopify.com" in low or "shopify.theme" in low:
        found.append("Shopify")
    if "/_next/static/" in low or "__next_data__" in low:
        found.append("Next.js")
    if "/_astro/" in low or 'name="generator" content="astro' in low:
        found.append("Astro")
    if "/_nuxt/" in low or "__nuxt__" in low:
        found.append("Nuxt")
    if "wp-content/" in low or "woocommerce" in low:
        found.append("WordPress/WooCommerce" if "woocommerce" in low else "WordPress")
    return found or ["Custom / Unknown"]


def infer_page_type(final_url: str, schema_types: List[str], html_low: str) -> str:
    path = urllib.parse.urlparse(final_url).path.lower()
    st_low = {s.lower() for s in schema_types}
    if path in {"", "/"}:
        return "homepage"
    if "product" in st_low or "productgroup" in st_low or "/products/" in path or "/product/" in path:
        return "pdp_product"
    if "collectionpage" in st_low or "/collections/" in path or "/category/" in path or "/categories/" in path:
        return "plp_collection"
    if "article" in st_low or "blogposting" in st_low or "/blog/" in path or "/blogs/" in path or "/posts/" in path:
        return "blog_article"
    if any(p in path for p in ["/vs-", "-vs-", "/compare", "/alternatives"]):
        return "comparison_page"
    return "general_page"


def analyze_html(final_url: str, html: str, headers: Dict[str, Any], keyword: Optional[str] = None) -> Dict[str, Any]:
    parser = SEOHTMLParser(final_url)
    parser.feed(html)

    parsed_url = urllib.parse.urlparse(final_url)
    query_params = urllib.parse.parse_qs(parsed_url.query, keep_blank_values=True)
    facet_params = [
        k for k in query_params.keys()
        if any(re.search(pat, k, re.I) for pat in FACET_PARAM_PATTERNS)
    ]

    title = re.sub(r"\s+", " ", "".join(parser.title_parts)).strip()
    meta_desc = ""
    robots_meta = []
    og_tags: Dict[str, str] = {}
    for m in parser.metas:
        name = m.get("name", "").lower()
        prop = m.get("property", "").lower()
        content = m.get("content", "").strip()
        if name == "description" and not meta_desc:
            meta_desc = content
        elif name in {"robots", "googlebot", "bingbot"} and content:
            robots_meta.append(f"{name}:{content}")
        if prop.startswith("og:") and content:
            og_tags[prop] = content

    canonical_raw = ""
    hreflangs = []
    for lk in parser.links_head:
        rel_tokens = lk.get("rel", "").lower().split()
        href = lk.get("href", "").strip()
        if "canonical" in rel_tokens and not canonical_raw:
            canonical_raw = href
        if "alternate" in rel_tokens and lk.get("hreflang"):
            hreflangs.append({
                "hreflang": lk["hreflang"].strip(),
                "href": urllib.parse.urljoin(final_url, href),
            })

    canonical_resolved = urllib.parse.urljoin(final_url, canonical_raw) if canonical_raw else None
    norm = lambda u: u.rstrip("/") if u and urllib.parse.urlparse(u).path != "/" else (u or "")
    self_canonical = bool(canonical_resolved and norm(canonical_resolved) == norm(final_url))

    all_robots_text = " ".join(robots_meta + ([headers.get("x_robots_tag")] if headers.get("x_robots_tag") else [])).lower()
    is_noindex = "noindex" in all_robots_text or "none" in all_robots_text

    # Headings
    h1s = [h["text"] for h in parser.headings if h["level"] == "h1" and h["text"]]
    h2s = [h["text"] for h in parser.headings if h["level"] == "h2" and h["text"]]
    heading_counts = {f"h{i}": sum(1 for h in parser.headings if h["level"] == f"h{i}") for i in range(1, 7)}

    # Body text & GEO answer block readiness
    main_text = re.sub(r"\s+", " ", " ".join(parser.visible_chunks)).strip()
    cjk_chars = len(re.findall(r"[\u4e00-\u9fff]", main_text))
    latin_words = len(re.findall(r"[A-Za-z0-9]+(?:['\-][A-Za-z0-9]+)*", main_text))
    effective_word_count = latin_words + cjk_chars
    first_100_words = " ".join(main_text.split()[:100])

    # Passages of 110-180 words (optimal self-contained GEO citation blocks)
    citable_paragraphs = 0
    for p in parser.paragraphs:
        pw = len(re.findall(r"[A-Za-z0-9]+", p)) + len(re.findall(r"[\u4e00-\u9fff]", p))
        if 80 <= pw <= 200 and re.search(r"\d", p):
            citable_paragraphs += 1

    # Images
    missing_alt = [img["src"] for img in parser.images if not img["has_alt_attr"] or not img["alt"]]
    legacy_format_imgs = [
        img["src"] for img in parser.images
        if re.search(r"\.(jpe?g|png)(\?|$)", img["src"], re.I)
    ]
    hero_lazy_issue = bool(parser.images and parser.images[0].get("loading") == "lazy")

    # Links & DTC storefront graph
    host = parsed_url.netloc.lower()
    internal_main = []
    internal_all = []
    external_links = []
    dtc_link_buckets = {"collections": 0, "products": 0, "blogs": 0}

    for a in parser.anchors:
        href = a["href"]
        if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
            continue
        resolved = urllib.parse.urljoin(final_url, href)
        rp = urllib.parse.urlparse(resolved)
        if rp.netloc.lower() == host:
            internal_all.append({"url": resolved, "anchor": a["anchor"], "in_chrome": a["in_chrome"]})
            if not a["in_chrome"]:
                internal_main.append({"url": resolved, "anchor": a["anchor"]})
            rpath = rp.path.lower()
            if "/collections/" in rpath or "/category/" in rpath:
                dtc_link_buckets["collections"] += 1
            elif "/products/" in rpath or "/product/" in rpath:
                dtc_link_buckets["products"] += 1
            elif "/blog" in rpath or "/posts/" in rpath:
                dtc_link_buckets["blogs"] += 1
        elif rp.scheme in {"http", "https"}:
            external_links.append({"url": resolved, "anchor": a["anchor"], "rel": a["rel"]})

    # Schema quick types
    schema_types: List[str] = []
    schema_parse_errors = 0
    for raw_ld in parser.json_ld_raw:
        try:
            data = json.loads(raw_ld)
            items = data if isinstance(data, list) else ([data] if isinstance(data, dict) else [])
            expanded = []
            for item in items:
                if isinstance(item, dict) and isinstance(item.get("@graph"), list):
                    expanded.extend(item["@graph"])
                else:
                    expanded.append(item)
            for node in expanded:
                if isinstance(node, dict) and node.get("@type"):
                    tval = node["@type"]
                    if isinstance(tval, list):
                        schema_types.extend(str(x) for x in tval)
                    else:
                        schema_types.append(str(tval))
        except Exception:
            schema_parse_errors += 1

    # Third-party script bloat check (CWV impact)
    detected_3p_apps = set()
    external_script_count = 0
    for s_url in parser.script_srcs:
        sp = urllib.parse.urlparse(s_url)
        if sp.netloc.lower() and sp.netloc.lower() != host:
            external_script_count += 1
            low_s = s_url.lower()
            for hint, label in THIRD_PARTY_SCRIPT_HINTS.items():
                if hint in low_s:
                    detected_3p_apps.add(label)

    page_type = infer_page_type(final_url, schema_types, html.lower())

    # Keyword matching if supplied
    keyword_signals = None
    if keyword:
        kw_low = keyword.strip().lower()
        in_first_100 = kw_low in first_100_words.lower()
        keyword_signals = {
            "target_keyword": keyword,
            "in_title": kw_low in title.lower(),
            "in_h1": any(kw_low in h.lower() for h in h1s),
            "in_meta_description": kw_low in meta_desc.lower(),
            "in_url_slug": kw_low.replace(" ", "-") in parsed_url.path.lower(),
            "in_first_100_words": in_first_100,
        }

    # Flag checks requiring Layer-2 LLM judgment
    llm_review_flags = [
        "Verify whether Title & H1 match search intent (transactional vs comparison vs informational)",
        "Assess E-E-A-T signals, buyer objection coverage, and product proof density",
    ]
    if page_type in {"pdp_product", "plp_collection"} and not any(
        t in {"Product", "ProductGroup", "CollectionPage", "ItemList"} for t in schema_types
    ):
        llm_review_flags.append("Storefront page missing expected Product/Collection JSON-LD — confirm if JS-injected client-side")
    if facet_params and self_canonical and not is_noindex:
        llm_review_flags.append(f"Faceted/filter URL parameters {facet_params} are indexable and self-canonical — high index bloat risk")

    return {
        "page_type_inferred": page_type,
        "platforms_detected": detect_platform(html, headers, parser.script_srcs),
        "html_lang": parser.html_lang,
        "url_analysis": {
            "path": parsed_url.path,
            "has_uppercase": any(c.isupper() for c in parsed_url.path),
            "has_underscores": "_" in parsed_url.path,
            "query_param_keys": list(query_params.keys()),
            "facet_filter_params_detected": facet_params,
        },
        "indexability": {
            "is_noindex": is_noindex,
            "robots_directives": robots_meta,
            "x_robots_tag": headers.get("x_robots_tag"),
            "canonical_url": canonical_resolved,
            "is_self_canonical": self_canonical,
            "canonical_noindex_conflict": bool(is_noindex and canonical_resolved and not self_canonical),
        },
        "tdk_and_headings": {
            "title": title,
            "title_length": len(title),
            "meta_description": meta_desc,
            "meta_description_length": len(meta_desc),
            "h1_count": len(h1s),
            "h1_values": h1s,
            "h2_count": len(h2s),
            "h2_sample": h2s[:12],
            "heading_counts": heading_counts,
        },
        "content_and_geo_signals": {
            "effective_word_count": effective_word_count,
            "paragraph_count": len(parser.paragraphs),
            "table_count": parser.table_count,
            "list_count": parser.list_count,
            "fact_rich_citable_blocks": citable_paragraphs,
            "first_100_words_preview": first_100_words[:450],
        },
        "images": {
            "total": len(parser.images),
            "missing_or_empty_alt_count": len(missing_alt),
            "missing_alt_sample": missing_alt[:8],
            "legacy_jpg_png_count": len(legacy_format_imgs),
            "first_image_lazy_loaded_cwv_risk": hero_lazy_issue,
        },
        "links": {
            "internal_total": len(internal_all),
            "internal_contextual_body": len(internal_main),
            "external_total": len(external_links),
            "dtc_storefront_links": dtc_link_buckets,
            "contextual_internal_sample": internal_main[:15],
        },
        "hreflang": {
            "count": len(hreflangs),
            "has_x_default": any(h["hreflang"].lower() == "x-default" for h in hreflangs),
            "has_self_reference": any(norm(h["href"]) == norm(final_url) for h in hreflangs),
            "entries": hreflangs[:20],
        },
        "schema_summary": {
            "json_ld_blocks": len(parser.json_ld_raw),
            "types_detected": schema_types,
            "json_parse_errors": schema_parse_errors,
        },
        "cwv_and_scripts": {
            "external_script_tags": external_script_count,
            "detected_third_party_apps": sorted(detected_3p_apps),
        },
        "social_open_graph": og_tags,
        "keyword_check": keyword_signals,
        "llm_review_required": True,
        "llm_review_prompts": llm_review_flags,
    }


def main():
    ap = argparse.ArgumentParser(description="Fetch a webpage and extract deterministic SEO/DTC/GEO signals as JSON.")
    ap.add_argument("url", help="Target page URL (https://...) or --html-file")
    ap.add_argument("--keyword", help="Primary target keyword to check placement against")
    ap.add_argument("--html-file", help="Parse a local HTML file instead of fetching over the network")
    ap.add_argument("--save-html", help="Optional file path to save raw fetched HTML (reusable by check_schema.py)")
    ap.add_argument("--allow-local", action="store_true", help="Allow localhost / private network URLs for local dev testing")
    ap.add_argument("--insecure", action="store_true", help="Skip TLS certificate verification if needed")
    ap.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    args = ap.parse_args()

    if args.html_file:
        with open(args.html_file, "r", encoding="utf-8", errors="replace") as f:
            html = f.read()
        analysis = analyze_html(args.url, html, {}, keyword=args.keyword)
        result = {
            "ok": True,
            "mode": "local_html_file",
            "final_url": args.url,
            "analysis": analysis,
        }
    else:
        fetched = fetch_with_redirects(
            args.url,
            allow_local=args.allow_local,
            insecure=args.insecure,
        )
        if not fetched.get("ok"):
            print(json.dumps(fetched, ensure_ascii=False, indent=2 if args.pretty else None))
            sys.exit(1)
        if args.save_html:
            with open(args.save_html, "w", encoding="utf-8") as out_f:
                out_f.write(fetched["html"])
        analysis = analyze_html(fetched["final_url"], fetched["html"], fetched["headers"], keyword=args.keyword)
        del fetched["html"]
        result = {**fetched, "analysis": analysis}

    print(json.dumps(result, ensure_ascii=False, indent=2 if args.pretty else None))


if __name__ == "__main__":
    main()
