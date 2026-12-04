#!/usr/bin/env python3
"""
Schema.org JSON-LD & GEO Citability Auditor for DTC Storefronts and Content Blogs.
Separates:
  1) Schema.org JSON-LD parse & structural validity
  2) Google Search rich-result property completeness (Product, ProductGroup, Article, FAQPage, BreadcrumbList, Organization)
  3) Visible HTML content parity (prevents hidden/mismatched markup issues)
  4) GEO / AI Search citability readiness (answer blocks, tables, question headings, llms.txt)
100% Python 3 standard library.
"""

import argparse
import gzip
import json
import re
import ssl
import sys
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from typing import Any, Dict, List, Optional, Tuple


class SchemaAndGEOParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.json_ld_blocks: List[str] = []
        self._in_ld = False
        self._ld_buf: List[str] = []
        self.ignored = 0
        self.visible_parts: List[str] = []
        self.headings: List[Tuple[str, str]] = []
        self._cur_h: Optional[str] = None
        self._h_buf: List[str] = []
        self.paragraphs: List[str] = []
        self._in_p = False
        self._p_buf: List[str] = []
        self.tables = 0
        self.dl_lists = 0

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]):
        t = tag.lower()
        amap = {k.lower(): (v or "") for k, v in attrs if k}
        if t == "script":
            if "application/ld+json" in amap.get("type", "").lower():
                self._in_ld = True
                self._ld_buf = []
            self.ignored += 1
        elif t in {"style", "noscript", "svg", "template"}:
            self.ignored += 1
        elif self.ignored == 0:
            if t in {"h1", "h2", "h3", "h4"}:
                self._cur_h = t
                self._h_buf = []
            elif t == "p":
                self._in_p = True
                self._p_buf = []
            elif t == "table":
                self.tables += 1
            elif t == "dl":
                self.dl_lists += 1

    def handle_endtag(self, tag: str):
        t = tag.lower()
        if t == "script":
            if self._in_ld:
                raw = "".join(self._ld_buf).strip()
                if raw:
                    self.json_ld_blocks.append(raw)
                self._in_ld = False
            if self.ignored > 0:
                self.ignored -= 1
        elif t in {"style", "noscript", "svg", "template"}:
            if self.ignored > 0:
                self.ignored -= 1
        elif self.ignored == 0:
            if self._cur_h == t:
                txt = re.sub(r"\s+", " ", "".join(self._h_buf)).strip()
                if txt:
                    self.headings.append((t, txt))
                self._cur_h = None
            elif t == "p" and self._in_p:
                ptxt = re.sub(r"\s+", " ", "".join(self._p_buf)).strip()
                if ptxt:
                    self.paragraphs.append(ptxt)
                self._in_p = False

    def handle_data(self, data: str):
        if self._in_ld:
            self._ld_buf.append(data)
        elif self.ignored == 0:
            if self._cur_h:
                self._h_buf.append(data)
            if self._in_p:
                self._p_buf.append(data)
            s = data.strip()
            if s:
                self.visible_parts.append(s)


def fetch_html(url: str, insecure: bool = False) -> Tuple[int, str]:
    ctx = ssl._create_unverified_context() if insecure else ssl.create_default_context()
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; DTC-SEO-SchemaCheck/1.0)",
            "Accept-Encoding": "gzip, identity",
        },
    )
    last_err: Optional[Exception] = None
    for attempt in range(2):
        try:
            with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
                raw = resp.read(4 * 1024 * 1024)
                if resp.headers.get("Content-Encoding", "").lower() == "gzip" or raw[:2] == b"\x1f\x8b":
                    try:
                        raw = gzip.decompress(raw)
                    except Exception:
                        pass
                return resp.getcode(), raw.decode("utf-8", errors="replace")
        except Exception as err:
            last_err = err
            if attempt == 0:
                import time
                time.sleep(0.35)
    raise last_err  # type: ignore[misc]


def flatten_nodes(data: Any) -> List[Dict[str, Any]]:
    nodes: List[Dict[str, Any]] = []
    if isinstance(data, list):
        for item in data:
            nodes.extend(flatten_nodes(item))
    elif isinstance(data, dict):
        if isinstance(data.get("@graph"), list):
            nodes.extend(flatten_nodes(data["@graph"]))
        else:
            nodes.append(data)
    return nodes


def normalize_types(node: Dict[str, Any]) -> List[str]:
    t = node.get("@type")
    if isinstance(t, list):
        return [str(x).split("/")[-1] for x in t]
    if isinstance(t, str):
        return [t.split("/")[-1]]
    return []


def audit_entity_graph(nodes: List[Dict[str, Any]], target: str) -> Dict[str, Any]:
    definitions: Dict[str, List[Dict[str, Any]]] = {}
    references: Dict[str, set] = {}
    entity_counts: Dict[str, int] = {}

    def collect_references(value: Any, source_id: str):
        if isinstance(value, dict):
            reference_id = value.get("@id")
            if set(value) == {"@id"} and isinstance(reference_id, str) and reference_id:
                resolved_id = urllib.parse.urljoin(target, reference_id)
                target_parts = urllib.parse.urlsplit(target)
                reference_parts = urllib.parse.urlsplit(resolved_id)
                if (reference_parts.scheme, reference_parts.netloc) == (
                    target_parts.scheme,
                    target_parts.netloc,
                ):
                    references.setdefault(resolved_id, set()).add(source_id)
                return
            for child in value.values():
                collect_references(child, source_id)
        elif isinstance(value, list):
            for child in value:
                collect_references(child, source_id)

    for node in nodes:
        for entity_type in normalize_types(node):
            entity_counts[entity_type] = entity_counts.get(entity_type, 0) + 1
        node_id = node.get("@id")
        if isinstance(node_id, str) and node_id:
            resolved_id = urllib.parse.urljoin(target, node_id)
            definitions.setdefault(resolved_id, []).append(node)
        source_id = urllib.parse.urljoin(target, node_id) if isinstance(node_id, str) else target
        collect_references(node, source_id)

    duplicates = []
    conflicts = []
    for node_id, matching_nodes in definitions.items():
        serialized_definitions: Dict[str, int] = {}
        for node in matching_nodes:
            serialized = json.dumps(node, sort_keys=True, ensure_ascii=False)
            serialized_definitions[serialized] = serialized_definitions.get(serialized, 0) + 1
        for definition_count in serialized_definitions.values():
            if definition_count > 1:
                duplicates.append({"@id": node_id, "definition_count": definition_count})

        conflicting_fields = set()
        for field in ("@type", "name", "url", "logo", "sameAs"):
            values = {
                json.dumps(node[field], sort_keys=True, ensure_ascii=False)
                for node in matching_nodes
                if field in node
            }
            if len(values) > 1:
                conflicting_fields.add(field)
        if conflicting_fields:
            conflicts.append({
                "@id": node_id,
                "conflicting_fields": sorted(conflicting_fields),
            })

    unresolved = [
        {"@id": reference_id, "referenced_by": sorted(sources)}
        for reference_id, sources in references.items()
        if reference_id not in definitions
    ]

    return {
        "ids_defined": sorted(definitions),
        "duplicate_id_definitions": sorted(duplicates, key=lambda item: item["@id"]),
        "conflicting_id_definitions": conflicts,
        "unresolved_internal_references": sorted(unresolved, key=lambda item: item["@id"]),
        "site_wide_entity_counts": dict(sorted(entity_counts.items())),
    }


def validate_node(node: Dict[str, Any], visible_low: str) -> Dict[str, Any]:
    types = normalize_types(node)
    primary = types[0] if types else "Unknown"
    missing_required: List[str] = []
    missing_recommended: List[str] = []
    parity_warnings: List[str] = []
    eligibility_notes: List[str] = []

    if primary in {"Product", "ProductGroup"}:
        for req in ["name", "image"]:
            if not node.get(req):
                missing_required.append(req)
        if primary == "Product" and not node.get("offers"):
            missing_required.append("offers")
        if primary == "ProductGroup" and not node.get("hasVariant"):
            missing_required.append("hasVariant")
        for rec in ["description", "brand", "sku", "aggregateRating"]:
            if not node.get(rec):
                missing_recommended.append(rec)

        offers = node.get("offers")
        offer_list = offers if isinstance(offers, list) else ([offers] if isinstance(offers, dict) else [])
        for off in offer_list[:3]:
            if isinstance(off, dict):
                for oreq in ["priceCurrency", "availability"]:
                    if not off.get(oreq) and oreq not in missing_required:
                        missing_required.append(f"offers.{oreq}")
                if off.get("price") is None and off.get("lowPrice") is None:
                    missing_required.append("offers.price_or_lowPrice")
                for orec in ["shippingDetails", "hasMerchantReturnPolicy", "priceValidUntil", "url"]:
                    if not off.get(orec) and f"offers.{orec}" not in missing_recommended:
                        missing_recommended.append(f"offers.{orec}")
                price_str = str(off.get("price") or off.get("lowPrice") or "").strip()
                if price_str and price_str not in visible_low:
                    parity_warnings.append(f"Offer price '{price_str}' not detected in static visible HTML (verify SSR/CSR parity)")

        prod_name = str(node.get("name", "")).strip()
        if prod_name and prod_name.lower()[:30] not in visible_low:
            parity_warnings.append(f"Product name '{prod_name[:40]}' not found verbatim in static visible text")

    elif primary in {"Article", "BlogPosting", "NewsArticle"}:
        for req in ["headline", "author", "datePublished"]:
            if not node.get(req):
                missing_required.append(req)
        for rec in ["dateModified", "image", "publisher", "description"]:
            if not node.get(rec):
                missing_recommended.append(rec)

    elif primary == "FAQPage":
        entities = node.get("mainEntity")
        if not entities or not isinstance(entities, list):
            missing_required.append("mainEntity (non-empty Question array)")
        else:
            for idx, qnode in enumerate(entities[:10]):
                if isinstance(qnode, dict):
                    qname = str(qnode.get("name", "")).strip()
                    if not qname:
                        missing_required.append(f"mainEntity[{idx}].name")
                    elif qname.lower()[:25] not in visible_low:
                        parity_warnings.append(f"FAQ question '{qname[:40]}...' not visible in static HTML")
                    ans = qnode.get("acceptedAnswer")
                    if not isinstance(ans, dict) or not ans.get("text"):
                        missing_required.append(f"mainEntity[{idx}].acceptedAnswer.text")
        eligibility_notes.append(
            "Google restricts FAQPage rich results primarily to authoritative government/health sites, "
            "but structured Q&A remains valuable for visible buyer objection handling and AI/GEO extraction."
        )

    elif primary == "BreadcrumbList":
        if not node.get("itemListElement"):
            missing_required.append("itemListElement")

    elif primary == "Organization":
        for rec in ["name", "url", "logo", "sameAs", "contactPoint"]:
            if not node.get(rec):
                missing_recommended.append(rec)

    status = "fail" if missing_required else ("warn" if (missing_recommended or parity_warnings) else "pass")
    return {
        "types": types,
        "status": status,
        "missing_required": missing_required,
        "missing_recommended": missing_recommended,
        "visible_parity_warnings": parity_warnings,
        "platform_eligibility_notes": eligibility_notes,
    }


def evaluate_geo_citability(parser: SchemaAndGEOParser) -> Dict[str, Any]:
    question_headings = [
        txt for _, txt in parser.headings
        if txt.endswith("?") or txt.endswith("？") or re.match(
            r"^(how|what|which|why|when|can|should|is|are|does|如何|怎么|为什么|哪个|是否|多大)\b", txt, re.I
        )
    ]
    fact_blocks = []
    for p in parser.paragraphs:
        wcount = len(re.findall(r"[A-Za-z0-9]+", p)) + len(re.findall(r"[\u4e00-\u9fff]", p))
        has_quant = bool(re.search(r"(\d+\s*(cm|mm|in|inch|lb|kg|%|days|years|hours|\$|€|£|¥|元)|[0-9]{2,})", p, re.I))
        if 70 <= wcount <= 190 and has_quant:
            fact_blocks.append({"word_count": wcount, "preview": p[:140] + ("..." if len(p) > 140 else "")})

    return {
        "self_contained_fact_blocks_count": len(fact_blocks),
        "fact_block_samples": fact_blocks[:4],
        "question_headings_count": len(question_headings),
        "question_headings_sample": question_headings[:8],
        "comparison_or_spec_tables": parser.tables,
        "definition_lists": parser.dl_lists,
        "guidance": (
            "Strong GEO pages pair clear question/decision headings with self-contained 80-180 word "
            "fact-backed passages (dimensions, materials, test metrics, shipping/return terms) and HTML comparison/spec tables."
        ),
    }


def main():
    ap = argparse.ArgumentParser(description="Validate JSON-LD structured data, visible HTML parity, and GEO citability.")
    ap.add_argument("target", help="Page URL (https://...) or path when --html-file is used")
    ap.add_argument("--html-file", help="Read HTML from local file instead of network")
    ap.add_argument("--insecure", action="store_true", help="Skip TLS verification")
    ap.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    args = ap.parse_args()

    if args.html_file:
        with open(args.html_file, "r", encoding="utf-8", errors="replace") as f:
            html_text = f.read()
    else:
        try:
            _, html_text = fetch_html(args.target, insecure=args.insecure)
        except Exception as exc:
            print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
            sys.exit(1)

    parser = SchemaAndGEOParser()
    parser.feed(html_text)
    visible_low = " ".join(parser.visible_parts).lower()

    syntax_errors = []
    validated_nodes = []
    graph_nodes = []
    for i, raw in enumerate(parser.json_ld_blocks):
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError as err:
            syntax_errors.append({"block_index": i, "error": str(err), "snippet": raw[:180]})
            continue
        for node in flatten_nodes(parsed):
            graph_nodes.append(node)
            validated_nodes.append(validate_node(node, visible_low))

    out = {
        "ok": True,
        "target": args.target,
        "json_ld_blocks_found": len(parser.json_ld_blocks),
        "syntax_errors": syntax_errors,
        "validated_entities": validated_nodes,
        "entity_graph_audit": audit_entity_graph(graph_nodes, args.target),
        "geo_citability_signals": evaluate_geo_citability(parser),
        "layer_distinction_note": (
            "Valid JSON-LD syntax != Google rich-result eligibility != guaranteed SERP display. "
            "Verify live rendering in Google Rich Results Test when structured data is injected via JS."
        ),
    }
    print(json.dumps(out, ensure_ascii=False, indent=2 if args.pretty else None))


if __name__ == "__main__":
    main()
