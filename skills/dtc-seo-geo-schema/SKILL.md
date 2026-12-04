---
name: dtc-seo-geo-schema
description: >-
  Schema.org JSON-LD validation/generation and Generative Engine Optimization
  (GEO / AI Search visibility) for DTC e-commerce storefronts. Use when
  auditing or generating Product, ProductGroup, Offer, MerchantReturnPolicy,
  OfferShippingDetails, Article, FAQPage, BreadcrumbList, or Organization
  JSON-LD; configuring robots.txt for AI crawlers (OAI-SearchBot vs GPTBot,
  PerplexityBot, ClaudeBot); improving citation and product recommendation
  readiness in Google AI Overviews, ChatGPT Search, and Perplexity; or creating
  llms.txt.
---

# Structured Data Engineering & GEO / AI Search Visibility (`dtc-seo-geo-schema`)

Bridge deterministic machine readability (**JSON-LD + clean semantic HTML**) with **AI Search retrieval, citation, and product recommendation** across Google AI Overviews / AI Mode, ChatGPT Search, and Perplexity.

---

## 1. Deterministic Schema & Citability Check First

Always run `check_schema.py` before diagnosing or rewriting a page's structured data or GEO readiness:

```bash
# Audit live URL
python3 scripts/check_schema.py https://example.com/products/modular-sofa --pretty

# Or audit local HTML build output
python3 scripts/check_schema.py https://example.com/blog/post --html-file ./dist/blog/post/index.html --pretty
```

Read `entity_graph_audit` alongside property validation. It reports `ids_defined`, equivalent `duplicate_id_definitions`, `conflicting_id_definitions` (including `@type`, `name`, `url`, `logo`, and `sameAs`), `unresolved_internal_references`, and `site_wide_entity_counts`. Resolve conflicts from the canonical source and define missing same-site/fragment entities; external-domain references are not unresolved internal entities.

---

## 2. Core Playbooks

### Playbook 1: Production JSON-LD Engineering (With Visible Parity)
Load [schema-and-geo-templates.md](./references/schema-and-geo-templates.md) and enforce **six strict rules**:
1. **Truth & Visible HTML Parity**: Every price, currency, stock availability, rating count, author name, and FAQ answer in JSON-LD MUST appear visibly on the rendered page. Never hardcode fake `AggregateRating` stars.
2. **Single Data-Derived Source**: Generate all JSON-LD from one canonical Schema layer backed by the same commerce/CMS data that renders the page. Never maintain unrelated hand-written Schema copies.
3. **Stable Entity IDs, Defined Once**: Define `Organization`, `WebSite`, and `Person` once at stable absolute `@id` URLs in each assembled page/site export, then reuse reference-only `{"@id": "..."}` objects. Do not redefine an author or publisher inline.
4. **Page-Type Schema Mapping**:
   - **Single-SKU PDP**: `Product` + `Offer` + `OfferShippingDetails` + `MerchantReturnPolicy` + `AggregateRating` + `BreadcrumbList`.
   - **Multi-Variant PDP (Color / Fabric / Size)**: `ProductGroup` (`productGroupID`, `variesBy`) + `hasVariant` array of `Product` items with SKU-accurate `url`, `image`, `price`, and `availability`.
   - **Collection Page (PLP)**: `CollectionPage` + `BreadcrumbList` (+ optional `ItemList` of visible product URLs).
   - **Blog Post / Buying Guide**: `Article` or `BlogPosting` (`headline`, `datePublished`, `dateModified`, `image`) referencing one `Person` author and one `Organization` publisher by stable `@id`; include `WebSite` in the same consistent graph.
   - **Homepage / About**: `Organization` (`name`, `url`, `logo`, `sameAs` social/Wiki/Trustpilot profiles, `contactPoint`) + `WebSite`.
5. **No Heading-Triggered `HowTo`**: Never generate `HowTo` solely because a title contains "how to" or similar wording. Require visible, genuine ordered steps and deliberate review.
6. **Keep Validation Tiers Separate**: Explicitly remind teams that valid Schema.org syntax != Google Rich Result feature eligibility (e.g., `FAQPage` rich snippets are restricted on Google, though still useful for entity disambiguation and AI extraction) != guaranteed SERP display.

### Playbook 2: AI Crawler Access Control (`robots.txt` Precision Matrix)
Never blindly block all AI bots if the business wants citations and shopping traffic from ChatGPT or Perplexity! Separate **Search/Citation Crawlers** from **Model Training Crawlers**:

| Bot User-Agent | Provider & Role | Recommended DTC / Blog Default | Impact of Blocking |
| :--- | :--- | :--- | :--- |
| `Googlebot` / `Bingbot` | Core Search index + Google AI Overviews + Copilot | **Allow** (except cart/checkout/admin/faceted junk) | Drops organic rankings AND AI Overviews / Copilot visibility |
| `OAI-SearchBot` | OpenAI **ChatGPT Search** surfacing & citations | **Allow** | Disappears from ChatGPT Search answers & shopping links |
| `PerplexityBot` | **Perplexity** search indexing & citations | **Allow** | Reduces direct Perplexity source citations |
| `Claude-SearchBot` | Anthropic **Claude Web Search** citations | **Allow** | Reduces Claude live search citations |
| `GPTBot` / `ClaudeBot` / `Google-Extended` | **Foundation Model Training** | **Business Choice** (Allow for max brand recall in base weights, or Disallow to opt out of training) | Does NOT block live Google Search or `OAI-SearchBot` when configured separately |

### Playbook 3: GEO Citability & DTC Shopping Recommendation Upgrade
AI engines synthesize answers from **verifiable, self-contained, high-density passages** and **corroborated third-party mentions**:
1. **Upgrade Key Pages With 3 Extractable Structures**:
   - **Direct Answer Lead (`80–150 words`)**: Immediately under question/comparison H2s, state the clear conclusion + quantified boundary conditions (`Best for living rooms >= 11 ft wide; requires 28" doorway clearance`).
   - **Semantic HTML `<table>` / `<dl>` Specs**: Convert image-only size charts and prose comparisons into clean `<table>` markup (`Dimension`, `Material Grade`, `Weight Capacity`, `Warranty`, `Price`).
   - **Decision-Framed Buyer Prompts Check**: Test 5–10 realistic buyer prompts (`best scratch-resistant sectional under $2,500 for small apartment`, `[Brand] vs [Competitor] durability`) and track progress along the **6-Stage GEO Evidence Ladder**:
     `1. Eligible (Crawlable/Indexed)` → `2. Retrieved` → `3. Cited (Linked)` → `4. Mentioned` → `5. Recommended` → `6. Converted`.
2. **Treat Prompt Checks Honestly**: Label any single live LLM check as a dated sample observation, never a permanent rank guarantee.
3. **Use the Repeatable Observation Ledger**: Load [geo-observation-ledger.md](./references/geo-observation-ledger.md) for the buyer prompt panel, market/language context, dated raw answers, citations, competitors, six-stage evidence, action, owner, review date, and outcome.
4. **Write `reports/` Only From Evidence**: Create or append `reports/geo-observations/` Markdown/JSONL after a real dated engine run or supplied export exists; record later outcomes after their measurement window. Static Schema audits must not create observation records.
5. **No Fabricated Live Testing**: Never fabricate, invent, or simulate a live LLM result or claim an unexecuted test. Keep a single run labeled as a sample, repeat the frozen panel before claiming movement, and require human approval before actions or conclusions.

### Playbook 4: Pragmatic `llms.txt` Implementation
- **Fact Check**: Google officially states `llms.txt` does **not** affect Google Search or AI Overviews. Do not pitch `llms.txt` as a magic SEO bullet.
- **When Worth Adding**: Useful as a clean, low-noise index of flagship categories, sizing guides, return/shipping policies, and cornerstone technical blog posts for developer tools, browsing agents, and LLM context fetchers—provided an owner/build step keeps URLs synced with `sitemap.xml`.
