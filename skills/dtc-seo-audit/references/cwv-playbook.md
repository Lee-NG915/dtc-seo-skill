# Core Web Vitals (CWV) Surgery Playbook for DTC Storefronts

Target p75 Real-User Field Thresholds:
- **LCP (Largest Contentful Paint)** <= `2.5s`
- **INP (Interaction to Next Paint)** <= `200ms`
- **CLS (Cumulative Layout Shift)** <= `0.1`

---

## 1. Top 5 Slowest Page Archetypes Diagnostic Checklist

When the user asks to speed up their site or fix Core Web Vitals, inspect these 5 templates first:

1. **Homepage**: Auto-playing hero video or multi-slide hero carousel with `loading="lazy"` on slide 1; un-sized promo bar shifting layout after hydration.
2. **Collection / Category Page (PLP)**: Rendering 48+ high-res product cards + hover-swap secondary images + client-side filter facets + "Quick Add" modals per card.
3. **Product Detail Page (PDP)**: Heavy 3rd-party review widget (`Yotpo`/`Judge.me`/`Loox`), BNPL Financing badges (`Klarna`/`Afterpay`), live chat (`Gorgias`/`Intercom`), and 3D/AR viewers all executing synchronously on load.
4. **High-Traffic Blog / Buying Guide**: Uncompressed inline PNGs, heavy Table-of-Contents / share plugins, embedded YouTube `<iframe>` without facade.
5. **Landing / Comparison Page**: Hydration of full client component bundles where static HTML/RSC suffices.

---

## 2. High-ROI Fixes Ranked by Impact

### Fix 1: Eliminate Above-the-Fold LCP Delays (Highest LCP Gain)
- **Never** put `loading="lazy"` or JS fade-in opacity (`opacity: 0` until JS loads) on the LCP hero banner or primary PDP gallery image!
- Preload and prioritize the exact responsive LCP image:
  ```html
  <img
    src="/hero-sofa-1200.webp"
    srcset="/hero-sofa-640.webp 640w, /hero-sofa-1200.webp 1200w, /hero-sofa-1920.webp 1920w"
    sizes="(max-width: 768px) 100vw, 50vw"
    width="1200"
    height="800"
    fetchpriority="high"
    decoding="sync"
    alt="Modular cognac leather sectional sofa in apartment living room"
  />
  ```
- On Shopify Liquid (`image_tag`): pass `preload: true, fetchpriority: 'high', loading: 'eager'` ONLY on the first visible product/hero image; keep `loading: 'lazy'` on gallery images 2+.

### Fix 2: Defer 3rd-Party App & Marketing Script Hydration (Highest INP Gain)
- Audit every external script reported in `fetch_page.py -> cwv_and_scripts`.
- **Chat widgets (`Gorgias`, `Zendesk`, `Intercom`)**: Replace eager boot with a lightweight static launcher button; load the vendor SDK only on `pointerdown` / `mouseover` or after a 5-second idle fallback.
- **Review widgets on PDP**: Server-render (or metafield-render) the aggregate star count `(4.8 ★ · 312 reviews)` in the buy box; lazy-load the full interactive review feed via `IntersectionObserver` when the user scrolls near `#reviews`.
- **Next.js `<Script>`**: Move pixels, heatmaps, and popup managers to `strategy="lazyOnload"` (or Web Worker via Partytown where verified compatible).

### Fix 3: Lock Layout Slots Against CLS (Highest CLS Gain)
- Explicit `width` and `height` (or CSS `aspect-ratio: 4 / 3`) on every `<img>` and `<video>`.
- Reserve min-height skeleton containers for:
  - Top sticky announcement / geo-currency switch bars (`min-height: 40px`)
  - Buy-box BNPL installment callouts (`min-height: 24px`)
  - Star rating summary row under PDP H1 (`min-height: 22px`)
- Use `font-display: swap` or `optional` with metric-matched fallback fonts (`size-adjust`) to eliminate font-swap reflow.
