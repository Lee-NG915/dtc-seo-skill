---
name: dtc-seo-content
description: >-
  AEO/GEO buying-guide topic clusters, evidence-slotted content briefs, semantic
  entity coverage, existing-page content relevance and evidence audits, decaying
  guide refresh, commercial internal link architecture, and optional
  GSC-prioritized internal links for DTC e-commerce storefronts. Use when
  planning buying-guide pillars and comparison articles, writing SEO content
  briefs, auditing existing-page relevance/evidence or topical entities and
  pre-publish fact checks, refreshing declining guides, or building and
  GSC-prioritizing internal links into Collection (PLP) and Product (PDP) money
  pages (including orphan page detection without needing GSC).
---

# AEO Buying-Guide Clusters, Editorial Briefs & Internal Link Engine (`dtc-seo-content`)

Turn DTC storefront editorial hubs, buying guides, and comparison pages into both **topical authority engines** (for Google Search and AI citations) and **commercial internal-link bridges** that funnel high-intent shoppers directly into **Collections (PLPs)** and **Products (PDPs)**.

---

## 1. Deterministic Internal Link Graph Scan

Before planning internal links on an existing storefront codebase, guide directory, or live site, run the zero-dependency link graph analyzer (works **without** GSC, even on pre-launch local repos!):

```bash
# Scan local Markdown / MDX / Astro / Next.js / Liquid content directory
python3 scripts/analyze_internal_links.py --dir ./src --pretty

# Or sample a live website (up to N pages)
python3 scripts/analyze_internal_links.py --url https://example.com --max-pages 30 --pretty

# Optional: join GSC page exposure and query-by-page evidence to either graph mode
python3 scripts/analyze_internal_links.py --dir ./src \
  --gsc-pages-csv ./gsc-pages.csv \
  --gsc-query-page-csv ./gsc-query-page.csv \
  --pretty
```

GSC exports use `page`, `clicks`, `impressions`, `ctr`, and `position`; the query/page export also uses `query` (header matching is case-insensitive). Full URLs and paths are normalized to a trailing-slash-insensitive path before joining to graph routes. Query parameters are not used as separate page identities.

Use its JSON output to immediately spot:
- `orphan_pages_zero_contextual_inlinks` (pages receiving zero in-body links)
- `blog_pages_missing_storefront_money_links` (editorial traffic leaks in DTC mode!)
- `underlinked_collections_and_products`
- `weak_generic_anchors_sample` (`click here`, `read more`, `了解更多`)
- `gsc_prioritized_link_opportunities`: deterministic source/target candidates with `priority`, `priority_reason`, `target_evidence`, `source_evidence`, `requires_semantic_review: true`, and deliberately empty `anchor` / `insertion_context`.

The crawled/local graph is the **only** source of link-existence, inlink-count, and orphan facts. GSC contributes impressions, clicks, CTR, position, and query-intent evidence only:
- **P1 striking distance**: an underlinked PLP/PDP (`< 2` contextual inlinks) has a commercial, transactional, or comparison-intent query at position 4–15. Included queries carry `intent_bucket` and `intent_evidence`.
- **P1 high-exposure orphan**: a zero-inlink PLP/PDP has at least 1,000 GSC impressions. This threshold escalates priority; it never removes a lower-exposure page from evidence.
- **P2 exposed underlinked**: any other GSC-exposed PLP/PDP with fewer than two contextual inlinks remains a candidate, including commercially important low-impression pages. Position 4–15 informational queries are retained under `excluded_noncommercial_position_4_to_15_queries` with an exclusion reason; they do not trigger P1.
- For each target, only the top three editorial sources with GSC impressions and no existing graph edge to that target are returned, ordered by impressions/clicks. Zero-exposure sources are excluded and the total list is capped at 100 rows. `gsc_prioritized_link_opportunities_limits` records these limits; omission or truncation is not a topical-relevance verdict.

Without GSC arguments, all legacy graph fields retain their behavior and the opportunities array is empty. Layer 2 must still read both pages and verify topical fit before writing an anchor or insertion context. See [the link handoff and validation rules](./references/aeo-and-linking-playbooks.md#4-gsc-candidate-handoff-and-layer-2-review).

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
   - Every buying-guide / cluster page → 1–2 exact-fit PLPs + 2–3 featured PDPs (when commercial catalog pages exist). See [aeo-and-linking-playbooks.md](./references/aeo-and-linking-playbooks.md).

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

### Playbook 4: Existing-Content Relevance Audit (`现有内容审计`)
Audit whether an existing URL satisfies the real search task before rewriting it. Do not use word count as a quality score or a decision rule.
1. **Define the Decision & Evidence Scope**: Record URL, primary query, audience, market/language/device, desired reader decision, audit date, and owner.
2. **Run Layer 1 With the Existing Fetcher**: Reuse `skills/dtc-seo-audit/scripts/fetch_page.py` for redirects, indexability, canonical, TDK/headings, visible content, links, images, and schema. Record whether the evidence is the **initial HTML** or a separately captured **rendered DOM**; the fetcher itself does not execute JavaScript.
3. **Inspect the Real SERP**: Record dated, localized result URLs and their actual formats (PLP, PDP, guide, comparison, tool, video, forum, etc.) plus SERP features. Do not infer the dominant format from the keyword alone.
4. **Name the Gaps**: List concrete unanswered reader questions and every unsupported decision-critical claim. Attach the missing evidence and the page section that needs it rather than prescribing generic “more depth.”
5. **Identify Unique Value & TDK Work**: Specify first-party tests, measurements, photos, cases, tools, or data that competing results do not provide. Audit title/meta description against the actual intent and offer.
6. **Publish Limitations With Actions**: Separate deployed content changes from future observed search outcomes and disclose fetch/render/SERP sampling limits. Use the full [content relevance audit template](./references/content-relevance-audit.md).

### Playbook 5: Pre- & Post-Launch Internal Link Engineering (`内链建设`)
Treat internal linking as a pre-publish checklist item, never an afterthought:
1. **Pick Priority Target Pages** (new Collection, flagship PDP, or cornerstone buying guide).
2. **Select Contextual Source Pages**: Use graph + optional GSC candidates as a deterministic shortlist, then read the source section and target page to verify topical fit. GSC exposure is not permission to insert an irrelevant link.
3. **Write Anchors Only After Semantic Review**: A raw analyzer candidate intentionally has `anchor: null` and `insertion_context: null`. Layer 2 supplies these only after confirming a real source section, user need, and target-page match.
4. **Deliver Ready-to-Paste Link Insertion Rows**:
   - Exact **Source URL/File** → **Target URL** → **Natural Descriptive Anchor Text** (vary anchors naturally; ban generic `here`/`read more`) → **Drafted insertion sentence** ready for the operator or developer to paste before launch!
5. **Verify the Deployed Graph**: Re-run the analyzer after deployment, confirm the intended contextual edge and no broken/duplicate link, and report orphan removal only when the new graph proves it. Later GSC movement is an observed outcome, not a deployed-fix guarantee.
