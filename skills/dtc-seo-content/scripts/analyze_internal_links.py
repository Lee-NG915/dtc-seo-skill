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
100% Python 3 standard library.
"""

import argparse
import json
import os
import re
import ssl
import sys
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from html.parser import HTMLParser
from typing import Any, Dict, List, Set, Tuple

WEAK_ANCHORS = {
    "click here", "here", "read more", "learn more", "more", "link", "this", "shop now",
    "点击这里", "了解更多", "查看详情", "阅读全文", "这里", "链接",
}

MD_LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HTML_A_RE = re.compile(r'<a\s+[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', re.I | re.S)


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


def main():
    ap = argparse.ArgumentParser(description="Analyze internal link architecture & Guide->Storefront money links.")
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--dir", help="Local codebase/content directory to scan")
    group.add_argument("--url", help="Live seed URL to crawl (lightweight sample)")
    ap.add_argument("--max-pages", type=int, default=25, help="Max pages to fetch in --url mode (default: 25)")
    ap.add_argument("--insecure", action="store_true", help="Skip TLS check in --url mode")
    ap.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    args = ap.parse_args()

    if args.dir:
        routes, edges = scan_local_dir(args.dir)
        mode = "local_directory"
    else:
        routes, edges = crawl_live_site(args.url, max_pages=args.max_pages, insecure=args.insecure)
        mode = "live_crawl_sample"

    report = {"ok": True, "mode": mode, **summarize_graph(routes, edges)}
    print(json.dumps(report, ensure_ascii=False, indent=2 if args.pretty else None))


if __name__ == "__main__":
    main()
