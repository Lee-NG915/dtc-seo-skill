# Storefront Copy, pSEO Gate & Interactive Tool Templates

## 1. Buyer Objection → Atomic Proof Table Template (Operator View)

| Rank | Buyer Hesitation (Shopper Verbatim) | Category Driver | Atomic Proof to Display (Data / Policy / UGC) | Exact Page Placement |
| :--- | :--- | :--- | :--- | :--- |
| 1 | *"Will this 3-seater fit through my 30-inch apartment door and elevator?"* | Delivery / Fit Fear (`#1` furniture return reason) | Individual box dimensions (`Box 1: 37"×35"×24"`), removable legs (`min doorway: 26"`), 30-second doorway check diagram | PDP Buy-Box Accordion ("Dimensions & Doorway Fit") + Strategic FAQ #1 |
| 2 | *"Does performance bouclé pill or snag with cats?"* | Material Durability | `75,000` rub-count abrasion rating, tight-loop weave macro photo, free swatch CTA + verified cat-owner review | PDP Fabric Selector Tooltip + PLP Below-Grid Material Table |

---

## 2. Programmatic SEO (pSEO) High-ROI DTC Playbooks

| Playbook Pattern | URL Pattern | Required Unique Data Per Page | Minimum Quality Gate |
| :--- | :--- | :--- | :--- |
| **Brand / Model Comparison** | `/compare/<our-model>-vs-<competitor-model>` | Side-by-side verified dimensions, frame/material build, warranty, price, lead time, honest "Who Competitor X is better for" | Honest trade-off analysis; dated price/spec verification note |
| **Attribute × Category Curated PLP** | `/collections/<material>-<category>` (e.g., `/collections/solid-walnut-bed-frames`) | Live filtered SKU grid (`>= 4` in-stock items), material-specific care/durability table, bespoke FAQs | Auto-`noindex` if in-stock SKU count drops below 3 |
| **Room / Dimension Guides** | `/guides/<size>-sofa-for-<room-size>` | Exact floor-plan layout SVG/diagram, walkway clearance math (`30"–36"` rule), matching in-stock SKUs | Unique layout geometry per size—never spun prose |

---

## 3. Product-Led SEO Interactive Tool Specification Template

```markdown
### Tool Name: [e.g., Living Room & Doorway Sofa Fit Calculator]
- **Target Queries**: `what size sofa for 12x15 living room`, `sofa doorway clearance calculator`, `will sofa fit through door`
- **Canonical URL**: `/tools/sofa-fit-calculator`
- **User Inputs (30-Second Completion)**:
  1. Room Width & Length (`ft` / `cm` toggle)
  2. Narrowest Doorway / Hallway Width (`in` / `cm`)
  3. Seating Goal (`2–3 people`, `4–5 people`, `L-shape lounger`)
- **Output Result**:
  - Max recommended sofa width & depth (preserving `30"` traffic flow)
  - Pass / Caution / Fail badge on doorway delivery clearance
  - **Instant Filtered Product Recommendations**: 3–4 matching in-stock SKUs whose boxed dimensions pass the user's doorway width!
- **Engineering Notes**:
  - Render static SEO H1, instructions, worked examples, and FAQs in SSR HTML so crawlers index full topical value.
  - Keep interactive state client-side; canonicalize `?w=...` share URLs back to `/tools/sofa-fit-calculator`.
```
