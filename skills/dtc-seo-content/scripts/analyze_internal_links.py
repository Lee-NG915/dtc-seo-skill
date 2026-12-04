#!/usr/bin/env python3
"""
Internal Link Graph & DTC Money-Page Equity Auditor.
Works WITHOUT Google Search Console on either:
  1) A local content/codebase directory (--dir) containing .md, .mdx, .html, .astro, .tsx, .liquid files
  2) A live website (--url) by sampling pages from its sitemap or homepage links.

Identifies:
  - Orphan pages (0 contextual inbound internal links)
  - Dead-end blog/editorial pages (0 contextual links pointing to /collections/ or /products/ money pages)
  - Generic weak anchors ("click here", "read more", "了解更多")
  - Top linked hub pages vs under-linked commercial targets
Optional GSC exports add exposure/query evidence and bounded candidates; the graph
remains the only source of link existence and orphan facts.
100% Python 3 standard library.
"""

import argparse
import csv
import json
import os
import re
import ssl
import sys
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from html.parser import HTMLParser
from typing import Any, Dict, List, Optional, Set, Tuple

WEAK_ANCHORS = {
    "click here", "here", "read more", "learn more", "more", "link", "this", "shop now",
    "点击这里", "了解更多", "查看详情", "阅读全文", "这里", "链接",
}

GSC_SOURCES_PER_TARGET_LIMIT = 3
GSC_OPPORTUNITIES_TOTAL_LIMIT = 100
GSC_HIGH_EXPOSURE_IMPRESSIONS = 1000

MD_LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HTML_A_RE = re.compile(r'<a\s+[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', re.I | re.S)

QUERY_INTENT_PATTERNS = (
    ("comparison_evaluation", re.compile(
        r"\b(vs|versus|compare|comparison|alternative|alternatives|review|reviews|best|top|worth it)\b|"
        r"(对比|比较|哪个好|测评|评测|推荐|平替)", re.I,
    )),
    ("transactional_purchase", re.compile(
        r"\b(buy|shop|purchase|order|price|cost|sale|deal|discount|coupon|near me)\b|"
        r"(购买|价格|多少钱|促销|折扣|优惠)", re.I,
    )),
    ("commercial_investigation", re.compile(
        r"\b(for small|pet friendly|waterproof|modular|leather|fabric|solid wood|size|dimensions|custom|shipping|warranty)\b|"
        r"(小户型|防猫抓|真皮|实木|尺寸|怎么选|选购)", re.I,
    )),
)


class BodyLinkParser(HTMLParser):
    def __init__(self, base_url: str):
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.chrome_depth = 0
        self.ignore_depth = 0
        self._cur_href = ""
        self._in_a = False
        self._a_buf: List[str] = []
        self.links: List[Tuple[str, str, bool]] = []

    def handle_starttag(self, tag: str, attrs):
        t = tag.lower()
        amap = {k.lower(): (v or "") for k, v in attrs if k}
        if t in {"nav", "header", "footer"}:
            self.chrome_depth += 1
        elif t in {"script", "style", "noscript", "svg"}:
            self.ignore_depth += 1
        elif t == "a" and self.ignore_depth == 0 and amap.get("href"):
            self._in_a = True
            self._cur_href = amap["href"].strip()
            self._a_buf = []

    def handle_endtag(self, tag: str):
        t = tag.lower()
        if t in {"nav", "header", "footer"} and self.chrome_depth > 0:
            self.chrome_depth -= 1
        elif t in {"script", "style", "noscript", "svg"} and self.ignore_depth > 0:
            self.ignore_depth -= 1
        elif t == "a" and self._in_a:
            anchor = re.sub(r"\s+", " ", "".join(self._a_buf)).strip()
            self.links.append((self._cur_href, anchor, self.chrome_depth == 0))
            self._in_a = False

    def handle_data(self, data: str):
        if self._in_a and self.ignore_depth == 0:
            self._a_buf.append(data)


def norm_path(path_or_url: str, host: str = "") -> str:
    p = urllib.parse.urlparse(path_or_url)
    if p.scheme in {"mailto", "tel", "javascript"}:
        return ""
    if p.netloc and host and p.netloc.lower() != host.lower():
        return ""
    clean = p.path or "/"
    if clean != "/" and clean.endswith("/"):
        clean = clean[:-1]
    return clean


def classify_route(route: str) -> str:
    low = route.lower()
    if "/products/" in low or "/product/" in low:
        return "pdp_product"
    if "/collections/" in low or "/category/" in low or "/categories/" in low:
        return "plp_collection"
    if "/blog" in low or "/posts/" in low or "/articles/" in low or "/guides/" in low:
        return "blog_editorial"
    if route == "/":
        return "homepage"
    return "other_page"


def scan_local_dir(root_dir: str) -> Tuple[Set[str], List[Dict[str, Any]]]:
    exts = {".md", ".mdx", ".html", ".astro", ".tsx", ".jsx", ".liquid"}
    known_routes: Set[str] = set()
    edges: List[Dict[str, Any]] = []

    for dirpath, dirnames, filenames in os.walk(root_dir):
        dirnames[:] = [d for d in dirnames if d not in {"node_modules", ".git", ".next", "dist", "build", ".astro"}]
        for fn in filenames:
            _, ext = os.path.splitext(fn)
            if ext.lower() not in exts:
                continue
            full = os.path.join(dirpath, fn)
            rel = "/" + os.path.relpath(full, root_dir).replace("\\", "/")
            route = re.sub(r"/(index|page)\.(md|mdx|html|astro|tsx|jsx|liquid)$", "", rel)
            route = re.sub(r"\.(md|mdx|html|astro|tsx|jsx|liquid)$", "", route) or "/"
            known_routes.add(route)

            with open(full, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()

            for anchor, href in MD_LINK_RE.findall(content):
                target = norm_path(href)
                if target.startswith("/"):
                    edges.append({"from": route, "to": target, "anchor": anchor.strip(), "contextual": True})

            for href, inner in HTML_A_RE.findall(content):
                anchor = re.sub(r"<[^>]+>", "", inner).strip()
                target = norm_path(href)
                if target.startswith("/"):
                    edges.append({"from": route, "to": target, "anchor": anchor, "contextual": True})

    return known_routes, edges


def crawl_live_site(seed_url: str, max_pages: int = 25, insecure: bool = False) -> Tuple[Set[str], List[Dict[str, Any]]]:
    parsed = urllib.parse.urlparse(seed_url)
    host = parsed.netloc
    origin = f"{parsed.scheme}://{host}"
    ctx = ssl._create_unverified_context() if insecure else ssl.create_default_context()

    queue = [norm_path(seed_url, host) or "/"]
    visited: Set[str] = set()
    edges: List[Dict[str, Any]] = []

    while queue and len(visited) < max_pages:
        route = queue.pop(0)
        if route in visited:
            continue
        visited.add(route)
        full_url = origin + (route if route.startswith("/") else f"/{route}")
        try:
            req = urllib.request.Request(full_url, headers={"User-Agent": "Mozilla/5.0 (compatible; DTC-LinkGraph/1.0)"})
            with urllib.request.urlopen(req, timeout=10, context=ctx) as resp:
                if "text/html" not in resp.headers.get("Content-Type", ""):
                    continue
                html = resp.read(2 * 1024 * 1024).decode("utf-8", errors="replace")
        except Exception:
            continue

        lp = BodyLinkParser(full_url)
        lp.feed(html)
        for href, anchor, is_contextual in lp.links:
            resolved = urllib.parse.urljoin(full_url, href)
            target = norm_path(resolved, host)
            if not target or target == route:
                continue
            edges.append({"from": route, "to": target, "anchor": anchor, "contextual": is_contextual})
            if target not in visited and target not in queue and len(visited) + len(queue) < max_pages * 2:
                queue.append(target)

    return visited, edges


def summarize_graph(known_routes: Set[str], edges: List[Dict[str, Any]]) -> Dict[str, Any]:
    inbound_contextual: Counter = Counter()
    outbound_contextual: Counter = Counter()
    blog_to_money: Dict[str, int] = defaultdict(int)
    weak_anchor_hits: List[Dict[str, str]] = []

    for e in edges:
        if not e["contextual"]:
            continue
        src, dst, anc = e["from"], e["to"], e["anchor"]
        inbound_contextual[dst] += 1
        outbound_contextual[src] += 1
        if classify_route(src) == "blog_editorial" and classify_route(dst) in {"plp_collection", "pdp_product"}:
            blog_to_money[src] += 1
        if anc.lower() in WEAK_ANCHORS:
            weak_anchor_hits.append({"from": src, "to": dst, "anchor": anc})

    orphans = sorted(r for r in known_routes if r != "/" and inbound_contextual[r] == 0)
    dead_end_blogs = sorted(
        r for r in known_routes
        if classify_route(r) == "blog_editorial" and blog_to_money[r] == 0
    )
    underlinked_money_pages = sorted(
        [{"route": r, "type": classify_route(r), "contextual_inlinks": inbound_contextual[r]}
         for r in known_routes if classify_route(r) in {"plp_collection", "pdp_product"} and inbound_contextual[r] < 2],
        key=lambda x: x["contextual_inlinks"],
    )

    return {
        "pages_analyzed": len(known_routes),
        "contextual_edges_count": sum(1 for e in edges if e["contextual"]),
        "orphan_pages_zero_contextual_inlinks": orphans[:30],
        "blog_pages_missing_storefront_money_links": dead_end_blogs[:30],
        "underlinked_collections_and_products": underlinked_money_pages[:30],
        "top_hub_targets": [{"route": r, "contextual_inlinks": c} for r, c in inbound_contextual.most_common(15)],
        "weak_generic_anchors_sample": weak_anchor_hits[:20],
    }


def parse_gsc_number(value: Any) -> float:
    text = str(value or "").strip().replace(",", "").replace(" ", "")
    try:
        if text.endswith("%"):
            return float(text[:-1]) / 100.0
        return float(text or 0)
    except ValueError:
        return 0.0


def classify_link_query_intent(query: str) -> Dict[str, str]:
    for bucket, pattern in QUERY_INTENT_PATTERNS:
        match = pattern.search(query)
        if match:
            return {
                "intent_bucket": bucket,
                "intent_evidence": f"Matched {bucket} signal {match.group(0)!r}.",
            }
    return {
        "intent_bucket": "informational_research",
        "intent_evidence": "No commercial, transactional, or comparison intent signal matched.",
    }


def load_gsc_csv(path: str) -> List[Dict[str, Any]]:
    """Load a GSC page or query/page export and normalize every page to a path."""
    with open(path, "r", encoding="utf-8-sig", errors="replace", newline="") as f:
        sample = f.read(4096)
        f.seek(0)
        delimiter = "\t" if sample.count("\t") > sample.count(",") else ","
        reader = csv.reader(f, delimiter=delimiter)
        headers = next(reader, [])
        columns: Dict[str, int] = {}
        for index, header in enumerate(headers):
            name = header.strip().lower().lstrip("\ufeff")
            if "query" in name or "查询" in name:
                columns.setdefault("query", index)
            elif "page" in name or "url" in name or "页面" in name:
                columns.setdefault("page", index)
            elif "impression" in name or "展示" in name or "曝光" in name:
                columns.setdefault("impressions", index)
            elif "position" in name or "排名" in name:
                columns.setdefault("position", index)
            elif "ctr" in name or "点击率" in name:
                columns.setdefault("ctr", index)
            elif "click" in name or "点击" in name:
                columns.setdefault("clicks", index)

        if "page" not in columns:
            raise ValueError(f"GSC export {path} is missing the required Page/URL column.")

        rows: List[Dict[str, Any]] = []
        for raw in reader:
            if not raw or all(not cell.strip() for cell in raw):
                continue

            def value(column: str) -> str:
                index = columns.get(column, -1)
                return raw[index].strip() if 0 <= index < len(raw) else ""

            route = norm_path(value("page"))
            if not route:
                continue
            row: Dict[str, Any] = {
                "page": route,
                "clicks": int(parse_gsc_number(value("clicks"))),
                "impressions": int(parse_gsc_number(value("impressions"))),
                "ctr": parse_gsc_number(value("ctr")),
                "position": parse_gsc_number(value("position")),
            }
            if value("query"):
                row["query"] = value("query")
            rows.append(row)
    return rows


def build_gsc_prioritized_link_opportunities(
    known_routes: Set[str],
    edges: List[Dict[str, Any]],
    page_rows: Optional[List[Dict[str, Any]]] = None,
    query_page_rows: Optional[List[Dict[str, Any]]] = None,
) -> List[Dict[str, Any]]:
    """Join GSC evidence to graph facts without turning GSC rows into links."""
    page_rows = page_rows or []
    query_page_rows = query_page_rows or []
    page_metrics: Dict[str, Dict[str, Any]] = {}
    for row in page_rows:
        page_metrics[row["page"]] = {k: v for k, v in row.items() if k != "query"}

    queries_by_page: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for row in query_page_rows:
        queries_by_page[row["page"]].append({k: v for k, v in row.items() if k != "page"})
        if row["page"] not in page_metrics:
            page_metrics[row["page"]] = {k: v for k, v in row.items() if k not in {"page", "query"}}

    inbound_contextual: Counter = Counter()
    linked_pairs = set()
    for edge in edges:
        linked_pairs.add((edge["from"], edge["to"]))
        if edge["contextual"]:
            inbound_contextual[edge["to"]] += 1

    editorial_sources = sorted(
        route for route in known_routes if classify_route(route) == "blog_editorial"
    )
    opportunities: List[Dict[str, Any]] = []
    for target in sorted(known_routes):
        route_type = classify_route(target)
        if route_type not in {"plp_collection", "pdp_product"} or target not in page_metrics:
            continue
        inlinks = inbound_contextual[target]
        if inlinks >= 2:
            continue

        metrics = page_metrics[target]
        striking_queries: List[Dict[str, Any]] = []
        excluded_position_queries: List[Dict[str, Any]] = []
        for query in queries_by_page.get(target, []):
            if not 4 <= query["position"] <= 15:
                continue
            annotated_query = {**query, **classify_link_query_intent(query["query"])}
            if annotated_query["intent_bucket"] == "informational_research":
                excluded_position_queries.append({
                    **annotated_query,
                    "exclusion_reason": (
                        "Excluded from striking-distance priority because no commercial, "
                        "transactional, or comparison intent signal matched."
                    ),
                })
            else:
                striking_queries.append(annotated_query)
        striking_queries.sort(
            key=lambda query: (query["position"], -query["impressions"], query["query"])
        )
        excluded_position_queries.sort(
            key=lambda query: (query["position"], -query["impressions"], query["query"])
        )
        high_impression_orphan = inlinks == 0 and metrics["impressions"] >= GSC_HIGH_EXPOSURE_IMPRESSIONS
        if not striking_queries and not high_impression_orphan:
            priority = "P2"
            priority_reason = f"Commercial target has {inlinks} contextual inlinks and GSC exposure."
        else:
            priority = "P1"
            reasons = [f"{inlinks} contextual inlinks"]
            if striking_queries:
                reasons.append(f"{len(striking_queries)} query(s) in positions 4-15")
            if high_impression_orphan:
                reasons.append(f"{metrics['impressions']} impressions with zero inlinks")
            priority_reason = "; ".join(reasons) + "."

        target_evidence = {
            "route_type": route_type,
            "contextual_inlinks": inlinks,
            **metrics,
            "striking_distance_queries": striking_queries,
            "excluded_noncommercial_position_4_to_15_queries": excluded_position_queries,
        }
        sources = sorted(
            (
                source for source in editorial_sources
                if source != target
                and (source, target) not in linked_pairs
                and page_metrics.get(source, {}).get("impressions", 0) > 0
            ),
            key=lambda source: (
                -page_metrics.get(source, {}).get("impressions", 0),
                -page_metrics.get(source, {}).get("clicks", 0),
                source,
            ),
        )[:GSC_SOURCES_PER_TARGET_LIMIT]
        for source in sources:
            source_metrics = page_metrics.get(source, {})
            opportunities.append({
                "source": source,
                "target": target,
                "priority": priority,
                "priority_reason": priority_reason,
                "target_evidence": target_evidence,
                "source_evidence": {
                    "clicks": source_metrics.get("clicks", 0),
                    "impressions": source_metrics.get("impressions", 0),
                    "ctr": source_metrics.get("ctr", 0.0),
                    "position": source_metrics.get("position", 0.0),
                    "has_gsc_exposure": source_metrics.get("impressions", 0) > 0,
                },
                "requires_semantic_review": True,
                "anchor": None,
                "insertion_context": None,
            })

    priority_order = {"P1": 0, "P2": 1}
    opportunities.sort(key=lambda row: (
        priority_order[row["priority"]],
        -row["target_evidence"]["impressions"],
        -row["source_evidence"]["impressions"],
        row["target"],
        row["source"],
    ))
    return opportunities[:GSC_OPPORTUNITIES_TOTAL_LIMIT]


def main():
    ap = argparse.ArgumentParser(description="Analyze internal link architecture & Guide->Storefront money links.")
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--dir", help="Local codebase/content directory to scan")
    group.add_argument("--url", help="Live seed URL to crawl (lightweight sample)")
    ap.add_argument("--max-pages", type=int, default=25, help="Max pages to fetch in --url mode (default: 25)")
    ap.add_argument("--insecure", action="store_true", help="Skip TLS check in --url mode")
    ap.add_argument("--gsc-pages-csv", help="Optional GSC page-level CSV export")
    ap.add_argument("--gsc-query-page-csv", help="Optional GSC query-by-page CSV export")
    ap.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    args = ap.parse_args()

    if args.dir:
        routes, edges = scan_local_dir(args.dir)
        mode = "local_directory"
    else:
        routes, edges = crawl_live_site(args.url, max_pages=args.max_pages, insecure=args.insecure)
        mode = "live_crawl_sample"

    gsc_opportunities: List[Dict[str, Any]] = []
    if args.gsc_pages_csv or args.gsc_query_page_csv:
        try:
            gsc_opportunities = build_gsc_prioritized_link_opportunities(
                routes,
                edges,
                load_gsc_csv(args.gsc_pages_csv) if args.gsc_pages_csv else [],
                load_gsc_csv(args.gsc_query_page_csv) if args.gsc_query_page_csv else [],
            )
        except (OSError, ValueError) as exc:
            print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
            sys.exit(2)
    report = {
        "ok": True,
        "mode": mode,
        **summarize_graph(routes, edges),
        "gsc_prioritized_link_opportunities": gsc_opportunities,
    }
    if args.gsc_pages_csv or args.gsc_query_page_csv:
        report["gsc_prioritized_link_opportunities_limits"] = {
            "max_sources_per_target": GSC_SOURCES_PER_TARGET_LIMIT,
            "max_total_opportunities": GSC_OPPORTUNITIES_TOTAL_LIMIT,
            "zero_exposure_sources_excluded": True,
            "selection_note": (
                "Only the top exposed, unlinked editorial sources are returned. "
                "Omitted or truncated pairs are not semantic-relevance verdicts; "
                "topical fit and anchor/context remain Layer 2 work."
            ),
        }
    print(json.dumps(report, ensure_ascii=False, indent=2 if args.pretty else None))


if __name__ == "__main__":
    main()
