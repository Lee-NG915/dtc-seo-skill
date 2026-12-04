#!/usr/bin/env python3
"""
Repository-wide validator & functional smoke test suite for dtc-seo-skill.
Verifies:
  1. All skills/*/SKILL.md frontmatter, folder naming, and progressive disclosure line limits
  2. Zero broken relative file links inside all SKILL.md and reference docs
  3. Antigravity plugin.json and Claude Code .claude-plugin/*.json schema integrity
  4. End-to-end deterministic execution of all Python scripts against fixtures
"""

import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ALLOWED_AGY_PLUGIN_KEYS = {
    "name", "description", "logo", "suggestedPrompts", "displayName",
    "version", "author", "homepage", "repository", "disabled",
}

EXPECTED_SKILLS = [
    "dtc-seo",
    "dtc-seo-audit",
    "dtc-seo-keywords",
    "dtc-seo-storefront",
    "dtc-seo-content",
    "dtc-seo-geo-schema",
]


def parse_frontmatter(text: str):
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end == -1:
        return None
    fm_block = text[4:end]
    name_m = re.search(r"^name:\s*(.+)$", fm_block, re.M)
    desc_m = re.search(r"^description:\s*(.+)$", fm_block, re.M)
    return {
        "name": name_m.group(1).strip() if name_m else "",
        "has_description": bool(desc_m),
    }


def check_markdown_links(md_path: str, errors: list):
    with open(md_path, "r", encoding="utf-8") as f:
        content = f.read()
    # Strip fenced code blocks before checking links
    stripped = re.sub(r"```.*?```", "", content, flags=re.S)
    for m in re.finditer(r"(?<!!)\[[^\]]+\]\(([^)]+)\)", stripped):
        target = m.group(1).strip().split("#")[0]
        if not target or target.startswith(("http://", "https://", "mailto:", "file://", "/")):
            continue
        resolved = os.path.normpath(os.path.join(os.path.dirname(md_path), target))
        if not os.path.exists(resolved):
            errors.append(f"Broken relative link in {os.path.relpath(md_path, ROOT)} -> {target}")


def run_cmd(cmd: list):
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed ({' '.join(cmd)}):\nSTDOUT: {proc.stdout}\nSTDERR: {proc.stderr}")
    return proc.stdout


def main():
    errors = []

    # 1. Validate Skills & Links
    for sname in EXPECTED_SKILLS:
        sdir = os.path.join(ROOT, "skills", sname)
        smd = os.path.join(sdir, "SKILL.md")
        if not os.path.isfile(smd):
            errors.append(f"Missing {smd}")
            continue
        with open(smd, "r", encoding="utf-8") as f:
            txt = f.read()
        fm = parse_frontmatter(txt)
        if not fm:
            errors.append(f"{sname}/SKILL.md missing valid YAML frontmatter")
        else:
            if fm["name"] != sname:
                errors.append(f"{sname}/SKILL.md frontmatter name '{fm['name']}' != directory '{sname}'")
            if not fm["has_description"]:
                errors.append(f"{sname}/SKILL.md missing description")
        line_count = len(txt.splitlines())
        if line_count > 260:
            errors.append(f"{sname}/SKILL.md has {line_count} lines (keep <= 260 for progressive disclosure)")
        check_markdown_links(smd, errors)
        references_dir = os.path.join(sdir, "references")
        if os.path.isdir(references_dir):
            for dirpath, _, filenames in os.walk(references_dir):
                for filename in sorted(filenames):
                    if filename.endswith(".md"):
                        check_markdown_links(os.path.join(dirpath, filename), errors)

    for main_doc in ["README.md", "README.en.md", "examples/prompt-cheatsheet.md"]:
        p = os.path.join(ROOT, main_doc)
        if os.path.isfile(p):
            check_markdown_links(p, errors)

    # 2. Validate Plugin Manifests
    agy_manifest = os.path.join(ROOT, "plugin.json")
    with open(agy_manifest, "r", encoding="utf-8") as f:
        pdata = json.load(f)
    unknown_keys = set(pdata.keys()) - ALLOWED_AGY_PLUGIN_KEYS
    if unknown_keys:
        errors.append(f"plugin.json contains unsupported keys: {unknown_keys}")
    if "logo" in pdata and not os.path.isfile(os.path.join(ROOT, pdata["logo"])):
        errors.append(f"plugin.json logo missing: {pdata['logo']}")

    for cp in [".claude-plugin/plugin.json", ".claude-plugin/marketplace.json"]:
        with open(os.path.join(ROOT, cp), "r", encoding="utf-8") as f:
            json.load(f)

    # 3. Functional End-to-End Script Smoke Tests
    with tempfile.TemporaryDirectory() as tmp:
        sample_html = os.path.join(tmp, "pdp.html")
        with open(sample_html, "w", encoding="utf-8") as hf:
            hf.write("""<!DOCTYPE html>
<html lang="en">
<head>
  <title>Owen 86" Cognac Leather Sofa | DemoHome</title>
  <meta name="description" content="Full-grain cognac leather 3-seater sofa with 26-inch doorway clearance and 30-day home trial." />
  <link rel="canonical" href="https://demo-store.example.com/products/owen-sofa" />
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "Product",
    "name": "Owen 86 Cognac Leather Sofa",
    "image": "https://demo-store.example.com/owen.webp",
    "offers": {
      "@type": "Offer",
      "priceCurrency": "USD",
      "price": "1999.00",
      "availability": "https://schema.org/InStock"
    }
  }
  </script>
</head>
<body>
  <h1>Owen 86 Cognac Leather Sofa</h1>
  <h2>Will this sofa fit through a narrow apartment doorway?</h2>
  <p>Yes. Every Owen 86 Cognac Leather Sofa ships in two modular boxes measuring 37 by 35 by 24 inches with removable solid ash legs, clearing any doorway 26 inches or wider. Priced at $1999.00 USD, the kiln-dried hardwood frame is rated to 900 lbs static load and backed by a 5-year structural warranty and 30-day in-home trial for apartment buyers.</p>
  <table><tr><th>Width</th><td>86 in</td></tr></table>
  <a href="https://demo-store.example.com/collections/leather-sofas">Browse Leather Sofas</a>
  <img src="https://demo-store.example.com/owen.webp" alt="Owen cognac leather sofa front view" width="1200" height="800" />
</body>
</html>""")

        # Test fetch_page.py
        fp_out = json.loads(run_cmd([
            sys.executable, "skills/dtc-seo-audit/scripts/fetch_page.py",
            "https://demo-store.example.com/products/owen-sofa",
            "--html-file", sample_html, "--keyword", "cognac leather sofa",
        ]))
        assert fp_out["analysis"]["page_type_inferred"] == "pdp_product"
        assert fp_out["analysis"]["indexability"]["is_self_canonical"] is True

        # Test check_schema.py
        sc_out = json.loads(run_cmd([
            sys.executable, "skills/dtc-seo-geo-schema/scripts/check_schema.py",
            "https://demo-store.example.com/products/owen-sofa",
            "--html-file", sample_html,
        ]))
        assert sc_out["json_ld_blocks_found"] == 1
        assert len(sc_out["syntax_errors"]) == 0
        assert "entity_graph_audit" in sc_out

        # Test analyze_gsc_csv.py
        gsc_out = json.loads(run_cmd([
            sys.executable, "skills/dtc-seo-keywords/scripts/analyze_gsc_csv.py",
            "examples/sample-gsc-export.csv", "--brand", "demohome",
        ]))
        assert len(gsc_out["quick_wins_pos_3_to_12"]) >= 3
        assert len(gsc_out["exact_query_coexistence_candidates"]) >= 2
        assert "exact_query_cannibalization" not in gsc_out
        assert "estimated_click_upside" not in json.dumps(gsc_out)

        # Test analyze_internal_links.py
        blog_dir = os.path.join(tmp, "site")
        os.makedirs(os.path.join(blog_dir, "blogs"), exist_ok=True)
        os.makedirs(os.path.join(blog_dir, "collections"), exist_ok=True)
        with open(os.path.join(blog_dir, "blogs", "post-a.md"), "w") as bf:
            bf.write("Check our [modular leather sofas](/collections/sofas).")
        with open(os.path.join(blog_dir, "blogs", "dead-end.md"), "w") as df:
            df.write("No commercial links here.")
        with open(os.path.join(blog_dir, "collections", "sofas.md"), "w") as cf:
            cf.write("# Sofas")
        lk_out = json.loads(run_cmd([
            sys.executable, "skills/dtc-seo-content/scripts/analyze_internal_links.py",
            "--dir", blog_dir,
        ]))
        assert "/blogs/dead-end" in lk_out["blog_pages_missing_storefront_money_links"]
        assert lk_out["gsc_prioritized_link_opportunities"] == []

        # Test render_html_report.py
        rep_json = os.path.join(tmp, "summary.json")
        rep_html = os.path.join(tmp, "report.html")
        with open(rep_json, "w") as rf:
            json.dump({
                "report_title": "DemoHome DTC Audit",
                "target_url": "https://demo-store.example.com",
                "executive_verdict": "1 P1 blocker, 2 Quick Wins identified.",
                "actions": [{"priority": "P1", "owner": "Eng", "title": "Fix facet canonical", "evidence": "?filter.v=1", "fix": "Canonicalize to base PLP", "verify": "fetch_page.py"}],
                "checks": [{"category": "Indexability", "name": "Self Canonical", "status": "pass", "evidence": "Matches URL"}],
            }, rf)
        run_cmd([
            sys.executable, "skills/dtc-seo-audit/scripts/render_html_report.py",
            rep_json, "--output", rep_html,
        ])
        assert os.path.isfile(rep_html) and os.path.getsize(rep_html) > 1500

    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print(" -", e)
        sys.exit(1)

    # 4. Business Behavior Tests (not just script smoke tests)
    try:
        run_cmd([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"])
    except RuntimeError as exc:
        print("VALIDATION FAILED:")
        print(" -", str(exc))
        sys.exit(1)

    print(json.dumps({
        "ok": True,
        "skills_validated": len(EXPECTED_SKILLS),
        "scripts_smoke_tested": 5,
        "behavior_tests": "passed",
        "message": "All SKILL.md manifests, links, plugin configs, and deterministic Python scripts passed validation.",
    }, indent=2))


if __name__ == "__main__":
    main()
