# Raindrop.io Ideation to Blog Drafts

Repo-owned scripts and prompts for turning Raindrop.io bookmarks (plus owner notes and highlights) into brand- and event-grounded blog drafts for Shopify (Phase 1) and WordPress (Phase 2).

The agent drafts; the human picks, reviews, and publishes.

## File layout

```text
integrations/raindrop/
  SKILL.md                     end-to-end agent workflow and review gates
  README.md                    setup, auth, configuration, and commands
  why-this-matters-prompt.md   destination-specific 2-3 paragraph prompt and checklist
scripts/raindrop_ideas.py      sole operator-facing CLI (pull, context, pick, why, drafts, publish)
publishers/
  __init__.py                  shared dual publish gate, target normalizers, secret redaction
  shopify.py                   Phase 1 Shopify Admin GraphQL articleCreate (isPublished: false)
  wordpress.py                 Phase 2 WordPress REST /wp-json/wp/v2/posts (status: draft)
tests/test_raindrop_blog_drafts.py
brands/<business>/blog/        gitignored private state created on first run
  backlog.json
  backlog.md
  config.json                  optional non-secret per-business target defaults
  drafts/
```

## Authentication and environment variables

Keep all secrets in environment variables. Never commit secrets, real store domains, or real blog GIDs into tracked files or issues.

| Variable | Required for | Notes |
|---|---|---|
| `RAINDROP_TOKEN` | `pull` (live REST) | Raindrop test token (single owner account) or OAuth2 Bearer access token. Read-only `GET` endpoints only. |
| `BLOG_DRAFT_ALLOW_PUBLISH` | `publish` (non-dry-run) | Must be set to `1` alongside `--approve-publish` before any CMS request is sent. |
| `SHOPIFY_ACCESS_TOKEN` | Phase 1 Shopify `publish` | Admin API access token with `write_content` (or `write_online_store_pages`). |
| `SHOPIFY_SHOP_DOMAIN` | Phase 1 Shopify (optional env default) | Store hostname such as `example-store.myshopify.com` (also configurable via CLI or gitignored `config.json`). |
| `SHOPIFY_BLOG_ID` | Phase 1 Shopify (optional env default) | Blog GID `gid://shopify/Blog/<BLOG_ID>` (also configurable via CLI or gitignored `config.json`). |
| `SHOPIFY_API_VERSION` | Phase 1 Shopify (optional) | Admin GraphQL API version (default `2025-10`). |
| `WORDPRESS_SITE_URL` | Phase 2 WordPress (optional env default) | HTTPS WordPress base URL such as `https://blog.example.com` (plain `http://` is refused). |
| `WORDPRESS_USERNAME` | Phase 2 WordPress `publish` | WordPress username for Application Password Basic Auth. |
| `WORDPRESS_APP_PASSWORD` | Phase 2 WordPress `publish` | WordPress Application Password (HTTPS only). |

### Raindrop REST vs optional MCP

- **Canonical path (this repo):** `scripts/raindrop_ideas.py pull` calls Raindrop REST v1 (`GET /rest/v1/raindrops/{collectionId}` and paginated `GET /rest/v1/highlights` / `/highlights/{collectionId}`) with `Authorization: Bearer <token>`, stopping cleanly on HTTP 429 and surfacing `X-RateLimit-Reset`.
- **Optional MCP helper:** If your assistant host has Raindrop's hosted MCP (`https://api.raindrop.io/rest/v2/ai/mcp`) or a local MCP connector enabled for reading/browsing bookmarks, you can export selected items to JSON and ingest them with `pull --input <file.json>`. The repo scripts still own deduplication, privacy checks, approval binding, and draft publishing.

## Optional per-business local config (non-secret only)

You may save non-secret defaults in the gitignored file `brands/<business-slug>/blog/config.json`:

```json
{
  "collection_id": 0,
  "tag": "blog-ideas",
  "destinations": {
    "shopify:main-store": {
      "shopify_shop_domain": "example-store.myshopify.com",
      "shopify_blog_id": "gid://shopify/Blog/<BLOG_ID>",
      "shopify_author": "Editorial Team"
    },
    "wordpress:editorial": {
      "wordpress_site_url": "https://blog.example.com"
    }
  }
}
```

Any secret-like key (`token`, `password`, `secret`, `api_key`, `authorization`, `cookie`) in `config.json` is rejected on load.

## Typical command sequence

From the repository root with Python 3.8+ (standard library only):

```sh
# 1. Pull bookmarks + highlights (or pass --input export.json)
RAINDROP_TOKEN=... python3 scripts/raindrop_ideas.py pull --business example --tag blog-ideas

# 2. Load grounded brand, catalog, and active Event Minder context
python3 scripts/raindrop_ideas.py context --business example

# 3. Record human pick of idea + concrete destination target
python3 scripts/raindrop_ideas.py pick --business example --idea rd-101 \
  --cms shopify --destination main-store \
  --shop-domain example-store.myshopify.com --blog-id 'gid://shopify/Blog/<BLOG_ID>'

# 4. Save destination-specific 2-3 paragraph "Why this matters" note (or --fit weak --reason ...)
python3 scripts/raindrop_ideas.py why --business example --idea rd-101 \
  --destination-key shopify:main-store --fit strong \
  --file brands/example/blog/why.md --placement intro --short-summary "Short summary"

# 5. Human reviews the note and approves before outlining
python3 scripts/raindrop_ideas.py approve-why --business example --idea rd-101 \
  --destination-key shopify:main-store

# 6. Save local draft and approve after human review
python3 scripts/raindrop_ideas.py save-draft --business example --idea rd-101 \
  --destination-key shopify:main-store --draft brands/example/blog/draft-in.json
python3 scripts/raindrop_ideas.py approve-draft --business example --idea rd-101 \
  --destination-key shopify:main-store

# 7. Dry-run first, then push an unpublished draft with both publish gates
python3 scripts/raindrop_ideas.py publish --business example --idea rd-101 \
  --destination-key shopify:main-store --dry-run

BLOG_DRAFT_ALLOW_PUBLISH=1 SHOPIFY_ACCESS_TOKEN=... \
  python3 scripts/raindrop_ideas.py publish --business example --idea rd-101 \
  --destination-key shopify:main-store --approve-publish
```

## Draft-only guarantee and cleanup

- **Phase 1 (Shopify):** Always sends `isPublished: false`, omits `publishDate`, sends `author: {"name": ...}`, and verifies the GraphQL response reports `isPublished: false` with zero `userErrors`.
- **Phase 2 (WordPress):** Always sends `status: "draft"` over HTTPS, omits `tags` unless positive integer term IDs are provided, and verifies the response returns `status: "draft"`.
- **Manual cleanup:** Local files stay under gitignored `brands/<business-slug>/blog/` and can be deleted locally. Any created CMS drafts remain unpublished until the owner publishes or deletes them in Shopify Admin or WordPress Admin.
