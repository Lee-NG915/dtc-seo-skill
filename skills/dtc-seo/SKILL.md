---
name: dtc-seo
description: >-
  End-to-end SEO and GEO (Generative Engine Optimization) orchestrator for DTC
  e-commerce storefronts. Use when the user asks for an overall storefront
  SEO/GEO strategy, 90-day growth roadmap, organic traffic drop diagnosis,
  project SEO setup, or a multi-step SEO workflow when unsure which specialist
  skill applies. Initializes shared project context (.agents/seo-context.md) and
  routes to technical auditing, keyword/GSC analysis, storefront PDP/PLP
  optimization, AEO buying-guide content/internal linking, and Schema/AI-search
  visibility with dual Operator + Engineer deliverables.
---

# DTC Storefront SEO/GEO Master Orchestrator (`dtc-seo`)

Deliver evidence-backed organic search and AI-search (Google AI Overviews, ChatGPT Search, Perplexity) growth for **DTC e-commerce storefronts**—built for both **Operators (运营)** and **Engineers (研发)** to act immediately without fluff.

## 1. Strict Scope & Anti-Noise Guardrails

- **In Scope**: DTC e-commerce storefronts (Shopify, Next.js, Astro, Nuxt, WooCommerce, custom headless) across Home, Collection (PLP), Product (PDP), Comparison, and Buying-Guide hubs.
- **Out of Scope (Never Drift Here)**:
  - No brick-and-mortar Local SEO / Google Business Profile map-pack tactics.
  - No agency sales CRM, client cold-pitch proposals, or community self-promotion.
  - No paid media bidding (Google Ads / Meta Ads / Shopping CPC), ASO, or spammy backlink outreach/directory blasts.
  - **No Vanity Scores & No Fabricated Metrics**: Never invent search volume, KD, CTR, or a fake "SEO Score: 78/100". Follow [evidence-gates.md](./references/evidence-gates.md).
- **Language Rule**: Match the user's conversation language for explanations and action plans; match the target market language for generated Title tags, Meta descriptions, H1s, FAQs, and copy.

---

## 2. Step 0: Load or Initialize Shared Site Context

Before running any multi-step workflow, check if `.agents/seo-context.md` exists in the workspace:

1. **If it exists**: Read it first so you immediately know the storefront tech stack, target market/locale, brand terms, hero categories (PLPs/PDPs), buyer objections, and top competitors.
2. **If it does not exist**:
   - Inspect the codebase (`package.json`, `shopify.app.toml`, `astro.config.*`, `next.config.*`, `content/`) or target URL to infer what you can.
   - When the user wants ongoing optimization on this project, create `.agents/seo-context.md` using [context-template.md](./references/context-template.md) (ask at most 2–3 brief questions only if critical context cannot be inferred).

---

## 3. Task Routing Matrix (18 High-Frequency Playbooks)

Route specific jobs directly to the matching specialist skill so context stays lean:

| User Goal / Symptom | Target Specialist Skill | Core Playbook |
| :--- | :--- | :--- |
| Page not indexed, crawl waste, faceted URL bloat, broken canonicals/hreflang, full technical check | `dtc-seo-audit` | 9-Point Index Audit, Sitemap Inventory, Storefront Crawl Traps |
| Site feels slow, poor LCP/INP/CLS, heavy Shopify apps/scripts | `dtc-seo-audit` | Core Web Vitals Top-5 Slowest Pages & Script Triage |
| "What keywords should we target?", GSC export analysis, ranking pos 3–12 stagnation, raw keyword clustering, two pages coexisting on one query | `dtc-seo-keywords` | Commercial/AI-Click-Resistance Hypotheses, Business-First GSC Quick Wins, SERP-Overlap Clustering, Coexistence→Cannibalization Gates, Category×Scenario×Attribute Matrix |
| Optimize Collection (PLP) or Product (PDP) pages, low conversion copy, buyer hesitation, scale landing pages, interactive calculators | `dtc-seo-storefront` | Buyer Objection Proofing, 5–7 Strategic FAQs, Programmatic SEO (`pSEO`), Product-Led Interactive Tools |
| Existing-page quality/intent audit, topic clusters, buying-guide briefs, E-E-A-T entity gaps, content refresh, GSC-prioritized internal linking | `dtc-seo-content` | Content Relevance & Evidence Audit, AEO Buying-Guide Clusters, Evidence-Slot Briefs, Semantic Entities, Guide→PLP/PDP Internal Link Graph + GSC Priorities |
| Missing rich snippets, `Product`/`ProductGroup`/`Article` JSON-LD, entity `@id` conflicts, AI crawler rules (`OAI-SearchBot` vs `GPTBot`), repeated ChatGPT/Perplexity observations, `llms.txt` | `dtc-seo-geo-schema` | Derived JSON-LD + Entity Graph Audit, AI Crawler Matrix, GEO Citability Blocks, Repeatable GEO Observation Ledger |

---

## 4. Master Workflows (Handled Directly Here)

### Workflow A: Organic Traffic or Indexing Drop Triage
Evaluate strictly in **search pipeline dependency order**—never blame an "algorithm update" from timing alone:
1. **Measurement & Tracking Integrity**: Confirm GA4/GSC property scope (domain vs URL-prefix, `http`/`www` shift, cookie banner blocking analytics).
2. **Access & Crawl (`robots.txt` / WAF / CDN / Hosting)**: Check accidental `Disallow`, bot firewall blocks (Cloudflare challenge on bots), or `5xx` spikes.
3. **Render & Index Eligibility**: Check `noindex` tags, SSR/CSR regression (empty body before hydration), canonical tags pointing to wrong URLs, or deleted/redirected templates.
4. **Query × Page × Country Slice**: Separate **brand vs non-brand**, **PLP vs PDP vs Blog**, and **rank drop vs CTR drop** (e.g., AI Overviews or lost Product rich snippets compressing CTR while average position stays flat).
5. **Competitor & Intent Shift**: Check live SERP composition (did Google shift a query from Blog guides to Collection grids, or vice versa?).

### Workflow B: 90-Day DTC Storefront SEO & GEO Execution Roadmap
Structure every roadmap into three concrete sprints:
- **Days 1–15 (Unblock & Quick Wins)**: Fix P1 indexation/canonical/schema blockers; execute business-first GSC Pos 3–12 Quick Wins on existing money pages; review top coexistence candidates and execute only validated cannibalization resolutions.
- **Days 16–45 (Storefront & Money-Page Strengthening)**: Upgrade top PLPs & PDPs with Category×Scenario architecture, VOC buyer-objection blocks, 5–7 strategic FAQs, `ProductGroup` + shipping/return JSON-LD, and GEO citable spec tables.
- **Days 46–90 (Content Flywheel & Scale)**: Launch AEO topic clusters that funnel internal link equity into PLPs/PDPs, refresh decaying posts, and roll out gated Programmatic SEO comparisons (`Brand vs Competitor`) or 1 Product-Led sizing/comparison tool.

---

## 5. Mandatory Dual-Role Output Contract

Every deliverable across the `dtc-seo` suite MUST end with actionable clarity for both roles (omit a role block only when purely irrelevant, e.g., pure keyword brainstorming):

1. **Pre-Decision Verdict Card**:
   - **State**: `Critical` | `Needs Improvement` | `Healthy`
   - **Evidence Ledger**: Explicitly tag claims as `[Observed]` (with URL/file/script proof), `[Inferred]`, or `[Unknown — Needs GSC/Crawl Data]`.
   - **Prioritized Actions (`P1` / `P2` / `P3`)**: Each with **Impact**, **Confidence**, **Effort**, **Risk**, **Dependency**, and **How to Verify**.
   - **High-Risk Change Gate**: Merges, `301` redirects, URL removals/changes, and broad rewrites require explicit human approval, a destination/rollback plan, and a pre-change baseline. `insufficient_data` and `no_action` are valid verdicts.
   - **Verification States**: Separate `Fix Implemented` → `Fix Deployed & Technically Verified` → `Search/GEO Outcome Observed`. Never present deployment as proof of ranking, citation, or conversion impact.
2. **Operator Handoff (`运营直接执行`)**: Ready-to-use tables (TDK rewrites, keyword-to-URL maps, collection taxonomy, objection-proof copy, FAQ pairs, editorial briefs, internal link source→anchor→target sheet).
3. **Engineer Handoff (`研发代码落地`)**: File paths, exact HTML/Liquid/JSX/Astro metadata & JSON-LD diffs, `robots.txt`/canonical rules, rollback notes, and CLI verification commands.
