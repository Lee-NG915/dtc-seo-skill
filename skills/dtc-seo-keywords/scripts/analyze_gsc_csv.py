#!/usr/bin/env python3
"""
Google Search Console (GSC) CSV/TSV deterministic analyzer for DTC Storefront SEO.
Finds Quick Wins (pos 3-12), Striking Distance (pos 13-20), and exact-query
URL coexistence candidates, with explicit intent and AI-resistance hypotheses.
100% Python 3 standard library.
"""

import argparse
import csv
import json
import os
import re
import sys
import urllib.parse
from collections import defaultdict
from typing import Any, Dict, List, Optional, Tuple

# Conservative non-branded organic CTR benchmark curve by rounded position
CTR_BENCHMARK = {
    1: 0.28, 2: 0.15, 3: 0.10, 4: 0.07, 5: 0.055,
    6: 0.042, 7: 0.034, 8: 0.028, 9: 0.024, 10: 0.020,
    11: 0.015, 12: 0.012,
}

BUSINESS_PRIORITY_RANK = {
    "deprioritized": 0,
    "low": 1,
    "medium": 2,
    "high": 3,
}

CTR_BELOW_REFERENCE_RANK = {
    True: 2,
    False: 1,
    None: 0,
}

BUSINESS_INTENT_BUCKETS = {
    "transactional_purchase",
    "commercial_investigation",
    "comparison_evaluation",
}

COMMERCIAL_DECISION_PATTERNS = re.compile(
    r"\b(buy|shop|price|cost|sale|deal|discount|coupon|best|top|vs|versus|compare|comparison|"
    r"review|reviews|worth it|alternative|alternatives|for small|pet friendly|waterproof|"
    r"modular|leather|fabric|solid wood|size|dimensions|custom|near me|shipping|warranty)\b|"
    r"(购买|价格|多少钱|推荐|测评|评测|对比|哪个好|平替|尺寸|小户型|防猫抓|真皮|实木|怎么选|选购)",
    re.I,
)

AI_ZERO_CLICK_RISK_PATTERNS = re.compile(
    r"^(what is|what are|define|definition of|meaning of|who invented|when was|history of|"
    r"how many inches in|convert\b)|"
    r"(什么是|是什么意思|的定义|历史起源|换算)",
    re.I,
)

STOP_SLUG_TOKENS = {
    "the", "and", "for", "with", "from", "best", "guide", "how", "to", "in", "of", "on",
    "collections", "collection", "products", "product", "blogs", "blog", "pages", "page",
    "news", "post", "posts", "en", "us", "au", "uk", "ca", "www",
}


def parse_number(val: str) -> float:
    if val is None:
        return 0.0
    s = str(val).strip().replace(",", "").replace(" ", "")
    if s.endswith("%"):
        try:
            return float(s[:-1]) / 100.0
        except ValueError:
            return 0.0
    try:
        return float(s)
    except ValueError:
        return 0.0


def map_columns(headers: List[str]) -> Dict[str, int]:
    mapping: Dict[str, int] = {}
    for idx, raw_h in enumerate(headers):
        h = raw_h.strip().lower().lstrip("\ufeff")
        if any(k in h for k in ["query", "queries", "查询", "搜尋字詞", "requête"]):
            mapping.setdefault("query", idx)
        elif any(k in h for k in ["page", "url", "网页", "網頁", "页面"]):
            mapping.setdefault("page", idx)
        elif any(k in h for k in ["click", "点击", "點擊", "clics"]) and "ctr" not in h and "率" not in h:
            mapping.setdefault("clicks", idx)
        elif any(k in h for k in ["impression", "展示", "曝光"]):
            mapping.setdefault("impressions", idx)
        elif any(k in h for k in ["ctr", "点击率", "點擊率", "taux"]):
            mapping.setdefault("ctr", idx)
        elif any(k in h for k in ["position", "排名"]):
            mapping.setdefault("position", idx)
        elif any(k in h for k in ["device", "设备", "裝置"]):
            mapping.setdefault("device", idx)
        elif any(k in h for k in ["country", "国家", "國家"]):
            mapping.setdefault("country", idx)
    return mapping


def classify_query_intent(query: str) -> Dict[str, Any]:
    q = query.strip()
    is_commercial = bool(COMMERCIAL_DECISION_PATTERNS.search(q))
    is_zero_click_risk = bool(AI_ZERO_CLICK_RISK_PATTERNS.search(q)) and not is_commercial
    if re.search(r"\b(vs|versus|compare|alternative|平替|对比|哪个好)\b", q, re.I):
        bucket = "comparison_evaluation"
    elif re.search(r"\b(buy|shop|price|sale|discount|购买|价格|多少钱)\b", q, re.I):
        bucket = "transactional_purchase"
    elif is_commercial:
        bucket = "commercial_investigation"
    elif is_zero_click_risk:
        bucket = "informational_zero_click_risk"
    else:
        bucket = "informational_research"
    if is_zero_click_risk:
        resistance_hypothesis = "low"
        resistance_basis = "definition_or_simple_fact_query_pattern"
    elif is_commercial:
        resistance_hypothesis = "high"
        resistance_basis = "commercial_or_decision_query_pattern"
    else:
        resistance_hypothesis = "unknown"
        resistance_basis = "insufficient_evidence_from_query_text"
    return {
        "intent_bucket": bucket,
        "ai_click_resistance_hypothesis": resistance_hypothesis,
        "ai_resistance_basis": resistance_basis,
    }


def business_priority_for_intent(intent_bucket: str) -> str:
    if intent_bucket in BUSINESS_INTENT_BUCKETS:
        return "high"
    if intent_bucket == "informational_zero_click_risk":
        return "deprioritized"
    if intent_bucket == "informational_research":
        return "medium"
    return "low"


def load_rows(csv_path: str) -> Tuple[Dict[str, int], List[Dict[str, Any]]]:
    with open(csv_path, "r", encoding="utf-8-sig", errors="replace") as f:
        sample = f.read(4096)
        f.seek(0)
        delimiter = "\t" if sample.count("\t") > sample.count(",") else ","
        reader = csv.reader(f, delimiter=delimiter)
        headers = next(reader, [])
        col_map = map_columns(headers)
        rows = []
        for raw in reader:
            if not raw or all(not c.strip() for c in raw):
                continue
            item: Dict[str, Any] = {}
            if "query" in col_map and col_map["query"] < len(raw):
                item["query"] = raw[col_map["query"]].strip()
            if "page" in col_map and col_map["page"] < len(raw):
                item["page"] = raw[col_map["page"]].strip()
            if "device" in col_map and col_map["device"] < len(raw):
                item["device"] = raw[col_map["device"]].strip().lower()
            if "country" in col_map and col_map["country"] < len(raw):
                item["country"] = raw[col_map["country"]].strip().lower()
            clicks = parse_number(raw[col_map["clicks"]]) if "clicks" in col_map and col_map["clicks"] < len(raw) else 0.0
            impr = parse_number(raw[col_map["impressions"]]) if "impressions" in col_map and col_map["impressions"] < len(raw) else 0.0
            ctr_val = parse_number(raw[col_map["ctr"]]) if "ctr" in col_map and col_map["ctr"] < len(raw) else (clicks / impr if impr > 0 else 0.0)
            if ctr_val > 1.0:
                ctr_val = ctr_val / 100.0
            pos = parse_number(raw[col_map["position"]]) if "position" in col_map and col_map["position"] < len(raw) else 0.0
            item.update({
                "clicks": int(round(clicks)),
                "impressions": int(round(impr)),
                "ctr": round(ctr_val, 4),
                "position": round(pos, 2),
            })
            rows.append(item)
    return col_map, rows


def position_band(position: float) -> str:
    if position < 3.0:
        return "1_to_2"
    if position < 6.0:
        return "3_to_5"
    if position < 9.0:
        return "6_to_8"
    if position <= 12.5:
        return "9_to_12"
    if position <= 20.5:
        return "13_to_20"
    return "over_20"


def row_intent_bucket(row: Dict[str, Any]) -> str:
    if row.get("query"):
        return classify_query_intent(row["query"])["intent_bucket"]
    return "page_level_aggregate"


def find_internal_ctr_reference(
    row: Dict[str, Any], rows: List[Dict[str, Any]]
) -> Optional[Dict[str, Any]]:
    segment = {
        "position_band": position_band(row["position"]),
        "intent_bucket": row_intent_bucket(row),
    }
    for dimension in ("device", "country"):
        if row.get(dimension):
            segment[dimension] = row[dimension]

    peers = []
    for candidate in rows:
        if candidate is row or candidate["impressions"] <= 0:
            continue
        if position_band(candidate["position"]) != segment["position_band"]:
            continue
        if row_intent_bucket(candidate) != segment["intent_bucket"]:
            continue
        if any(
            candidate.get(dimension, "") != row.get(dimension, "")
            for dimension in ("device", "country")
        ):
            continue
        peers.append(candidate)

    if not peers:
        return None
    impressions = sum(peer["impressions"] for peer in peers)
    clicks = sum(peer["clicks"] for peer in peers)
    return {
        "type": "internal_segmented",
        "value": round(clicks / impressions, 4),
        "sample_rows": len(peers),
        "impressions": impressions,
        "segment": segment,
    }


def main():
    ap = argparse.ArgumentParser(description="Analyze GSC CSV export for Quick Wins, Striking Distance, and URL coexistence candidates.")
    ap.add_argument("csv_file", help="Path to GSC Queries CSV, Pages CSV, or combined Query+Page CSV")
    ap.add_argument("--pages-csv", help="Optional second CSV (Pages table) if main file is Queries-only")
    ap.add_argument("--brand", default="", help="Comma-separated brand terms to exclude from non-brand Quick Wins")
    ap.add_argument("--min-impressions", type=int, default=30, help="Minimum impressions threshold (default: 30)")
    ap.add_argument("--top", type=int, default=20, help="Max items per output bucket (default: 20)")
    ap.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    args = ap.parse_args()

    if not os.path.exists(args.csv_file):
        print(json.dumps({"ok": False, "error": f"File not found: {args.csv_file}"}))
        sys.exit(1)

    brand_terms = [b.strip().lower() for b in args.brand.split(",") if b.strip()]
    col_map, rows = load_rows(args.csv_file)

    def is_branded(q: str) -> bool:
        ql = q.lower()
        return any(bt in ql for bt in brand_terms)

    reference_rows = [
        row for row in rows
        if not row.get("query") or not is_branded(row["query"])
    ]

    # 1. Quick Wins (position 3.0 to 12.5)
    quick_wins = []
    striking_distance = []
    zero_click_warnings = []

    for r in rows:
        pos = r["position"]
        impr = r["impressions"]
        if impr < args.min_impressions or pos <= 0:
            continue
        q = r.get("query", "")
        if q and is_branded(q):
            continue

        intent_info = classify_query_intent(q) if q else {
            "intent_bucket": "page_level_aggregate",
            "ai_click_resistance_hypothesis": "unknown",
            "ai_resistance_basis": "query_text_unavailable",
        }
        rounded_pos = max(1, int(round(pos)))
        internal_reference = find_internal_ctr_reference(r, reference_rows)
        expected_ctr = (
            internal_reference["value"]
            if internal_reference is not None
            else CTR_BENCHMARK.get(rounded_pos)
        )
        business_priority = business_priority_for_intent(intent_info["intent_bucket"])
        if internal_reference is not None:
            ctr_reference = internal_reference
        elif expected_ctr is None:
            ctr_reference = {
                "type": "unavailable",
                "value": None,
                "sample_rows": 0,
                "impressions": 0,
            }
        else:
            ctr_reference = {
                "type": "external_indicative",
                "value": expected_ctr,
                "sample_rows": 0,
                "impressions": 0,
            }

        enriched = {
            **r,
            **intent_info,
            "business_priority": business_priority,
            "ctr_reference": ctr_reference,
            "ctr_below_reference": (
                r["ctr"] < expected_ctr if expected_ctr is not None else None
            ),
        }

        if 3.0 <= pos <= 12.5:
            quick_wins.append(enriched)
        elif 12.5 < pos <= 20.5:
            striking_distance.append(enriched)

        if q and intent_info["intent_bucket"] == "informational_zero_click_risk" and impr >= args.min_impressions * 2:
            zero_click_warnings.append(enriched)

    quick_wins.sort(
        key=lambda x: (
            BUSINESS_PRIORITY_RANK[x["business_priority"]],
            CTR_BELOW_REFERENCE_RANK[x["ctr_below_reference"]],
            x["impressions"],
        ),
        reverse=True,
    )
    striking_distance.sort(key=lambda x: (1 if "commercial" in x["intent_bucket"] or "transactional" in x["intent_bucket"] else 0, x["impressions"]), reverse=True)

    # 2. Exact-query coexistence candidate detection
    coexistence_candidates = []
    if "query" in col_map and "page" in col_map:
        by_query: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for r in rows:
            if r.get("query") and r.get("page") and r["impressions"] >= max(10, args.min_impressions // 3):
                if not is_branded(r["query"]):
                    by_query[r["query"]].append(r)

        for q, plist in by_query.items():
            if len(plist) < 2:
                continue
            plist.sort(key=lambda x: x["impressions"], reverse=True)
            total_impr = sum(x["impressions"] for x in plist)
            secondary_share = (total_impr - plist[0]["impressions"]) / total_impr if total_impr else 0
            if secondary_share >= 0.15:
                coexistence_candidates.append({
                    "detection_mode": "exact_query_multi_page",
                    "query": q,
                    "status": "coexistence_observed",
                    "recommended_action": "no_action_until_validated",
                    "required_checks": [
                        "read_both_content",
                        "check_canonicals",
                        "segment_by_date_country_device",
                        "check_temporal_coexistence_and_rank_oscillation",
                        "validate_intent_and_page_purpose",
                    ],
                    "total_impressions": total_impr,
                    "secondary_impression_share": round(secondary_share, 3),
                    "coexisting_pages": [
                        {
                            "page": p["page"],
                            "impressions": p["impressions"],
                            "clicks": p["clicks"],
                            "ctr": p["ctr"],
                            "position": p["position"],
                        }
                        for p in plist[:5]
                    ],
                })
        coexistence_candidates.sort(key=lambda x: x["total_impressions"], reverse=True)

    # Also check URL slug token overlap if Pages CSV is provided or main file has pages
    page_rows = rows if ("page" in col_map and "query" not in col_map) else []
    if args.pages_csv and os.path.exists(args.pages_csv):
        _, page_rows = load_rows(args.pages_csv)

    slug_overlaps = []
    if page_rows:
        by_signature: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for pr in page_rows:
            u = pr.get("page", "")
            path = urllib.parse.urlparse(u).path.lower()
            tokens = sorted({
                tok for tok in re.split(r"[/\-_]+", path)
                if len(tok) > 2 and not tok.isdigit() and tok not in STOP_SLUG_TOKENS
            })
            if len(tokens) >= 2:
                sig = "+".join(tokens[:3])
                by_signature[sig].append(pr)
        for sig, group in by_signature.items():
            if len(group) >= 2:
                group.sort(key=lambda x: x["impressions"], reverse=True)
                slug_overlaps.append({
                    "detection_mode": "url_slug_topic_overlap_hypothesis",
                    "shared_topic_tokens": sig,
                    "note": "Inferred from URL slug overlap; verify in GSC query-per-page filter before merging.",
                    "pages": group[:5],
                })
        slug_overlaps.sort(key=lambda x: sum(p["impressions"] for p in x["pages"]), reverse=True)

    result = {
        "ok": True,
        "rows_loaded": len(rows),
        "columns_detected": list(col_map.keys()),
        "brand_terms_excluded": brand_terms,
        "quick_wins_pos_3_to_12": quick_wins[: args.top],
        "striking_distance_pos_13_to_20": striking_distance[: args.top],
        "exact_query_coexistence_candidates": coexistence_candidates[: args.top],
        "url_slug_overlap_candidates": slug_overlaps[: args.top],
        "ai_zero_click_risk_queries": zero_click_warnings[:10],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2 if args.pretty else None))


if __name__ == "__main__":
    main()
