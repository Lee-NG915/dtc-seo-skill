<p align="center">
  <img src="assets/logo.svg" width="88" height="88" alt="dtc-seo-skill logo" />
</p>

<h1 align="center">dtc-seo-skill</h1>

<p align="center">
  <b>Focused SEO &amp; GEO (AI Search Visibility) Agent Skills for DTC E-Commerce Storefronts</b><br/>
  Zero-Dependency Python Deterministic Auditors · Strict Evidence Gates · Dual Operator + Engineer Handoffs
</p>

<p align="center">
  <a href="README.md">简体中文</a> · <b>English</b> · <a href="examples/prompt-cheatsheet.md">18 Workflow Prompts</a>
</p>

---

## Why `dtc-seo-skill`?

Most generic SEO prompt packs fail real **DTC e-commerce storefronts** in three ways:
1. **Role Disconnect**: Either raw code diffs marketers cannot use, or vague advice engineers have to translate from scratch.
2. **Hallucinated Audits**: Claiming "missing H1" without fetching HTML, or inventing monthly search volumes and arbitrary "78/100" SEO scores.
3. **B2B / Local Noise**: Stuffed with brick-and-mortar Local GBP maps and agency sales CRMs, while missing critical DTC architecture like **Shopify/Next.js faceted URL bloat, `ProductGroup` multi-variant schema, 4-state out-of-stock handling, buyer-objection proofing, and buying-guide-to-Collection internal link equity**.

`dtc-seo-skill` pairs **zero-dependency Python 3 stdlib deterministic scripts (Layer 1)** with **evidence-gated LLM semantic workflows (Layer 2)** so both **Operators** and **Engineers** ship high-impact storefront SEO and GEO improvements fast.

---

## Quick Install

Works across **Claude Code, Cursor, Google Antigravity, OpenAI Codex, and Windsurf** (requires only Python 3 stdlib—no `pip install` needed):

```bash
# Install all 6 skills via Skills CLI
npx skills add Lee-NG915/dtc-seo-skill

# List available skills
npx skills add Lee-NG915/dtc-seo-skill --list

# Or install a single self-contained skill
npx skills add Lee-NG915/dtc-seo-skill --skill dtc-seo-audit
```

---

## Architecture (`1 Orchestrator + 5 Specialist Skills`)

| Skill | Core Workflows | Deterministic Scripts | Storefront Surfaces |
| :--- | :--- | :--- | :--- |
| **[`dtc-seo`](skills/dtc-seo/SKILL.md)** | 90-day growth roadmap, traffic-drop triage, shared `.agents/seo-context.md` bootstrapper & task router | Evidence Gates (`Observed` / `Inferred` / `Unknown`) | Full Storefront Strategy |
| **[`dtc-seo-audit`](skills/dtc-seo-audit/SKILL.md)** | **9-Point Index Audit**, Sitemap URL Inventory, faceted/variant/OOS crawl surgery, **Core Web Vitals**, Hreflang | `audit_site.py` · `fetch_page.py` · `render_html_report.py` | Home / PLP / PDP / Multi-Market |
| **[`dtc-seo-keywords`](skills/dtc-seo-keywords/SKILL.md)** | Buyer-intent keywords, **business-first GSC Quick Wins**, **SERP-overlap clustering**, **coexistence-to-cannibalization gates**, **Category×Scenario×Attribute Matrix** | `analyze_gsc_csv.py` with labeled internal CTR references and no promised click uplift | Collections / PDPs / Guides |
| **[`dtc-seo-storefront`](skills/dtc-seo-storefront/SKILL.md)** | PLP/PDP conversion-SEO blueprint, **Buyer Objection Proofing**, **5–7 Strategic FAQs**, **Programmatic SEO**, **Product-Led Tools** | Anti-doorway pSEO gates & calculator specs | Collections (PLP) & Products (PDP) |
| **[`dtc-seo-content`](skills/dtc-seo-content/SKILL.md)** | **Content relevance & evidence audits**, **AEO Buying-Guide Clusters**, evidence-slotted briefs, **GSC-prioritized commercial links** | `analyze_internal_links.py` (local/live graph + optional GSC join) and content-audit template | Buying Guides / Comparisons / Links |
| **[`dtc-seo-geo-schema`](skills/dtc-seo-geo-schema/SKILL.md)** | Data-derived JSON-LD with stable entity `@id`s, **AI Crawler Matrix**, **GEO citability and repeatable observations**, `llms.txt` | `check_schema.py` with entity-graph conflict/reference audit + GEO ledger | Storefront Schema & AI Search |

---

## Validate Locally

```bash
python3 scripts/validate_skills.py
```

## License

[MIT](LICENSE)
