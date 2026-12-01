# GH-13 Plan: Raindrop.io Ideation to Blog Draft Workflow (Shopify Phase 1, WordPress Phase 2)

- **Issue:** https://github.com/noelsaw1/marketing-minder-skill/issues/13
- **Branch:** `feat/marketing-minder-skill-gh13-raindrop-blog-drafts-2026-11-30`
- **Base SHA:** `22624d941d6665d4f4e81a6e77b369d6a697d869` (`origin/main`)
- **Governance / Qualification:** Consumer repository (no `AGENTS.md`, `SOP.md`, `PROJECT/`, `releases.db`, or hosted GitHub Actions workflows). Documented local verification gate in `README.md`: `python3 -B -m unittest discover -s tests`. Baseline observed in task clone: 8 tests passing (`tests/test_save_connections.py`: 5, `tests/test_inventory_workflows.py`: 3).
- **Task Rating:** `rated 65/40/50/55` (`pri=65 / sev=40 / appeal=50 / effort=55`), assessed 2026-11-30.
  - *Consequence / Severity (40):* Net-new feature with no existing defect, crash, or data loss; CMS publish-safety and secret-handling mistakes carry moderate risk if unguarded, mitigated by strict draft-only payloads, human review binding, and dual publish gates.
  - *Priority (65):* Operator explicitly dispatched `#13` via `/start-task` in the initiating prompt (elevated above raw severity due to explicit operator ordering).
  - *Appeal (50):* Neutral default; no user-supplied appeal score.
  - *Effort / Cheapness (55):* Self-contained Python 3.8+ stdlib scripts, Markdown skill/setup/prompt docs, and deterministic `unittest` coverage; no external dependencies or server infrastructure.
  - *Recurrence evidence:* Inspected all repository issues (`#1`–`#13`, open and closed, via `gh issue list --repo noelsaw1/marketing-minder-skill --state all`) across 2026-11-16..2026-11-30 vs 2026-11-02..2026-11-16: 0 defect/incident reports for Raindrop or blog drafting (`#13` is a net-new feature request).

---

## 1. Recon Summary & Observed Problem

### Observed gap
- `origin/main` (`22624d9`) has no Raindrop.io connector, no blog idea backlog, no destination-specific "Why this matters" workflow, and no Shopify/WordPress draft article publisher.
- Existing store and planning modules on `origin/main`:
  - `skills/marketing-manager/SKILL.md`: defines `brands/<business-slug>/brand.md` sections (`Brand`, `Ideal customer`, `Offer`, `Voice`, `Channels in use`, `Key dates`, `Site notes`, `Open questions`, `Change log`), `Site:` identity collision rule before reusing a folder, provenance marks (`[site: /path]`, `[owner]`, `[guess]`, `[unknown]`), optional `brands/<business-slug>/catalog.md`, `git check-ignore -q brands/` write guard, and module routing under `## Point the user at a module`.
  - `skills/event-minder/SKILL.md`: defines per-event files at `brands/<business-slug>/events/<YYYY-MM-DD>-<event-slug>.md` with in-file target dates (filename date is stable ID, not launch date) and legacy `launch-plan.md` fallback only when unrepresented.
  - `recipes/ecommerce.md` and `recipes/insightfulpipe-ahrefs.md`: cover store audits and optional Ahrefs/InsightfulPipe SEO briefs, not blog article creation.
  - `.gitignore` already ignores `/brands/` and `/temp/`.
- Open PRs checked (`#8`, `#10`, `#12`):
  - PR `#8` (`cursor/grok-bot-content-45c8`, open/unmerged) uses `integrations/<name>/`, `scripts/<name>.py`, `tests/test_<name>.py`, `0o700`/`0o600` atomic writes under `brands/<slug>/`, and a dual publish gate (`--approve-publish` + env var `=1` + `--dry-run`). Because PR `#8` is not merged to `main`, GH-13 stays completely self-contained on `main` and applies a stricter fail-closed `git check-ignore` guard (never returning early when `.git` is absent and checking every concrete private output path against the Git index and ignore rules).
  - PR `#12` (open) touches `skills/shipping-audit/SKILL.md`, `README.md`, `skills/marketing-manager/SKILL.md`, `CHANGELOG.md`. Our doc edits in those three shared files are single-line additions to minimize merge-conflict surface.
- Untraced / unknown external state: live Raindrop, Shopify, and WordPress credentials and target store/blog IDs are intentionally absent in this repo; network API contracts are grounded against official Raindrop REST v1, Shopify Admin GraphQL (`articleCreate` / `ArticleCreateInput` / `AuthorInput`), and WordPress REST v2 (`POST /wp-json/wp/v2/posts`) specs cited in `#13` and tested via injected recording HTTP openers.

---

## 2. Preflight Bet Check (Solution-Fit)

- **Outcome sought:** Enable an operator and agent to turn saved Raindrop.io bookmarks (plus notes and highlights) into brand- and event-grounded blog drafts with a human-picked, human-reviewed, destination-specific "Why this matters" note, and push unpublished drafts only to Shopify (Phase 1) or WordPress (Phase 2) without leaking secrets or auto-publishing.
- **Smallest viable bet (what WILL be built):**
  1. `integrations/raindrop/` docs (`SKILL.md`, `README.md`, `why-this-matters-prompt.md`) codifying the human-in-the-loop workflow (including explicit human review checklists for factual grounding, brand-claim marks, and waiting for `approve-why` before outlining), Raindrop REST auth + optional MCP note, per-business local/env configuration, and guardrails.
  2. `scripts/raindrop_ideas.py` (Python 3.8+ stdlib): the single operator-facing CLI for Raindrop pull (collection/tag + paginated highlights + ID-first dedupe with URL-only fallback), brand/event/catalog clustering context reader, human pick binding concrete non-secret destination identity (clearing prior relevance/note/draft state on retarget), per-destination "Why this matters" validator & writer (with weak-fit skip and hash-bound human-review gate), draft composer/validator + `approve-draft`, and the sole operator-facing `publish` command.
  3. `publishers/__init__.py`, `publishers/shopify.py` (Phase 1 `articleCreate` with `author: {"name": ...}`, `isPublished: false`, no `publishDate`), and `publishers/wordpress.py` (Phase 2 `POST /wp-json/wp/v2/posts` with `status: "draft"`, HTTPS-only, integer-only optional term IDs), sharing one minimal dual publish gate (`--approve-publish` + `BLOG_DRAFT_ALLOW_PUBLISH=1`), `--dry-run`, and secret redaction. Kept as library modules invoked by `scripts/raindrop_ideas.py publish` (no standalone unreviewed raw-JSON upload CLI that could bypass human pick/review).
  4. `tests/test_raindrop_blog_drafts.py`: deterministic `unittest` suite covering validation, fail-closed gitignore + tracked-leaf privacy guard, paginated pulls & fresh-process ID/URL dedupe, human gates & hash-bound invalidation, destination-identity verification & retarget reset, weak-fit skip, per-destination isolation, publish gate refusals across both providers, secret redaction, and draft-only CMS wire payloads/responses.
  5. Minimal navigation updates in `README.md`, `skills/marketing-manager/SKILL.md`, and `CHANGELOG.md`.
- **Explicit non-goals (Out of Scope for v1):**
  - Auto-publishing, scheduling (`publishDate`), or changing any CMS draft to published.
  - Generating or uploading featured images.
  - Fan-out pushing or reusing one write-up/draft across multiple brands or CMS targets at once.
  - Multi-language variants, full OAuth2 web callback server, or modifying Raindrop bookmarks/tags via write APIs.
  - Replacing or modifying PR `#8`'s social content queue.
  - Standalone unreviewed CMS upload CLIs outside `scripts/raindrop_ideas.py publish`.
  - Adding third-party Python dependencies (`requests`, `pydantic`, `pytest`) or new CI/test frameworks.
- **Alternatives rejected:**
  - *Hosted MCP-only / prompt-only workflow without scripts:* Rejected because `#13` explicitly requires repo-owned scripts (`scripts/raindrop_ideas.py`, `publishers/shopify.py`, `publishers/wordpress.py`) so dedupe, gitignore safety, weak-fit/review gates, destination binding, and draft-only publish gates are deterministically enforced rather than prompt-only conventions.
  - *Tagging processed items back in Raindrop for dedupe:* Rejected for v1 because local gitignored state under `brands/<business-slug>/blog/` requires only read-only Raindrop access (`GET`) and avoids mutating the user's Raindrop account.
  - *Standalone raw-JSON CLI on `publishers/shopify.py` and `publishers/wordpress.py`:* Rejected because it would allow pushing unpicked or unreviewed drafts directly to a CMS, bypassing human pick, weak-fit skip, and review gates.
  - *Extending `scripts/content_queue.py`:* Rejected because `scripts/content_queue.py` is unmerged (PR `#8`) and `#13` explicitly keeps long-form blog drafts separate from social drafts while aligning publish-gate conventions.
- **Rollback / containment:**
  - Code rollback: all changes are additive new files (`integrations/raindrop/`, `scripts/raindrop_ideas.py`, `publishers/`, `tests/test_raindrop_blog_drafts.py`, `docs/GH-13-*`) plus 3 single-line doc entries; reverting the PR cleanly removes the entire workflow with zero impact on existing skills or tests.
  - Retained side effects: reverting tracked code does NOT delete private local files already written under gitignored `brands/<business-slug>/blog/` (the operator may remove or archive them locally) and does NOT delete external CMS drafts already created in Shopify or WordPress (the operator deletes unwanted unpublished drafts manually in Shopify Admin or WP Admin).

---

## 3. Design Details & Contracts

### 3.1 Fail-Closed Private Storage & Brand Identity Guard (`brands/<business-slug>/blog/`)
- **Single fail-closed private-write rule (directory + every concrete output leaf):** `ensure_private_outputs_ignored(root, output_paths)` ALWAYS runs against Git with the index enabled (no non-git bypass or override flag):
  1. Runs `git -C <root> check-ignore -q -- brands/` — refuses on any non-zero exit (catches non-git roots and repos where `brands/` is not ignored).
  2. For every concrete planned output file path (`backlog.json`, `backlog.md`, and any `drafts/<file>.json` / `drafts/<file>.md` being written or read for `publish`), computes its repo-relative path and checks BOTH:
     - `git -C <root> ls-files --error-unmatch -- <rel_path>` MUST exit non-zero (refuses immediately if that file is already tracked in the Git index, since `git check-ignore` exempts tracked files by default).
     - `git -C <root> check-ignore -q -- <rel_path>` MUST exit `0` (refuses immediately whenever Git ignore rules leave that specific leaf unignored — e.g. under traversable parent patterns with an effective leaf negation).
  3. Runs before any local file mutation AND before `publish` makes any CMS request.
- **Slug & path containment:** `require_slug(slug)` enforces `[a-z0-9]+(?:-[a-z0-9]+)*` directly under `<root>/brands/<slug>/blog`. All writes use `0o700` directories, `0o600` files, `assert_inside`, and atomic temp+fsync+replace.
- **Brand `Site:` collision check:** When `brand.md` exists and declares `Site: <url>`, `context` and `pick` surface its normalized host; if `backlog.json` already records a `brand_site` that disagrees with `brand.md`'s `Site:`, or `--expected-site` disagrees with `brand.md`'s `Site:`, refuse rather than silently mixing distinct businesses in one folder (honoring `skills/marketing-manager/SKILL.md:12`).

Private files under `brands/<business-slug>/blog/`:
- `backlog.json` — canonical state:
  - `schema_version`: `1`
  - `business`: `<business-slug>`
  - `brand_site`: normalized `Site:` value from `brand.md` when present
  - `processed_raindrop_ids`: sorted list of string Raindrop IDs
  - `processed_urls`: sorted list of normalized canonical URLs across ALL processed items (ID-backed and URL-only; used by the URL-only fallback path)
  - `processed_url_only_urls`: sorted list of normalized canonical URLs first ingested WITHOUT a Raindrop `_id` (used to reconcile a later live ID-backed copy of a URL-only import without blocking distinct Raindrop IDs that share a URL)
  - `ideas`: list of bookmark records:
    - `id`: immutable local CLI ID assigned once at row creation (`rd-<raindrop_id>` when numeric/string `_id` is present at creation, else `rd-url-<sha1(canonical_url)[:12]>` — retained unchanged if a later live pull attaches `raindrop_id`)
    - `raindrop_id`: string (empty if URL-only offline item)
    - `canonical_url`: normalized URL (lowercase scheme/host, stripped `#fragment`, stripped trailing `/` except root)
    - `title`, `url`, `excerpt`, `note`, `tags` (list of strings), `collection_id`, `created`, `highlights` (list of `{text, note, created}`)
    - `cluster`: optional `{theme, angle, matched_events, basis}`
    - `destinations`: dict keyed by `<destination_key>` (`<cms>:<site-slug>`), holding strictly per-destination state:
      - `destination_key`, `cms` (`"shopify"` | `"wordpress"`), `site_slug`, `site_label`
      - `target`: persisted normalized non-secret destination identity bound at `pick`:
        - Shopify: `{"cms": "shopify", "shop_domain": "<normalized host>", "blog_id": "gid://shopify/Blog/<digits>"}`
        - WordPress: `{"cms": "wordpress", "site_url": "<normalized https URL>"}`
      - `picked_by_human: true`, `picked_at`
      - `fit`: `"pending"` | `"strong"` | `"weak"`
      - `weak_fit_reason`: string
      - `why_this_matters`: `{target: {...}, paragraphs: [...], text: "...", placement: "intro"|"editors_note", short_summary: "...", source_url: "...", basis_marks: [...], content_hash: "<sha256>", updated_at: "..."}` or `null`
      - `why_reviewed`: bool (default `false`)
      - `why_approved_hash`: string (SHA-256 recomputed from canonical `{target, paragraphs, placement, short_summary, source_url}`)
      - `why_reviewed_at`: string
      - `draft`: `{path: "drafts/<file>.json", markdown_path: "drafts/<file>.md", title: "...", author: "...", tags: [...], summary: "...", why_hash: "<sha256>", content_hash: "<sha256>", target: {...}, draft_reviewed: bool, draft_approved_hash: "<sha256>", draft_reviewed_at: "...", updated_at: "..."}` or `null`
      - `cms_draft`: `{cms: "shopify"|"wordpress", remote_id: "...", remote_url: "...", status: "draft", target: {...}, pushed_at: "..."}` or `null`
      - `status`: `"picked"` | `"skipped_weak_fit"` | `"why_drafted"` | `"why_approved"` | `"draft_ready"` | `"draft_approved"` | `"draft_pushed"`
- `backlog.md` — human-readable summary view generated from `backlog.json`.
- `drafts/<idea_id>--<safe_dest_key>.json` and `.md` — local outline/brief + article draft (embedding the approved "Why this matters" note as intro or editor's-note block).
- Optional `config.json` (gitignored, non-secret per-business defaults: default `collection_id`, `tag`, `destinations` mapping with `shopify_shop_domain`, `shopify_blog_id`, `shopify_author`, `wordpress_site_url`; **rejects** any secret keys matching `token`, `password`, `secret`, `api_key`, `access_key`, `authorization`, `cookie` anywhere in the JSON tree!).

### 3.2 `scripts/raindrop_ideas.py` Subcommands (Sole Operator CLI)
1. `pull`: Pull bookmarks + highlights from Raindrop REST API v1 or `--input <file.json>` (offline/MCP export):
   - Raindrop auth: reads `RAINDROP_TOKEN` env var (`Authorization: Bearer <token>`). Never echoes token in output or errors.
   - Bookmarks: paginates `GET https://api.raindrop.io/rest/v1/raindrops/{collectionId}?perpage=50&page=0..N` (default `collectionId=0`; optional `--tag <tag>` passes `search=#<tag>`) until an empty page or `< 50` items.
   - Highlights: paginates `GET https://api.raindrop.io/rest/v1/highlights` (when `collectionId == 0`) or `/highlights/{collectionId}` with `perpage=50&page=0..N` until an empty page or `< 50` items, merging highlights by `str(raindropRef)` onto fetched bookmarks (deduplicating highlight entries by text+note).
   - Rate limit / errors: stops immediately on HTTP 429 (reading `X-RateLimit-Reset`, fallback `RateLimit-Reset` or `Retry-After`) or 401/403, redacting `RAINDROP_TOKEN`, and exits non-zero without hammering.
   - **ID-first dedupe with explicit URL-only fallback:**
     - Incoming item HAS non-empty `raindrop_id`:
       1. If `raindrop_id` is already in `processed_raindrop_ids` or any existing idea's `raindrop_id`: skip.
       2. Else if `canonical_url` is in `processed_url_only_urls` (a URL-only copy arrived first): record `raindrop_id` in `processed_raindrop_ids`, remove `canonical_url` from `processed_url_only_urls` (so a *second* distinct Raindrop ID for that same URL is NOT collapsed), and if the existing `rd-url-...` row is still in `ideas` attach `raindrop_id` + any new highlights/notes to it while keeping its original creation-time local `id` (`rd-url-...`), destinations, approval state, and draft paths unchanged (no duplicate row).
       3. Else: create new idea `rd-<raindrop_id>`, add `raindrop_id` to `processed_raindrop_ids`, and add `canonical_url` to `processed_urls`. Two distinct non-empty Raindrop IDs sharing one `canonical_url` (`rd-101` and `rd-102`) are BOTH retained!
     - Incoming item has NO `raindrop_id` (URL-only fallback):
       1. If `canonical_url` is in `processed_urls`, `processed_url_only_urls`, or any existing idea's `canonical_url`: skip (covers both a URL-only copy of an already-known ID-backed item AND a rerun after removing a URL-only idea row).
       2. Else: create new idea `rd-url-<sha1(canonical_url)[:12]>`, and add `canonical_url` to both `processed_urls` and `processed_url_only_urls`.
2. `context`: Reads `brands/<business-slug>/brand.md` (preserving `[site: ...]`, `[owner]`, `[guess]`, `[unknown]` marks verbatim), optional `brands/<business-slug>/catalog.md`, and `brands/<business-slug>/events/*.md` (selecting in-file target dates, never filename date; resolving legacy `launch-plan.md` only when no event file represents it; flagging conflicting/unknown dates; partitioning `active_events` where target date >= `--as-of` date [default today] vs `past_events`). Outputs structured JSON clustering context without inventing brand facts.
3. `cluster`: Saves cluster metadata (`theme`, `angle`, `matched_events`, `basis`) onto existing ideas in `backlog.json`. Validates `basis` uses allowed provenance marks (`[site...]`, `[owner]`, `[guess]`, `[unknown]`) and that any `matched_events` refer to active (non-expired, non-conflicting) event IDs from the business's events folder.
4. `pick`: Records human pick of `--idea <id> --cms shopify|wordpress --destination <site-slug>` AND binds the concrete normalized non-secret target identity at pick time:
   - Shopify: `--shop-domain` + `--blog-id` (or resolved from gitignored `config.json` / non-secret env vars `SHOPIFY_SHOP_DOMAIN`, `SHOPIFY_BLOG_ID` — refuses if missing or invalid `gid://shopify/Blog/<digits>`).
   - WordPress: `--site-url` (or resolved from gitignored `config.json` / `WORDPRESS_SITE_URL` — refuses if missing or non-`https://`).
   - Persists `target` on `destinations["<cms>:<site-slug>"]`.
   - **Retarget reset rule:** If `<cms>:<site-slug>` already exists with the SAME `target`, keep its existing state idempotently. If it already exists with a DIFFERENT concrete `target` (changed `shop_domain`, `blog_id`, or `site_url`), **clear all prior relevance, note, draft, and approval state** (`fit="pending"`, `weak_fit_reason=""`, `why_this_matters=None`, `why_reviewed=False`, `why_approved_hash=""`, `why_reviewed_at=""`, `draft=None`, `cms_draft=None`, `status="picked"`) so `approve-why`, `save-draft`, `approve-draft`, and `publish` all refuse until a fresh site-specific "Why this matters" note and draft are authored and approved for the new target. Sibling destination keys remain untouched.
5. `why`: Stores the destination-specific "Why this matters" write-up on a picked destination (`--idea`, `--destination-key`, `--fit strong|weak`, `--file <json-or-md>` or `--text`, `--reason`, `--placement intro|editors_note`, `--short-summary`).
   - Refuses if `(idea, destination)` was not picked.
   - If `--fit weak`: requires `--reason`, sets `fit="weak"`, `status="skipped_weak_fit"`, clears `why_reviewed`/`why_approved_hash`, invalidates any existing draft review (`draft_reviewed=False`, `draft_approved_hash=""`), blocking `approve-why`, `save-draft`, `approve-draft`, and `publish` for that destination only.
   - If `--fit strong`: validates:
     - 2–3 non-empty paragraphs (`2 <= len(paragraphs) <= 3`).
     - Exact source citation: extracts URLs from markdown links `[...](url)` and bare `https?://...` tokens (stripping trailing sentence punctuation) and requires an exact canonical match to the bookmark's source URL (rejects lookalike prefixes such as `https://example.invalid/story-other` when source is `https://example.invalid/story`).
     - Short-excerpt guardrail: rejects any quoted span (`"..."`, `“...”`, or markdown blockquote `> ...`) longer than 300 characters, and rejects pasting the bookmark's full source excerpt verbatim when the source excerpt exceeds 200 characters.
     - Binds `target` (snapshot of `destination["target"]`) into `why_this_matters` and computes `content_hash = compute_why_hash(why_this_matters)` from canonical JSON of `{target, paragraphs, placement, short_summary, source_url}`.
     - Resets `why_reviewed=False`, `why_approved_hash=""`, AND invalidates any downstream draft approval (`draft.draft_reviewed=False`, `draft.draft_approved_hash=""`) so editing note text, placement, or `short_summary` ALWAYS requires re-approving the note AND re-saving/re-approving the draft before publish.
6. `approve-why`: Records human review approval (`why_reviewed=True`, `why_approved_hash=compute_why_hash(why_this_matters)`, `status="why_approved"`). Refuses on `weak` fit, missing note, or target mismatch (`why_this_matters["target"] != destination["target"]`). Workflow docs require completing `approve-why` before writing the outline or draft.
7. `save-draft`: Saves local outline/brief + article draft (`--idea`, `--destination-key`, `--draft <json>`).
   - Recomputes `current_why_hash = compute_why_hash(why_this_matters)` from canonical note fields. Refuses if destination not picked, `fit != "strong"`, `why_this_matters` missing, `why_this_matters["target"] != destination["target"]`, `why_reviewed` is not `True`, or `why_approved_hash != current_why_hash`.
   - Composes the rendered article HTML/Markdown embedding the approved "Why this matters" note as `intro` (top section) or `editors_note` (labeled `Editor's Note` section), and carries `short_summary` from the approved note.
   - Validates CMS-specific draft fields up front: Shopify requires non-empty `author` string and optional string `tags`; WordPress rejects non-integer string `tags` (omits `tags` unless positive integer term IDs are supplied).
   - Computes `draft_hash = compute_draft_hash(...)` over canonical JSON of `{title, body_html, body_markdown, author, summary, tags, placement, why_hash, target}`, verifies private output paths are ignored and untracked, writes `drafts/<idea_id>--<safe_dest_key>.json` + `.md`, and sets `draft_reviewed=False`, `draft_approved_hash=""`, `status="draft_ready"`.
8. `approve-draft`: Records human review approval of the current rendered draft (`--idea`, `--destination-key`).
   - Re-reads the on-disk draft JSON, recomputes `current_why_hash` and `current_draft_hash`, verifies `why_reviewed=True`, `why_approved_hash == current_why_hash`, `why_this_matters["target"] == destination["target"]`, `draft["why_hash"] == current_why_hash`, `draft["target"] == destination["target"]`, and `current_draft_hash == draft["content_hash"]`.
   - Sets `draft["draft_reviewed"]=True`, `draft["draft_approved_hash"]=current_draft_hash`, `status="draft_approved"`.
9. `validate`: Runs all structural, privacy, provenance, target-identity, recomputed approval-hash, and CMS payload checks on one destination (or all picked entries), returning `{ok, errors, warnings}` and exit code `0`/`1`.
10. `publish`: The **sole operator-facing CMS write command** (`--business`, `--idea`, `--destination-key`, `--dry-run`, `--approve-publish`, optional `--shop-domain`/`--blog-id`/`--site-url`/`--api-version`).
    - Runs `ensure_private_outputs_ignored(root, [backlog.json, backlog.md, draft.json, draft.md])` BEFORE any state change or network call.
    - Recomputes `current_why_hash` and on-disk `current_draft_hash`; verifies `picked_by_human`, `fit == "strong"`, `why_reviewed == True`, `why_approved_hash == current_why_hash`, `why_this_matters["target"] == destination["target"]`, `draft_reviewed == True`, `draft["why_hash"] == current_why_hash`, `draft["target"] == destination["target"]`, and `current_draft_hash == draft["draft_approved_hash"]`.
    - Verifies the resolved non-secret target (`shop_domain` + `blog_id` for Shopify, `site_url` for WordPress) matches `destination["target"]` byte-for-byte; any mismatch refuses with ZERO HTTP requests.
    - Reads credentials ONLY from env vars (`SHOPIFY_ACCESS_TOKEN`; `WORDPRESS_USERNAME` + `WORDPRESS_APP_PASSWORD`) and delegates to `publishers.shopify.create_shopify_draft(...)` or `publishers.wordpress.create_wordpress_draft(...)`.
    - Records `cms_draft` and `status="draft_pushed"` ONLY after a verified draft-only response (not on `--dry-run` and never on errors or non-draft CMS responses).

### 3.3 `publishers/` (Internal CMS Writers & Shared Publish Gate)
Both `publishers/shopify.py` and `publishers/wordpress.py` are library modules invoked by `scripts/raindrop_ideas.py publish` (no standalone raw-JSON write CLI that bypasses backlog/review state). Both enforce the shared network gate at the writer boundary:
- `publishers/__init__.py`:
  - `PUBLISH_ALLOW_ENV = "BLOG_DRAFT_ALLOW_PUBLISH"`
  - `PublishGateRefused(ValueError)`
  - `require_publish_gate(approve_publish: bool, allow_publish_value: str, dry_run: bool)` — returns `"dry_run"` when `dry_run=True` (zero HTTP calls); otherwise requires BOTH `approve_publish is True` AND `allow_publish_value == "1"`, else raises `PublishGateRefused`.
  - `redact_secrets(text, secrets)` — strips raw tokens, passwords, and synthesized `Basic <b64>` header values from all error strings.
- `publishers/shopify.py` (Phase 1):
  - `build_article_create_payload(blog_id, title, author, body, summary="", tags=None, is_published=False, publish_date=None)`:
    - Validates `blog_id` matches `^gid://shopify/Blog/\d+$`.
    - Validates non-empty `title`, `author` (non-empty string), `body`.
    - Serializes wire author explicitly as `"author": {"name": author.strip()}` per Shopify `AuthorInput`.
    - Hardcodes `"isPublished": False`; raises `ValueError` if `is_published` is truthy or `publish_date` is provided.
    - Maps non-empty `summary` -> `"summary"`, optional list of non-empty strings -> `"tags"`.
    - GraphQL mutation requests `articleCreate(article: $article) { article { id title handle isPublished } userErrors { code field message } }`.
  - `create_shopify_draft(...)`: validates `shop_domain` (HTTPS host, no path/scheme injection), builds payload, enforces `require_publish_gate`, sends HTTPS POST to `https://{shop_domain}/admin/api/{api_version}/graphql.json` with `X-Shopify-Access-Token` header.
  - Response verification: refuses (raises error, records NO draft success) on HTTP error, top-level GraphQL `errors`, non-empty `userErrors`, missing `article`/`article.id`, or `article.isPublished is not False`. Redacts `access_token` on all error paths.
- `publishers/wordpress.py` (Phase 2):
  - `build_post_draft_payload(title, content, excerpt="", status="draft", tags=None)`:
    - Validates non-empty `title`, `content`.
    - Hardcodes `"status": "draft"`; raises `ValueError` if `status != "draft"`.
    - Maps non-empty `excerpt` -> `"excerpt"`.
    - Omits `tags` by default; if provided, accepts ONLY a list of positive integers (WP term IDs) and raises `ValueError` on strings/booleans.
  - `create_wordpress_draft(...)`: validates `site_url` starts with `https://` with valid host (rejects `http://`), builds payload, enforces `require_publish_gate`, sends HTTPS POST to `{site_url}/wp-json/wp/v2/posts` with `Authorization: Basic <base64(username:app_password)>`.
  - Response verification: refuses (raises error, records NO draft success) on HTTP error, invalid JSON, missing `id`, or `response.get("status") != "draft"`. Redacts password AND the synthesized `Basic <b64>` header value on all error paths.

---

## 4. Acceptance Criteria Mapping & Falsifiable Checks

| # | Issue #13 Acceptance Criterion | Implementation Surface | Falsifiable Check & Red Control |
|---|---|---|---|
| 1 | No Raindrop/Shopify/WP secrets, store URLs, or blog GIDs in tracked docs/code | Scoped tracked-file hygiene + `config.json` secret-key rejection + error/dry-run redaction | Unit test scans tracked GH-13 files for real token/GID patterns, confirms `config.json` containing secret keys is rejected (red control), and asserts sentinel Raindrop token, Shopify token, WP password, and synthesized `Basic <b64>` header are absent from dry-run and HTTP/API error output across both writers. |
| 2 | `scripts/raindrop_ideas.py` pulls collection or tag + notes/highlights; writes under `brands/<slug>/` only when `brands/` is gitignored | `ensure_private_outputs_ignored` (fail-closed directory + tracked-leaf + unignored-leaf checks) + `pull` (paginated bookmarks + paginated highlights) | Unit tests verify real Git ignore semantics and refuse before local writes or CMS requests on (a) non-git root, (b) git repo without `brands/` ignored, (c) git repo with `/brands/` ignored and `brands/acme/blog/backlog.json` pre-tracked in index (integration check beyond directory rule), and (d) git repo with traversable parent ignore rules (`brands/**` + re-included parent dirs + `!brands/acme/blog/backlog.json`) after asserting Git's real `check-ignore` returns 1 on that leaf (while also verifying `/brands/` + bare negation stays ignored by Git); ignored repo pulls paginated bookmarks + 2-page highlights (`raindropRef` on page 2) + tag filter + handles 429 with `X-RateLimit-Reset` without exposing token. |
| 3 | Processed bookmarks deduped on rerun | ID-first `processed_raindrop_ids` + fallback `processed_urls` / `processed_url_only_urls` in `backlog.json` | Unit test imports two distinct Raindrop IDs sharing a canonical URL (`rd-101`, `rd-102`) in separate pulls -> BOTH retained; removes idea rows while keeping ledger state and reruns both IDs + a URL-only copy in fresh CLI subprocesses -> none recreated; tests URL-only-first (`rd-url-...`), picks it and saves a draft, then imports `_id=101` for the same URL -> row keeps its original `rd-url-...` CLI ID, destination, approvals, and draft paths with `raindrop_id="101"` attached, and a later `_id=102` for the same URL still creates `rd-102`. |
| 4 | Clustering uses `brand.md` and Event Minder files; no invented brand facts | `context` + `cluster` + `integrations/raindrop/SKILL.md` human checklist | Unit test with dated fixture (1 active rescheduled event, 1 duplicate legacy `launch-plan.md`, 1 past/expired event, 1 `[guess]` brand claim) verifies `context` selects the active event once (by in-file date, not filename date), excludes duplicate legacy, separates expired event, preserves `[guess]` verbatim; `cluster` rejects expired/unknown event IDs. |
| 5 | Human must pick idea AND destination site before "Why this matters" or draft | `pick` (with persisted concrete `target` + retarget reset), `why`, `save-draft`, `publish` | Unit tests calling `why` or `save-draft` before `pick` refuse; changing concrete target at `publish` refuses with 0 HTTP calls; re-picking same destination key with a NEW concrete target clears prior fit/note/draft/approvals so `approve-why` refuses until a fresh `why` and draft are approved while unchanged sibling destinations keep their state; no standalone unreviewed publisher CLI exists. |
| 6 | 2–3 paragraph "Why this matters" note covering source/timeliness, brand/catalog/event relevance, reader angle | `why` validator + `why-this-matters-prompt.md` + `SKILL.md` review checklist | Unit test rejects 1-paragraph and 4-paragraph notes (red controls); accepts 2- or 3-paragraph notes; skill/prompt include explicit human review checklist verifying all 3 paragraphs and factual fidelity against `brand.md`/events/catalog. |
| 7 | Same bookmark supports distinct write-ups per destination; never reused across brands/CMS targets | Per-destination `destinations[key]` map + bound `target` + retarget reset | Unit test picks same bookmark for `shopify:store-a`, `shopify:store-b`, and `wordpress:blog-b`, stores distinct notes, verifies isolation, zero cross-target reuse, and fresh-note requirement when retargeting a key from site A to site B. |
| 8 | Full note stored on backlog entry and used as draft intro/editor's-note; optional short summary -> Shopify `summary` & WP `excerpt` | `backlog.json`, `save-draft`, `publishers/shopify.py`, `publishers/wordpress.py` | Unit test verifies both `intro` and `editors_note` placements render into draft content and wire payloads, and `short_summary` maps to Shopify `article.summary` and WP `excerpt` (omitted when empty). |
| 9 | Note cites/links source, quotes only short excerpts, no invented facts | Exact URL extraction + short-excerpt guard in `why` + prompt/skill checklist | Unit test rejects missing URL, rejects lookalike URL `https://example.invalid/story-other` for source `https://example.invalid/story`, and rejects >300-char quotes or full-excerpt pastes (red controls). |
| 10 | Weak relevance flagged and idea skipped for that destination | `why --fit weak` -> `skipped_weak_fit` | Unit test flags weak fit on destination A -> `approve-why`, `save-draft`, `approve-draft`, and `publish` MUST refuse destination A with 0 HTTP calls (red controls), while destination B for the same bookmark proceeds cleanly. |
| 11 | Human reviews write-up before outline/draft and before CMS push | Recomputed hash-bound `why_reviewed`/`why_approved_hash` + `approve-draft` + `draft_approved_hash` | Unit test verifies `save-draft` refuses when `why_reviewed=False`; A→B note edit (text, placement, or `short_summary`) + re-approving B still produces 0 CMS requests until draft is re-saved with B and re-approved via `approve-draft`, then the next request carries B and B's summary. |
| 12 | Phase 1 creates Shopify article with `isPublished: false`, never publishes | `publishers/shopify.py` | Recording opener test asserts wire payload has `author: {"name": ...}`, `isPublished: False`, no `publishDate`; rejects `is_published=True`, `publish_date=...`, GraphQL `errors`/`userErrors`, or `article.isPublished != False` (red controls). |
| 13 | Phase 2 creates WordPress post with `status: draft`, never publishes | `publishers/wordpress.py` | Recording opener test asserts wire payload has `status: "draft"`, omits `tags` unless integer term IDs, rejects string `tags`, non-draft `status`, non-HTTPS URL, or response `status != "draft"` (red controls). |
| 14 | Any CMS write requires `--approve-publish` AND `BLOG_DRAFT_ALLOW_PUBLISH=1`; without both, dry run or refusal | `publishers/__init__.py` + both writers + `scripts/raindrop_ideas.py publish` | Full 5-case gate matrix (neither, flag-only, env-only, `--dry-run`, both) executed against BOTH Shopify and WordPress writers AND `scripts/raindrop_ideas.py publish` through real validation/gate/payload builders with recording HTTP transport. |
| 15 | Tests cover validation, publish gate, and draft-only payloads (like `tests/test_content_queue.py`) | `tests/test_raindrop_blog_drafts.py` | `python3 -B -m unittest discover -s tests` runs existing 8 tests plus all new tests cleanly with zero network access. |

---

## 5. Bounded Test Scope & Explicit Non-Scope

- **In-scope tests (`tests/test_raindrop_blog_drafts.py`):** stdlib `unittest` tests using `tempfile.TemporaryDirectory`, real temporary `git init` repos (and non-git dirs / pre-tracked leaf / negation-rule repos for fail-closed checks), synthetic Raindrop/brand/event/catalog fixtures, and injected recording HTTP openers (testing both library functions and fresh CLI subprocesses).
- **Explicit test non-scope:** No live network calls to Raindrop, Shopify, or WordPress; no third-party test runners (`pytest`), mock libraries, or fuzzers; no changes to existing `tests/test_save_connections.py` or `tests/test_inventory_workflows.py`.
- **Manual smoke runs (Step 7):**
  1. *Main path:* Temp git repo with `brands/` gitignored -> CLI `pull --input` -> `context` -> `pick` -> `why` -> `approve-why` -> `save-draft` -> `approve-draft` -> `validate` -> `publish --dry-run` for both Shopify and WordPress destinations.
  2. *Adjacent real-world path:* Rerun `pull` in a fresh CLI process after removing an idea row (confirm persisted dedupe), pick a destination with `--fit weak` (confirm skipped & blocked), retarget an existing destination key (confirm prior note/draft cleared), edit an approved note A→B (confirm stale draft refused), and attempt `publish` without `BLOG_DRAFT_ALLOW_PUBLISH=1` (confirm refusal exit 1).

---

## 6. Ordered Implementation List

1. Create `publishers/__init__.py`, `publishers/shopify.py`, and `publishers/wordpress.py` (shared gate + secret redaction + Phase 1 & Phase 2 draft-only library writers).
2. Create `scripts/raindrop_ideas.py` (fail-closed directory + tracked/unignored-leaf privacy guard, Raindrop paginated pull + highlights + ID-first / URL-fallback dedupe, brand/event/catalog context reader, target-bound `pick` with retarget reset, per-destination `why` validator with exact URL & short-excerpt checks, recomputed hash-bound `approve-why`/`save-draft`/`approve-draft`, `validate`, and sole operator-facing `publish`).
3. Create `integrations/raindrop/SKILL.md`, `integrations/raindrop/README.md`, and `integrations/raindrop/why-this-matters-prompt.md` (including explicit human review checklist and waiting for `approve-why` before outlining).
4. Add single-line module links/entries in `README.md`, `skills/marketing-manager/SKILL.md`, and `CHANGELOG.md`.
5. Create `tests/test_raindrop_blog_drafts.py` covering all 15 acceptance criteria, all red controls, and both CMS writers end-to-end.
6. Run `python3 -B -m unittest discover -s tests -v`, run §5 manual main + adjacent CLI smoke checks (recording receipts), and verify `git diff` / secret hygiene.

---

## 7. Risks & Mitigations

- **Secret or private-data leakage into tracked files:** Mitigated by fail-closed `git check-ignore` on both `brands/` and every concrete output leaf plus `git ls-files --error-unmatch` (refusing non-git roots, unignored dirs, tracked leaves, and negated leaves), rejecting secret keys in `config.json`, reading credentials only from env vars, redacting tokens/passwords/Basic headers in errors, and excluding credentials from `--dry-run` output.
- **Bypassing human review or pushing stale/mismatched targets:** Mitigated by keeping `scripts/raindrop_ideas.py publish` as the sole operator-facing write CLI, persisting concrete non-secret target identity at `pick`, clearing prior fit/note/draft/approvals on retarget, verifying target identity at `publish`, and recomputing SHA-256 content hashes for both `why` and `draft` approvals so any edit invalidates downstream eligibility.
- **Accidental live publication on Shopify or WordPress:** Mitigated by hardcoding `isPublished: false` / `status: "draft"`, rejecting `publishDate` / non-draft statuses at payload construction, verifying draft status in CMS responses before recording success, and enforcing the dual gate (`--approve-publish` + `BLOG_DRAFT_ALLOW_PUBLISH=1`) at the writer boundary.
- **Merge conflict with open PRs `#8` / `#12`:** Mitigated by keeping all code in new GH-13 paths (`integrations/raindrop/`, `scripts/raindrop_ideas.py`, `publishers/`, `tests/test_raindrop_blog_drafts.py`) and limiting shared doc edits to single-line additions in `README.md`, `skills/marketing-manager/SKILL.md`, and `CHANGELOG.md`.
