# DTC Storefront Keyword Mapping Templates and Decision Rules

## 1. SERP Archetype → Page Type Matching Matrix

Never fight Google's dominant page format for a keyword:

| Dominant Top-5 SERP Results | True Buyer Mindset | Right Page Type to Build/Optimize | Mistake to Avoid |
| :--- | :--- | :--- | :--- |
| Category grids (`Wayfair`, `Burrow`, `Allbirds` PLPs) | Wants to browse options, prices, and filters | **Collection / Category Page (PLP)** | Writing a 2,500-word blog post that will never crack Top 5 |
| Single product pages + Merchant listings | Looking for a specific SKU, model, or narrow spec | **Product Detail Page (PDP)** (or indexable variant URL) | Creating an empty wrapper collection around 1 product |
| Listicle roundups & buying guides (`Wirecutter`, `Best X for Y`) | Weighing trade-offs across options before choosing | **Storefront Buying Guide** (with product comparison table) | Stuffing 2,000 words onto a PDP |
| Head-to-head reviews (`Brand A vs Brand B`, `X Review`) | Final pre-purchase validation & objection check | **Comparison Page (`/compare/a-vs-b`)** or **In-Depth Review Post** | Hiding comparisons inside generic FAQ accordions |
| Calculators / interactive charts (`rug size calculator`) | Needs a deterministic answer for their exact inputs | **Product-Led Interactive Tool Page** + recommended SKUs | Static wall of text explaining formulas manually |

---

## 2. SERP Overlap Cluster → URL Pre-Decision Table

Use comparable, dated SERPs for the same country and device. **SERP overlap** is the strongest clustering signal; record the overlapping URLs and dominant page archetype rather than inventing a numeric score. Semantic/intent grouping without SERP evidence must be labeled `clustering_status=hypothesis_no_serp` and remains a hypothesis.

Always check existing URLs before proposing a new one. Deliver this operator table instead of a raw keyword dump:

| Cluster / Pivot | Secondary Variants | SERP Overlap Evidence / Status | Intent & AI Hypothesis + Basis | Existing URL / Page Type | Pre-Decision | `evidence_status` | Evidence Assets / Blockers | GSC Impressions (`unknown` if absent) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `pet friendly modular sofa` | `scratch resistant sectional`, `dog proof couch` | `[dated URLs]` or `hypothesis_no_serp` | Commercial · `high` / `[basis]` | `/collections/pet-friendly-sofas` · PLP | `Upgrade Existing` | `sufficient` | `[SKU count, demand source, test data]` | `[Observed: 4,200]` or `unknown` |

Choose exactly one pre-decision:

- **Upgrade Existing**: An existing URL matches the SERP archetype and can cover the unmet intent.
- **Create**: No suitable URL exists, and SERP fit, real SKU/audience demand, and unique evidence are all present.
- **Merge Candidate**: URLs appear redundant; send them through coexistence confirmation before any merge/301.
- **Section Only**: The modifier is best answered as a section, specs, comparison, or FAQ on an existing page.
- **Reject**: No defensible audience need, catalog fit, or unique value exists.
- **Blocked**: SERP, evidence, access, or approval is missing; name the blocker and owner.

Set `evidence_status` to `sufficient`, `insufficient`, or `blocked`. Evidence assets mean real SKU coverage, audience/VOC demand, unique data, cases, measurements, or testing—not invented text-variation percentages. A no-SERP hypothesis cannot justify `Create`; use `Blocked` with `evidence_status=insufficient` or `blocked` and record what would unblock it.

---

## 3. Quick Win (Pos 3–12) Rewrite Card Template

For each prioritized GSC Quick Win page, provide a copy-paste comparison:

```markdown
### Quick Win #1: `/collections/mid-century-dining-tables`
- **GSC Baseline**: [Observed] Query `solid wood dining table for 6` · Pos `6.4` · `8,900` impr · `1.4%` CTR
- **CTR Evidence**: `ctr_reference.type=internal_segmented` · `value=0.021` · `sample_rows=4` · `impressions=12600` · segment `[position band, intent, device, country]`
- **CTR Comparison**: `ctr_below_reference=true`; no click increase is inferred.
- **Current Title**: `Mid-Century Dining Tables | BrandName`
- **Recommended Title**: `Solid Wood Dining Tables (Seats 6–8) | Mid-Century Modern | BrandName`
- **Current Meta**: `Shop our collection of dining tables.`
- **Recommended Meta**: `Kiln-dried solid walnut & oak dining tables built for 6–8 guests. Freeswatch kit, 30-day home trial & white-glove delivery.`
- **On-Page Addition**: Add a quick dimension guide table (`Table Length vs. Room Clearance & Chair Count`) below the product grid + 3 internal links from dining room blog guides.
```

If the reference is `external_indicative`, label the comparison as an external hypothesis and never calculate promised or estimated click gains. If it is `unavailable`, record `value=null` and `ctr_below_reference=null`, omit the CTR-gap claim, and request segmented internal data.

---

## 4. Exact-Query Coexistence Confirmation Card

Use `exact_query_coexistence_candidates` as leads only. The initial state is `coexistence_observed` and the initial action is `no_action_until_validated`.

```markdown
### Query / market: [query] · [country] · [device] · [date range]
- Coexisting URLs: [URL A] / [URL B]
- Required checks:
  - [ ] `read_both_content` — record page purpose, intent, unique value, and evidence read.
  - [ ] `check_canonicals` — record declared canonicals, redirects, and actual indexation where available.
  - [ ] `segment_by_date_country_device` — distinguish stable coexistence, rank rotation, and segment-specific exposure.
  - [ ] Check temporal overlap, internal links, backlinks, conversions, and wrong-page evidence.
- State: `coexistence_observed` | `conflict_probable` | `conflict_confirmed` | `no_action` | `insufficient_data`
- Missing evidence / blockers: [items]
- Recommended action: `no_action_until_validated` until the relevant checks are complete.
```

`conflict_probable` requires converging content, canonical, and temporal/segmented evidence. `conflict_confirmed` additionally requires human review and an explicit primary target. `no_action` is a valid conclusion for complementary pages or separate segments; `insufficient_data` is mandatory when the needed slices or page reads are unavailable.

**High-risk gate:** Any merge, 301, canonical consolidation, or URL change needs documented **human approval**, target URL, pre-change snapshot, redirect/internal-link/sitemap plan, owner, review date, and **rollback** procedure. Deployment and subsequent observed search outcomes are separate ledger entries.
