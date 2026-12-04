# Existing-Content Relevance Audit

Use this template to decide whether an existing page satisfies a real reader/search decision. It is an evidence worksheet, not a numeric SEO score. **Word count is descriptive context only and must never be used as the quality verdict.**

## 1. Scope and Decision

- **URL / file**:
- **Audit date / owner**:
- **Primary query and reader segment**:
- **Market / language / device**:
- **Reader decision to complete**:
- **Business role**: PLP / PDP / editorial / other
- **Desired action**: Upgrade existing / Keep / Verify first / No action
- **Known constraints**:

## 2. Layer 1: Reuse `fetch_page.py`

From the repository root, run:

```bash
python3 skills/dtc-seo-audit/scripts/fetch_page.py \
  https://example.com/page \
  --keyword "target query" \
  --save-html /tmp/page-initial.html \
  --pretty
```

For a local HTML capture:

```bash
python3 skills/dtc-seo-audit/scripts/fetch_page.py \
  https://example.com/page \
  --html-file /tmp/page-capture.html \
  --keyword "target query" \
  --pretty
```

The fetcher parses the server-returned **initial HTML**; it does not execute JavaScript. A browser-captured rendered DOM is a separate evidence version. Save that rendered HTML independently and use `--html-file` to run the same deterministic parser against it. Do not claim that a rendered-only paragraph, link, canonical, or title was observed in initial HTML.

Record:

| Evidence control | Observation |
| :--- | :--- |
| Fetch timestamp / final URL / redirect chain | |
| Read version | `initial_html` or `rendered_dom` (never leave ambiguous) |
| Capture source | Direct fetch / saved initial HTML / independently captured browser DOM |
| HTTP/indexability/canonical evidence | |
| Rendering difference | Not checked / no observed difference / exact differences listed |
| Fetch or capture limitations | Blocked resources, truncation, geolocation, authentication, JS not executed, etc. |

Useful `analysis` inputs include `indexability`, `tdk_and_headings`, `content_and_geo_signals`, `links`, `images`, and `schema_summary`. `effective_word_count` may help identify extraction anomalies, but a short page can fully answer a task and a long page can remain irrelevant.

## 3. Layer 2: Observe the Real SERP

Manually inspect the actual results for the chosen market/language/device on the audit date. Do not infer search format from a keyword label or from an AI-generated list of supposed competitors.

| Rank / result URL | Actual page format (PLP, PDP, guide, comparison, tool, video, forum…) | Search intent and promise | Evidence of usefulness / format | Limitations |
| :--- | :--- | :--- | :--- | :--- |
| | | | | |

- **Observed dominant and secondary formats**:
- **SERP features / modules** (shopping, video, forum, AI feature, local, etc.):
- **What the audited URL currently matches**:
- **Format mismatch or uncertainty**:
- **SERP sampling limits** (personalization, location, device, date, logged-in state):

If the query has mixed intent, name the supported segments instead of forcing one winner. If no trustworthy SERP observation is available, mark the decision `Blocked` or `Verify first` and record what must be observed.

## 4. Specific Unanswered Questions

List the exact questions a reader still cannot answer after reading the audited page. “Add more depth” and “cover more keywords” are not acceptable gaps.

| Specific unanswered question | Why it blocks the reader decision | Current page observation | SERP/customer evidence | Required answer or asset | Proposed existing section |
| :--- | :--- | :--- | :--- | :--- | :--- |
| | | | | | |

Also note questions the page answers well so the rewrite preserves useful material.

## 5. Decision-Critical Claims and Evidence

Audit claims that could change a purchase, setup, compatibility, safety, sizing, price, availability, or suitability decision.

| Exact claim + location | Decision affected | Current evidence / source | Verification needed and authoritative source | Status (supported / unsupported / outdated / unknown) | Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| | | | | | |

Do not convert an unsupported claim into more confident prose. Remove, qualify, or verify it. Record source dates for changing prices, specifications, inventory, policies, and standards.

## 6. Unique Value That Deserves to Exist

Name what this page can provide beyond rephrasing competing copy:

| Proposed unique value | First-party proof or asset | Reader decision improved | Competitor/SERP gap observed | Owner / availability | Limitations |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Original test, measurement, photo, case, calculator, dataset, policy detail, or expert review | | | | | |

If no unique evidence is available, state that limitation. Do not fabricate experience, test results, customer quotes, or numeric superiority.

## 7. TDK and On-Page Search Promise

| Element | Observed value (with read version) | Evidence-based issue | Proposed value / action |
| :--- | :--- | :--- | :--- |
| Title | | Does it identify the actual topic, intent, and offer without clickbait? | |
| Meta description | | Does it accurately summarize the answer/value and set the right expectation? | |
| H1 / heading sequence | | Does it match the page task and reader question order? | |
| Meta keywords, if present | | Not a Google ranking lever; do not use it as an audit fix | |

Judge snippet quality by accuracy and intent alignment, not arbitrary character/word quotas. Verify the deployed title/description in the same HTML/DOM version audited.

## 8. Findings, Actions, and Limitations

### Findings
- **Verified strengths to preserve**:
- **Specific relevance gaps**:
- **Unsupported decision-critical claims**:
- **Unique-value gap/opportunity**:
- **TDK/search-promise gap**:

### Action ledger

| Priority | Specific change | Evidence supporting it | Owner | Deployed date / URL diff | Verification method | Observed outcome + review date |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| | | | | | | |

Keep deployed fixes separate from later search performance. A content deployment is verified by inspecting the page and its evidence; ranking/traffic outcomes require dated post-deployment observations.

### Required limitations disclosure
- Initial HTML vs rendered DOM actually read:
- Fetch/extraction restrictions:
- SERP date/location/device/personalization restrictions:
- Claims still unverified:
- Missing first-party evidence:
- Search outcomes not yet observed:
