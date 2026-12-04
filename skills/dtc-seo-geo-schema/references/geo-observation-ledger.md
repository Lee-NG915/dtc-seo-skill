# Repeatable GEO Observation Ledger

Use this ledger to preserve **dated evidence**, not to manufacture an AI-visibility score. The URLs, answers, names, and results below are fictitious `example.com` formatting examples, not observations to copy into a report.

## Collection protocol

1. **Create the buyer prompt panel before testing.** Freeze realistic prompts, target URLs, market, language/locale, device or account context where relevant, and an owner. Do not change prompts between runs merely to improve results.
2. **Record an observation only after a real engine run.** Save the engine/product, exact timestamp, raw answer verbatim, linked citations, and competitors actually mentioned. Keep untouched exports or screenshots alongside the ledger when available. Never replace a missing run with model-generated text.
3. **Assign the furthest directly evidenced stage.** Do not infer hidden retrieval, a citation, a recommendation, or a conversion. Use `not_observed` or `unknown` when evidence is unavailable.
4. **Treat one run as one sample.** A single result is `single_observation`, never a trend, ranking guarantee, or causal attribution. Repeat the frozen panel across comparable dated runs before claiming movement.
5. **Require review before action.** A human owner must approve the evidence interpretation and any content, technical, or digital-PR action. Record the follow-up result only after the review date and analytics window; conversion requires attributable analytics evidence.

## Six-stage evidence ladder

`1. eligible` → `2. retrieved` → `3. cited` → `4. mentioned` → `5. recommended` → `6. converted`

| Stage | Minimum evidence | Do not infer |
| :--- | :--- | :--- |
| `eligible` | The intended page is crawlable and indexing eligibility has direct technical/search evidence. | Retrieval or inclusion in an answer. |
| `retrieved` | The engine exposes retrieval/source evidence for the page or source set. | A visible citation when the engine does not expose one. |
| `cited` | The raw answer contains a linked citation to the recorded URL or domain. | Brand preference or a recommendation. |
| `mentioned` | The raw answer names the brand or product, linked or unlinked. | A positive recommendation. |
| `recommended` | The raw answer explicitly recommends the brand/product for the buyer's need. | A click or sale. |
| `converted` | Attributable analytics confirms the defined conversion for the observed journey. | Conversion from mentions, citations, or rankings alone. |

## Markdown ledger template

### Buyer prompt panel

| prompt_id | buyer_prompt | market | language | intent / decision context | target_url | owner |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| US-EN-SOFA-001 | Best scratch-resistant sectional under $2,500 for a small apartment | US | en-US | Material durability, budget, and small-space fit | https://example.com/collections/sectionals | SEO lead |

### Dated observations and follow-up

| run_id | prompt_id | engine | observed_at | market | language | raw_answer | citations | competitors_mentioned | evidence_stage | action | owner | review_date | outcome | human_approval |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-04-chatgpt-search-us-en-001 | US-EN-SOFA-001 | ChatGPT Search | 2026-12-04T10:00:00+08:00 | US | en-US | Fictitious example answer naming ExampleHome for a washable-cover shortlist. | https://example.com/collections/sectionals | Competitor A | cited | Verify the cited landing-page evidence, then repeat the same prompt before proposing changes. | SEO lead | 2026-12-11 | Pending repeat observation and analytics review | pending |

For actual work, store the completed Markdown table or newline-delimited JSON under the project's `reports/` directory (for example, `reports/geo-observations/2026-12-04-us-en.jsonl`). Create or update a ledger **after a prompt panel is defined and a real dated observation/export exists**. Add outcomes after their review window; do not create observations during a static Schema audit or in anticipation of a future LLM run.

## JSONL template

Each line is an independent JSON object. Keep the prompt-panel record stable and append one observation record per prompt/engine/run; do not paste Markdown comments or commas between lines.

```jsonl
{"record_type":"prompt_panel","example_only":true,"prompt_id":"US-EN-SOFA-001","buyer_prompt":"Best scratch-resistant sectional under $2,500 for a small apartment","market":"US","language":"en-US","intent":"Material durability, budget, and small-space fit","target_url":"https://example.com/collections/sectionals","owner":"SEO lead"}
{"record_type":"observation","example_only":true,"sample_kind":"single_observation","run_id":"2026-12-04-chatgpt-search-us-en-001","prompt_id":"US-EN-SOFA-001","engine":"ChatGPT Search","observed_at":"2026-12-04T10:00:00+08:00","market":"US","language":"en-US","raw_answer":"Fictitious example answer naming ExampleHome for a washable-cover shortlist.","citations":[{"url":"https://example.com/collections/sectionals","domain":"example.com"}],"competitors_mentioned":["Competitor A"],"evidence_stage":"cited","action":"Verify the cited landing-page evidence, then repeat the same prompt before proposing changes.","owner":"SEO lead","review_date":"2026-12-11","outcome":"Pending repeat observation and analytics review","human_approval":"pending"}
```

`raw_answer` must preserve the observed answer rather than a summary. `citations` and `competitors_mentioned` must contain only what that answer actually surfaced. Update `outcome` with later measured evidence, retain the original observation, and set `human_approval` to the actual reviewer/decision rather than auto-approving it.
