# GH-13 Plan: Raindrop.io Ideation to Blog Draft Workflow (Shopify Phase 1, WordPress Phase 2)

- **Issue:** https://github.com/noelsaw1/marketing-minder-skill/issues/13
- **Branch:** `feat/marketing-minder-skill-gh13-raindrop-blog-drafts-2026-11-30`
- **Base SHA:** `22624d941d6665d4f4e81a6e77b369d6a697d869` (`origin/main`)
- **Governance / Qualification:** Consumer repository (no `AGENTS.md`, `SOP.md`, `PROJECT/`, `releases.db`, or hosted GitHub Actions workflows). Documented local verification gate in `README.md`: `python3 -B -m unittest discover -s tests`. Baseline: 8 tests passing (0.072s).
- **Task Rating:** `rated 65/40/50/55` (`pri=65 / sev=40 / appeal=50 / effort=55`), assessed 2026-11-30.
  - *Consequence / Severity (40):* Net-new feature with no existing defect, crash, or data loss; CMS publish-safety and secret-handling mistakes carry moderate risk if unguarded, mitigated by strict draft-only payloads and dual publish gates.
  - *Priority (65):* Operator explicitly dispatched `#13` via `/start-task` (elevated above raw severity due to explicit operator ordering).
  - *Appeal (50):* Neutral default; no user-supplied appeal score.
  - *Effort / Cheapness (55):* Self-contained Python 3.8+ stdlib scripts, Markdown skill/setup/prompt docs, and deterministic `unittest` coverage; no external dependencies or server infrastructure.
  - *Recurrence evidence:* Inspected all repository issues (`#1`–`#13`) across the last 14 days (2026-11-16..2026-11-30) vs preceding 14 days (2026-11-02..2026-11-16): 0 defect/incident reports for Raindrop or blog drafting (net-new workflow).

---

## 1. Recon Summary & Observed Problem

### Observed gap
- `origin/main` (`22624d9`) has no Raindrop.io connector, no blog idea backlog, no destination-specific "Why this matters" workflow, and no Shopify/WordPress draft article publisher.
- Existing store and planning modules on `origin/main`:
  - `skills/marketing-manager/SKILL.md`: defines `brands/<business-slug>/brand.md` sections (`Brand`, `Ideal customer`, `Offer`, `Voice`, `Channels in use`, `Key dates`, `Site notes`, `Open questions`, `Change log`), provenance marks (`[site: /path]`, `[owner]`, `[guess]`, `[unknown]`), optional `brands/<business-slug>/catalog.md`, `git check-ignore -q brands/` write guard, and module routing under `## Point the user at a module`.
  - `skills/event-minder/SKILL.md`: defines per-event files at `brands/<business-slug>/events/<YYYY-MM-DD>-<event-slug>.md` with in-file target dates (filename date is stable ID, not launch date) and legacy `launch-plan.md` fallback only when unrepresented.
  - `recipes/ecommerce.md` and `recipes/insightfulpipe-ahrefs.md`: cover store audits and optional Ahrefs/InsightfulPipe SEO briefs, not blog article creation.
  - `.gitignore` already ignores `/brands/` and `/temp/`.
- Open PRs checked (`#8`, `#10`, `#12`):
  - PR `#8` (`cursor/grok-bot-content-45c8`, open/unmerged) establishes the repository's integration convention (`integrations/<name>/`, `scripts/<name>.py`, `tests/test_<name>.py`, `ensure_brands_gitignored`, `0o700`/`0o600` atomic writes under `brands/<slug>/`, and dual publish gate `--approve-publish` + env var `=1` + `--dry-run`). Because PR `#8` is not merged to `main`, GH-13 must remain completely self-contained on `main` while aligning with those exact safety and CLI conventions.
  - PR `#12` (open) touches `skills/shipping-audit/SKILL.md`, `README.md`, `skills/marketing-manager/SKILL.md`, `CHANGELOG.md`. Our doc edits in those three shared files are single-line additions to minimize merge-conflict surface.
- Untraced / unknown external state: live Raindrop, Shopify, and WordPress credentials and target store/blog IDs are intentionally absent in this repo; network API contracts are grounded against official Raindrop REST v1, Shopify Admin GraphQL (`articleCreate`), and WordPress REST v2 (`POST /wp-json/wp/v2/posts`) specs cited in `#13` and tested via injected mock HTTP openers.

---

## 2. Preflight Bet Check (Solution-Fit)

- **Outcome sought:** Enable an operator and agent to turn saved Raindrop.io bookmarks (plus notes and highlights) into brand- and event-grounded blog drafts with a human-picked, human-reviewed, destination-specific "Why this matters" note, and push unpublished drafts only to Shopify (Phase 1) or WordPress (Phase 2) without leaking secrets or auto-publishing.
- **Smallest viable bet (what WILL be built):**
  1. `integrations/raindrop/` docs (`SKILL.md`, `README.md`, `why-this-matters-prompt.md`) codifying the human-in-the-loop workflow, Raindrop REST auth + optional MCP note, per-business local/env configuration, and guardrails.
  2. `scripts/raindrop_ideas.py` (Python 3.8+ stdlib): Raindrop pull (collection/tag + highlights + dedupe), brand/event/catalog clustering context reader, human pick per `(idea, destination)`, per-destination "Why this matters" validator & writer (with weak-fit skip and human-review gate), draft composer/validator, and `publish` dispatcher.
  3. `publishers/__init__.py`, `publishers/shopify.py` (Phase 1 `articleCreate` with `isPublished: false`), and `publishers/wordpress.py` (Phase 2 `POST /wp-json/wp/v2/posts` with `status: "draft"`), sharing one minimal dual publish gate (`--approve-publish` + `BLOG_DRAFT_ALLOW_PUBLISH=1`) and `--dry-run`.
  4. `tests/test_raindrop_blog_drafts.py`: deterministic `unittest` suite covering validation, gitignore guard, dedupe, human gates, weak-fit skip, per-destination isolation, publish gate refusals, and draft-only CMS payloads.
  5. Minimal navigation updates in `README.md`, `skills/marketing-manager/SKILL.md`, and `CHANGELOG.md`.
- **Explicit non-goals (Out of Scope for v1):**
  - Auto-publishing, scheduling (`publishDate`), or changing any CMS draft to published.
  - Generating or uploading featured images.
  - Fan-out pushing or reusing one write-up/draft across multiple brands or CMS targets at once.
  - Multi-language variants, full OAuth2 web callback server, or modifying Raindrop bookmarks/tags via write APIs.
  - Replacing or modifying PR `#8`'s social content queue.
  - Adding third-party Python dependencies (`requests`, `pydantic`, `pytest`) or new CI/test frameworks.
- **Alternatives rejected:**
  - *Hosted MCP-only / prompt-only workflow without scripts:* Rejected because `#13` explicitly requires repo-owned scripts (`scripts/raindrop_ideas.py`, `publishers/shopify.py`, `publishers/wordpress.py`) so dedupe, gitignore safety, weak-fit/review gates, and draft-only publish gates are deterministically enforced rather than prompt-only conventions.
  - *Tagging processed items back in Raindrop for dedupe:* Rejected for v1 because local gitignored state under `brands/<business-slug>/blog/` requires only read-only Raindrop access (`GET`) and avoids mutating the user's Raindrop account.
  - *Extending `scripts/content_queue.py`:* Rejected because `scripts/content_queue.py` is unmerged (PR `#8`) and `#13` explicitly keeps long-form blog drafts separate from social drafts while aligning publish-gate conventions.
- **Rollback / containment:** All changes are additive new files (`integrations/raindrop/`, `scripts/raindrop_ideas.py`, `publishers/`, `tests/test_raindrop_blog_drafts.py`, `docs/GH-13-*`) plus 3 one-line doc entries. Reverting the PR cleanly removes the entire workflow with zero impact on existing skills or tests. All business state is isolated under gitignored `brands/<business-slug>/blog/`.

---

## 3. Design Details & Contracts

### 3.1 Private Storage Layout (gitignored `brands/<business-slug>/blog/`)
Every write command calls `ensure_brands_gitignored(root)` (`git -C <root> check-ignore -q -- brands/`, failing closed if non-zero — including when not a git repo with an explicit `--require-gitignore` or checking `.git` exactly as PR `#8`; wait: to guarantee the red control works even in temp git repos without `.gitignore`, when `.git` exists and `git check-ignore -q -- brands/` exits non-zero, refuse immediately; if `.git` does not exist at `root`, also refuse unless explicitly overridden, or check `git check-ignore` on `root` so an unignored repo can never be written to!).
Let's make the gitignore guard crystal clear and fail-closed:
- Run `git -C <root> check-ignore -q -- brands/`.
- If `returncode != 0` (whether `brands/` is unignored OR `root` is not a git repo without an explicit `--allow-non-git`? Wait: in unit tests we can initialize a temporary git repo with and without `brands/` in `.gitignore`!). Making `ensure_brands_gitignored(root)` always require `git -C <root> check-ignore -q -- brands/` to return `0` guarantees strict fail-closed compliance with AC #2 ("write a backlog under `brands/<business-slug>/` only when `brands/` is gitignored")!

Private files under `brands/<business-slug>/blog/` (dir `0o700`, files `0o600`, atomic temp+fsync+replace):
- `backlog.json` — canonical state:
  - `schema_version`: `1`
  - `business`: `<business-slug>`
  - `processed_raindrop_ids`: sorted list of string Raindrop IDs (plus `processed_urls` fallback set for items without numeric `_id`) so skipped/archived/deleted backlog items are never recreated on rerun.
  - `ideas`: list of bookmark records:
    - `id`: deterministic ID (e.g. `rd-<raindrop_id>` or `rd-url-<sha1[:10]>`)
    - `raindrop_id`: string
    - `title`, `url`, `excerpt`, `note`, `tags` (list), `collection_id`, `created`, `highlights` (list of `{text, note, created}`)
    - `cluster`: optional `{theme, angle, matched_events, basis}` written from clustering step
    - `destinations`: dict keyed by `<destination_key>` (e.g. `shopify:<site-slug>` or `wordpress:<site-slug>`), holding strictly per-destination state:
      - `destination_key`, `cms` (`"shopify"` | `"wordpress"`), `site_label`, `picked_by_human: true`, `picked_at`
      - `fit`: `"pending"` | `"strong"` | `"weak"`
      - `weak_fit_reason`: string
      - `why_this_matters`: `{paragraphs: [...], text: "...", placement: "intro"|"editors_note", short_summary: "...", source_url: "...", basis_marks: [...], updated_at: "..."}` or `null`
      - `why_reviewed`: bool (default `false`; must be set `true` via explicit `approve-why` before `save-draft` or `publish`)
      - `why_reviewed_at`: string
      - `draft`: `{path: "drafts/<file>.json", markdown_path: "drafts/<file>.md", title: "...", author: "...", tags: [...], summary: "...", draft_reviewed: bool, updated_at: "..."}` or `null`
      - `cms_draft`: `{cms: "shopify"|"wordpress", remote_id: "...", remote_url: "...", status: "draft", pushed_at: "..."}` or `null`
      - `status`: `"picked"` | `"skipped_weak_fit"` | `"why_drafted"` | `"why_approved"` | `"draft_ready"` | `"draft_pushed"`
- `backlog.md` — human-readable summary view generated from `backlog.json`.
- `drafts/<idea_id>--<safe_dest_key>.json` and `.md` — local outline/brief + article draft (embedding the approved "Why this matters" note as intro or editor's-note block).
- Optional `config.json` (gitignored, non-secret per-business defaults: default `collection_id`, `tag`, `destinations` mapping with `shopify_shop_domain`, `shopify_blog_id`, `shopify_author`, `wordpress_site_url`; **rejects** any secret keys like `raindrop_token`, `shopify_access_token`, `wordpress_app_password`, `password`, `token`, `secret` if accidentally placed there!).

### 3.2 `scripts/raindrop_ideas.py` Subcommands
1. `pull`: Pull bookmarks + highlights from Raindrop REST API v1 (`GET /rest/v1/raindrops/{collectionId}` with `perpage=50`, `page=0..N`, optional `search=#<tag>`, and `GET /rest/v1/highlights` or `/rest/v1/highlights/{collectionId}` merged by `raindropRef`), or from `--input <file.json>` for offline/MCP export ingestion. Uses `RAINDROP_TOKEN` env var (`Authorization: Bearer <token>`). Stops cleanly on HTTP 429 (surfacing `RateLimit-Reset` if present) or 401/403 without leaking token. Deduplicates against `processed_raindrop_ids` and existing items.
2. `context`: Reads `brands/<business-slug>/brand.md`, optional `brands/<business-slug>/catalog.md`, and `brands/<business-slug>/events/*.md` (in-file target date, never filename date; legacy `launch-plan.md` fallback only if no event file represents it; flags conflicting/unknown dates). Outputs clean JSON clustering input + unpicked ideas without fabricating brand facts.
3. `cluster`: Saves cluster metadata (`theme`, `angle`, `matched_events`, `basis`) onto existing ideas in `backlog.json` (validating that `matched_events` exist in loaded event IDs when provided and `basis` uses valid provenance marks).
4. `pick`: Records human pick of `--idea <id> --cms shopify|wordpress --destination <site-slug>` (creating `destinations["<cms>:<site-slug>"]`).
5. `why`: Stores the destination-specific "Why this matters" write-up on a picked destination (`--idea`, `--destination-key`, `--fit strong|weak`, `--file <json-or-md>` / `--reason`, `--placement intro|editors_note`, `--short-summary`).
   - Refuses if `(idea, destination)` has not been picked.
   - If `--fit weak`: sets `fit="weak"`, `status="skipped_weak_fit"`, requires `--reason`, clears any draft eligibility for that destination.
   - If `--fit strong`: validates:
     - 2–3 non-empty paragraphs (`2 <= len(paragraphs) <= 3`).
     - Cites and links the bookmark's original source URL (must contain the source URL).
     - Short-excerpt guardrail: rejects any quoted span (`"..."`, `“...”`, or markdown blockquote `> ...`) exceeding 300 characters, and rejects pasting the full source excerpt/body verbatim when the source excerpt is long (>200 chars).
     - Preserves provenance marks and does not carry secret patterns.
     - Resets `why_reviewed=False` whenever text is updated so edited notes always require fresh human review.
6. `approve-why`: Records human review approval (`--idea`, `--destination-key`) after reviewing the stored "Why this matters" note. Refuses on `weak` fit or missing note.
7. `save-draft`: Saves local outline/brief + draft article (`--idea`, `--destination-key`, `--draft <json>`).
   - Refuses if destination not picked, `fit != "strong"`, `why_this_matters` missing, or `why_reviewed` is `False`.
   - Embeds the approved "Why this matters" note into the rendered draft HTML/Markdown according to `placement` (`intro` prepends it at top; `editors_note` wraps it in a labeled `Editor's Note` section) unless already present verbatim, and carries optional `short_summary`.
   - Sets `draft_reviewed` (`False` by default; explicit `approve-draft` subcommand or `--approve-draft` step marks human review before CMS push).
8. `validate`: Validates one destination entry (or all picked entries), returning structured JSON `{ok, errors, warnings}` and exit code `0` or `1`.
9. `publish`: Validates the destination entry, verifies `why_reviewed=True` and `draft_reviewed=True`, resolves non-secret target config from CLI/env/gitignored `config.json` and secrets strictly from env vars, and delegates directly to `publishers.shopify.create_shopify_draft(...)` or `publishers.wordpress.create_wordpress_draft(...)`.

### 3.3 `publishers/` (Canonical CMS Writers & Shared Gate)
- `publishers/__init__.py`:
  - `PUBLISH_ALLOW_ENV = "BLOG_DRAFT_ALLOW_PUBLISH"`
  - `require_publish_gate(approve_publish: bool, allow_publish_value: str, dry_run: bool)` — returns `"dry_run"` if `dry_run` is True (making zero network calls); otherwise requires BOTH `approve_publish is True` AND `allow_publish_value == "1"`, else raises `PublishGateRefused` (subclass of `ValueError`).
  - `redact_secrets(text, secrets)` helper so error messages never expose tokens/passwords.
- `publishers/shopify.py` (Phase 1):
  - `build_article_create_payload(blog_id, title, author, body, summary="", tags=None, is_published=False, publish_date=None)`:
    - Validates `blog_id` matches `gid://shopify/Blog/<digits>` (rejects malformed IDs).
    - Validates non-empty `title`, `author`, `body`.
    - Hardcodes `isPublished: False`; explicitly raises `ValueError` if `is_published` is truthy or `publish_date` is provided.
    - Builds exact Shopify Admin GraphQL `articleCreate($article: ArticleCreateInput!)` query + variables, mapping optional `summary` to `article.summary`.
  - `create_shopify_draft(...)`: validates payload, applies `require_publish_gate`, sends HTTPS POST to `https://{shop_domain}/admin/api/{api_version}/graphql.json` with `X-Shopify-Access-Token` (only when gate passes and not `dry_run`), validates HTTP response and `data.articleCreate.userErrors`, returns `{dry_run, published: False, status: "draft", ...}`.
  - Standalone CLI (`python3 publishers/shopify.py ...`) supporting `--draft-json`, `--shop-domain`, `--blog-id`, `--api-version`, `--dry-run`, `--approve-publish`.
- `publishers/wordpress.py` (Phase 2):
  - `build_post_draft_payload(title, content, excerpt="", status="draft", tags=None)`:
    - Validates non-empty `title`, `content`.
    - Hardcodes `status: "draft"`; explicitly raises `ValueError` if `status != "draft"`.
    - Maps optional `excerpt` to WordPress `excerpt` field.
  - `create_wordpress_draft(...)`: validates payload + requires `https://` `site_url`, applies `require_publish_gate`, sends HTTPS POST to `{site_url}/wp-json/wp/v2/posts` with HTTP Basic Auth (`base64(username:app_password)`), parses JSON response, verifies returned status or records created draft ID/link, returns `{dry_run, published: False, status: "draft", ...}`.
  - Standalone CLI (`python3 publishers/wordpress.py ...`) supporting `--draft-json`, `--site-url`, `--dry-run`, `--approve-publish`.

---

## 4. Acceptance Criteria Mapping & Falsifiable Checks

| # | Issue #13 Acceptance Criterion | Implementation Surface | Falsifiable Check & Red Control |
|---|---|---|---|
| 1 | No Raindrop/Shopify/WP secrets, store URLs, or blog GIDs in tracked docs/code | All tracked files + `config.json` secret-key rejection + error redaction | Static grep/test scans tracked files for real token/GID patterns; unit test confirms `config.json` containing secret keys is rejected (red control) and error output redacts tokens. |
| 2 | `scripts/raindrop_ideas.py` pulls collection or tag + notes/highlights; writes under `brands/<slug>/` only when `brands/` is gitignored | `scripts/raindrop_ideas.py` (`pull`, `ensure_brands_gitignored`, `require_slug`) | Unit test with temp git repo WITHOUT `brands/` in `.gitignore` MUST refuse and write 0 files (red control); temp git repo WITH `brands/` in `.gitignore` pulls collection + tag + highlights and writes `backlog.json`/`backlog.md`. |
| 3 | Processed bookmarks deduped on rerun | `processed_raindrop_ids` + existing-item dedupe in `pull` | Unit test runs `pull` twice with overlapping bookmarks (including one previously skipped) and asserts idea count does not increase and no duplicate IDs appear. |
| 4 | Clustering uses `brand.md` and Event Minder files; no invented brand facts | `context` + `cluster` commands + `integrations/raindrop/SKILL.md` | Unit test verifies `context` loads `brand.md` sections/marks + in-file event target date (NOT filename date) + rejects unknown/conflicting event dates as unscheduled; `cluster` rejects unknown event IDs. |
| 5 | Human must pick idea AND destination site before "Why this matters" or draft | `pick`, `why`, `save-draft` state checks | Unit test calling `why` or `save-draft` on an unpicked idea/destination MUST fail (red control); succeeds only after `pick`. |
| 6 | 2–3 paragraph "Why this matters" note covering source/timeliness, brand/catalog/event relevance, reader angle | `why` validator + `integrations/raindrop/why-this-matters-prompt.md` + `SKILL.md` | Unit test rejects 1-paragraph and 4-paragraph notes (red controls); accepts 2- or 3-paragraph grounded notes. |
| 7 | Same bookmark supports distinct write-ups per destination; never reused across brands/CMS targets | `destinations[destination_key]` map + per-destination draft paths | Unit test picks the same bookmark for `shopify:store-a` and `wordpress:blog-b`, stores distinct notes, and verifies neither overwrites or leaks into the other. |
| 8 | Full note stored on backlog entry and used as draft intro/editor's-note; optional short summary -> Shopify `summary` & WP `excerpt` | `backlog.json`, `save-draft`, `publishers/shopify.py`, `publishers/wordpress.py` | Unit test checks both `intro` and `editors_note` placements appear in draft content, and `short_summary` maps to Shopify `article.summary` and WP `excerpt` (and is omitted when empty). |
| 9 | Note cites/links source, quotes only short excerpts, no invented facts | `why` validator + prompt/skill guardrails | Unit test rejects note missing source URL and rejects note with >300-char quoted block or verbatim full-excerpt copy (red controls). |
| 10 | Weak relevance flagged and idea skipped for that destination | `why --fit weak` -> `skipped_weak_fit` | Unit test flags weak fit on destination A -> `approve-why`, `save-draft`, and `publish` MUST refuse destination A (red control), while destination B for the same bookmark still proceeds. |
| 11 | Human reviews write-up before outline/draft and before CMS push | `why_reviewed` (`approve-why`) + `draft_reviewed` (`approve-draft`) gates | Unit test verifies `save-draft` refuses when `why_reviewed=False`, editing `why` resets `why_reviewed=False`, and `publish` refuses when `draft_reviewed=False` (red controls). |
| 12 | Phase 1 creates Shopify article with `isPublished: false`, never publishes | `publishers/shopify.py` | Unit test inspects GraphQL variables (`isPublished is False`), rejects `is_published=True` and `publish_date=...` (red controls). |
| 13 | Phase 2 creates WordPress post with `status: draft`, never publishes | `publishers/wordpress.py` | Unit test inspects POST JSON (`status == "draft"`), rejects non-draft status and non-HTTPS site URL (red controls). |
| 14 | Any CMS write requires `--approve-publish` AND `BLOG_DRAFT_ALLOW_PUBLISH=1`; without both, dry run or refusal | `publishers/__init__.py` + both publishers + `scripts/raindrop_ideas.py publish` | Unit tests verify (a) neither flag nor env -> refusal + 0 HTTP calls, (b) flag only -> refusal + 0 HTTP calls, (c) env only -> refusal + 0 HTTP calls, (d) `--dry-run` -> payload returned + 0 HTTP calls, (e) both set -> mock HTTP opener called once. |
| 15 | Tests cover validation, publish gate, and draft-only payloads (like `tests/test_content_queue.py`) | `tests/test_raindrop_blog_drafts.py` | `python3 -B -m unittest discover -s tests` runs existing 8 tests plus all new tests and passes cleanly with zero network access. |

---

## 5. Bounded Test Scope & Explicit Non-Scope

- **In-scope tests (`tests/test_raindrop_blog_drafts.py`):** stdlib `unittest` tests using `tempfile.TemporaryDirectory`, real temporary `git init` repos (for gitignore red/green controls), synthetic Raindrop/brand/event/catalog fixtures, and injected fake HTTP openers (testing both library functions and CLI subprocess exits).
- **Explicit test non-scope:** No live network calls to Raindrop, Shopify, or WordPress; no third-party test runners (`pytest`), mock libraries, or fuzzers; no changes to existing `tests/test_save_connections.py` or `tests/test_inventory_workflows.py`.
- **Manual smoke runs (Step 7):**
  1. *Main path:* Temp git repo with `brands/` gitignored -> CLI `pull --input` -> `context` -> `pick` -> `why` -> `approve-why` -> `save-draft` -> `approve-draft` -> `validate` -> `publish --cms shopify --dry-run` and `--cms wordpress --dry-run`.
  2. *Adjacent real-world path:* Rerun `pull` with overlapping bookmarks (confirm dedupe), pick a second destination with `--fit weak` (confirm skipped & blocked), and attempt `publish` without `BLOG_DRAFT_ALLOW_PUBLISH=1` (confirm refusal exit 1).

---

## 6. Ordered Implementation List

1. Create `publishers/__init__.py`, `publishers/shopify.py`, and `publishers/wordpress.py` (shared gate + Phase 1 & Phase 2 draft-only publishers + CLIs). Verify with focused import/CLI checks.
2. Create `scripts/raindrop_ideas.py` (gitignore guard, Raindrop pull + highlights + dedupe, brand/event/catalog context reader, pick, per-destination why-this-matters validator/writer, human review gates, draft composer/validator, and publish dispatcher).
3. Create `integrations/raindrop/SKILL.md`, `integrations/raindrop/README.md`, and `integrations/raindrop/why-this-matters-prompt.md`.
4. Add single-line module links/entries in `README.md`, `skills/marketing-manager/SKILL.md`, and `CHANGELOG.md`.
5. Create `tests/test_raindrop_blog_drafts.py` covering all 15 acceptance criteria and red controls.
6. Run `python3 -B -m unittest discover -s tests -v`, run Step 7 main + adjacent CLI smoke checks, and verify `git diff` / secret hygiene.

---

## 7. Risks & Mitigations

- **Secret or private-data leakage into tracked files:** Mitigated by fail-closed `git check-ignore -q -- brands/`, rejecting secret keys in `config.json`, reading credentials only from env vars, redacting tokens in error messages, and excluding tokens from `--dry-run` output.
- **Accidental live publication on Shopify or WordPress:** Mitigated by hardcoding `isPublished: false` / `status: "draft"`, rejecting `publishDate` / non-draft statuses at payload construction, and enforcing the dual gate (`--approve-publish` + `BLOG_DRAFT_ALLOW_PUBLISH=1`) before any HTTP call.
- **Merge conflict with open PRs `#8` / `#12`:** Mitigated by keeping all code in new GH-13 paths (`integrations/raindrop/`, `scripts/raindrop_ideas.py`, `publishers/`, `tests/test_raindrop_blog_drafts.py`) and limiting shared doc edits to single-line additions in `README.md`, `skills/marketing-manager/SKILL.md`, and `CHANGELOG.md`.
