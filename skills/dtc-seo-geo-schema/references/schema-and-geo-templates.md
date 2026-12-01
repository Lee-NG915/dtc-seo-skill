# Production JSON-LD, `robots.txt` AI Policy & `llms.txt` Templates

## 1. Multi-Variant DTC `ProductGroup` JSON-LD (Shopify / Next.js Ready)

```json
{
  "@context": "https://schema.org",
  "@type": "ProductGroup",
  "@id": "https://example.com/products/owen-sectional#productgroup",
  "name": "Owen Modular Chaise Sectional Sofa",
  "description": "Kiln-dried solid ash frame modular sectional with 100,000-rub performance fabric and removable washable covers.",
  "url": "https://example.com/products/owen-sectional",
  "productGroupID": "OWEN-SEC",
  "brand": {
    "@type": "Brand",
    "name": "ExampleHome"
  },
  "variesBy": [
    "https://schema.org/color",
    "https://schema.org/material"
  ],
  "aggregateRating": {
    "@type": "AggregateRating",
    "ratingValue": "4.8",
    "reviewCount": "214"
  },
  "hasVariant": [
    {
      "@type": "Product",
      "sku": "OWEN-SEC-COGNAC",
      "name": "Owen Modular Chaise Sectional Sofa — Cognac Full-Grain Leather",
      "image": "https://example.com/images/owen-cognac-front.webp",
      "color": "Cognac",
      "material": "Full-Grain Leather",
      "offers": {
        "@type": "Offer",
        "url": "https://example.com/products/owen-sectional?variant=101",
        "priceCurrency": "USD",
        "price": "2499.00",
        "availability": "https://schema.org/InStock",
        "itemCondition": "https://schema.org/NewCondition",
        "shippingDetails": {
          "@type": "OfferShippingDetails",
          "shippingRate": {
            "@type": "MonetaryAmount",
            "value": "0.00",
            "currency": "USD"
          },
          "shippingDestination": {
            "@type": "DefinedRegion",
            "addressCountry": "US"
          }
        },
        "hasMerchantReturnPolicy": {
          "@type": "MerchantReturnPolicy",
          "applicableCountry": "US",
          "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow",
          "merchantReturnDays": 30,
          "returnMethod": "https://schema.org/ReturnByMail"
        }
      }
    }
  ]
}
```

---

## 2. Blog / Buying Guide `Article` + `Person` + `BreadcrumbList` (`@graph`)

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "BlogPosting",
      "@id": "https://example.com/blogs/guides/modular-sofa-buying-guide#article",
      "headline": "How to Choose a Modular Sofa for Small Apartments (2026 Sizing Guide)",
      "description": "Exact doorway clearance formulas, rub-count durability benchmarks, and layout dimensions tested across 12 apartment floorplans.",
      "image": "https://example.com/images/modular-guide-hero.webp",
      "datePublished": "2026-06-15T08:00:00Z",
      "dateModified": "2026-11-20T10:30:00Z",
      "author": {
        "@type": "Person",
        "name": "Alex Chen",
        "jobTitle": "Lead Furniture Product Engineer",
        "url": "https://example.com/authors/alex-chen",
        "sameAs": [
          "https://www.linkedin.com/in/alexchen-example"
        ]
      },
      "publisher": {
        "@type": "Organization",
        "name": "ExampleHome",
        "logo": {
          "@type": "ImageObject",
          "url": "https://example.com/logo.png"
        }
      },
      "mainEntityOfPage": "https://example.com/blogs/guides/modular-sofa-buying-guide"
    },
    {
      "@type": "BreadcrumbList",
      "itemListElement": [
        { "@type": "ListItem", "position": 1, "name": "Home", "item": "https://example.com/" },
        { "@type": "ListItem", "position": 2, "name": "Buying Guides", "item": "https://example.com/blogs/guides" },
        { "@type": "ListItem", "position": 3, "name": "Modular Sofa Sizing Guide", "item": "https://example.com/blogs/guides/modular-sofa-buying-guide" }
      ]
    }
  ]
}
```

---

## 3. DTC Storefront `robots.txt` With Explicit AI Search Crawler Policy

```txt
User-agent: *
Allow: /
Disallow: /cart
Disallow: /checkout
Disallow: /account
Disallow: /orders
Disallow: /search
Disallow: /*?*sort_by=*
Disallow: /*?*filter.*&*filter.*

# Explicitly welcome AI Search & Citation bots
User-agent: OAI-SearchBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Claude-SearchBot
Allow: /

# Optional: Uncomment ONLY if opting out of foundation model training
# User-agent: GPTBot
# Disallow: /
# User-agent: Google-Extended
# Disallow: /

Sitemap: https://example.com/sitemap.xml
```

---

## 4. Clean `llms.txt` Template (DTC Store or Personal Blog)

```markdown
# BrandName / BlogName

> Concise 1-sentence positioning: Direct-to-consumer solid wood & performance-fabric furniture engineered for apartment living, shipping across US/CA/AU with a 30-day home trial.

## Core Product Categories
- [Modular & Sectional Sofas](https://example.com/collections/modular-sofas): 80" to 124" configurations with removable washable covers and 26" doorway clearance.
- [Solid Wood Dining Tables](https://example.com/collections/dining-tables): Kiln-dried FSC walnut and oak tables for 4 to 10 guests.

## Cornerstone Buying Guides & Sizing Tools
- [Apartment Sofa & Doorway Fit Calculator](https://example.com/tools/sofa-fit-calculator): Interactive clearance and room traffic-flow calculator.
- [Leather vs. Performance Bouclé Durability Test](https://example.com/blogs/guides/leather-vs-boucle): Abrasion rub-count, stain resistance, and pet-scratch comparison.

## Policies & Support
- [Shipping, White-Glove Assembly & 30-Day Returns](https://example.com/pages/shipping-returns): Delivery lead times, box dimensions, and return fees by region.
```
