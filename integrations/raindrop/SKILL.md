---
name: raindrop-blog-drafts
description: Turn saved Raindrop.io bookmarks, notes, and highlights into brand- and event-grounded blog drafts with a human-picked, human-reviewed destination-specific "Why this matters" note, then push unpublished drafts to Shopify (Phase 1) or WordPress (Phase 2). Use for long-form blog ideation and draft preparation from Raindrop bookmarks.
---

# Raindrop Ideation to Blog Drafts

Turn saved Raindrop.io bookmarks into unpublished blog drafts for one chosen destination site at a time. The agent pulls, clusters, drafts the "Why this matters" note, and prepares the article draft. The human picks the idea and destination, reviews the note before outlining, reviews the rendered draft, and publishes in Shopify or WordPress.

This workflow covers long-form blog posts only. Social posts stay separate.

## Privacy and safety rules

- Before writing anything under `brands/<business-slug>/`, verify `brands/` and the concrete output files are gitignored and untracked (`scripts/raindrop_ideas.py` enforces this fail-closed on every write and before `publish`).
- Never commit anything under `brands/`. Never paste Raindrop tokens, Shopify tokens, WordPress application passwords, real store URLs, or real blog GIDs into tracked docs, issues, or pull requests.
- Keep secrets strictly in environment variables (`RAINDROP_TOKEN`, `SHOPIFY_ACCESS_TOKEN`, `WORDPRESS_USERNAME`, `WORDPRESS_APP_PASSWORD`). Local `brands/<business-slug>/blog/config.json` may hold non-secret defaults only and rejects secret keys.
- Check `Site:` in `brands/<business-slug>/brand.md` before reusing a folder. Do not mix distinct businesses in one folder.
- Use `scripts/raindrop_ideas.py publish` as the sole operator-facing CMS write command. Never bypass it with raw CMS uploads.

## Phase 0 — Intake and backlog

1. Pull bookmarks, owner notes, and paginated highlights from Raindrop (by collection, tag such as `blog-ideas`, or both), or ingest an offline JSON export:

```sh
RAINDROP_TOKEN=... python3 scripts/raindrop_ideas.py pull \
  --business BUSINESS_SLUG --collection 0 --tag blog-ideas
```

2. Processed bookmarks are deduplicated automatically across reruns (ID-first with a URL-only fallback). Reruns do not recreate already-processed or skipped items.
3. Load grounded clustering context from `brands/<business-slug>/brand.md`, optional `brands/<business-slug>/catalog.md`, and active Event Minder files (`brands/<business-slug>/events/<YYYY-MM-DD>-<event-slug>.md`, using in-file target dates rather than filename dates, with legacy `launch-plan.md` only when unrepresented):

```sh
python3 scripts/raindrop_ideas.py context --business BUSINESS_SLUG
```

4. Cluster unpicked ideas using only the loaded brand, catalog, and active event files. Preserve `[site: /path]`, `[owner]`, `[guess]`, and `[unknown]` provenance marks; never invent brand facts, prices, dates, or customer proof. Save cluster notes with `cluster`.
5. **Stop for a human pick.** Present the clustered backlog and ask the human to pick **both** the idea and the **concrete destination site** (Shopify store + blog GID, or WordPress HTTPS site URL). Record the pick:

```sh
python3 scripts/raindrop_ideas.py pick --business BUSINESS_SLUG \
  --idea IDEA_ID --cms shopify --destination SITE_SLUG \
  --shop-domain SHOP_DOMAIN --blog-id 'gid://shopify/Blog/<BLOG_ID>'
```

Re-picking an existing destination key for a different concrete target automatically clears prior relevance, note, draft, and approval state so the new site starts fresh.

## Phase 0b — Destination-specific "Why this matters"

Do not write a "Why this matters" note or article draft until the human has picked the idea and destination.

1. Read `integrations/raindrop/why-this-matters-prompt.md` and assess fit for the single chosen destination using `brand.md`, Shopify products/collections when applicable (`catalog.md`), and active Event Minder events.
2. **Weak fit:** If relevance to the chosen site is weak, flag it and skip that destination rather than forcing a post:

```sh
python3 scripts/raindrop_ideas.py why --business BUSINESS_SLUG \
  --idea IDEA_ID --destination-key shopify:SITE_SLUG \
  --fit weak --reason "Explain why this bookmark does not fit this site's audience or offer"
```

3. **Strong fit:** Write a 2–3 paragraph note specific to that destination (never reuse a write-up across brands or CMS targets):
   - Paragraph 1: What the source says and why it is interesting or timely. Cite and link the exact source URL. Quote only short excerpts.
   - Paragraph 2: Why it is relevant to this specific site from `brand.md` (audience, offer, voice), Shopify products/collections when applicable, and active Event Minder events. Do not invent facts; keep provenance marks.
   - Paragraph 3: The angle or takeaway for this site's readers in the brand's voice.
4. Save the note on the backlog entry (`--placement intro` or `--placement editors_note`, plus optional `--short-summary` for Shopify `summary` / WordPress `excerpt`):

```sh
python3 scripts/raindrop_ideas.py why --business BUSINESS_SLUG \
  --idea IDEA_ID --destination-key shopify:SITE_SLUG \
  --fit strong --file brands/BUSINESS_SLUG/blog/note.md \
  --placement intro --short-summary "Optional 1-2 sentence summary"
```

5. **Stop for human review before outlining.** Ask the human to verify this checklist before proceeding:
   - [ ] Does the note accurately summarize the source and cite/link the exact original URL with short excerpts only?
   - [ ] Are all brand, product/collection, and active-event claims grounded in `brand.md`, `catalog.md`, and active Event Minder files with `[site]`/`[owner]`/`[guess]`/`[unknown]` marks respected (no fabricated claims, prices, or dates)?
   - [ ] Does the note cover source/timeliness, site-specific relevance, and reader takeaway in the brand's voice for **this** destination?
   - [ ] If the note, placement, or short summary needs edits, edit it now before approving.

Only after the human confirms, record approval:

```sh
python3 scripts/raindrop_ideas.py approve-why --business BUSINESS_SLUG \
  --idea IDEA_ID --destination-key shopify:SITE_SLUG
```

## Outline and local draft

Do not draft the outline or article until `approve-why` has completed.

1. Draft a concise outline/brief grounded in the approved note, `brand.md`, and active events. If the operator explicitly asks for keyword or search-intent research, optionally consult `recipes/insightfulpipe-ahrefs.md`.
2. Draft the article body (supplying either `body_markdown` or `body_html`, never both, so the review file and CMS payload stay identical) and save it via `save-draft` (which embeds the approved "Why this matters" note as the intro or labeled Editor's Note and carries the optional short summary):

```sh
python3 scripts/raindrop_ideas.py save-draft --business BUSINESS_SLUG \
  --idea IDEA_ID --destination-key shopify:SITE_SLUG \
  --draft brands/BUSINESS_SLUG/blog/draft-input.json
```

3. Ask the human to review the rendered local draft (`brands/<business-slug>/blog/drafts/<idea>-<hash>--<dest>.md`) and approve it:

```sh
python3 scripts/raindrop_ideas.py approve-draft --business BUSINESS_SLUG \
  --idea IDEA_ID --destination-key shopify:SITE_SLUG
```

Any later edit to the "Why this matters" note (text, placement, or short summary) automatically invalidates prior note and draft approvals until the note is re-approved, the draft is regenerated via `save-draft`, and `approve-draft` is re-run.

## Phase 1 (Shopify) and Phase 2 (WordPress) — Draft-only CMS push

1. Validate and inspect the exact dry-run payload first (makes zero network requests):

```sh
python3 scripts/raindrop_ideas.py validate --business BUSINESS_SLUG \
  --idea IDEA_ID --destination-key shopify:SITE_SLUG --require-draft

python3 scripts/raindrop_ideas.py publish --business BUSINESS_SLUG \
  --idea IDEA_ID --destination-key shopify:SITE_SLUG --dry-run
```

2. Push an unpublished draft only after explicit human confirmation, passing **both** `--approve-publish` and `BLOG_DRAFT_ALLOW_PUBLISH=1`:

- **Phase 1 — Shopify (`isPublished: false`, no `publishDate`):**

```sh
BLOG_DRAFT_ALLOW_PUBLISH=1 SHOPIFY_ACCESS_TOKEN=... \
  python3 scripts/raindrop_ideas.py publish --business BUSINESS_SLUG \
  --idea IDEA_ID --destination-key shopify:SITE_SLUG --approve-publish
```

- **Phase 2 — WordPress (`status: "draft"`, HTTPS Basic Auth):**

```sh
BLOG_DRAFT_ALLOW_PUBLISH=1 WORDPRESS_USERNAME=... WORDPRESS_APP_PASSWORD=... \
  python3 scripts/raindrop_ideas.py publish --business BUSINESS_SLUG \
  --idea IDEA_ID --destination-key wordpress:SITE_SLUG --approve-publish
```

3. Confirm the created draft ID in the output and remind the human to review and publish manually in Shopify Admin or WordPress Admin.

## Out of scope for v1

- Auto-publishing, scheduling (`publishDate`), or changing any draft to published.
- Generating or uploading featured images.
- Pushing or reusing one write-up/draft across multiple brands or CMS targets at once.
- Multi-language variants or mutating Raindrop bookmarks/tags via write APIs.
