#!/usr/bin/env python3
"""
Site-level technical SEO, AI crawler matrix, Sitemap URL Inventory, and 9-Point URL Indexability Auditor.
Uses 100% Python 3 standard library.
"""

import argparse
import gzip
import json
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Tuple

from fetch_page import analyze_html, fetch_with_redirects

# Distinct Search/Citation bots vs Foundation Model Training bots
AI_CRAWLERS = {
    "search_and_citation_bots": [
        ("OAI-SearchBot", "ChatGPT Search surfacing & citations"),
        ("PerplexityBot", "Perplexity AI search index & citations"),
        ("Claude-SearchBot", "Claude web search citations"),
        ("DuckAssistBot", "DuckDuckGo AI answers"),
        ("Applebot", "Apple Search / Siri"),
    ],
    "training_and_extended_bots": [
        ("GPTBot", "OpenAI model training"),
        ("ClaudeBot", "Anthropic model training"),
        ("Google-Extended", "Gemini / Vertex training opt-out control"),
        ("Applebot-Extended", "Apple Intelligence training control"),
        ("CCBot", "Common Crawl open dataset"),
        ("Meta-ExternalAgent", "Meta AI crawling"),
        ("Bytespider", "ByteDance crawler"),
        ("Amazonbot", "Amazon Alexa / shopping crawler"),
    ],
    "search_engine_bots": [
        ("Googlebot", "Google Search core index & AI Overviews"),
        ("Bingbot", "Bing Search & Copilot grounding"),
    ],
}


def parse_robots_txt(text: str) -> Dict[str, Any]:
    groups: Dict[str, Dict[str, List[str]]] = defaultdict(lambda: {"allow": [], "disallow": []})
    sitemaps: List[str] = []
    current_agents: List[str] = []
    seen_rule_in_group = False

    for raw_line in text.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        field, val = [x.strip() for x in line.split(":", 1)]
        fl = field.lower()
        if fl == "user-agent":
            if seen_rule_in_group:
                current_agents = []
                seen_rule_in_group = False
            current_agents.append(val.lower())
        elif fl in {"allow", "disallow"}:
            seen_rule_in_group = True
            for ag in current_agents or ["*"]:
                groups[ag][fl].append(val)
        elif fl == "sitemap" and val:
            sitemaps.append(val)

    return {"groups": dict(groups), "sitemaps": sitemaps}


def evaluate_bot_access(groups: Dict[str, Dict[str, List[str]]], bot_name: str, test_path: str = "/") -> str:
    bot_key = bot_name.lower()
    applicable = groups.get(bot_key) or groups.get("*")
    if not applicable:
        return "allowed_implicit"

    best_len = -1
    decision = "allowed"
    for rule_path in applicable.get("disallow", []):
        if not rule_path:
            continue
        if test_path.startswith(rule_path) and len(rule_path) > best_len:
            best_len = len(rule_path)
            decision = "blocked" if bot_key in groups else "blocked_by_wildcard"
    for rule_path in applicable.get("allow", []):
        if not rule_path:
            continue
        if test_path.startswith(rule_path) and len(rule_path) >= best_len:
            best_len = len(rule_path)
            decision = "allowed_explicit" if bot_key in groups else "allowed_by_wildcard"
    return decision


def fetch_raw_text_or_xml(url: str, allow_local: bool = False, insecure: bool = False) -> Tuple[int, str]:
    res = fetch_with_redirects(url, allow_local=allow_local, insecure=insecure)
    if not res.get("ok"):
        return 0, ""
    return res["status_code"], res["html"]


def parse_sitemap_urls(
    sitemap_url: str,
    max_child_sitemaps: int = 8,
    max_urls: int = 5000,
    allow_local: bool = False,
    insecure: bool = False,
) -> Dict[str, Any]:
    visited_sitemaps: List[str] = []
    urls_collected: List[Dict[str, Optional[str]]] = []
    errors: List[str] = []

    def _load(sm_url: str, depth: int = 0):
        if len(visited_sitemaps) >= max_child_sitemaps + 1 or len(urls_collected) >= max_urls:
            return
        visited_sitemaps.append(sm_url)
        status, content = fetch_raw_text_or_xml(sm_url, allow_local=allow_local, insecure=insecure)
        if status != 200 or not content.strip():
            errors.append(f"{sm_url} -> HTTP {status}")
            return
        try:
            xml_clean = re.sub(r'\sxmlns="[^"]+"', "", content, count=1)
            root = ET.fromstring(xml_clean.encode("utf-8", errors="ignore"))
        except Exception as exc:
            errors.append(f"{sm_url} -> XML parse error: {exc}")
            return

        tag = root.tag.split("}")[-1].lower()
        if tag == "sitemapindex" and depth == 0:
            locs = [el.text.strip() for el in root.findall(".//sitemap/loc") if el.text]
            for child_loc in locs[:max_child_sitemaps]:
                _load(child_loc, depth + 1)
        elif tag == "urlset":
            for url_el in root.findall(".//url"):
                loc_el = url_el.find("loc")
                lastmod_el = url_el.find("lastmod")
                if loc_el is not None and loc_el.text:
                    urls_collected.append({
                        "loc": loc_el.text.strip(),
                        "lastmod": lastmod_el.text.strip() if (lastmod_el is not None and lastmod_el.text) else None,
                    })
                    if len(urls_collected) >= max_urls:
                        break

    _load(sitemap_url)

    # Build Sitemap URL Inventory by directory
    dir_counts: Counter = Counter()
    dir_examples: Dict[str, str] = {}
    with_lastmod = 0
    for item in urls_collected:
        loc = item["loc"] or ""
        if item.get("lastmod"):
            with_lastmod += 1
        p = urllib.parse.urlparse(loc).path
        parts = [seg for seg in p.split("/") if seg]
        if not parts:
            bucket = "/"
        elif len(parts) >= 2 and re.match(r"^[a-z]{2}(-[a-z]{2})?$", parts[0], re.I):
            bucket = f"/{parts[0]}/{parts[1]}/"
        else:
            bucket = f"/{parts[0]}/" if len(parts) > 1 or p.endswith("/") else "/ (root-slug)"
        dir_counts[bucket] += 1
        if bucket not in dir_examples:
            dir_examples[bucket] = loc

    inventory = []
    for directory, count in dir_counts.most_common(20):
        low_d = directory.lower()
        if "product" in low_d:
            ptype = "PDP / Product Pages"
        elif "collection" in low_d or "categor" in low_d:
            ptype = "PLP / Collection Pages"
        elif "blog" in low_d or "post" in low_d or "article" in low_d:
            ptype = "Blog / Editorial Pages"
        elif "page" in low_d:
            ptype = "Static / Trust Pages"
        else:
            ptype = "Other / Localized Routes"
        inventory.append({
            "directory": directory,
            "url_count": count,
            "page_type_guess": ptype,
            "example_url": dir_examples[directory],
        })

    return {
        "sitemaps_fetched": visited_sitemaps,
        "total_urls_sampled": len(urls_collected),
        "lastmod_coverage_ratio": round(with_lastmod / len(urls_collected), 3) if urls_collected else 0.0,
        "directory_inventory": inventory,
        "errors": errors,
        "_raw_urls": [u["loc"] for u in urls_collected if u.get("loc")],
        "_lastmod_map": {u["loc"]: u.get("lastmod") for u in urls_collected if u.get("loc")},
    }


def run_nine_point_index_check(
    urls: List[str],
    robots_groups: Dict[str, Any],
    sitemap_set: set,
    lastmod_map: Dict[str, Optional[str]],
    allow_local: bool = False,
    insecure: bool = False,
) -> List[Dict[str, Any]]:
    results = []
    for u in urls:
        fetched = fetch_with_redirects(u, allow_local=allow_local, insecure=insecure)
        if not fetched.get("ok"):
            results.append({"url": u, "verdict": "CRITICAL", "error": fetched.get("error")})
            continue
        parsed_u = urllib.parse.urlparse(fetched["final_url"])
        bot_access = evaluate_bot_access(robots_groups, "Googlebot", parsed_u.path or "/")
        analysis = analyze_html(fetched["final_url"], fetched["html"], fetched["headers"])
        idx = analysis["indexability"]
        in_sitemap = u in sitemap_set or fetched["final_url"] in sitemap_set
        words = analysis["content_and_geo_signals"]["effective_word_count"]

        blockers = []
        warnings = []
        if fetched["status_code"] != 200:
            blockers.append(f"HTTP {fetched['status_code']}")
        if fetched["redirect_hops"] >= 2:
            warnings.append(f"Redirect chain ({fetched['redirect_hops']} hops)")
        elif fetched["redirect_hops"] == 1 and u in sitemap_set:
            warnings.append("Redirecting URL listed in sitemap")
        if "blocked" in bot_access:
            blockers.append(f"robots.txt blocks Googlebot ({bot_access})")
        if idx["is_noindex"]:
            blockers.append(f"Noindex directive ({idx['robots_directives'] or idx['x_robots_tag']})")
        if not idx["canonical_url"]:
            warnings.append("Missing canonical tag")
        elif not idx["is_self_canonical"]:
            blockers.append(f"Canonical points elsewhere -> {idx['canonical_url']}")
        if not in_sitemap and sitemap_set:
            warnings.append("Absent from sampled XML sitemap")
        if words < 80:
            warnings.append(f"Thin visible text ({words} words) — soft-404 or CSR-only risk")
        if analysis["tdk_and_headings"]["h1_count"] == 0:
            warnings.append("Missing H1 tag")

        verdict = "BLOCKED" if blockers else ("NEEDS_ATTENTION" if warnings else "INDEX_READY")
        results.append({
            "url": u,
            "final_url": fetched["final_url"],
            "verdict": verdict,
            "points": {
                "1_http_status": fetched["status_code"],
                "2_redirect_hops": fetched["redirect_hops"],
                "3_robots_txt_googlebot": bot_access,
                "4_noindex_directive": idx["is_noindex"],
                "5_self_canonical": idx["is_self_canonical"],
                "6_in_sitemap": in_sitemap,
                "7_sitemap_lastmod": lastmod_map.get(u) or lastmod_map.get(fetched["final_url"]),
                "8_visible_word_count": words,
                "9_internal_contextual_links_out": analysis["links"]["internal_contextual_body"],
            },
            "blockers": blockers,
            "warnings": warnings,
        })
    return results


def main():
    ap = argparse.ArgumentParser(description="Audit site-level robots.txt, AI crawlers, Sitemap URL Inventory, 404 behavior, and 9-point URL indexability.")
    ap.add_argument("site_url", help="Root or page URL of the target website (https://example.com)")
    ap.add_argument("--urls", help="Comma-separated list of specific URLs for 9-point indexability check")
    ap.add_argument("--sample-sitemap", type=int, default=5, help="Sample up to N URLs across sitemap directories for 9-point check (default: 5)")
    ap.add_argument("--allow-local", action="store_true", help="Allow localhost / private IPs")
    ap.add_argument("--insecure", action="store_true", help="Skip TLS verification")
    ap.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    args = ap.parse_args()

    parsed = urllib.parse.urlparse(args.site_url)
    origin = f"{parsed.scheme}://{parsed.netloc}"
    path_segments = [s for s in parsed.path.split("/") if s]
    base_prefix = f"{origin}/{path_segments[0]}" if path_segments else origin

    # 1. robots.txt + AI crawler matrix (check origin root first, fallback to subpath site root e.g. GitHub Pages)
    robots_url = f"{origin}/robots.txt"
    r_status, r_text = fetch_raw_text_or_xml(robots_url, allow_local=args.allow_local, insecure=args.insecure)
    if r_status != 200 and base_prefix != origin:
        sub_robots_url = f"{base_prefix}/robots.txt"
        sr_status, sr_text = fetch_raw_text_or_xml(sub_robots_url, allow_local=args.allow_local, insecure=args.insecure)
        if sr_status == 200:
            robots_url, r_status, r_text = sub_robots_url, sr_status, sr_text
    robots_parsed = parse_robots_txt(r_text) if r_status == 200 else {"groups": {}, "sitemaps": []}

    crawler_matrix: Dict[str, List[Dict[str, str]]] = {}
    for category, bots in AI_CRAWLERS.items():
        crawler_matrix[category] = [
            {
                "bot": bot,
                "purpose": desc,
                "status": evaluate_bot_access(robots_parsed["groups"], bot) if r_status == 200 else "robots_missing_allowed",
            }
            for bot, desc in bots
        ]

    # 2. Sitemap inventory (support both root sitemap and subpath sitemap like /cBlog/sitemap.xml)
    candidate_sitemaps = list(robots_parsed["sitemaps"])
    if not candidate_sitemaps:
        if base_prefix != origin:
            candidate_sitemaps.append(f"{base_prefix}/sitemap.xml")
        candidate_sitemaps.append(f"{origin}/sitemap.xml")
    sitemap_report = parse_sitemap_urls(
        candidate_sitemaps[0],
        allow_local=args.allow_local,
        insecure=args.insecure,
    )
    if sitemap_report["total_urls_sampled"] == 0 and len(candidate_sitemaps) > 1:
        sitemap_report = parse_sitemap_urls(
            candidate_sitemaps[1],
            allow_local=args.allow_local,
            insecure=args.insecure,
        )

    # 3. 404 / Soft-404 handling check
    probe_404_url = f"{base_prefix}/dtc-seo-nonexistent-404-probe-987123"
    probe_res = fetch_with_redirects(probe_404_url, allow_local=args.allow_local, insecure=args.insecure)
    if probe_res.get("ok"):
        sc_404 = probe_res["status_code"]
        if sc_404 in {404, 410}:
            handling_404 = {"status": "pass", "detail": f"Returns proper HTTP {sc_404}"}
        elif probe_res["redirect_hops"] > 0 and urllib.parse.urlparse(probe_res["final_url"]).path in {"", "/"}:
            handling_404 = {"status": "fail", "detail": "Redirects nonexistent URLs to homepage (causes soft-404 issues)"}
        elif sc_404 == 200:
            handling_404 = {"status": "fail", "detail": "Returns HTTP 200 for nonexistent URLs (Soft-404 trap)"}
        else:
            handling_404 = {"status": "warn", "detail": f"Unexpected HTTP {sc_404}"}
    else:
        handling_404 = {"status": "unknown", "detail": probe_res.get("error")}

    # 4. llms.txt check (informational agent-readability signal, never treated as Google ranking factor)
    llms_status, llms_body = fetch_raw_text_or_xml(f"{base_prefix}/llms.txt", allow_local=args.allow_local, insecure=args.insecure)
    if llms_status != 200 and base_prefix != origin:
        llms_status, llms_body = fetch_raw_text_or_xml(f"{origin}/llms.txt", allow_local=args.allow_local, insecure=args.insecure)
    llms_txt_info = {
        "exists": llms_status == 200 and len(llms_body.strip()) > 20 and "<html" not in llms_body[:200].lower(),
        "http_status": llms_status,
        "note": "Optional agent-readability index; Google states llms.txt has no Google Search ranking effect.",
    }

    # 5. 9-Point URL Indexability check
    raw_sitemap_urls = sitemap_report.pop("_raw_urls", [])
    lastmod_map = sitemap_report.pop("_lastmod_map", {})
    sitemap_set = set(raw_sitemap_urls)

    target_urls: List[str] = []
    if args.urls:
        target_urls = [u.strip() for u in args.urls.split(",") if u.strip()]
    else:
        target_urls.append(args.site_url)
        for inv in sitemap_report["directory_inventory"]:
            if len(target_urls) >= max(1, args.sample_sitemap):
                break
            ex = inv["example_url"]
            if ex not in target_urls:
                target_urls.append(ex)

    nine_point_results = run_nine_point_index_check(
        target_urls,
        robots_parsed["groups"],
        sitemap_set,
        lastmod_map,
        allow_local=args.allow_local,
        insecure=args.insecure,
    )

    output = {
        "origin": origin,
        "robots_txt": {
            "url": robots_url,
            "http_status": r_status,
            "sitemaps_declared": robots_parsed["sitemaps"],
        },
        "crawler_access_matrix": crawler_matrix,
        "not_found_404_handling": handling_404,
        "llms_txt": llms_txt_info,
        "sitemap_inventory": sitemap_report,
        "nine_point_index_audit": nine_point_results,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2 if args.pretty else None))


if __name__ == "__main__":
    main()
