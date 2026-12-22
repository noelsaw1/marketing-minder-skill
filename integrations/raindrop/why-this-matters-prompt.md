# Prompt: Destination-Specific "Why This Matters" Note

Use this prompt only **after** a human has picked both the Raindrop bookmark and the concrete destination site. Generate a separate note per destination; never reuse one write-up across brands, Shopify stores, or WordPress sites.

## Prompt template

```text
You are writing a 2–3 paragraph "Why this matters" note for one destination site.

Source:
- Title: {title}
- URL: {url}
- Excerpt: {excerpt}
- Owner highlights: {highlights}
- Owner notes: {owner_notes}

Destination:
- Business slug: {business_slug}
- Destination key: {destination_key} ({cms}: {site_label})

Brand context (from brands/{business_slug}/brand.md — preserve [site], [owner], [guess], and [unknown] marks):
- Brand & Offer: {brand_and_offer}
- Ideal customer: {ideal_customer}
- Voice: {voice}

Commerce context (Shopify only, from brands/{business_slug}/catalog.md if present):
- Relevant products or collections: {products_or_collections_or_none}

Active events (from brands/{business_slug}/events/*.md — active in-file dates only):
- Active Event Minder events: {active_events_or_none}

Instructions:
Write 2–3 paragraphs covering:
1. What the source says and why it is interesting or timely (grounded in title, excerpt, highlights, and owner notes).
2. Why it is relevant to this specific site, using ONLY the brand file, products/collections, and active events above.
3. The angle or takeaway for this site's readers, written in the brand's voice.

Optional: If requested, also provide a 1–2 sentence `short_summary` suitable for the Shopify article `summary` or WordPress post `excerpt`.

Hard guardrails:
- Cite and link the exact original source URL ({url}).
- Quote only short excerpts (under 300 characters); never paste or rewrite the source in full.
- Do not invent facts, product claims, prices, dates, or customer proof beyond the source and brand files. Keep existing [site], [owner], [guess], and [unknown] marks where claims are tentative.
- If relevance to this chosen destination is weak, STOP, flag it as weak fit, and explain why instead of stretching the fit.
```

## Placement options

- **`intro`** (default): Embeds the approved 2–3 paragraph note at the top of the article draft.
- **`editors_note`**: Embeds the approved note in a labeled `Editor's Note: Why This Matters` section at the top of the article draft.

## Human review checklist (required before outlining or drafting)

Before running `approve-why` and moving to the outline:

- [ ] The note cites and links the exact source URL and quotes only short excerpts.
- [ ] Every claim about the business, products/collections, or upcoming events matches `brand.md`, `catalog.md`, and active Event Minder files (and does not turn `[guess]` or `[unknown]` statements into stated facts).
- [ ] The relevance and takeaway genuinely fit **this** chosen destination site rather than generic filler.
- [ ] Placement (`intro` vs `editors_note`) and optional `short_summary` are approved as written.
