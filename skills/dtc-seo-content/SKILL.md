---
name: dtc-seo-content
description: >-
  AEO/GEO topic clusters, evidence-slotted content briefs, semantic entity
  coverage, decaying article refresh, and internal link architecture for both
  DTC brand blogs and standalone personal/editorial blogs. Use when planning
  content pillars and satellite articles, writing SEO content briefs, auditing
  topical entities and pre-publish fact checks, refreshing declining blog posts,
  or building internal links (including Blog-to-Collection/Product money links
  and orphan page detection without needing GSC).
---

# AEO Content Clusters, Editorial Briefs & Internal Link Engine (`dtc-seo-content`)

Works seamlessly in **two modes** (check `.agents/seo-context.md` or infer from project):
- **`dtc-store` Mode**: Editorial content builds topical authority AND acts as a commercial bridge feeding contextual link equity and high-intent shoppers into **Collections (PLPs)** and **Products (PDPs)**.
- **`content-blog` Mode (Personal / Tech / Niche Blog)**: Maximizes topical authority, first-hand E-E-A-T differentiation, AI/GEO citations, and pillar-to-satellite reader depth without forcing e-commerce blocks.

---

## 1. Deterministic Internal Link Graph Scan

Before planning internal links on an existing codebase, markdown blog, or live site, run the zero-dependency link graph analyzer (works **without** GSC, even on pre-launch local repos!):

```bash
# Scan local Markdown / MDX / Astro / Next.js / Liquid content directory
python3 scripts/analyze_internal_links.py --dir ./src --pretty

# Or sample a live website (up to N pages)
python3 scripts/analyze_internal_links.py --url https://example.com --max-pages 30 --pretty
```

Use its JSON output to immediately spot:
- `orphan_pages_zero_contextual_inlinks` (pages receiving zero in-body links)
- `blog_pages_missing_storefront_money_links` (editorial traffic leaks in DTC mode!)
- `underlinked_collections_and_products`
- `weak_generic_anchors_sample` (`click here`, `read more`, `了解更多`)

---

## 2. Core Playbooks

### Playbook 1: AEO / GEO Topic Clusters (`AEO内容簇`)
Design MECE (Mutually Exclusive, Collectively Exhaustive) content clusters that own both Google SERPs and multi-turn AI follow-up prompts:
1. **List Real Audience Questions Across 3 Stages**:
   - **Understand (`Know`)**: Concepts, trade-offs, sizing/framework fundamentals.
   - **Evaluate (`Compare`)**: `X vs Y`, material/approach comparisons, pros/cons by use case.
   - **Act (`Do / Buy`)**: Selection checklists, setup/care/implementation, curated recommendations.
2. **Apply the Standalone-Page vs. H2-Section Gate**:
   - Create a **separate satellite URL** ONLY when the question has distinct search intent and requires `>= 600` words of unique depth/examples.
   - Otherwise, fold it as an **H2/FAQ inside the Pillar Page**—preventing thin-post bloat and self-cannibalization!
3. **Wire the Cluster Link Topology Upfront**:
   - Pillar ↔ Every Satellite (bidirectional contextual links).
   - Satellite → Adjacent Next-Step Satellite.
   - *(DTC Mode)* Every cluster page → 1–2 exact-fit PLPs + 2–3 featured PDPs. See [aeo-and-linking-playbooks.md](./references/aeo-and-linking-playbooks.md).

### Playbook 2: Evidence-Slotted Content Brief (`内容简报`)
Never hand a writer—or an AI drafter—a bare list of H2s that produces generic filler. Every brief MUST follow 3 steps:
1. **Reader Question Sequence**: Order sections by what the reader needs answered *first* to stay on the page (lead with the conclusion/comparison summary in the top 150 words, never a 300-word throat-clearing intro!).
2. **Structured H1 → H2 → H3 Skeleton**: Specify target intent, angle differentiation vs. current top-3 results, and exact HTML elements required (`comparison <table>`, `step checklist`, `callout box`).
3. **Mandatory `[EVIDENCE SLOT]` Placeholders**: Explicitly mark every section where **first-hand proof, real measurements, code/benchmark results, original photos, or customer case studies** must be inserted so the article demonstrates genuine **Experience (`E-E-A-T`)**.

### Playbook 3: Semantic Entities & Pre-Publish Fact Checklist (`语义实体`)
Ensure comprehensive topical depth without keyword stuffing:
1. **Core Concepts & Sub-Topics**: List the essential mechanisms, evaluation criteria, and edge cases a true domain expert always covers on this topic.
2. **Domain Terminology & Standards**: List precise industry terms, material grades, technical protocols, or certifications (e.g., `OEKO-TEX Standard 100`, `Martindale rub test`, `FSC-certified`, `p75 INP`, `BCP 47`).
3. **Pre-Publish Verification Ledger**: Output a checklist of specific quantitative claims, dates, prices, compatibility specs, or external citations the author must verify before hitting publish.

### Playbook 4: Pre- & Post-Launch Internal Link Engineering (`内链建设`)
Treat internal linking as a pre-publish checklist item, never an afterthought:
1. **Pick Priority Target Pages** (new Collection, flagship PDP, or cornerstone blog guide).
2. **Select Contextual Source Pages**: Identify 5–10 topically related existing pages (via `analyze_internal_links.py`, `site:domain.com "topic"`, or GSC top-impression pages).
3. **Deliver Ready-to-Paste Link Insertion Rows**:
   - Exact **Source URL/File** → **Target URL** → **Natural Descriptive Anchor Text** (vary anchors naturally; ban generic `here`/`read more`) → **Drafted insertion sentence** ready for the operator or developer to paste before launch!
