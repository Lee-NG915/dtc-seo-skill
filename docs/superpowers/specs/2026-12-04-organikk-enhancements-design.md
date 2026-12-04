# Organikk-Inspired DTC SEO Enhancements Design

**Status:** Approved for implementation by the user's request to land the seven recommendations in `docs/research/organikk-skills-review.md`.

## Scope

Implement the two P0 correctness changes and five P1 workflow/architecture changes from the review. Keep the existing `1 orchestrator + 5 specialist skills` structure and Python standard-library-only runtime. Do not implement optional Lighthouse, URL Inspection API, or Obsidian-compatible automation.

## Design

### 1. Evidence-safe GSC Quick Wins

`analyze_gsc_csv.py` will classify business intent before ranking opportunities. It will no longer expose `estimated_click_upside` or sort by a fixed CTR curve. Each row will contain a structured `ctr_reference` whose type is `internal_segmented`, `external_indicative`, or `unavailable`; external values are hypotheses and never promised click gains. AI click resistance becomes an explicit hypothesis with its basis.

The sample regression test must place a commercial query before `what is kiln dried hardwood`.

### 2. Cannibalization confirmation gate

The CSV analyzer detects `exact_query_coexistence_candidates`, not confirmed cannibalization. Candidates start at `coexistence_observed` and require content, canonical, temporal, country, and device checks before `conflict_probable` or `conflict_confirmed`. The keyword skill will allow `no_action` and `insufficient_data`, and will require human validation plus rollback planning for merges, 301s, and URL changes.

### 3. Existing-content relevance audit

`dtc-seo-content` gains a playbook and reference template for auditing existing pages. Layer 1 reuses `fetch_page.py`; Layer 2 evaluates real SERP format, named unanswered questions, unsupported decision-critical claims, unique value, title/meta, and whether initial HTML or rendered DOM was read. Word count is not a quality verdict.

### 4. SERP-backed keyword clustering

`dtc-seo-keywords` gains a cluster-to-URL pre-decision workflow. SERP overlap is the strongest grouping signal; semantic/intent grouping without SERP data remains a hypothesis. Decisions are `Upgrade Existing`, `Create`, `Merge Candidate`, `Section Only`, `Reject`, or `Blocked`, with evidence availability and blockers recorded.

### 5. GSC-prioritized internal links

`analyze_internal_links.py` accepts optional `--gsc-pages-csv` and `--gsc-query-page-csv`. The link graph remains the only source of link existence/orphan facts. GSC supplies target and source exposure, commercial-query evidence, and priority reasons. Suggested source/target pairs remain semantic candidates until Layer 2 verifies topical fit and writes anchor/insertion context.

### 6. Derived schema and entity graph checks

`check_schema.py` gains an `entity_graph_audit` reporting duplicate IDs, conflicting definitions, unresolved same-site references, and site-wide entity counts. The GEO/schema skill and templates will require a single data-derived schema source, stable `@id` references, and visible parity. No automatic HowTo based only on heading words.

### 7. Repeatable GEO observation ledger

`dtc-seo-geo-schema` gains a reusable Markdown/JSONL ledger template for buyer prompt panels, dated engine observations, citations, competitors, six-stage evidence, actions, owners, review dates, and outcomes. Single tests remain samples; repeated runs and human approval are required.

### Cross-cutting contracts

- The orchestrator action contract adds `Risk` and `Dependency` and separates deployed fixes from observed search outcomes.
- The pSEO gate replaces arbitrary percentage uniqueness with real per-page data/case/measurement evidence.
- README/README.en and prompt examples expose the new workflows.
- `scripts/validate_skills.py` runs the standard-library `unittest` behavior suite in addition to existing smoke tests.

## Verification

- `python3 -m unittest discover -s tests -v`
- `python3 scripts/validate_skills.py`
- `python3 -m compileall -q skills scripts tests`
- `git diff --check`
- Inspect final diff for scope, compatibility notes, broken links, and accidental fabricated metrics.
