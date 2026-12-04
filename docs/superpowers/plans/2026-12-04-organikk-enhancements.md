# Organikk-Inspired Enhancements Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use test-driven-development for every behavior change. Disjoint modules may be implemented in parallel; integrate and review all changes before completion.

**Goal:** Land the seven approved Organikk-inspired improvements without changing the existing 1+5 skill architecture or adding dependencies.

**Architecture:** Standard-library Python scripts provide deterministic evidence; SKILL.md and reference templates define semantic decisions. Independent keyword, content-link, and schema modules have disjoint tests and write scopes.

**Tech Stack:** Python 3 stdlib, `unittest`, Markdown Agent Skills.

## Global Constraints

- No third-party packages and no new top-level skill.
- No numeric SEO/GEO confidence or promised click/conversion gains.
- Link existence comes only from crawled/local graphs.
- Preserve existing valid script behavior unless this specification changes its contract.
- Do not commit or push unless the user explicitly requests it.

### Task 1: GSC correctness and coexistence candidates

**Files:** `skills/dtc-seo-keywords/scripts/analyze_gsc_csv.py`, `skills/dtc-seo-keywords/SKILL.md`, `skills/dtc-seo-keywords/references/dtc-keyword-playbooks.md`, `tests/test_keywords.py`.

**Interfaces:** `classify_query_intent()` returns `intent_bucket`, `ai_click_resistance_hypothesis`, and `ai_resistance_basis`. JSON emits `quick_wins_pos_3_to_12`, `exact_query_coexistence_candidates`, and `url_slug_overlap_candidates`. Each Quick Win contains `business_priority`, `ctr_reference`, and `ctr_below_reference`.

- [x] RED: test that the sample's first Quick Win is commercial and no row contains `estimated_click_upside`; run `python3 -m unittest tests.test_keywords -v` and confirm failure.
- [x] GREEN: rank by business priority, verified CTR gap, then impressions; add internal segmented CTR with labeled external fallback.
- [x] RED: test that multi-URL output uses `exact_query_coexistence_candidates`, `coexistence_observed`, and required validation checks.
- [x] GREEN: emit candidates without declaring cannibalization.
- [x] Add SERP-overlap clustering and temporal/segmented cannibalization gates to the skill and reference template.
- [x] Verify `python3 -m unittest tests.test_keywords -v`.

### Task 2: Content relevance and GSC-prioritized links

**Files:** `skills/dtc-seo-content/scripts/analyze_internal_links.py`, `skills/dtc-seo-content/SKILL.md`, `skills/dtc-seo-content/references/aeo-and-linking-playbooks.md`, `skills/dtc-seo-content/references/content-relevance-audit.md`, `tests/test_internal_links.py`.

**Interfaces:** Optional CLI `--gsc-pages-csv PATH --gsc-query-page-csv PATH`. JSON adds `gsc_prioritized_link_opportunities`; each row has `source`, `target`, `priority`, `priority_reason`, `target_evidence`, `source_evidence`, `requires_semantic_review: true`, `anchor: null`, and `insertion_context: null`.

- [x] RED: build a local graph and GSC fixtures; assert a commercial PLP with zero/few inlinks yields a P1 candidate and a high-impression editorial source. Confirm failure before implementation.
- [x] GREEN: parse GSC CSV, normalize URL paths, join exposure to graph routes, and rank categorically without composite scores.
- [x] Test that no GSC input preserves existing output and that orphan detection remains graph-derived.
- [x] Add the content-relevance audit reference and link it from a new content playbook.
- [x] Document source/target/anchor/context handoff and semantic review requirement.
- [x] Verify `python3 -m unittest tests.test_internal_links -v`.

### Task 3: Entity graph validation and GEO ledger

**Files:** `skills/dtc-seo-geo-schema/scripts/check_schema.py`, `skills/dtc-seo-geo-schema/SKILL.md`, `skills/dtc-seo-geo-schema/references/schema-and-geo-templates.md`, `skills/dtc-seo-geo-schema/references/geo-observation-ledger.md`, `tests/test_schema_graph.py`.

**Interfaces:** `audit_entity_graph(nodes, target)` and JSON key `entity_graph_audit` with `ids_defined`, `duplicate_id_definitions`, `conflicting_id_definitions`, `unresolved_internal_references`, and `site_wide_entity_counts`.

- [x] RED: fixture with two different Organization definitions for one `@id` must report a conflict; an Article referencing an absent same-site Person must report an unresolved reference.
- [x] GREEN: collect definitions/references recursively and audit same-site IDs without rejecting external references.
- [x] RED: a consistent Organization/Person/Article graph must produce no conflicts or unresolved references.
- [x] GREEN: handle equivalent duplicate definitions separately from conflicting definitions.
- [x] Update schema templates for stable IDs and data-derived references; add the GEO ledger template and repeatable sampling/human-approval workflow.
- [x] Verify `python3 -m unittest tests.test_schema_graph -v`.

### Task 4: Shared policies and repository documentation

**Files:** `skills/dtc-seo/SKILL.md`, `skills/dtc-seo-storefront/SKILL.md`, `README.md`, `README.en.md`, `examples/prompt-cheatsheet.md`.

- [x] Add `Risk`, `Dependency`, deployed-vs-observed verification, and high-risk human approval to the master output contract.
- [x] Route content audits, SERP clustering, GSC link prioritization, and GEO observation ledgers to existing specialists.
- [x] Replace the pSEO percentage-uniqueness rule with per-page real evidence and staged rollout.
- [x] Update both READMEs and the prompt cheat sheet without changing the 1+5 architecture.
- [x] Verify all relative links.

### Task 5: Integration and final verification

**Files:** `scripts/validate_skills.py`, all changed files.

- [x] Replace the old `exact_query_cannibalization` smoke assertion with `exact_query_coexistence_candidates`.
- [x] Run `python3 -m unittest discover -s tests -v` from the validator and fail on any behavior-test regression.
- [x] Extend Markdown-link validation to skill reference documents.
- [x] Run all verification commands from the design document and inspect the complete diff.
- [x] Report changed files, behavior changes, test counts, and any residual limits.
