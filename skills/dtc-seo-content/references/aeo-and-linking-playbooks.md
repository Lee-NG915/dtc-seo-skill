# AEO Topic Cluster, Brief & Internal Linking Templates

## 1. AEO Topic Cluster Master Table

| Role | Proposed Title / Topic | Target Query & Stage (`Know` / `Compare` / `Buy`) | Standalone URL or H2 in Pillar? | Links Out To (Target + Anchor) | Unique Proof / Asset Needed |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Pillar** | Complete Guide to Choosing a Modular Sectional for Apartment Living | `modular sectional guide` (`Know/Compare`) | Standalone: `/blogs/guides/modular-sectional-guide` | All satellites + `/collections/modular-sofas` | Room size matrix + 3 apartment floorplans |
| **Satellite 1** | Leather vs. Performance Fabric Sofas With Dogs & Cats: 2-Year Wear Test | `leather vs fabric sofa for pets` (`Compare`) | Standalone: `/blogs/guides/leather-vs-fabric-sofa-pets` | Pillar + `/collections/pet-friendly-sofas` | Scratch & stain test photos + rub-count table |
| **Sub-Question** | How do modular sofa alligator clips stay locked on hardwood floors? | `do modular sofas slide apart` (`Know`) | **Keep as H2 + FAQ inside Pillar** (too narrow for standalone URL) | Flagship modular PDP | Under-frame latch close-up photo |

---

## 2. Evidence-Slotted Content Brief Template

```markdown
# Content Brief: [Working Title]
- **Target URL**: `/blogs/...`
- **Primary Query**: `...` | **Secondary Queries**: `...`
- **Reader Persona & Core Job**: What decision or problem are they trying to finish in the next 5 minutes?
- **Opening Answer Block (First 120 Words)**: Direct takeaway + summary table/jump links (zero filler intro).

## Outline & Mandatory Evidence Slots
### H2: [Question/Decision Heading 1]
- Key points to cover: ...
- 📌 **[EVIDENCE SLOT]**: Insert [exact measurement table / real test photo / benchmark log / customer quote].
- 🔗 **Internal Link Out**: Link `[descriptive anchor]` → `/collections/...` (or related pillar post).

### H2: [Question/Decision Heading 2]
- Key points to cover: ...
- 📌 **[EVIDENCE SLOT]**: ...

## Semantic Entities & Terms to Cover Naturally
- Entities: `[Term 1]`, `[Standard 2]`, `[Metric 3]`

## Pre-Publish Fact Check
- [ ] Verify current pricing / availability / spec numbers match live PDPs or official docs
- [ ] Confirm 3+ inbound internal links added from older high-authority posts to this new URL
```

---

## 3. Internal Link Insertion Sheet (Pre-Launch Ready)

| Priority | Source Page (From) | Target Page (To) | Placement Section | Exact Recommended Sentence & `[Anchor Text]` |
| :--- | :--- | :--- | :--- | :--- |
| `P1` | `/blogs/small-living-room-layout` | `/collections/apartment-sofas` | H2 "Choosing Proportionate Seating" | "For rooms narrower than 11 feet, browse our [80-inch apartment-sized sofas](/collections/apartment-sofas) designed with slim 4-inch track arms." |

---

## 4. GSC Candidate Handoff and Layer 2 Review

### Layer 1: deterministic candidate, not a finished link recommendation

Run from `skills/dtc-seo-content/`:

```bash
python3 scripts/analyze_internal_links.py --dir ./src \
  --gsc-pages-csv ./gsc-pages.csv \
  --gsc-query-page-csv ./gsc-query-page.csv \
  --pretty
```

The same optional CSV arguments work with `--url`. The page export needs `page/clicks/impressions/ctr/position`; query/page also needs `query`. URLs normalize to paths before joining to the graph. Only graph routes and graph edges establish page inclusion, existing links, contextual inlinks, and orphan status.

Each `gsc_prioritized_link_opportunities` row is a handoff object:

| Field | Layer 1 meaning | Layer 2 obligation |
| :--- | :--- | :--- |
| `source` / `target` | Graph editorial route and underlinked commercial route joined to GSC paths | Open both final URLs/files; confirm indexability, canonical destination, and a real user journey |
| `priority` / `priority_reason` | Categorical graph + GSC evidence, not a traffic forecast | Check business context and evidence freshness; never promise ranking/click gains |
| `target_evidence` | Graph inlinks plus page metrics, eligible striking queries, and excluded informational-query evidence | Check query/Page fit and whether the target actually satisfies the query intent |
| `source_evidence` | GSC exposure for an editorial source without an existing graph edge to target | Find a specific relevant section; exposure alone is not topical fit |
| `requires_semantic_review: true` | Mandatory gate | Reject or defer the pair when fit cannot be supported by observed content |
| `anchor: null` / `insertion_context: null` | No fabricated wording or placement | Write these only after reading the source and target |

Only commercial, transactional, or comparison-intent queries at positions 4–15 enter `striking_distance_queries`, with `intent_bucket` and matched `intent_evidence`. Other queries in that position range remain visible in `excluded_noncommercial_position_4_to_15_queries` and do not trigger P1. This rule-based intent label is prioritization evidence, not a substitute for reading the query and page.

An exposed PLP/PDP with fewer than two contextual inlinks stays eligible at any impression level. Zero inlinks plus at least 1,000 impressions escalates it to P1; lower-exposure underlinked pages remain P2 rather than disappearing. Eligible commercial striking-distance targets are P1.

To bound large-graph output, each target gets at most three unlinked editorial sources with GSC impressions, ranked by impressions then clicks. Zero-exposure sources are not emitted, and all candidates are capped at 100 rows after priority/evidence ordering. Consult `gsc_prioritized_link_opportunities_limits`; omission means only “not in this deterministic shortlist,” never “topically irrelevant.” Run separate content/source discovery when the shortlist has no valid fit.

### Layer 2: insertion worksheet

Complete this worksheet only for pairs that passed review:

| Source + Existing H2/H3 | Target | Observed Topical Fit & Reader Need | Natural Descriptive Anchor | Exact Insertion Sentence | Reviewer / Date |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `/blogs/...` + verbatim existing heading | `/collections/...` | Quote or summarize the relevant source passage and the target category it helps reach | Anchor written from the actual source sentence | Ready-to-paste sentence; no invented source section | Name + date |

Rules:
- Do not invent an anchor, sentence, heading, target inventory, product attribute, or contextual claim. If a suitable passage does not exist, mark `Needs content edit` instead of forcing a link.
- Anchor text must describe the destination accurately in the surrounding sentence. Avoid generic anchors and repeated exact-match keyword stuffing.
- Use one useful contextual placement; do not add duplicates when the graph already contains that source→target edge.
- Preserve the source page's primary intent. A link should help the reader's next decision, not turn an informational guide into a doorway page.

## 5. Post-Insertion Verification

1. **Pre-deployment**: Resolve source/target to the intended canonical URLs; verify target availability and that the proposed source section exists in the version being edited.
2. **Content diff**: Confirm the exact anchor and insertion sentence were deployed once, are visible to users, and do not misrepresent the target.
3. **Graph re-scan**: Re-run the same `--dir` or sampled `--url` mode. Verify the new contextual edge, the target's changed inlink count, and the absence of broken/duplicate links. Declare an orphan fixed only when the graph now shows an inbound contextual link.
4. **Read-version check**: If content is client-rendered, record whether the graph saw initial HTML or rendered DOM; do not generalize one version to the other.
5. **Outcome ledger**: Record deployment date and review date separately. Later rankings, impressions, clicks, and conversions are observed outcomes requiring fresh GSC/analytics evidence—not guaranteed effects of insertion.
