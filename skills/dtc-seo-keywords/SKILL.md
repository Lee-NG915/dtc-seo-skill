---
name: dtc-seo-keywords
description: >-
  High-intent keyword research, Google Search Console (GSC) Quick Wins (pos
  3-12), keyword cannibalization resolution, and DTC Category x Scenario x
  Attribute matrix builder for e-commerce stores and blogs. Use when the user
  wants to find keywords that drive real buyers instead of zero-click AI
  traffic, analyze a GSC CSV export, boost pages ranking positions 3 to 12,
  resolve two pages competing for the same query, or expand a broad product
  category into targeted collection and guide pages.
---

# Intent-First Keyword Strategy, Quick Wins & Cannibalization (`dtc-seo-keywords`)

Prioritize **revenue and qualified reader intent over vanity search volume**. Never fabricate search volumes or KD scores—mark unavailable third-party metrics as `unknown` and rely on observable query modifiers, SERP page-type composition, and real GSC data.

---

## 1. Deterministic GSC Analysis First (When CSV Is Available)

Whenever the user provides a Google Search Console export (Queries CSV, Pages CSV, or combined Query+Page export), run the built-in analyzer **before** writing recommendations:

```bash
python3 scripts/analyze_gsc_csv.py path/to/gsc-export.csv --brand "YourBrand" --min-impressions 30 --pretty
```

If separate Queries and Pages CSVs were exported from the GSC web UI:
```bash
python3 scripts/analyze_gsc_csv.py path/to/Queries.csv --pages-csv path/to/Pages.csv --brand "YourBrand" --pretty
```

---

## 2. Core Playbooks

### Playbook 1: Buyer-Intent & AI-Resistant Keyword Research (`关键词研究`)
Execute in 3 disciplined steps:
1. **Surface Real Customer Queries**: Expand from seed products/topics using real buyer phrasing—problem triggers, comparisons (`vs`, `alternatives`), constraints (`for small apartment`, `under $1000`, `pet friendly`), sizing/compatibility, and trust checks (`reviews`, `worth it`, `durability`).
2. **Decode Intent & Filter Out AI Zero-Click Traps**:
   - **AI Zero-Click Risk (Deprioritize standalone articles)**: Pure definitions or trivial facts (`what is top grain leather`, `how many cm in 80 inches`) that AI Overviews / ChatGPT answer completely in 2 sentences without a click. Fold these into brief sections or specs instead.
   - **AI-Resistant / High-Visit Queries (Prioritize)**: Queries requiring visual inspection, curated product selection, real-world testing proof, interactive sizing, or price/spec comparison.
3. **Evaluate Ranking Opportunity & SERP Format Fit**:
   - **SERP Format Law**: Never map a keyword to a Blog post if 8/10 top Google results are e-commerce Collection grids (PLPs)—and never map an informational comparison query to a bare PDP. Match the dominant SERP page archetype. See [dtc-keyword-playbooks.md](./references/dtc-keyword-playbooks.md).

### Playbook 2: GSC Quick Wins — Positions 3 to 12 (`快速见效项`)
Optimize existing ranking assets before creating new content:
1. Filter non-brand queries/pages ranking **positions `3.0` to `12.5`** with high impressions and below-benchmark CTR (via `analyze_gsc_csv.py`).
2. Check whether the ranking URL matches the query's true intent (e.g., if a PDP is ranking #9 for a plural category query, build/link the proper Collection page; if intent already matches, upgrade the page).
3. Deliver **5 surgical page upgrades** per Quick Win URL:
   - **CTR Title Rewrite**: Front-load exact modifier + concrete differentiator (price tier, material, warranty, or count/year).
   - **Meta Description**: Buyer benefit + concrete proof (shipping/returns/rating) under ~155 chars.
   - **H1 & Opening 100 Words**: Directly confirm the search sub-intent in the first viewport.
   - **Missing Sub-Entities / Spec Table**: Add the specific comparison table or dimension spec top competitors show.
   - **3–5 Internal Links From High-Authority Pages**: Point exact/partial-match contextual anchors to push the page into Top 3.

### Playbook 3: Keyword Cannibalization Triage (`关键词蚕食`)
When 2+ URLs compete for the same query ( causing rank oscillation, split backlinks, or wrong landing page):
1. **Identify Competing Pair**: Use `exact_query_cannibalization` or `url_slug_overlap_candidates` from `analyze_gsc_csv.py`, or scan sitemap slugs (`/collections/leather-sofas` vs `/collections/leather-couches`, `/blogs/best-ergonomic-chair` vs `/products/ergonomic-chair-pro`).
2. **Crown the Single Primary Owner**: Pick the URL whose page type matches SERP intent, converts better, and holds stronger historical clicks/links.
3. **Choose Exactly One Resolution Action**:
   - **Action A — `301 Merge` (Same Intent + Redundant Pages)**: Consolidate unique copy/reviews into the winner, `301` redirect the weaker URL, and update all internal links.
   - **Action B — `Canonical Consolidation` (Storefront Variants / Filtered Views Needed for UX)**: Keep the secondary URL live for shoppers if needed, set `<link rel="canonical">` to the primary URL, and remove the secondary from XML sitemaps.
   - **Action C — `Intent Split` (Distinct Intents Blurred Together)**: Re-focus Page A strictly on `Transactional Category` (`Buy Modular Leather Sofas`) and Page B strictly on `Educational Care / Comparison` (`Full-Grain vs Top-Grain Leather Sofa Durability`), then link Page B → Page A with commercial anchor text.

### Playbook 4: DTC Category × Scenario × Attribute Matrix (`品类×场景×属性矩阵`)
*(DTC e-commerce evolution of B2B "Goal × Industry" matrices—designed for catalog expansion without thin-page bloat.)*
1. **Start from Core Category Seed**: e.g., `Sectional Sofa`, `Running Shoes`, `Travel Backpack`, `Standing Desk`.
2. **Cross Multiply Across 3 Buyer Dimensions**:
   - **Space / Usage Scenario**: `for small apartments`, `for narrow doorways`, `carry-on 40L`, `home office corner`.
   - **Material / Spec / Aesthetic**: `performance bouclé`, `full-grain cognac leather`, `waterproof Gore-Tex`, `solid walnut`, `80-inch`.
   - **Buyer Persona / Pain Point**: `for pet owners / scratch-resistant`, `for back pain / deep seat`, `easy tool-free assembly`.
3. **Apply the Page-Creation Gate**:
   - **`>= 4` matching SKUs + transactional SERP** → Create an indexable **Sub-Collection (PLP)**.
   - **`1–3` matching SKUs or consultative SERP** → Create a **Curated Buying Guide / Comparison Post** linking directly to those PDPs.
   - **Attribute modifier specific to 1 SKU** → Integrate into that **PDP's H2 specs, variant copy, and FAQ** (do NOT spin up thin 1-product collections!).
