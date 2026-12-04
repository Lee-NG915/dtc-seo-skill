---
name: dtc-seo-keywords
description: >-
  High-intent keyword research, SERP overlap clustering and cluster-to-URL
  pre-decisions, Google Search Console (GSC) Quick Wins (pos 3-12), exact-query
  URL coexistence candidates, validated cannibalization resolution, and DTC
  Category x Scenario x Attribute matrices for e-commerce storefronts. Use when
  the user wants buyer-intent keywords, SERP-backed keyword clustering, GSC CSV
  analysis, positions 3-12 opportunities, multi-URL coexistence triage, or a
  category/scenario/attribute expansion plan without unsupported click gains.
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

Interpret the deterministic output with these evidence rules:

- **Quick Win order is contractual**: `business_priority` first (`high > medium > low > deprioritized`), then `ctr_below_reference` (`true > false > null`), then `impressions`. Commercial, transactional, and comparison intent are `high`; ordinary informational research is `medium`; page-level aggregates without query evidence are `low`; simple-answer/zero-click-risk queries are `deprioritized`. Never reintroduce a fixed-CTR click-upside score.
- **`ctr_reference.type = internal_segmented`** means a leave-one-out, impression-weighted internal reference from the same position band and intent, plus device/country when those columns exist. Read `value`, `sample_rows`, and `impressions` together; small samples are weak evidence.
- **`external_indicative`** is only an external benchmark hypothesis, and **`unavailable`** means no usable reference. When there is no reference, `value` and `ctr_below_reference` are `null`. Never convert an external reference into estimated or promised click gains.
- **AI resistance is not a fact**: use `ai_click_resistance_hypothesis` with its `ai_resistance_basis`. Query-text heuristics must never be presented as measured SERP behavior; validate important decisions against the live SERP and page purpose.

---

## 2. Core Playbooks

### Playbook 1: Buyer-Intent & AI-Resistant Keyword Research (`关键词研究`)
Execute in 3 disciplined steps:
1. **Surface Real Customer Queries**: Expand from seed products/topics using real buyer phrasing—problem triggers, comparisons (`vs`, `alternatives`), constraints (`for small apartment`, `under $1000`, `pet friendly`), sizing/compatibility, and trust checks (`reviews`, `worth it`, `durability`).
2. **Decode Intent & State AI Click-Resistance Hypotheses**:
   - **Low-resistance hypothesis**: Pure definitions or trivial facts (`what is top grain leather`, `how many cm in 80 inches`) may be answered without a click. Mark the basis and consider folding them into brief sections or specs; do not claim observed zero-click behavior from a regex.
   - **High-resistance hypothesis**: Queries requiring visual inspection, curated product selection, real-world testing proof, interactive sizing, or price/spec comparison may justify a visit. Confirm with the actual SERP and evidence assets.
3. **Evaluate Ranking Opportunity & SERP Format Fit**:
   - **SERP Format Law**: Never map a keyword to a Blog post if 8/10 top Google results are e-commerce Collection grids (PLPs)—and never map an informational comparison query to a bare PDP. Match the dominant SERP page archetype. See [dtc-keyword-playbooks.md](./references/dtc-keyword-playbooks.md).

### Playbook 2: GSC Quick Wins — Positions 3 to 12 (`快速见效项`)
Optimize existing ranking assets before creating new content:
1. Filter non-brand queries/pages ranking **positions `3.0` to `12.5`**, then follow the contractual `business_priority → ctr_below_reference → impressions` order. Prefer segmented internal CTR evidence; treat external values as indicative hypotheses and make no CTR comparison when the reference is unavailable.
2. Check whether the ranking URL matches the query's true intent (e.g., if a PDP is ranking #9 for a plural category query, build/link the proper Collection page; if intent already matches, upgrade the page).
3. Deliver **5 surgical page upgrades** per Quick Win URL:
   - **CTR Title Rewrite**: Front-load exact modifier + concrete differentiator (price tier, material, warranty, or count/year).
   - **Meta Description**: Buyer benefit + concrete proof (shipping/returns/rating) under ~155 chars.
   - **H1 & Opening 100 Words**: Directly confirm the search sub-intent in the first viewport.
   - **Missing Sub-Entities / Spec Table**: Add the specific comparison table or dimension spec top competitors show.
   - **3–5 Internal Links From High-Authority Pages**: Point exact/partial-match contextual anchors to push the page into Top 3.

### Playbook 3: Exact-Query Coexistence & Cannibalization Confirmation (`关键词蚕食`)
Two or more URLs appearing for one query are an observation, not a cannibalization diagnosis.

1. **Start with candidates**: Use `exact_query_coexistence_candidates` or `url_slug_overlap_candidates`. Every exact-query candidate starts as `status=coexistence_observed` with `recommended_action=no_action_until_validated`.
2. **Complete the required checks**: `read_both_content`, `check_canonicals`, and `segment_by_date_country_device`; also check temporal coexistence/rank oscillation, intent/page purpose, internal links, and whether the URLs serve different countries or devices. A single aggregated Query+Page CSV cannot prove those checks.
3. **Assign one evidence state**:
   - `coexistence_observed`: Multi-URL exposure exists; no conflict has been validated.
   - `conflict_probable`: Content, canonical, and segmented evidence indicate overlapping intent and likely competition, but confirmation is incomplete.
   - `conflict_confirmed`: All required checks support the same intent and harmful competition, and a human reviewer has validated the target URL and evidence.
   - `no_action`: The pages serve distinct intents/segments, coexist without evidence of harm, or consolidation would destroy value.
   - `insufficient_data`: Content, canonical, date, country, or device evidence is missing; request it rather than guessing.
4. **Only then choose an action**: Keep `no_action` when appropriate. After `conflict_confirmed`, consider an intent split, canonical consolidation, content merge, or 301. Canonicals are hints, not proof of indexing or ownership.

**High-risk human gate**: Merges, 301 redirects, canonical consolidation, and URL changes require explicit **human approval**, a named target URL, a pre-change snapshot, internal-link/sitemap updates, and a tested **rollback** plan. Record “fix deployed” separately from “search outcome observed”; never promise ranking or traffic recovery.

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

### Playbook 5: SERP-Backed Cluster → URL Pre-Decision (`聚类到URL预决策`)
1. **Cluster with comparable SERPs**: Use **SERP overlap** as the strongest grouping signal, recorded for the same market, device, and date. Save the actual overlapping URLs and page-type composition; do not invent an overlap percentage.
2. **Label missing evidence**: Semantic or intent grouping without a SERP is `clustering_status=hypothesis_no_serp`. It is a hypothesis, not a `Create` or merge decision; use `Blocked` until the missing SERP evidence is available.
3. **Check existing content before creating**: Map each cluster to one candidate primary URL and choose exactly one pre-decision: `Upgrade Existing`, `Create`, `Merge Candidate`, `Section Only`, `Reject`, or `Blocked`. `Merge Candidate` must enter the coexistence confirmation gate; it never authorizes an automatic merge.
4. **Record evidence assets**: Set `evidence_status` to `sufficient`, `insufficient`, or `blocked`, and list real SKU coverage, audience demand, unique data/cases/measurements, source URLs, owners, and blockers. `Create` requires SERP fit, real SKU/audience demand, and unique evidence—not keyword volume alone.
5. **Keep the decision provisional**: This is a research-to-URL pre-decision, not deployment approval. High-risk changes still require the human gate above.
