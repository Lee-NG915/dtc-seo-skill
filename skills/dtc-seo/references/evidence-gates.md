# Non-Negotiable Evidence Gates & Platform Boundaries

Every skill in `dtc-seo-skill` enforces these evidence rules to prevent LLM hallucinations and outdated SEO folklore.

## 1. Three-State Evidence Tagging

Tag every major finding and metric with one of three states:

- **`[Observed]`**: Directly verified via deterministic script output, HTTP headers, raw HTML / rendered DOM, repository source files, or user-supplied GSC / analytics / crawl exports. Cite the exact artifact.
- **`[Inferred]`**: Logical deduction from observed signals (e.g., inferring crawl budget waste from indexed `?filter.*` URLs in `fetch_page.py`). State the assumption clearly.
- **`[Unknown]`**: Data requires private tool access not provided in session (e.g., exact monthly search volume, keyword difficulty, real-user CrUX distribution, full server crawl logs). **Write `unknown`—never fabricate a number.**

## 2. Action Boundary (Read-Only vs. Authorized Edits)

- **Audit / Diagnose / Plan / Compare**: Strictly read-only on target codebases and production systems. Saving local audit reports under `reports/` or updating `.agents/seo-context.md` when requested is permitted.
- **Implement / Fix / Optimize Code**: Modify only files in the user's active scope. Record a before-state summary, apply minimal clean diffs, run build/lint/script checks, and state how to verify post-deploy.

## 3. Critical Search & AI Platform Distinctions

1. **Crawl vs. Index vs. Rank**:
   - `robots.txt` controls **crawling** (a blocked URL with external links can still appear indexed without a snippet).
   - `<meta name="robots" content="noindex">` / `X-Robots-Tag: noindex` controls **indexing** (the page MUST be crawlable for bots to see `noindex`!).
   - `<link rel="canonical">` is a strong **deduplication hint**, not a hard directive; conflicting internal links or sitemaps weaken it.
2. **Structured Data Three-Layer Separation**:
   - Layer A: Valid JSON-LD / Schema.org syntax.
   - Layer B: Google Search feature eligibility (e.g., Google restricts `FAQPage` rich results primarily to authoritative government/health sites; `Product` snippets require visible price/availability parity).
   - Layer C: Actual SERP display (never guaranteed even when eligible).
3. **Lab Speed vs. Field Core Web Vitals**:
   - Single-run TTFB / Lighthouse is **Lab diagnostic data**.
   - Ranking page-experience signals rely on **Field data** (28-day CrUX real-user p75 LCP <= 2.5s, INP <= 200ms, CLS <= 0.1). Never claim CWV passed or failed solely from static HTML byte size.
4. **AI Search Crawlers & `llms.txt` Reality Check**:
   - **Google AI Overviews / AI Mode**: Built on core Google Search indexing + snippet eligibility. Google explicitly documents that `llms.txt` and special "AI schema" have **no effect** on Google Search or AI Overviews.
   - **OpenAI**: Separate `OAI-SearchBot` (ChatGPT Search citations—keep **Allowed** for visibility) from `GPTBot` (model training—blockable without losing ChatGPT Search citations) and `ChatGPT-User` (live user browsing).
   - **Perplexity**: Controlled via `PerplexityBot` for search indexing.
   - **AI Visibility Ladder**: Keep `eligible` → `retrieved` → `cited` → `mentioned` → `recommended` → `converted` distinct. One live prompt test is a point-in-time sample, not a stable ranking position.
