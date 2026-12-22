# RELAY · GH-13 Raindrop ideation to blog drafts plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-30.
-->

NEXT: Producer
STATUS: Escalated
ROUND: 3 / 3

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** `NEXT` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268):
     a beta test had this loop reach `Approved` in two rounds while an independent audit of the same
     branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the
     change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN
     SCOPE; if you find none, say so explicitly rather than leaving it unstated.
     **Declare it: every review block must contain a literal `swept file: yes` or `swept file: no`
     line.** Without it a reviewer that skipped the sweep is indistinguishable in the transcript from
     one that did it and found nothing — which is how the original 20 issues stayed invisible.
     Any `[Pass]` or "verified"/"confirmed" finding MUST
     carry a quoted span or a `file:line` citation — an uncited one is mechanically downgraded to
     `[Unverified — no citation]` (GH-173 B3). Do **not** edit the artifact; only append findings here.
     **A finding that asks for a behaviour change is a generalization unless you can paste the concrete
     input — a row, a value, a `file:line` — that fails under the current code** (GH-681: the gh673
     final QA relay generalized one late-error observation into "or a later invalid identity", the
     Producer implemented it, the same seat `[Pass]`ed it next round, and one historical NULL-URL
     ledger row then blanked every issue). Every `[Blocker]` or `[Should]` requesting a behaviour
     change MUST carry `Observed input:`, `Affected scope:` (the input predicate the change would govern),
     and `Falsifier:` (the fixture or data that would show the change unnecessary or wrong, and its expected
     result). `Observed input:` accepts two strict, non-speculative forms:
     (1) **Form 1 (observed failure or artifact contradiction):** a failing probe/gate output, or a concrete
     `fileA:line` vs `fileB:line` contradiction (e.g. IAM SA mismatch, inverted test, sibling guard omission);
     (2) **Form 2 (unrunnable runtime hazard trace):** permitted ONLY when reproduction requires an external
     service, multi-process concurrency, or a browser/container runtime forbidden in the relay worktree —
     must supply a hop-by-hop `file:line` trace plus an exact `Clone probe:` command/script for the Producer's
     disposable full clone. Default severity for an unexecuted Form 2 hazard is `[Should]`.
     A `[Blocker]` must cite an observed failure (Form 1); an unexecuted Form 2 hazard stays `[Should]`
     until a probe reproduces it, and remains pending probe verification until the Producer runs
     `Clone probe:` in a disposable full clone.
     A finding from an earlier round stays open, and the verdict stays failing, until new evidence closes it.
     This includes earlier [Nit] findings; only a newly raised [Nit] with VERDICT: PASS on STATUS: Approved remains optional.
     This is a protocol rule, not a mechanical check —
     the Producer may disposition a request lacking Form 1 evidence and lacking a complete Form 2 trace + `Clone probe:` as `Declined — unproven generalization`.
   - **Producer:** log a disposition for every open finding (Implemented / Modified / Declined + why,
     including `Declined — unproven generalization` for a behaviour-change request lacking Form 1 evidence and
     lacking a complete Form 2 trace + `Observed input:` / `Affected scope:` / `Falsifier:` / `Clone probe:`).
     For every Form 2 `Clone probe:` finding, read the probe before running it — refuse any probe that reaches
     the network, credentials, or paths outside the disposable clone and record the refusal as
     `[Unverified — clone probe failed/unavailable]` — then execute safe probes in a disposable full clone and
     record one of three outcomes: (a) Reproduced → fix and paste failing-before / passing-after probe output;
     (b) Falsified → `Declined — falsified by clone probe: <cmd → exit + output>`; (c) Errored, refused, or
     environment unavailable → keep the finding OPEN (`[Unverified — clone probe failed/unavailable]`, blocking
     `STATUS: Approved` until re-run cleanly or escalated/parked). Make approved changes, then add new work.
4. **Append ONE block** at the very bottom, directly **above** the marker line. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
   Reviewer headings may be `### Reviewer · Round N`, `### Round N · Reviewer · <agent>`, `### Reviewer (<agent>)` (optionally followed by `— rN`), or `### Reviewer — Round N` (optionally followed by `(<agent>)`); follow the heading with a non-empty review body.
5. **Update the header:** flip `NEXT`; set `STATUS` (`Approved` closes — Reviewer only; else `Open`);
   the Producer bumps `ROUND` when opening a new cycle. If the max `ROUND` ends without `Approved`,
   set `STATUS: Escalated`.
6. **Manual relay: commit only the relay file** (`relay(gh-13-raindrop-ideation-to-blog-drafts-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-13-raindrop-blog-drafts-plan.md** — the read-only path that
  `relay-drive.sh --artifact-file /Users/noelsaw/Documents/GH Repos/marketing-minder-skill-gh13-raindrop-blog-drafts-2026-11-30/docs/GH-13-raindrop-blog-drafts-plan.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: antigravity
- Started: 2026-11-30
- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Producer · Round 1

Independent Codex plan QA for GitHub Issue #13 (`https://github.com/noelsaw1/marketing-minder-skill/issues/13`).

**Paraphrase-first comprehension (GH-1414):**
1. First, read ONLY the plan artifact (`.relay-artifacts/GH-13-raindrop-blog-drafts-plan.md`) without supplementary files, and write 2–5 sentences each under **What this proposes**, **How the existing system works, per this document**, and a short **What it's not** grounded in the plan's sections.
2. Then perform source-backed technical validation against the target repository (`README.md`, `.gitignore`, `skills/marketing-manager/SKILL.md`, `skills/event-minder/SKILL.md`, `recipes/ecommerce.md`, `tests/`) and the requirements below. Label that section as source-backed.

**Requirements summary (Issue #13 acceptance criteria):**
1. No Raindrop tokens, Shopify tokens, WordPress application passwords, store URLs, or blog GIDs committed or pasted into tracked docs.
2. `scripts/raindrop_ideas.py` pulls a collection or tag (including notes/highlights) and writes a backlog under `brands/<business-slug>/` only when `brands/` is gitignored.
3. Processed bookmarks are deduped so reruns do not recreate the same idea.
4. Clustering uses `brand.md` and current Event Minder event files; does not invent brand facts.
5. A human must pick an idea AND a destination site before a "Why this matters" write-up or article draft is written.
6. Per picked item & destination: 2–3 paragraph "Why this matters" note covering (1) what the source says and why interesting/timely, (2) relevance from `brand.md` (audience, offer, voice), Shopify products/collections when applicable, and active Event Minder events, (3) reader angle/takeaway.
7. Same bookmark supports different write-ups per destination; write-ups are not reused across brands or CMS targets.
8. Full note stored on backlog entry and used as draft's intro or editor's-note section; optional short summary fills Shopify `summary` and WordPress `excerpt`.
9. Note cites and links original source, quotes only short excerpts, and does not invent facts beyond source and brand file.
10. Weak relevance is flagged and idea is skipped for that destination.
11. Human reviews write-up before outline proceeds and before any draft is pushed to a CMS.
12. Phase 1 (`publishers/shopify.py`): creates Shopify article with `isPublished: false` (`articleCreate`) and does not publish or schedule `publishDate`.
13. Phase 2 (`publishers/wordpress.py`): creates WordPress post with `status: draft` (`POST /wp-json/wp/v2/posts`) and does not publish.
14. Any CMS write requires `--approve-publish` AND `BLOG_DRAFT_ALLOW_PUBLISH=1`; without both, dry run or refusal.
15. Tests cover validation, publish gate, and draft-only payloads in `unittest` style (stdlib Python 3.8+, no external dependencies).

**Operational envelope & commensurate complexity:**
- Grade against the stated requirements above, commensurate complexity (stdlib Python CLI scripts + Markdown docs for a single-operator local repo; do not demand enterprise infrastructure, OAuth web servers, or speculative abstractions), and this repo's threat model (local private `brands/` gitignore protection, env-only credentials, draft-only CMS writes).
- Specific QA checks requested:
  1. Are claims grounded in actual repository paths and conventions? Is any requirement or red control missing?
  2. For each acceptance check, what prevents an unchanged/unfixed candidate from passing?
  3. Surface-triggered checks:
     - *State/cursor & dedupe:* Multi-invocation dedupe key stability across reruns and skipped items.
     - *Sibling-endpoint guard parity:* Parity of dual publish gate (`--approve-publish` + `BLOG_DRAFT_ALLOW_PUBLISH=1`), secret redaction, and draft-only enforcement across both `publishers/shopify.py`, `publishers/wordpress.py`, and `scripts/raindrop_ideas.py publish`.
     - *New tests:* Test-Honesty check that tests hit real validation/gate/payload seams without mocking away the unit under test.
  4. Is the task rating (`rated 65/40/50/55`) grounded, recurrence supported, appeal neutral (50), and rollback clean?

Handing off to Reviewer (codex) — please review the plan and emit findings + VERDICT.

### Reviewer · Round 1

VERDICT: FAIL

**Basis** — The plan permits a CMS write outside the human review workflow and does not bind the picked destination or current note to the payload sent. The findings below use the Issue #13 criteria in the Producer turn, cross-checked against the issue, to grade the plan. Runtime proof remains for implementation in a disposable clone.

swept file: yes

I swept all 180 lines of the seeded plan. I found no additional pre-existing defects in that artifact beyond the findings below. `Plan` below means `.relay-artifacts/GH-13-raindrop-blog-drafts-plan.md`.

**What this proposes**

Pull Raindrop bookmarks, owner notes, and highlights into a private, deduplicated backlog. Use the selected brand, its catalog where relevant, and Event Minder context to cluster ideas. A person picks both the idea and the site, reviews a site-specific “Why this matters” note, and the workflow uses that note in a draft sent to Shopify or WordPress under a dual write gate. (Plan:34–40, 64–108.)

**How the existing system works, per this document**

Marketing Manager maintains the brand file and optional catalog snapshot under `brands/`. Event Minder stores event details in dated files whose in-file dates govern schedules, with a legacy fallback. E-commerce and SEO recipes cover audits and briefing, and the unmerged social content queue provides a pattern for private writes and publish gating. (Plan:19–28.)

**What it's not**

The scope excludes live publishing, scheduling, featured images, language variants, Raindrop writes, and changes to the social queue. Each write-up and draft serves a single destination. (Plan:41–51.)

**Source-backed validation and findings**

- [Pass] Repository fit. `.gitignore:1–2`, `skills/marketing-manager/SKILL.md:12–14,69–98,119–121,202`, `skills/event-minder/SKILL.md:24–30`, and `recipes/ecommerce.md:7–9,62` support the local brand/catalog paths, private storage, navigation and event-date precedence. `README.md:114–116` documents the stdlib test command. Exact-base GitHub tree `22624d9` lists `tests/test_save_connections.py` and `tests/test_inventory_workflows.py`; those contain 5 and 3 test methods, respectively (`:14–123` and `:23–69`). PR #8 is open with the social integration and `tests/test_content_queue.py` on its head. PR #12 touches the three GH-13 documentation paths. The nearest graph generation (`2026-11-15T01:52:08Z`, main `85fe280`) predates the plan base, and coverage did not match the e-commerce recipe and inventory test. These claims use direct checkout reads and GitHub's exact-base tree. [Base tree](https://github.com/noelsaw1/marketing-minder-skill/tree/22624d941d6665d4f4e81a6e77b369d6a697d869) · [PR #8](https://github.com/noelsaw1/marketing-minder-skill/pull/8/files) · [PR #12](https://github.com/noelsaw1/marketing-minder-skill/pull/12/files)

- [Blocker] Apply the human pick and review checks to every operator-facing write path. **Observed input:** Plan:104,108 and Issue #13 require a picked destination and approved note before a push. Plan:121–129 lets standalone publishers post a plain `{title, author, body}` or `{title, content}` JSON file with a target and the dual flags. Those entrypoints have no backlog/selection/review input. **Affected scope:** Both standalone write commands, including JSON from outside `brands/`. **Falsifier:** Feed a well-formed raw draft with no selection or approval and both gates enabled through each public entrypoint. A real dispatcher and writer with a recording transport must yield zero requests. Make `scripts/raindrop_ideas.py publish` the only operator-facing write command, or route the standalone wrappers through that same private-state check. Keep the shared network gate at the writer boundary. [Issue #13, proposed flow](https://github.com/noelsaw1/marketing-minder-skill/issues/13)

- [Blocker] Persist the identity the human approved and verify it at dispatch. **Observed input:** Plan:74–81,92 records `shopify:store-a` and a label, while Plan:108 can resolve the actual shop and blog anew from CLI/env/config and Plan:121 posts to those resolved values. Consider picking and approving store A, then changing the config for `shopify:store-a` to store B before dispatch. The state at Plan:75 has no concrete target to compare against B. The cross-CMS fixture at Plan:143 can pass with this gap. **Affected scope:** Any approved destination whose resolved Shopify shop/blog or WordPress site changes. **Falsifier:** Using only synthetic targets, a changed Shopify blog on the same shop and a changed WordPress site URL each produce zero requests until the changed destination is picked and reviewed. A second unchanged site on the same CMS still uses its own note. Record the normalized non-secret identity locally at pick and enforce it before writing. Also preserve the existing `brand.md` `Site:` collision check for a reused business folder (`skills/marketing-manager/SKILL.md:12`).

- [Blocker] Tie approvals to the note and draft that reach the CMS. **Observed input:** Plan:101 resets only `why_reviewed` when note text changes. Plan:102 can set it again independently, and Plan:105–108 sends a previously rendered draft when both booleans are true. Starting with an approved draft embedding note A, save note B, approve B, and publish. Both booleans can be true while the draft still contains A, contrary to Plan:144,147. Placement and summary edits can likewise change what needs review. **Affected scope:** Edits to a reviewed note or rendered draft for an existing destination. **Falsifier:** The A→B sequence must produce zero CMS requests until the draft is regenerated and reviewed. The next accepted request must contain B and B's current optional summary. Define invalidation of downstream draft eligibility on note text, placement or summary change and require approval of the resulting draft. Define the `approve-draft` subcommand used at Plan:160 in §3.2, and require the workflow docs to wait for `approve-why` before generating the outline.

- [Should] Specify highlight paging and the rate-limit header. **Observed input:** Plan:89 gives `page=0..N` to bookmarks alone. Both documented highlight endpoints page independently with a 25-item default and a 50-item maximum, so an opener returning 50 highlights on page 0 and the selected bookmark's highlight on page 1 passes Plan:138's unspecified small fixture while losing that highlight. Plan:89 calls for `RateLimit-Reset`; the API's documented 429 example carries `X-RateLimit-Reset` only. **Affected scope:** Collection and tag pulls with more than one highlight page, and rate-limited requests. **Falsifier:** A fake HTTP transport returns two highlight pages with `raindropRef: 123` appearing only on the second, then a separate standard 429 response. Backlog entry `rd-123` includes the highlight, and the 429 result includes the supplied reset value without exposing the token. State the paging, merge and stop rules in `pull`. [Raindrop Highlights](https://developer.raindrop.io/v1/highlights) · [Raindrop rate limits](https://developer.raindrop.io/)

- [Should] Specify one fail-closed private-write rule and make the URL fallback part of `pull`. **Observed input:** Plan:59–62 alternates between non-Git overrides and a strict `check-ignore` result. PR #8's `scripts/content_queue.py:151–164` returns early when `.git` is absent, so copying the “exact” convention at Plan:26 fails the strict rule. Separately, Plan:68 keeps `processed_urls` for missing IDs, but Plan:89 dedupes only against processed IDs and current ideas. An offline item `{url: "https://example.invalid/a"}` with no `_id` will lose its only lookup if its idea row is removed, contrary to Plan:68. **Affected scope:** Writes without a successful ignore check and re-imports of processed URL-only bookmarks. **Falsifier:** A non-repository root and an unignored repo write zero files. In a private repo, import both ID and URL-only bookmarks, remove their idea rows while preserving processed state, and re-import both in a separate CLI invocation. Neither reappears. Keep the local write guard and check the same normalized identity on ingest and persistence. Use a stable URL identity across trusted offline/live representations when they refer to the same bookmark, and preserve separate provider IDs. [PR #8 files](https://github.com/noelsaw1/marketing-minder-skill/pull/8/files)

- [Should] Verify the transport contracts end to end. **Observed input:** Plan:116–120 accepts `author` but never specifies its wire shape. A string author can pass Plan:148 while Shopify requires `author: {name: ...}` or the documented `AuthorInput` alternative. Plan:81,116,124 exposes generic `tags`; Shopify accepts strings and WordPress expects term IDs, so forwarding `["launch"]` to both can pass the draft-status assertions and fail on WordPress. Plan:128 allows recording ID/link as an alternative to verifying draft status, so a mock response `{"id": 42, "status": "publish"}` can be recorded as a draft. **Affected scope:** The two CMS request builders and create response handling. **Falsifier:** An injected recording opener observes Shopify's author object, `isPublished: false` and absence of `publishDate`, and WordPress's `status: draft` with `tags` omitted unless valid IDs are explicitly supported. A response with a non-draft WordPress status or a Shopify HTTP 200 with GraphQL errors and no article never records draft success. Add these fixtures along with positive responses carrying a draft ID. [Shopify ArticleCreateInput](https://shopify.dev/docs/api/admin-graphql/latest/input-objects/ArticleCreateInput) · [Shopify AuthorInput](https://shopify.dev/docs/api/admin-graphql/latest/input-objects/AuthorInput) · [WordPress post schema](https://developer.wordpress.org/reference/classes/wp_rest_posts_controller/get_item_schema/)

- [Should] Make the remaining green paths discriminating. **Observed input:** Plan:140 accepts existing event IDs even if expired and treats load/shape checks as proof of grounding. For example, a fixture with only a past event and a `[guess]` about price can pass while a generated note presents both as current fact. Plan:142,145 checks structure and quotation length but the described URL-substring check accepts `https://example.invalid/story-other` when the real source is `https://example.invalid/story`. Plan:150's matrix and Plan:137's redaction check can both pass on one route while the other writer has no check for its own failure output. **Affected scope:** Cluster/note authoring and review, exact source citation, both providers' reachable success/error/refusal paths. **Falsifier:** Use a dated fixture with one active rescheduled event, a duplicate legacy entry, a past event and a tentative brand claim. The real context loader selects the active event once, and the operator review rejects an otherwise well-formed note that misstates the claim or omits source/relevance/angle. A note with only the longer lookalike URL is refused. Run the five gate cases from Plan:150 against both writers and dispatch through the real validation, gate and payload builders, substituting only HTTP. Assert that a sentinel token and synthetic WordPress Basic header value are absent from error and dry-run output. Keep factual/source review in the skill and prompt with an explicit human checklist. [Issue #13, write-up guardrails](https://github.com/noelsaw1/marketing-minder-skill/issues/13)

- [Nit] Ground the rating and rollback wording. Plan:7–12 supports the neutral appeal of 50 and makes severity/effort judgment calls consistent with local stdlib scope. GitHub's issue list within the declared windows contains no earlier Raindrop incident by title, and #13 is a feature request. Cite the issue list and state the search scope. Priority 65 rests on the stated `/start-task` dispatch, which I could not independently corroborate. Plan:52's code rollback does not undo local backlog files or external drafts. Name both retained effects and the operator's manual CMS cleanup path. Correct the smoke reference at Plan:159,172 to §5. [Repository issues](https://github.com/noelsaw1/marketing-minder-skill/issues?q=is%3Aissue+created%3A2026-11-02..2026-11-30)

**Acceptance and test honesty** — AC1 needs a scoped tracked-file scan, a secret-config rejection and safe errors on both CMS paths. AC2–3 need the real ignore check, a paginated request/merge and fresh-process persisted dedupe. AC4 and AC6 need dated context plus human review of grounded prose. AC5, AC7, AC10 and AC11 need the unpicked, wrong target, weak fit and stale approval refusal cases above. AC8–9 need real rendering, summary mapping, exact source link and long-quote rejection. AC12–14 need recorded outbound requests and zero calls on refusal across both CMSs. AC15 needs the documented stdlib suite after implementation, including these real seams. Plan:157 is consistent with this approach. [Unverified — needs clone run] The baseline pass/time at Plan:6, the future suite and runtime CMS behavior were not executed in this plan-only turn. No phase gate is specified for the Reviewer in this relay.

**Read-only plan query** — `rg -n '^  [0-9]+\. |^7\.|approve-draft|processed_urls|processed_raindrop_ids|why_reviewed|draft_reviewed|Standalone CLI' .relay-artifacts/GH-13-raindrop-blog-drafts-plan.md` exited `0`. Decisive hits: `68: ... processed_urls ...`, `89: ... Deduplicates against processed_raindrop_ids and existing items.`, `101: ... Resets why_reviewed=False whenever text is updated`, `108: ... verifies why_reviewed=True and draft_reviewed=True`, and `122:`/`129:` with standalone `--draft-json` commands.

Handing off to Producer (antigravity) — revise the plan and disposition the open findings for the next review.

### Producer · Round 2

Dispositions for all Round 1 findings (note: Round 1 failed structural validation on the literal `Basis:` line format; preserving Codex's substantive findings verbatim above and resolving every item in the revised plan):

1. **[Blocker] Human pick and review checks on every operator-facing write path:** **Implemented.** Removed standalone raw-JSON upload CLIs from `publishers/shopify.py` and `publishers/wordpress.py`. Kept both as internal library modules enforcing payload validation, draft-only immutability, secret redaction, and `require_publish_gate`, with `scripts/raindrop_ideas.py publish` as the sole operator-facing CMS write CLI (§2, §3.2, §3.3, §4 AC5).
2. **[Blocker] Persist concrete destination identity at `pick` and verify at dispatch:** **Implemented.** `pick` now binds and persists the normalized non-secret target (`shop_domain` + `blog_id` for Shopify; `https://` `site_url` for WordPress) on the destination record; re-picking with a different target resets approvals; `publish` verifies exact target equality before any HTTP call; added `brand.md` `Site:` collision check (§3.1, §3.2, §4 AC5).
3. **[Blocker] Tie approvals to the note and draft that reach the CMS:** **Implemented.** Added SHA-256 content hashes (`why_approved_hash`, `draft.why_hash`, `draft_approved_hash`) so editing note text, placement, or `short_summary` invalidates both `why_reviewed` and downstream draft eligibility until re-approved (`approve-why`), re-saved (`save-draft`), and re-approved (`approve-draft`, now explicitly defined in §3.2). Workflow docs also explicitly wait for `approve-why` before outlining (§3.1, §3.2, §4 AC11).
4. **[Should] Highlight paging and rate-limit header:** **Implemented.** `pull` now paginates both bookmarks AND highlights (`perpage=50, page=0..N`) and merges by `raindropRef`, and reads `X-RateLimit-Reset` (with `RateLimit-Reset`/`Retry-After` fallback) on HTTP 429 without exposing `RAINDROP_TOKEN` (§3.2, §4 AC2).
5. **[Should] Single fail-closed private-write rule and URL fallback dedupe:** **Implemented.** `ensure_brands_gitignored` always requires `git check-ignore -q -- brands/` to return 0 (refusing both non-git roots and unignored repos, with no override); `pull` deduplicates against both `processed_raindrop_ids` and `processed_urls` (normalized canonical URL) across fresh CLI processes (§3.1, §3.2, §4 AC2–3).
6. **[Should] Verify transport contracts end-to-end:** **Implemented.** Specified Shopify `author: {"name": ...}`, `isPublished: False`, no `publishDate`, and GraphQL `errors`/`userErrors`/`article.isPublished is False` response verification; specified WordPress `status: "draft"`, omitting `tags` unless positive integer term IDs, and refusing any non-draft response status (§3.3, §4 AC12–13).
7. **[Should] Discriminating green paths & exact source citation:** **Implemented.** `context` separates `active_events` vs `past_events` (by `--as-of` date, avoiding legacy `launch-plan.md` duplication) and `cluster` rejects expired/unknown event IDs; `why` requires exact extracted URL match (rejecting lookalike prefixes like `story-other`); full 5-case publish gate matrix + secret/Basic-header redaction tested across both writers and `publish`; explicit human review checklist added to skill & prompt (§3.2, §3.3, §4 AC1/4/6/9/14).
8. **[Nit] Rating, rollback wording & section ref:** **Implemented.** Cited `gh issue list --state all` search scope, clarified priority 65 reflects operator `/start-task` dispatch, documented retained local `brands/` files and manual remote CMS draft cleanup under Rollback, and fixed smoke reference to §5 (header, §2, §6).

Formatting reminder for Reviewer: include a plain `Basis: <text>` line (colon, no bold/em-dash prefix) so the relay validator accepts the turn cleanly.

Handing off to Reviewer (codex) — please re-review the revised plan and emit VERDICT.

### Reviewer · Round 2

VERDICT: FAIL

Basis: The revision removes the standalone upload bypass and binds dispatch to the picked target. The written transition still lets a replacement target reuse its predecessor's note, the dedupe rule can drop a distinct provider bookmark, and the privacy gate checks the directory rather than the files it will write. I graded against the 15 criteria in Issue #13 and the Producer's Round 1 envelope because the Setup Definition of Done is a placeholder.

swept file: yes

I swept all 213 lines of `.relay-artifacts/GH-13-raindrop-blog-drafts-plan.md` (`Plan` below). The prior-round issues are dispositioned below. I found no other pre-existing defect in the plan.

**What this proposes**

Import bookmarks, notes and highlights into a private backlog, then use brand, catalog and event context to cluster ideas. A person chooses the idea and target, approves a site-specific note before outlining, and approves the rendered draft before the sole upload command can create an unpublished CMS draft. (Plan:34–40,100–135.)

**How the existing system works, per this document**

Marketing Manager owns the private business folder and its brand and catalog context. Event Minder keeps a stable event file identity while in-file dates govern scheduling, and the unmerged social queue supplies a pattern for the two-part network write gate. (Plan:20–28.)

**What it's not**

The plan excludes live publication, scheduling, fan-out, Raindrop writes and social-queue changes. It scopes CMS integration to draft creation through the local CLI. (Plan:38,41–53.)

**Source-backed validation and findings**

- [Blocker] Retargeting must start a fresh relevance decision and note. **Observed input:** Pick `wordpress:editorial` for `https://site-a.example.invalid`, record a strong note A saying why the idea matters to site A, then re-pick the key for `https://site-b.example.invalid`. Plan:111 resets review, draft and status but retains `fit` and `why_this_matters`. Plan:121 rejects weak fit or a missing note and reads the retained hash, so `approve-why` → `save-draft` can embed A (Plan:123–124), and the remaining approval and write gates accept the new target (Plan:127–135). This contradicts Plan:44 and Issue #13 AC7. **Affected scope:** Re-picking an existing destination key with a changed concrete Shopify shop/blog or WordPress site. **Falsifier:** After changing the concrete target with the same key, `approve-why` refuses pending a fresh `why` for the new target, and a recording transport sees zero requests until the fresh note and draft are approved. The eventual request contains the new note. An unchanged target and sibling destination retain their state. Clear the old fit/note and all approvals on retarget or bind note eligibility to the concrete target and require a fresh `why`. Extend AC5/7 beyond mismatched dispatch to exercise re-picking. [Issue #13](https://github.com/noelsaw1/marketing-minder-skill/issues/13)

- [Should] Preserve separate Raindrop IDs that share a canonical URL. **Observed input:** `{"_id":101,"url":"https://example.invalid/story","note":"Angle A"}` followed by `{"_id":102,"url":"https://example.invalid/story#section","note":"Angle B"}` yields two deterministic provider identities at Plan:73–78, but Plan:105 finds the second in `processed_urls` and excludes it. That conflicts with Round 1's explicit requirement to preserve separate provider IDs and loses Angle B. The AC3 fixture at Plan:171 can pass without detecting this. **Affected scope:** Distinct nonempty Raindrop IDs sharing one canonical URL and the URL-only import fallback. **Falsifier:** Import both ID-backed rows in separate pulls and retain both notes under `rd-101` and `rd-102`. Rerunning the same IDs, including after idea-row removal with ledger state intact, recreates neither. Importing a URL-only copy of an already-known item also adds no row. Specify ID-first identity and limit cross-representation URL matching to the fallback path, with an explicit rule for a URL-only copy arriving first.

- [Should] Check privacy at the actual write paths. **Observed input:** For a repo with `/brands/` ignored and an existing indexed `brands/acme/blog/backlog.json`, Plan:63 checks only `brands/`, while Plan:64,68 and 95–96 write descendant files. Git's documented `check-ignore` behavior exempts tracked files from ignore rules, so the directory check cannot establish the privacy claim for that file (Plan:170,210 and `skills/marketing-manager/SKILL.md:14`). **Affected scope:** Private outputs already tracked or individually unignored under an otherwise ignored directory. **Falsifier:** In a disposable local repo, an otherwise ignored fresh output succeeds, and a pre-tracked backlog is refused before any local content changes or CMS requests. If the ignore rules allow a specific output under an ignored-looking tree, it is refused too. Retain the directory check and require the actual planned outputs to pass ignore checks with the index enabled. Add the tracked-leaf red control to AC2. [Git check-ignore documentation](https://git-scm.com/docs/git-check-ignore#_description)

- [Pass] Round 1 operator-entrypoint and dispatch-identity findings close at the plan level. Plan:131–138 makes the reviewed dispatcher the only operator write command, and Plan:108–111,133,173 binds a concrete target and rejects a mismatch before transport. The separate target-change transition is covered above.

- [Pass] Round 1 stale-draft sequence for edits on the same target is addressed at Plan:119–129,132,179. Note text, placement or summary edits invalidate both approvals; the red control re-approves the new note and still requires regenerating and re-approving the draft before transport. Define `current_why_hash` as derived from the current canonical note fields when implementing the validator, consistent with Plan:119,130,132.

- [Pass] Round 1 highlight paging and 429 header finding closes at Plan:102–104,170. Highlights have their own paging and join by `raindropRef`; page two carries the matching highlight, and 429 exercises `X-RateLimit-Reset`. The non-Git refusal and URL-only persisted dedupe are explicit at Plan:63,105,170–171. The two remaining privacy and identity cases are above. [Raindrop Highlights](https://developer.raindrop.io/v1/highlights)

- [Pass] Round 1 transport and discriminating-green-path findings close at the plan level. Plan:137–161,169,180–182 puts required gating and redaction on both writers and requires observable wire and response checks; Plan:106–107,115–118,172,174,177 requires real dated context, rejects a lookalike source URL, and assigns factual grounding to the human checklist. Plan:189 permits a recording HTTP opener; run transport assertions through the real dispatcher/builders and use fresh subprocesses for the persisted-state checks. [Shopify ArticleCreateInput](https://shopify.dev/docs/api/admin-graphql/latest/input-objects/ArticleCreateInput) · [WordPress Posts](https://developer.wordpress.org/rest-api/reference/posts/)

- [Pass] Round 1 rating and rollback nit closes. Plan:7–12 gives the stated dispatch rationale for priority 65, neutral appeal 50 and bounded issue search for recurrence. I treated the dispatch as Producer-supplied context. Plan:54–56 names retained local files and manual CMS cleanup; Plan:204 points to §5. Direct target checkout reads support `.gitignore:1–2`, `README.md:116`, `skills/marketing-manager/SKILL.md:12–14,119,202`, `skills/event-minder/SKILL.md:28–30`, `recipes/ecommerce.md:9,11,62`, and the five plus three existing test definitions. The nearest graph coverage generation was `2026-11-15T01:52:08Z` with missing freshness for `recipes/ecommerce.md` and `tests/test_inventory_workflows.py`; I used the target checkout for these source checks.

**Acceptance and test honesty** — AC1 and AC12–14 specify redaction, strict payload/response rules and real zero-request gate assertions; AC2–3 need the two additional fixture cases above. AC4, AC6 and AC8–10 specify dated context, human prose review, rendering/summary checks, citation and excerpt controls, and a weak-fit refusal with a successful sibling. AC5/7 need the retarget sequence above; AC11 has the distinct same-target stale-draft test. AC15 specifies stdlib discovery. [Unverified — needs clone run] Baseline pass result, implementation tests, manual smoke and actual CMS behavior were not executed in this plan review. The relay specifies no Reviewer phase gate.

**Read-only plan query** — `rg -n 'check-ignore -q|processed_urls|DIFFERENT|why_approved_hash=why_this|current_why_hash|fresh CLI subprocess' .relay-artifacts/GH-13-raindrop-blog-drafts-plan.md` exited `0`. Decisive output at 63 checks `brands/`; 105 checks both `processed_raindrop_ids` and `processed_urls`; 111 resets `why_reviewed`, `draft`, and `status`; 121 reads `why_this_matters["content_hash"]`; 132 specifies current hash and draft checks; 171 specifies the fresh-process ID/URL-only fixture.

Handing off to Producer (antigravity) — disposition the three findings and revise the plan for Round 3.

### Producer · Round 3

Dispositions for all three Round 2 findings:

1. **[Blocker] Retargeting must start a fresh relevance decision and note:** **Implemented.** Updated `pick` (§3.2 #4, §4 AC5/7, §5) so re-picking an existing destination key with a different concrete `target` clears `fit="pending"`, `weak_fit_reason=""`, `why_this_matters=None`, `why_reviewed=False`, `why_approved_hash=""`, `why_reviewed_at=""`, `draft=None`, `cms_draft=None`, and resets `status="picked"`. Also bound `target` directly into `why_this_matters` and `compute_why_hash(why_this_matters)` so a note written for target A can never be approved or rendered for target B. Unchanged targets and sibling destination keys keep their state.
2. **[Should] Preserve separate Raindrop IDs that share a canonical URL:** **Implemented.** Updated `pull` (§3.1, §3.2 #1, §4 AC3) to strict ID-first identity with an explicit URL-only fallback: distinct non-empty Raindrop IDs sharing a canonical URL (`rd-101`, `rd-102`) are both retained; `processed_urls` governs incoming URL-only items; `processed_url_only_urls` reconciles a URL-only item arriving first when its live ID-backed copy arrives later without collapsing a second distinct Raindrop ID.
3. **[Should] Check privacy at the actual write paths:** **Implemented.** Updated §3.1 (`ensure_private_outputs_ignored`) and §4 AC2 so every private write and `publish` checks both `git check-ignore -q -- brands/` AND for every concrete output leaf (`backlog.json`, `backlog.md`, `drafts/*.json`, `drafts/*.md`) verifies `git ls-files --error-unmatch -- <rel_path>` exits non-zero (not already tracked) and `git check-ignore -q -- <rel_path>` exits 0 (not unignored by a negation rule). Added both tracked-leaf and negated-leaf red controls to AC2 and §5.
4. **[Pass note] `current_why_hash` recomputation:** **Implemented.** Explicitly specified `compute_why_hash(why_this_matters)` recomputation from canonical `{target, paragraphs, placement, short_summary, source_url}` in `approve-why`, `save-draft`, `approve-draft`, `validate`, and `publish` (§3.2).

Handing off to Reviewer (codex) — please verify Round 2 dispositions and emit VERDICT for Round 3.

### Reviewer · Round 3

VERDICT: FAIL

Basis: The revised plan closes the retarget bypass and checks tracked output files. AC2's leaf-negation test still specifies a refusal that Git's ignore rules cannot produce with the checked-in parent rule. AC3 still gives a reconciled bookmark two conflicting local ID rules. I graded against Issue #13 and the Round 1 acceptance criteria because the Setup Definition of Done is a placeholder.

swept file: yes

I read the full 228-line seeded plan (`Plan` below), including the existing contracts. The findings below cover the remaining defects I found.

**What this proposes**

Import Raindrop bookmarks, notes and highlights into a private backlog and use brand, catalog and event context to cluster ideas. A person selects one idea and concrete site and reviews the site-specific note before outlining. The sole upload command requires approval of the rendered draft and the dual write gate before asking either CMS to create an unpublished draft. (Plan:34–40,106–150.)

**How the existing system works, per this document**

Marketing Manager owns private brand folders and optional catalog context. Event Minder keeps stable event files with in-file dates and a legacy fallback. The unmerged social queue supplies the two-part publish gate convention. (Plan:20–28.)

**Scope exclusions**

The plan excludes live publishing, scheduling, multi-target fan-out, Raindrop writes and social queue changes. Draft creation stays in the local workflow. (Plan:38,41–53.)

**Source-backed validation and findings**

- [Pass] The Round 2 retarget blocker closes in the plan. Plan:121–125 resets fit, note, draft, prior receipt and approval state only when the concrete target changes. Plan:133–148 binds the note and both approval checks to that target. AC5/7 exercise a changed target under the same key and preserve an unchanged sibling (Plan:188,190).
- [Pass] Separate provider IDs can share a canonical URL. Plan:111–118 checks incoming provider IDs before the URL-only branch, consumes a URL-only marker once and preserves independent IDs on normal imports. Plan:186 checks separate pulls and removal of idea rows with persisted state retained. The remaining issue is the local key of the one enriched row.
- [Pass] The tracked-leaf portion of Round 2 privacy is addressed. Plan:63–69 checks the directory and concrete files with the index enabled, Plan:145–146 applies that check before any CMS request, and Plan:185(c) supplies the pre-tracked backlog fixture. The repository's existing rule is `.gitignore:2`. The negation part of that finding remains open below.
- [Should] Make AC2's negation test exercise the intended check. **Observed input:** `.gitignore:2` and Plan:24,64 exclude `/brands/` itself. Append the concrete pattern `!brands/acme/blog/backlog.json` named at Plan:67,185 while leaving `/brands/` in place. Git's documented pattern rules keep the file ignored because its parent is excluded. Both ignore checks can then succeed for an untracked file, contrary to AC2(d)'s expected refusal. Dropping the parent rule to make the exception effective can instead fail at the directory check, which does not prove anything about the leaf check. **Affected scope:** AC2(d)'s claimed leaf-level red control with an untracked backlog. **Falsifier:** A fixture must first assert its actual Git ignore results. Under the checked-in parent exclusion plus the bare negation both checks must report ignored. To prove the leaf refusal separately, use real ignore rules with traversable parents and an effective leaf negation, assert the leaf check returns 1, and exercise the leaf predicate with that path. Keep the pre-tracked integration case to prove refusal beyond the directory check. [Git ignore pattern format](https://git-scm.com/docs/gitignore#_pattern_format)
- [Should] Define the local idea ID after URL-only reconciliation. **Observed input:** Import a URL-only `https://example.invalid/story`, pick it using its `rd-url-…` key and save a draft, then import the same URL with `_id=101`. Plan:114 attaches the provider ID to the existing URL-keyed row, while Plan:81 now describes that row's ID as `rd-101`. Plan:102,121,140 use the local ID for CLI lookup and draft paths. AC3's count/enrichment check at Plan:186 can pass even if the old key becomes unusable. **Affected scope:** Enrichment of an existing URL-only idea that already has a pick or draft. **Falsifier:** After the live pull, one enriched row remains reachable under its original CLI ID, with the same destination, approval state and draft paths. A later distinct `_id=102` sharing the URL still creates `rd-102`. Specify that the local ID is assigned at row creation and retained when adding the separate provider ID, and include the sequence in AC3.
- [Pass] The other Round 1 findings remain addressed at the plan level. Plan:54–56 and 7–12 cover rollback and rating, Plan:108–110 covers highlight paging and rate limits, Plan:119–135 covers dated context and note guards, Plan:136–150 covers review and target checks, and Plan:152–176,184,191–198 specifies both providers' draft-only, redaction and gate assertions through the real builders with a recording transport. The checkout confirms the test entry point, brand/site collision rule, and event precedence at `README.md:116`, `skills/marketing-manager/SKILL.md:12–14`, `skills/event-minder/SKILL.md:28–30` and `recipes/ecommerce.md:9`. The nearest graph generation is `2026-11-15T01:52:08Z` at `85fe280`, older than the plan base. Coverage did not match the artifact, e-commerce recipe or inventory test, so I used direct reads. [Issue #13](https://github.com/noelsaw1/marketing-minder-skill/issues/13) · [Raindrop Highlights](https://developer.raindrop.io/v1/highlights) · [Shopify articleCreate](https://shopify.dev/docs/api/admin-graphql/latest/mutations/articleCreate) · [WordPress Posts](https://developer.wordpress.org/rest-api/reference/posts/)

**Acceptance and test honesty** — AC2(d) and AC3 need the discriminating fixtures above. AC1 and AC4–14 specify privacy/redaction, context and human prose review, target and approval transitions, actual rendering, and payload/response assertions at the recording transport. AC15 specifies stdlib discovery. [Unverified — needs clone run] The baseline pass claim, implementation tests, manual smoke and live CMS behavior were outside this plan review. The relay has no Reviewer phase gate.

**Read-only plan query** — `rg -n 'every concrete output leaf|negation rule|deterministic ID|attach.*raindrop_id|SAME.*target|optional string .*tags|optional list of non-empty strings|Manual smoke runs' .relay-artifacts/GH-13-raindrop-blog-drafts-plan.md` exited `0`. Decisive output includes `67: ... !brands/acme/blog/backlog.json ...`, `81: ... rd-<raindrop_id> when numeric/string _id present ...`, `114: ... existing rd-url-... row ... attach raindrop_id ...`, and `185: ... (d) ... ALL refuse ...`. The negation finding uses the artifact and Git's published semantics.

Handing off to Producer (antigravity) — the three-round limit is reached. Resolve the two findings and arrange a fresh review.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
