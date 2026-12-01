---
name: dtc-seo-audit
description: >-
  Deterministic + LLM technical SEO, 9-point URL indexability, Sitemap URL
  inventory, DTC crawl-trap, Core Web Vitals, and international hreflang auditor
  for DTC e-commerce storefronts. Use when the user asks to audit a storefront
  or page URL, check why pages are not indexed in Google, inspect robots.txt /
  sitemap.xml / canonicals / 404s, diagnose Shopify or Next.js faceted filter
  duplication and out-of-stock URLs, find the slowest pages hurting Core Web
  Vitals, or generate a visual HTML SEO audit report.
---

# Technical SEO, Indexability & CWV Auditor (`dtc-seo-audit`)

Built on a **Two-Layer Script + LLM Architecture**:
1. **Layer 1 (Deterministic Python Scripts)**: Run zero-dependency stdlib scripts first to collect exact HTTP status codes, redirect chains, `robots.txt` + 14 AI crawler rules, XML sitemap directory inventories, 9-point indexability states, TDK/H1/Canonical/Hreflang tags, and 3rd-party script bloat. **Never guess factual HTML or header states.**
2. **Layer 2 (Semantic LLM Review)**: Evaluate search-intent alignment, page-type expectations, E-E-A-T trust signals, and codebase root causes, then output both a **standalone visual HTML report** and **Operator + Engineer action lists**.

---

## 1. Mandatory Step-by-Step Execution

### Step 1: Run Deterministic Discovery Scripts
Run from this skill's directory (pass `--allow-local` only when auditing a user's `localhost` dev server):

```bash
# Site-level check: robots.txt, AI crawlers, 404 behavior, Sitemap URL Inventory, and 9-point sample check
python3 scripts/audit_site.py https://example.com --sample-sitemap 6 --pretty

# Deep single-page check (run on homepage, key PLP, key PDP, or target blog post)
python3 scripts/fetch_page.py https://example.com/collections/sofas --keyword "modular sofa" --pretty
```

If the user supplies specific unindexed URLs, pass them directly:
```bash
python3 scripts/audit_site.py https://example.com --urls "https://example.com/p1,https://example.com/p2" --pretty
```

### Step 2: Resolve Layer-2 Semantic Judgments
Review `llm_review_prompts` from `fetch_page.py` without falling into rigid SEO myths:
- **Homepage vs. Inner-Page Title Rule**: Brand-first on the homepage (`Brand | Core Category Proposition`) is normal; inner PLPs/PDPs/Blog posts should front-load the primary topic/product intent.
- **CTR Modifiers Are Positives**: Do NOT penalize years (`2026`), concrete numbers (`7 Best`, `Under $1,500`), or buyer qualifiers (`Pet-Friendly`, `Small Spaces`, `Solid Wood`) in titles.
- **CSR / Hydration Awareness**: If `effective_word_count < 80` or `json_ld_blocks == 0` on a modern JS site, check whether critical content is rendered client-side only—warn about AI crawler & non-JS bot blind spots rather than assuming content does not exist visually.

### Step 3: Render Standalone Visual HTML Report (When Auditing a Site/URL)
Assemble findings into a JSON summary file and generate a shareable HTML report in the user's workspace `reports/` folder:

```bash
python3 scripts/render_html_report.py /tmp/audit-summary.json --output reports/<domain>-seo-audit.html
```
Tell the user the saved path (`reports/<domain>-seo-audit.html`) alongside your concise Markdown summary.

---

## 2. Specialist Playbooks

### Playbook A: 9-Point URL Indexability Audit (`索引审计`)
For every target URL (or sitemap directory sample), verify all 9 points from `audit_site.py`:
1. **HTTP Status**: Must be `200` (flag `3xx` in sitemaps, `4xx`, `5xx`).
2. **Redirect Hops**: `0` hops for canonical internal links; collapse chains `>= 2` hops.
3. **`robots.txt` Access**: Ensure `Googlebot`, `Bingbot`, `OAI-SearchBot`, and `PerplexityBot` are not blocked on indexable assets or CSS/JS bundles.
4. **Robots Meta / `X-Robots-Tag`**: Confirm no stray `noindex` from staging or filter templates; ensure `noindex` pages are NOT blocked in `robots.txt` (otherwise Google cannot read the `noindex`!).
5. **Canonical Alignment**: Self-referencing canonical on primary pages; never canonicalize page 2+ of pagination to page 1.
6. **XML Sitemap Presence**: Every indexable money page (`200` + self-canonical) belongs in `sitemap.xml`; zero `noindex` or redirecting URLs in sitemap.
7. **Sitemap `lastmod` Accuracy**: Real content/price/inventory modification timestamp—not build-time reset across all URLs.
8. **Visible Content & Soft-404 Check**: Flag empty collection pages (`0 products`), thin stub pages, or non-existent URLs returning `200 OK` / `301` to homepage.
9. **Inbound Internal Link Discovery**: Confirm the page is reachable via crawlable `<a href>` links within `<= 3` clicks, not trapped behind JS `onClick` drawers.

### Playbook B: DTC Storefront Crawl & Duplication Surgery
Load [ecommerce-crawl-index.md](./references/ecommerce-crawl-index.md) when auditing an online store to fix:
- **Shopify Dual Product URL Trap**: `/collections/*/products/<slug>` linking instead of canonical `/products/<slug>`.
- **Faceted Navigation Explosion**: `?filter.v.price=`, `/collections/sofa/leather+grey+3-seater` generating thousands of thin combinations.
- **Product Variant URL Strategy**: Separate indexable URLs (when color/size has distinct search demand, e.g., `emerald green velvet sofa`) vs. single canonical PDP with `ProductGroup` schema.
- **Out-of-Stock / Discontinued 4-State Matrix**: Temporary OOS vs. Direct Replacement (`301`) vs. High-Authority Archive vs. True Removal (`404`/`410`).

### Playbook C: Core Web Vitals — Top 5 Slowest Page Templates (`CWV 提速`)
Load [cwv-playbook.md](./references/cwv-playbook.md) when diagnosing speed:
1. Identify the **5 highest-risk templates** (typically: Homepage hero slider, Collection product grid with quick-view modals, PDP with review/UGC carousels, Blog post with unoptimized embeds, Search/Filter results).
2. Inspect `cwv_and_scripts` and `images` from `fetch_page.py`:
   - Flag `first_image_lazy_loaded_cwv_risk: true` (destroys LCP!).
   - Flag heavy third-party marketing/review/chat scripts (`Klaviyo`, `Yotpo`, `Gorgias`, `Meta/TikTok Pixels`) blocking main-thread INP.
3. Output prioritized code fixes ranked by **LCP / INP / CLS gain vs. engineering effort** (and remind the user to verify real-user 28-day CrUX / PageSpeed Insights field metrics).

### Playbook D: Multi-Market Hreflang & Locale Consistency
When `hreflang.count > 0` or the store runs multi-country subfolders/domains (`/en-au/`, `/en-uk/`):
- Every localized page MUST self-canonicalize to **itself** (never canonicalize `/en-au/products/x` to `/en-us/products/x`!).
- Every `hreflang` cluster MUST include **self-reference** + **100% reciprocal return tags** + valid `ISO 639-1` language (`en-AU`, never `en-UK`—use `en-GB`!).
- Never force IP auto-redirects that trap `Googlebot` (which crawls primarily from US IPs) out of regional storefronts; use a dismissible country banner instead.
