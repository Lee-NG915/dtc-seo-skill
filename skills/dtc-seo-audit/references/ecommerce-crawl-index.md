# DTC E-Commerce Crawl, Indexation & Inventory State Reference

Concrete architecture rules and code fixes for Shopify Liquid, Next.js App Router, and Astro storefronts.

---

## 1. Shopify Dual-URL Canonical & Internal Link Fix

**Problem**: By default, Shopify collection grids generate links like `/collections/living-room/products/owen-sofa` while canonicalizing to `/products/owen-sofa`. This splits internal link equity and wastes crawl budget across `N collections × M products`.

**Engineer Fix (Shopify Liquid `card-product.liquid` / `product-grid-item.liquid`)**:
```liquid
{# Replace: {{ product.url | within: collection }} #}
<a href="{{ product.url }}">{{ product.title | escape }}</a>
```
Verify that every collection card links directly to `{{ product.url }}` (`/products/<handle>`).

---

## 2. Faceted Navigation (Filter & Sort Parameters) Governance

| URL Pattern | Search Demand? | Crawl & Index Rule |
| :--- | :--- | :--- |
| Core Category (`/collections/sofas`) | High | `200 OK`, self-canonical, in XML sitemap, unique H1 + intro/FAQ |
| Curated Sub-Collection with Demand (`/collections/leather-sectional-sofas`) | Medium–High (verified) | Dedicated clean URL slug, `200 OK`, self-canonical, >= 3 products in stock |
| Single Filter Param (`?filter.v.option.color=grey`) | Usually Low / Duplicate | Canonicalize to clean parent `/collections/sofas`; `noindex, follow` if crawlable; avoid internal `<a href>` where UI state suffices |
| Multi-Select Filter Combos (`?filter.p.m.material=leather&filter.v.price.gte=500&sort_by=price-ascending`) | Zero | Block in `robots.txt` (`Disallow: /*?*filter.*&*filter.*`, `Disallow: /*?*sort_by=*`) + render filter controls without crawlable `<a href>` |

**Next.js App Router Dynamic Metadata Guard (`app/collections/[slug]/page.tsx`)**:
```tsx
export async function generateMetadata({ params, searchParams }: Props): Promise<Metadata> {
  const { slug } = await params;
  const sp = await searchParams;
  const hasFilters = Object.keys(sp).length > 0;

  return {
    alternates: {
      canonical: `https://example.com/collections/${slug}`,
    },
    robots: hasFilters
      ? { index: false, follow: true }
      : { index: true, follow: true },
  };
}
```

---

## 3. Pagination & "Load More" Rules

- **Never** set `<link rel="canonical" href="/collections/sofas">` on `/collections/sofas?page=2`. Google treats page 2 as a duplicate of page 1 and drops products listed deeper in the catalog from discovery!
- **Correct Pattern**:
  - Give each paginated page a self-referencing canonical (`/collections/sofas?page=2` → canonical `/collections/sofas?page=2`).
  - Render real `<a href="/collections/sofas?page=2">` links in SSR HTML even if infinite scroll / "Load More" enhances UX via JS.

---

## 4. Product Variants: Separate URLs vs. Single Canonical PDP

| Decision Factor | Keep Single Canonical PDP (`/products/luna-chair`) | Split into Indexable Variant URLs (`/products/luna-chair-emerald-velvet`) |
| :--- | :--- | :--- |
| Non-brand search demand by attribute | Low (e.g., sizes `S / M / L`, minor shade codes) | High distinct queries (e.g., `emerald green velvet accent chair`, `walnut vs oak dining table`) |
| Unique visual & copy assets | Shared photos and description | Variant-specific gallery, H1, room styling, and reviews |
| Structured Data | `ProductGroup` with `variesBy` + `hasVariant` `Product` array | Self-canonical `Product` per URL + cross-linked variant swatches (`<a href>`) |

---

## 5. Out-of-Stock & Discontinued SKU 4-State Matrix

Never blanket-redirect discontinued products to the homepage (Google treats mass irrelevant redirects to `/` as Soft-404s and drops all accumulated backlink equity).

1. **Temporarily Out of Stock (Restocking)**:
   - Keep `200 OK` and self-canonical.
   - Update Schema `Offer.availability` to `https://schema.org/OutOfStock` (or `BackOrder` with `availabilityStarts`).
   - Display restock date / email waitlist + 3–4 in-stock comparable alternatives above the fold.
2. **Permanently Discontinued — Direct Successor Exists**:
   - `301 Redirect` to the exact successor model (`/products/sofa-v1` → `/products/sofa-v2`), and remove the old URL from `sitemap.xml`.
3. **Permanently Discontinued — No Exact Successor, High Backlinks / Traffic**:
   - Keep `200 OK` as an informative archived product spec page with clear "Discontinued" notice + prominent internal links to the closest current SKUs and parent collection. Remove from active collection grids.
4. **Permanently Removed — Zero Backlinks, Zero Traffic, No Replacement**:
   - Return proper HTTP `404` or `410 Gone` and remove from `sitemap.xml` and all internal links.
