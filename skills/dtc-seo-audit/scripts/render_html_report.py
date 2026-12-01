#!/usr/bin/env python3
"""
Renders a standalone, dark/light responsive HTML SEO & GEO report from structured JSON input.
Zero external dependencies.
"""

import argparse
import datetime as dt
import html
import json
import os
import sys
from typing import Any, Dict, List


def esc(val: Any) -> str:
    return html.escape(str(val if val is not None else ""))


def badge(status: str) -> str:
    s = status.lower()
    if s in {"p1", "critical", "fail", "blocked"}:
        cls = "badge-p1"
    elif s in {"p2", "warn", "warning", "needs_attention"}:
        cls = "badge-p2"
    elif s in {"p3", "pass", "ok", "index_ready", "allowed", "allowed_implicit", "allowed_explicit"}:
        cls = "badge-p3"
    else:
        cls = "badge-info"
    return f'<span class="badge {cls}">{esc(status.upper())}</span>'


def render(payload: Dict[str, Any], template_text: str) -> str:
    actions: List[Dict[str, Any]] = payload.get("actions", [])
    checks: List[Dict[str, Any]] = payload.get("checks", [])
    inventory: List[Dict[str, Any]] = payload.get("sitemap_inventory", [])

    p1_count = sum(1 for a in actions if str(a.get("priority", "")).upper() == "P1")
    p2_count = sum(1 for a in actions if str(a.get("priority", "")).upper() == "P2")
    pass_count = sum(1 for c in checks if str(c.get("status", "")).lower() in {"pass", "ok", "index_ready"})

    action_rows = []
    for a in actions:
        ev_type = a.get("evidence_type", "Observed")
        action_rows.append(
            "<tr>"
            f"<td>{badge(a.get('priority', 'P2'))}</td>"
            f"<td><code>{esc(a.get('owner', 'Operator + Eng'))}</code></td>"
            f"<td><strong>{esc(a.get('title', ''))}</strong><br/><small>[{esc(ev_type)}] {esc(a.get('evidence', ''))}</small></td>"
            f"<td>{esc(a.get('fix', ''))}<br/><small><em>Verify:</em> {esc(a.get('verify', ''))}</small></td>"
            f"<td>{esc(a.get('confidence', 'High'))} / {esc(a.get('effort', 'Low'))}</td>"
            "</tr>"
        )

    inv_rows = []
    for item in inventory:
        inv_rows.append(
            "<tr>"
            f"<td><code>{esc(item.get('directory', '/'))}</code></td>"
            f"<td>{esc(item.get('url_count', 0))}</td>"
            f"<td>{esc(item.get('page_type_guess', ''))}</td>"
            f"<td><code>{esc(item.get('example_url', ''))}</code></td>"
            "</tr>"
        )
    if not inv_rows:
        inv_rows.append('<tr><td colspan="4">No XML sitemap inventory collected in this run.</td></tr>')

    check_rows = []
    for c in checks:
        check_rows.append(
            "<tr>"
            f"<td>{esc(c.get('category', 'General'))}</td>"
            f"<td><strong>{esc(c.get('name', ''))}</strong></td>"
            f"<td>{badge(c.get('status', 'info'))}</td>"
            f"<td>{esc(c.get('evidence', ''))}</td>"
            "</tr>"
        )

    op_items = "".join(f"<li>{esc(x)}</li>" for x in payload.get("operator_handoff", ["No operator items recorded."]))
    eng_items = "".join(f"<li>{esc(x)}</li>" for x in payload.get("engineer_handoff", ["No engineer items recorded."]))

    replacements = {
        "{{lang}}": esc(payload.get("lang", "zh-CN")),
        "{{report_title}}": esc(payload.get("report_title", "DTC SEO & GEO Audit Report")),
        "{{target_url}}": esc(payload.get("target_url", "")),
        "{{site_mode}}": esc(payload.get("site_mode", "DTC Storefront")),
        "{{detected_stack}}": esc(payload.get("detected_stack", "Unknown")),
        "{{generated_at}}": esc(payload.get("generated_at", dt.date.today().isoformat())),
        "{{executive_verdict}}": esc(payload.get("executive_verdict", "")),
        "{{p1_count}}": str(p1_count),
        "{{p2_count}}": str(p2_count),
        "{{pass_count}}": str(pass_count),
        "{{sitemap_total_urls}}": esc(payload.get("sitemap_total_urls", sum(i.get("url_count", 0) for i in inventory))),
        "{{actions_rows_html}}": "\n".join(action_rows) or '<tr><td colspan="5">No actions listed.</td></tr>',
        "{{operator_list_html}}": op_items,
        "{{engineer_list_html}}": eng_items,
        "{{inventory_rows_html}}": "\n".join(inv_rows),
        "{{checks_rows_html}}": "\n".join(check_rows) or '<tr><td colspan="4">No checks listed.</td></tr>',
    }

    out = template_text
    for k, v in replacements.items():
        out = out.replace(k, v)
    return out


def main():
    ap = argparse.ArgumentParser(description="Render an HTML SEO/GEO audit report from JSON payload.")
    ap.add_argument("input_json", help="Path to audit summary JSON file")
    ap.add_argument("--output", required=True, help="Output HTML path (e.g. reports/domain-audit.html)")
    ap.add_argument("--template", help="Optional custom HTML template path")
    args = ap.parse_args()

    here = os.path.dirname(os.path.abspath(__file__))
    default_tpl = os.path.normpath(os.path.join(here, "..", "assets", "report-template.html"))
    tpl_path = args.template or default_tpl

    with open(args.input_json, "r", encoding="utf-8") as f:
        payload = json.load(f)
    with open(tpl_path, "r", encoding="utf-8") as tf:
        tpl_text = tf.read()

    rendered = render(payload, tpl_text)
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as out_f:
        out_f.write(rendered)

    print(json.dumps({"ok": True, "output_html": os.path.abspath(args.output)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
