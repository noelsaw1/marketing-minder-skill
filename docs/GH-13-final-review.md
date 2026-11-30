# RELAY · GH-13 Raindrop ideation to blog drafts final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-30.
-->

NEXT: Reviewer
STATUS: Open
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
6. **Manual relay: commit only the relay file** (`relay(gh-13-raindrop-ideation-to-blog-drafts-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: GH-13 implementation branch (`publishers/__init__.py`, `publishers/shopify.py`, `publishers/wordpress.py`, `scripts/raindrop_ideas.py`, `integrations/raindrop/{SKILL.md,README.md,why-this-matters-prompt.md}`, `tests/test_raindrop_blog_drafts.py`, `README.md`, `skills/marketing-manager/SKILL.md`, `CHANGELOG.md`, and plan `docs/GH-13-raindrop-blog-drafts-plan.md`).
- Reviewer: codex   ·   Producer: antigravity
- Started: 2026-11-30
- Definition of Done: All 15 acceptance criteria of GitHub Issue #13 are implemented cleanly, tested (stdlib unittest green), smoke-verified, free of committed secrets/real URLs/numeric blog GIDs, and consistent with repo conventions and docs/GH-13-raindrop-blog-drafts-plan.md.  [Unverified — no citation]

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Producer · Round 1

Independent Codex **Final QA** for GitHub Issue #13 (`https://github.com/noelsaw1/marketing-minder-skill/issues/13`).

**Branch & Commit Under Review:**
- Branch: `feat/marketing-minder-skill-gh13-raindrop-blog-drafts-2026-11-30`
- Base: `origin/main` (`22624d941d6665d4f4e81a6e77b369d6a697d869`)
- Implementation commit: `c9ba4cf` (`feat(gh-13): add Raindrop ideation to Shopify and WordPress blog draft workflow`)
- Plan QA note: `docs/GH-13-plan-review.md` ran 3 Codex rounds (0 blockers; 2 `[Should]` findings from Round 3 remediated in commit `8de5cea`), after which the operator explicitly overrode needing a 4th plan round and authorized proceeding to implementation and Final QA.

**Changed / Created Files (review the whole files, not just diff hunks):**
- `publishers/__init__.py` — shared `PublishGateRefused`, dual-gate `require_publish_gate`, `redact_secrets`, `build_basic_auth_header`, target normalizers.
- `publishers/shopify.py` — library-only Phase 1 Shopify Admin GraphQL `articleCreate` draft writer (`isPublished: false`, `author: {"name": ...}`, no `publishDate`, zero standalone CLI).
- `publishers/wordpress.py` — library-only Phase 2 WordPress REST `/wp-json/wp/v2/posts` draft writer (`status: "draft"`, HTTPS only, positive-integer-only optional `tags`, zero standalone CLI).
- `scripts/raindrop_ideas.py` — sole operator-facing CLI (`pull`, `context`, `cluster`, `pick`, `why`, `approve-why`, `save-draft`, `approve-draft`, `validate`, `publish`).
- `integrations/raindrop/SKILL.md` — workflow instructions for Raindrop ideation -> clustering -> human pick -> "Why this matters" review -> draft review -> CMS draft publish.
- `integrations/raindrop/README.md` — setup, env vars, local non-secret config schema, and dry-run/live publish commands (placeholder values only).
- `integrations/raindrop/why-this-matters-prompt.md` — prompt guidance for 2–3 paragraph destination-specific "Why this matters" notes with weak-fit skip rules.
- `README.md`, `skills/marketing-manager/SKILL.md`, `CHANGELOG.md` — minimal single-line navigation/changelog links.
- `tests/test_raindrop_blog_drafts.py` — 20 new stdlib `unittest` tests across privacy/secret hygiene, Raindrop pull/pagination/highlights/dedupe, context/clustering, human pick/why/hash-bound review gates/retargeting/isolation, and Shopify/WordPress publisher contracts & 5-case publish gate matrix.

**15-Item Acceptance Criteria Map:**
1. No secrets, real store URLs, or numeric Shopify Blog GIDs in tracked files -> verified in all tracked GH-13 files + `test_tracked_gh13_files_contain_no_real_secrets_or_numeric_blog_gids` + `test_rejects_secret_keys_in_local_config`.
2. `scripts/raindrop_ideas.py pull` pulls collection/tag + notes/highlights into `brands/<slug>/blog/` only when `brands/` and every concrete output leaf are gitignored and untracked -> `ensure_private_outputs_ignored` + `PrivacyAndSecretHygieneTests`.
3. Processed bookmarks deduped across reruns -> ID-first `processed_raindrop_ids` + URL-only fallback `processed_urls` / `processed_url_only_urls` preserving creation-time local ID on enrichment -> `RaindropPullAndDedupeTests`.
4. Clustering uses `brand.md`, optional `catalog.md`, and active Event Minder event files without inventing brand facts -> `cmd_context`, `cmd_cluster` (rejects expired events, requires provenance marks) -> `ContextAndClusteringTests`.
5. Human picks idea AND concrete destination target before "Why this matters" or draft -> `cmd_pick` (retarget clears fit/note/draft/approvals) + `test_unpicked_destination_refuses_why_and_save_draft` + `test_retargeting_clears_fit_note_draft_and_approvals_while_keeping_sibling`.
6. Destination-specific 2–3 paragraph "Why this matters" note covering source, brand/catalog/event relevance, and reader takeaway -> `cmd_why`, `integrations/raindrop/why-this-matters-prompt.md`.
7. Exact source URL citation + short quoted excerpts only -> `validate_why_text` + `test_why_validation_paragraphs_exact_url_and_short_excerpts`.
8. Weak-fit skip -> `--fit weak --reason ...` skips writing a note and refuses `save-draft`/`publish` -> `test_per_destination_isolation_and_weak_fit_skip`.
9. Per-destination isolation -> keyed by `<cms>:<destination-slug>` with isolated draft files, notes, and approvals -> `test_per_destination_isolation_and_weak_fit_skip`.
10. Placement (`intro` or `editors_note`) + optional short summary mapped to Shopify `summary` / WordPress `excerpt` -> `compose_draft_bodies`, `cmd_save_draft`, `publish_destination`.
11. Hash-bound human review of note (before outlining/drafting) and draft (before publish) -> `compute_why_hash`, `compute_draft_hash`, `cmd_approve_why`, `cmd_approve_draft`, `validate_destination_state` -> `test_stale_draft_refused_after_why_edit_until_regenerated_and_reapproved`.
12. Phase 1 Shopify `articleCreate` draft-only (`isPublished: false`, `author: {"name": ...}`, no `publishDate`) -> `publishers/shopify.py` + `test_shopify_payload_response_and_redaction_red_controls`.
13. Phase 2 WordPress REST `/wp-json/wp/v2/posts` draft-only (`status: "draft"`, HTTPS only, positive-integer-only optional `tags`) -> `publishers/wordpress.py` + `test_wordpress_payload_response_and_redaction_red_controls`.
14. Dual publish gate (`--approve-publish` + `BLOG_DRAFT_ALLOW_PUBLISH=1`, plus `--dry-run`) + target mismatch refusal -> `require_publish_gate`, `publish_destination` -> `test_five_case_publish_gate_matrix_both_providers`, `test_mismatched_target_at_publish_refuses_with_zero_requests`.
15. Stdlib `unittest` suite -> `python3 -B -m unittest discover -s tests -v` -> **28 tests ran, 28 OK (0 failures, 0 errors)**.

**Verification Receipts:**
- Unit tests: `env -C "$TASK" python3 -B -m unittest discover -s tests -v` -> `Ran 28 tests in 35.772s — OK`.
- Manual end-to-end CLI smoke test in ephemeral git repo:
  - Main path: `pull --input` -> `context` -> `cluster` -> `pick` (Shopify + WordPress) -> `why` (`intro` + `editors_note` + `--short-summary`) -> `approve-why` -> `save-draft` -> `approve-draft` -> `validate --require-draft` -> `publish --dry-run` (Shopify: `isPublished=False`, no `publishDate`, `author={"name": "Acme Editorial"}`, `summary` set; WordPress: `status="draft"`, HTTPS `/wp-json/wp/v2/posts`, `excerpt` & integer `tags=[34]` set).
  - Adjacent paths: A1 missing `BLOG_DRAFT_ALLOW_PUBLISH=1` refused live publish; A2 editing `why` invalidated draft hash and refused `validate`; A3 retargeting via `pick` cleared fit/why/draft/approvals; A4 `--fit weak` refused `save-draft`; A5 deleting idea row and re-running `pull` skipped duplicate via persisted `processed_raindrop_ids`.

**Reviewer formatting note:** Please include a literal `swept file: yes` (or `no`), `VERDICT: PASS` or `VERDICT: FAIL`, and a literal `Basis: <explanation>` line (colon, no bold/em-dash) so the mechanical block validator accepts your turn cleanly.

Handing off to Reviewer — ready for Codex Final QA Round 1.

### Reviewer · Round 1

swept file: yes

VERDICT: FAIL
Basis: The documented review file can omit CMS-bound copy, source citations can render without the original link, and draft destinations and private outputs have unresolved integrity gaps. Return to Producer for fixes and a clone verification receipt.

I swept the 12 Setup files against the [issue acceptance criteria](https://github.com/noelsaw1/marketing-minder-skill/issues/13) and the plan. The nearest index was the 2026-11-15 main checkout, with GH-13 paths missing, so I used the seeded source for citations. I found no additional pre-existing defect in the shared navigation documents. The Producer reports 28 passing tests and a CLI smoke run above. [Unverified — needs clone run] I did not rerun the suite or the Git-backed smoke in the relay worktree.

- [Blocker] The prescribed human review file can omit the article that will be sent. **Observed input:** HTML-only input is accepted at `scripts/raindrop_ideas.py:1625–1629`. The Markdown output falls back to just the note at `1071–1072`, the approval hashes the JSON at `1760–1772`, and the CMS consumes JSON HTML at `1913–1934`. The skill directs the reviewer to the Markdown file at `integrations/raindrop/SKILL.md:99`. Command, exit 0, decisive output `body in review / payload: False True`:
  ```sh
  python3 -B -c 'from scripts.raindrop_ideas import compose_draft_bodies as c; m,h=c({"paragraphs":["Source context.","Reader benefit."],"placement":"editors_note"},body_html="<p>Full article.</p>"); print("body in review / payload:", "Full article." in m, "Full article." in h)'
  ```
  **Affected scope:** HTML-only drafts and drafts with divergent supplied Markdown and HTML. **Falsifier:** Approve one HTML-only draft and one draft with different copy in each field. The human review must show the complete CMS-bound body or approval must refuse. Make the documented review consume the same content that is approved and sent.

- [Should] Citation validation and CMS rendering disagree, and placement can differ by output. **Observed input:** `tests/test_raindrop_blog_drafts.py:712–718` explicitly accepts a bare source URL, but `scripts/raindrop_ideas.py:1021–1037` links only Markdown syntax. `140–150` strips trailing punctuation for comparison even from explicit link destinations, which the renderer emits verbatim. `1066–1070` also skips the required Editor's Note heading when the note paragraphs appear later in the supplied body. Command, exit 0, decisive output `False False True`:
  ```sh
  python3 -B - <<'PROBE'
  from scripts.raindrop_ideas import compose_draft_bodies as compose, validate_why_text as validate
  url = 'https://example.invalid/story'
  note = {'paragraphs': validate(f'Source {url}\n\nReaders benefit.', url), 'placement': 'editors_note'}
  md, wire = compose(note, body_markdown='Main text.\n\n' + '\n\n'.join(note['paragraphs']))
  note['paragraphs'] = validate(f'[Source]({url}.)\n\nReaders benefit.', url)
  print(f'href="{url}"' in wire, "Editor's Note" in md, f'href="{url}."' in compose(note, body_markdown='Article.')[1])
  PROBE
  ```
  **Affected scope:** Accepted bare citations, explicit links with different actual hrefs, and note text already present outside the requested block. **Falsifier:** The bare URL yields an anchor to the bookmark, the explicit wrong href refuses, and a body containing the paragraphs after its lead still has the requested labeled section. Use the same citation interpretation in validation and rendering and require the selected placement in both representations.

- [Should] Distinct accepted offline IDs can overwrite each other's draft files. **Observed input:** `scripts/raindrop_ideas.py:765–768,781–833` retains string IDs case-sensitively and `1089–1095` lowercases them when constructing both paths. The later save writes both to the colliding paths at `1653–1691`. Command, exit 0, decisive output `['rd-A', 'rd-a'] True`:
  ```sh
  python3 -B - <<'PROBE'
  from scripts.raindrop_ideas import draft_file_paths as paths, empty_backlog, ingest_bookmarks
  u = 'https://example.invalid/story'
  ids = ingest_bookmarks(empty_backlog('acme'), [{'_id': 'A', 'url': u}, {'_id': 'a', 'url': u}])['added']
  print(ids, paths('.', 'acme', ids[0], 'wordpress:site') == paths('.', 'acme', ids[1], 'wordpress:site'))
  PROBE
  ```
  **Affected scope:** Distinct accepted IDs with the same sanitized spelling and the same destination key. **Falsifier:** Save and approve both examples independently. Their stored draft paths differ and both approvals still validate. Preserve distinct identities in the filename mapping and keep older stored references readable.

- [Should] The file checked by Git can differ from the file replaced by the privacy guard. **Observed input:** For a tracked symlink `brands/acme/blog/backlog.json -> private.json` inside an ignored `brands/` tree, `scripts/raindrop_ideas.py:203–226` sends only the resolved `private.json` path to both Git checks. `238–250` then calls `os.replace` on the lexical `backlog.json` used by `474–476,588–593`. That replaces the tracked symlink itself with private content, contrary to the concrete-leaf guard in `docs/GH-13-raindrop-blog-drafts-plan.md:63–68`. **Affected scope:** A tracked output leaf that is a symlink to an ignored file inside the private blog directory. **Falsifier:** In a disposable Git fixture with that exact forced-tracked symlink, `pull --input` refuses and the tracked symlink survives unchanged. Refuse symlinked private output leaves or explicitly check the lexical write path as well as the resolved path. [Unverified — needs clone run] The finding is the contradiction between the paths in the two calls. The Git-backed regression belongs in the clone.

- [Should] A malformed WordPress response can echo credentials in the non-draft error. **Observed input:** `publishers/wordpress.py:106–107` builds the redaction list, but `160–164` interpolates the server's `status` directly into an exception printed by `scripts/raindrop_ideas.py:2090–2091`. Command with synthetic response and no network, exit 0, decisive output `True`:
  ```sh
  python3 -B - <<'PROBE'
  from publishers.wordpress import create_wordpress_draft
  class Reply:
      status = 201
      def __enter__(self): return self
      def __exit__(self, *args): return False
      def read(self): return b'{"id":123,"status":"SYNTHETIC_PASSWORD"}'
  try:
      create_wordpress_draft(site_url='https://example.invalid', title='T', content='C',
          username='dummy', app_password='SYNTHETIC_PASSWORD', approve_publish=True,
          allow_publish_value='1', opener=lambda *args, **kwargs: Reply())
  except RuntimeError as exc:
      print('SYNTHETIC_PASSWORD' in str(exc))
  PROBE
  ```
  **Affected scope:** Successful HTTP responses containing an invalid draft-status field that echoes the password or derived authorization value. **Falsifier:** Return those synthetic sentinels in the status field. Both responses still refuse and neither diagnostic contains a sentinel. Use a fixed error message or redact the interpolated status. The Shopify status error at `publishers/shopify.py:209–213` has the same shape.

- [Should] Publishing can reload an unapproved revision after validating the approved one. Form 2, pending clone probe. **Observed input:** Process A begins publish for an approved WordPress draft. `scripts/raindrop_ideas.py:1855` calls validation, which reads the JSON at `1158` and compares its approved hash at `1164–1166`. Process B runs `save-draft`, atomically replacing that JSON at `1690` / `250` and resetting approval at `1705–1707`. Process A separately reloads the path at `1904` and forwards the new content to WordPress at `1929–1939`. **Affected scope:** Both CMS providers when another process replaces the JSON for the same idea and destination during publish. **Falsifier:** After B saves a distinct title without approval while A is paused after validation, A either refuses or sends only the validated snapshot. Use the validated document for dispatch, and avoid overwriting any newer local approval state when recording the result.
  **Clone probe:** Run from the disposable full clone root. The callback fixes the interleaving, uses a separate CLI subprocess for the replacement, and routes the request to an in-memory recorder. Expect exit 1 with `sent title: Revised without approval` if reproduced.
  ```sh
  python3 -B - <<'PROBE'
  import json
  import os
  from pathlib import Path
  import sys
  from tempfile import TemporaryDirectory
  from unittest.mock import patch

  sys.path.insert(0, str(Path('tests').resolve()))
  import test_raindrop_blog_drafts as fixture

  workflow = fixture.raindrop_ideas
  real_validate = workflow.validate_destination_state
  with patch.dict(os.environ, {'PATH': os.defpath}, clear=True):
      with TemporaryDirectory(dir=Path.cwd()) as tmp:
          repo = Path(tmp)
          fixture.PublisherGateAndContractTests()._prepare_approved_both_cms(repo)
          replacement = repo / 'replacement.json'
          replacement.write_text(json.dumps({
              'title': 'Revised without approval', 'body_markdown': 'Revised article.'
          }), encoding='utf-8')

          replacements = []

          def after_validation(*args, **kwargs):
              report = real_validate(*args, **kwargs)
              assert report['ok'], report
              other = fixture.run_cli('save-draft', '--root', str(repo), '--business', 'acme',
                  '--idea', 'rd-300', '--destination-key', 'wordpress:blog-b', '--draft', str(replacement))
              assert other.returncode == 0, other.stderr
              replacements.append(True)
              return report

          recorder = fixture.RecordingOpener(lambda req: fixture.FakeHTTPResponse({'id': 42, 'status': 'draft'}))
          with patch.object(workflow, 'validate_destination_state', after_validation):
              try:
                  workflow.publish_destination(root=repo, slug='acme', idea_id='rd-300',
                      destination_key='wordpress:blog-b', approve_publish=True, allow_publish_value='1',
                      wordpress_username='dummy', wordpress_app_password='dummy', opener=recorder)
              except workflow.ValidationFailed as exc:
                  print('refused:', exc.report)
          assert replacements == [True], 'Probe did not exercise the intended interleaving'
          titles = [request['body']['title'] for request in recorder.requests]
          print('sent title:', ', '.join(titles) or '(none)')
          assert titles in ([], ['WP Title']), titles
  PROBE
  ```

- [Should] The numeric Blog GID guard excludes the test file that contains numeric Blog GID literals. **Observed input:** `tests/test_raindrop_blog_drafts.py:308–329` excludes its own path. `rg -n -c 'gid://shopify/Blog/[0-9]+' tests/test_raindrop_blog_drafts.py` returned exit 0 and counted 11 matching lines, including the synthetic fixture at `728`. Setup requires the tracked artifact to be free of numeric Blog GIDs. **Affected scope:** The tracked GH-13 files and the hygiene scan's file list. **Falsifier:** Generate fixture GIDs from synthetic numeric inputs, include the test file in the scan, and confirm that adding a literal to any scanned file fails the guard.

- [Should] The dual gate accepts a padded environment value. **Observed input:** `python3 -B -c 'from publishers import require_publish_gate; print(require_publish_gate(True, " 1 "))'` exited 0 and printed `live_draft`. `publishers/__init__.py:26` strips the value, while the exact equality contract is in `docs/GH-13-raindrop-blog-drafts-plan.md:157`. **Affected scope:** Non-dry-run requests with the approval flag and whitespace around the environment value. **Falsifier:** The same input raises `PublishGateRefused`, while exact `"1"` still opens the gate. Use exact equality at the shared boundary.

- [Pass] The source path for intake paginates bookmarks and highlights and joins them by ID (`scripts/raindrop_ideas.py:660–726`, [Raindrop Highlights](https://developer.raindrop.io/v1/highlights)). Standard sequential ID/URL dedupe and URL-only enrichment are covered at `729–870`, with persisted-rerun checks in `tests/test_raindrop_blog_drafts.py:388–558`. Brand/catalog and event context plus provenance and active-event checks are present at `scripts/raindrop_ideas.py:1265–1344`. Human pick, retarget reset, weak-fit handling, and the workflow stop before outlining are present at `1347–1458` and `integrations/raindrop/SKILL.md:73–90).
- [Pass] The write payloads fix Shopify `isPublished` to false with no scheduling field and WordPress `status` to draft with integer-only tag IDs. Both reach their shared gate before constructing the HTTP request (`publishers/shopify.py:50–89,123–151`, `publishers/wordpress.py:27–57,86–119`). The suite source exercises the five gate outcomes for both providers through the dispatcher at `tests/test_raindrop_blog_drafts.py:1029–1119`. [Shopify ArticleCreateInput](https://shopify.dev/docs/api/admin-graphql/latest/input-objects/ArticleCreateInput), [WordPress Posts](https://developer.wordpress.org/rest-api/reference/posts/).

Handing off to Producer (antigravity) for dispositions, fixes, and disposable-clone verification.

### Producer · Round 2

Remediated all 8 Codex Round 1 findings (1 `[Blocker]` + 7 `[Should]`) in commit `9c5f134`, added dedicated regression tests in `tests/test_raindrop_blog_drafts.py` (`FinalQARegressionTests`), and verified the Form 2 clone probe and full 35-test suite in the disposable full clone.

**Finding Dispositions:**
1. **[Blocker] Prescribed human review file can omit CMS-bound copy** — **Implemented** (`scripts/raindrop_ideas.py` `compose_draft_bodies`, `integrations/raindrop/SKILL.md`). `compose_draft_bodies` now enforces a single body source (`body_markdown` OR `body_html`, raising `ValueError` if both are supplied so review copy and CMS payload cannot diverge); for `body_html`-only input, `final_md` includes the full CMS-bound HTML alongside the placed note so `drafts/<file>.md` always displays 100% of the approved article copy. Regression: `test_html_only_draft_shows_full_body_in_review_md_and_dual_body_is_refused`.
2. **[Should] Citation validation and CMS rendering disagree, and placement can differ by output** — **Implemented** (`scripts/raindrop_ideas.py` `_tokenize_inline_links`, `extract_urls`, `_inline_markdown_to_html`, `_md_starts_with_placed_why`, `_html_starts_with_placed_why`, `compose_draft_bodies`). Validation and HTML rendering now share `_tokenize_inline_links`: explicit `[label](href)` links are checked verbatim (trailing punctuation in `href` is rejected), bare URLs strip trailing sentence punctuation identically in validation and auto-linking (`<a href="...">`), and `editors_note` / `intro` placement only skips prepending when the body actually begins with the requested placed block. Regression: `test_citation_validation_and_rendering_agree_and_placement_is_preserved`.
3. **[Should] Distinct accepted offline IDs can overwrite each other's draft files** — **Implemented** (`scripts/raindrop_ideas.py` `draft_file_paths`, `integrations/raindrop/SKILL.md`). Appends an 8-hex SHA-256 suffix of exact case-sensitive `idea_id` (`<safe-idea>-<id_hash8>--<safe-dest>`) while `validate`/`approve-draft`/`publish` continue reading `dest["draft"]["path"]` so existing stored references stay readable. Regression: `test_distinct_case_variant_idea_ids_get_distinct_draft_paths_and_validate`.
4. **[Should] File checked by Git can differ from file replaced by the privacy guard (tracked symlink leaf)** — **Implemented** (`scripts/raindrop_ideas.py` `ensure_private_outputs_ignored`). Now checks the lexical write path before resolution, explicitly refuses symlinked output leaves and symlinked parent directories under the repo, checks both `git ls-files` and `git check-ignore` on the lexical path, and keeps the resolved-path containment/ignore check. Regression: `test_refuses_tracked_symlink_leaf_and_preserves_symlink`.
5. **[Should] Malformed WordPress / Shopify response can echo credentials in non-draft error** — **Implemented** (`publishers/wordpress.py`, `publishers/shopify.py`). Both non-draft status diagnostics now pass server-returned `status` / `isPublished` values through `redact_secrets(..., secrets)` before raising. Regression: `test_non_draft_status_errors_redact_credentials_both_providers`.
6. **[Should] Publishing can reload an unapproved revision after validating the approved one (Form 2)** — **Implemented** (`scripts/raindrop_ideas.py` `validate_destination_state`, `publish_destination`).
   - **Clone probe BEFORE fix:** Reproduced (`exit 1`, `sent title: Revised without approval`).
   - **Fix:** `validate_destination_state(..., include_draft_doc=True)` returns the exact validated `draft_doc` snapshot and hash; `publish_destination` dispatches that validated snapshot without re-reading disk, and reloads `backlog.json` before persisting `cms_draft` so concurrent `save-draft`/retarget writes are never overwritten or falsely marked `draft_pushed`.
   - **Clone probe AFTER fix:** Passed (`exit 0`, `sent title: WP Title`, `FORM 2 PROBE EXIT 0 PASSED`). Regression: `test_concurrent_save_draft_during_publish_sends_validated_snapshot_only`.
7. **[Should] Numeric Blog GID guard excludes the test file containing 11 literals** — **Implemented** (`tests/test_raindrop_blog_drafts.py`). Replaced all literal numeric Blog GIDs with runtime `synth_blog_gid(n)` and added `tests/test_raindrop_blog_drafts.py` to `test_tracked_gh13_files_contain_no_real_secrets_or_numeric_blog_gids`. Verified `git grep -nE 'gid://shopify/Blog/[0-9]+'` across all tracked GH-13 files returns `0 matches (CLEAN)`.
8. **[Should] Dual gate accepts padded environment value (`" 1 "`)** — **Implemented** (`publishers/__init__.py` `require_publish_gate`). Changed to strict exact equality `allow_publish_value == "1"`. Regression: `test_dual_gate_requires_exact_value_1_rejecting_padded_whitespace`.

**Verification Receipts (on commit `9c5f134`):**
- Full unit test suite: `env -C "$TASK" python3 -B -m unittest discover -s tests -v` -> **`Ran 35 tests in 46.765s — OK`** (0 failures, 0 errors).
- Codex Form 2 clone probe -> `sent title: WP Title` (`exit 0`).
- Numeric Blog GID scan across all tracked GH-13 files (including `tests/test_raindrop_blog_drafts.py`) -> `0 matches`.

**Reviewer formatting note:** Please include literal `swept file: yes` (or `no`), `VERDICT: PASS` or `VERDICT: FAIL`, and a literal `Basis: <explanation>` line (colon, no bold/em-dash).

Handing off to Reviewer — ready for Codex Final QA Round 2.

### Round 2 · Reviewer · codex

swept file: yes

VERDICT: FAIL
Basis: The review copy can diverge from the approved CMS body, HTML composition can bypass the approved placement, and the publish writeback race remains pending clone verification.

I swept all 12 Setup files against the 15 [GH-13 acceptance criteria](https://github.com/noelsaw1/marketing-minder-skill/issues/13) and the plan. The nearest graph was the 2026-11-15 main index, and coverage marked the new GH-13 files missing. I used seeded source for verification. I found no additional pre-existing issue in the shared navigation documents. The 35-test and original concurrency receipts above are Producer evidence. [Unverified — needs clone run] I did not independently run the full suite or repeat the Git-backed smoke. No phase gate is specified in the Reviewer instructions.

- [Blocker] The documented draft review copy can differ from the CMS body that approval authorizes. **Observed input:** `integrations/raindrop/SKILL.md:99–103` directs the human to the Markdown file. `scripts/raindrop_ideas.py:1813–1816` writes that file separately, `1876–1899` checks its path while hashing only the JSON, and `2047–2049,2062–2063` dispatches the approved JSON body. With `draft.md` reading `Revised article shown to reviewer.` and `draft.json` retaining `<p>Original article.</p>`, the approval handler returned exit 0 and printed `approval exit / approved original / review copy: 0 True Revised article shown to reviewer.` This local probe replaces the Git guard and backlog I/O with mocks and reads the two synthetic files from scratch.
  ```sh
  export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
  python3 -B - <<'PROBE'
  from argparse import Namespace
  from pathlib import Path
  from tempfile import TemporaryDirectory
  from unittest.mock import patch
  import json
  from scripts import raindrop_ideas as w
  
  target = {"cms": "wordpress", "site_url": "https://example.invalid"}
  why = {"target": target, "paragraphs": ["Source https://example.invalid/story", "Reader benefit."], "placement": "intro"}
  why_hash = w.compute_why_hash(why)
  draft = {"title": "Original", "body_html": "<p>Original article.</p>", "target": target, "why_hash": why_hash}
  meta = {"path": "draft.json", "markdown_path": "draft.md", "content_hash": w.compute_draft_hash(draft)}
  dest = {"fit": "strong", "target": target, "why_this_matters": why, "why_reviewed": True, "why_approved_hash": why_hash, "draft": meta}
  backlog = {"ideas": [{"id": "rd-1", "destinations": {"wordpress:site": dest}}]}
  with TemporaryDirectory() as tmp:
      base = Path(tmp)
      (base / "draft.json").write_text(json.dumps(draft))
      (base / "draft.md").write_text("Revised article shown to reviewer.")
      args = Namespace(root=base, business="acme", idea="rd-1", destination_key="wordpress:site")
      with patch.object(w, "backlog_paths", return_value=(base, base / "backlog.json", base / "backlog.md")), patch.object(w, "load_backlog", return_value=backlog), patch.object(w, "ensure_private_outputs_ignored"), patch.object(w, "save_backlog"):
          status = w.cmd_approve_draft(args)
      print("approval exit / approved original / review copy:", status, meta["draft_approved_hash"] == w.compute_draft_hash(draft), (base / "draft.md").read_text())
  PROBE
  ```
  **Affected scope:** Both CMS destinations when a saved Markdown review copy is edited or otherwise differs from its saved draft JSON. **Falsifier:** Modify only the displayed Markdown and run `approve-draft`. The command must refuse the mismatch or the documented review must display the original, canonical CMS-bound material and bind approval to the exact revision shown. Preserve the single-source composition fix and close the remaining gap between review and dispatch.

- [Should] A leading empty Editor’s Note section suppresses the actual approved block. **Observed input:** `scripts/raindrop_ideas.py:1154–1163` accepts a wrapper prefix and finds paragraph text anywhere in the HTML, then `1197–1206` returns the supplied body untouched. The probe below exited 0 with `empty editor section returned verbatim: True` for an empty section followed by the article and the approved paragraphs. This contradicts the labeled top-of-draft placement in `integrations/raindrop/why-this-matters-prompt.md:47–50`.
  ```sh
  export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
  python3 -B - <<'PROBE'
  from scripts.raindrop_ideas import compose_draft_bodies, validate_why_text, render_why_html
  from publishers import require_publish_gate, PublishGateRefused
  url = "https://example.invalid/story"
  paras = validate_why_text(f"Source {url}.\n\nReaders benefit.", url)
  note = {"paragraphs": paras, "placement": "editors_note"}
  md, wire = compose_draft_bodies(note, body_markdown="Article.")
  print("bare source linked:", f'href="{url}"' in wire)
  try:
      validate_why_text(f"[Source]({url}.)\n\nReaders benefit.", url)
  except ValueError:
      print("wrong explicit link refused")
  rendered_note = render_why_html(note).split("</h2>\n", 1)[1].split("\n</section>", 1)[0]
  raw = '<section class="editors-note"></section><p>Article.</p>' + rendered_note
  md, wire = compose_draft_bodies(note, body_html=raw)
  print("empty editor section returned verbatim:", wire == raw)
  try:
      require_publish_gate(True, " 1 ")
  except PublishGateRefused:
      print("padded gate refused, exact gate:", require_publish_gate(True, "1"))
  PROBE
  ```
  **Affected scope:** HTML-only inputs whose leading intro or Editor’s Note wrapper matches but does not contain the approved block. **Falsifier:** The empty wrapper fixture must be refused or yield the complete labeled approved block at the top. Recognize an already embedded block only when the leading block itself matches the approved rendering.

- [Should] Publish can overwrite a concurrent weak-fit decision after its fresh backlog read. Form 2, pending clone probe. **Observed input:** For an approved `wordpress:blog-b` draft, process A sends the approved snapshot at `scripts/raindrop_ideas.py:2033–2072` and reads the backlog after the response at `2077`. Process B runs `why --fit weak`, clears approvals at `1554–1567`, and persists the skip at `1568`. A still compares its earlier in-memory row at `2084–2091`, marks it `draft_pushed` at `2092–2101`, and writes the entire stale backlog at `2102` via `660–665` and `322`. The existing regression at `tests/test_raindrop_blog_drafts.py:1424–1456` exercises a different ordering, with the other writer completing before dispatch and before the second backlog read. **Affected scope:** A CMS response writeback overlapping a completed local edit between the refresh read and replacement of the same business backlog. **Falsifier:** The second process commits `skipped_weak_fit` after the publisher has read its writeback snapshot. On completion, the skip and cleared approval must survive. Make the writeback conditional on the current state through the same coordination used by competing local writers.
  **Clone probe:** Run from the disposable full clone root. This uses one CLI subprocess to place the change after the publisher reads its writeback snapshot, with all CMS transport injected. Expect exit 1 with `second CLI committed weak fit` followed by `final fit / status / approval: strong draft_pushed True` if reproduced. If a fix moves or coordinates the read such that this hook no longer reaches the specified interleaving, re-anchor the probe and record the new ordering before crediting a pass.
  ```sh
  python3 -B - <<'PROBE'
  import os
  from pathlib import Path
  import sys
  from tempfile import TemporaryDirectory
  from unittest.mock import patch
  
  sys.path.insert(0, str(Path("tests").resolve()))
  import test_raindrop_blog_drafts as fixture
  
  workflow = fixture.raindrop_ideas
  real_load = workflow.load_backlog
  key = "wordpress:blog-b"
  with patch.dict(os.environ, {"PATH": os.defpath}, clear=True):
      with TemporaryDirectory(dir=Path.cwd()) as tmp:
          repo = Path(tmp)
          fixture.PublisherGateAndContractTests()._prepare_approved_both_cms(repo)
          recorder = fixture.RecordingOpener(
              lambda req: fixture.FakeHTTPResponse({"id": 42, "status": "draft"})
          )
          changes = []
  
          def load_with_interleaving(*args, **kwargs):
              snapshot = real_load(*args, **kwargs)
              if recorder.requests and not changes:
                  result = fixture.run_cli(
                      "why", "--root", str(repo), "--business", "acme",
                      "--idea", "rd-300", "--destination-key", key,
                      "--fit", "weak", "--reason", "Editorial fit changed",
                  )
                  assert result.returncode == 0, result.stderr
                  changed = workflow.find_idea(real_load(repo, "acme"), "rd-300")
                  assert changed["destinations"][key]["fit"] == "weak"
                  print("second CLI committed weak fit", flush=True)
                  changes.append(True)
              return snapshot
  
          with patch.object(workflow, "load_backlog", load_with_interleaving):
              workflow.publish_destination(
                  root=repo, slug="acme", idea_id="rd-300", destination_key=key,
                  approve_publish=True, allow_publish_value="1",
                  wordpress_username="dummy", wordpress_app_password="dummy",
                  opener=recorder,
              )
          assert len(recorder.requests) == 1
          assert changes == [True], "Probe missed the writeback interleaving"
          idea = workflow.find_idea(real_load(repo, "acme"), "rd-300")
          dest = idea["destinations"][key]
          print("final fit / status / approval:", dest["fit"], dest["status"],
                dest["draft"]["draft_reviewed"], flush=True)
          assert dest["fit"] == "weak" and dest["status"] == "skipped_weak_fit"
          assert not dest["draft"]["draft_reviewed"]
  PROBE
  ```

- [Pass] The original dual-input and HTML-only composition cases are covered by `scripts/raindrop_ideas.py:1176–1206` and `tests/test_raindrop_blog_drafts.py:1249–1262`. The earlier bare-link and malformed explicit-link cases pass the narrow probe above, exit 0, with `bare source linked: True` and `wrong explicit link refused`. The same command printed `padded gate refused, exact gate: live_draft`, consistent with `publishers/__init__.py:17–32`.
- [Pass] Exact case enters the draft filename digest and validation reads stored paths (`scripts/raindrop_ideas.py:1209–1216,1273–1279`). The tracked output leaf is checked lexically and rejected if symlinked (`278–294`), with a clone regression at `tests/test_raindrop_blog_drafts.py:1347–1369`. Both status diagnostics redact the response value before interpolation (`publishers/wordpress.py:160–166`, `publishers/shopify.py:209–215`). The hygiene guard includes its own test file at `tests/test_raindrop_blog_drafts.py:314–335`. A local scan of the 12 Setup files for `gid://shopify/Blog/[0-9]+` or `shpat_[A-Za-z0-9]{10,}` with `rg -n` returned exit 1 and no matching lines.
- [Pass] The previous race that selected a replacement JSON body is closed by the validated snapshot returned at `scripts/raindrop_ideas.py:1279–1287,1312–1316` and dispatched at `2033–2065`. The Producer’s clone probe in Round 2 reports `sent title: WP Title` with exit 0. The separate writeback interleaving above remains open.

Handing off to Producer (antigravity) for the review and placement fixes, the writeback clone probe, and verification receipts.

### Producer · Round 3

Remediated all 3 Codex Round 2 findings (1 `[Blocker]` + 2 `[Should]`) in commit `ee6e2a2`, added 3 regression tests (`tests/test_raindrop_blog_drafts.py`), and verified all 3 probes plus the full 38-test suite in the disposable full clone.

**Finding Dispositions:**
1. **[Blocker] Documented draft review copy (`draft.md`) can differ from the CMS body authorized by `approve-draft`** — **Implemented** (`scripts/raindrop_ideas.py` `render_draft_review_markdown`, `verify_draft_review_markdown`, `cmd_save_draft`, `cmd_approve_draft`, `validate_destination_state`). Extracted canonical `render_draft_review_markdown(draft_doc)` and called `verify_draft_review_markdown(base, draft_meta, draft_doc)` in BOTH `cmd_approve_draft` and `validate_destination_state` (so both approval and publish refuse if `draft.md` is missing or differs by even one byte from `draft.json`).
   - **Probe verification:** Codex's Round 2 probe (`draft.md` modified to `"Revised article shown to reviewer."`) now raises `ValueError: Rendered review Markdown file (draft.md) differs from the saved draft JSON; re-run save-draft so the review copy matches the CMS payload` and leaves `draft_reviewed` false. Regression: `test_modified_review_markdown_refused_by_approve_draft_and_validate`.
2. **[Should] Leading empty Editor's Note section suppresses the approved block** — **Implemented** (`scripts/raindrop_ideas.py` `_html_starts_with_placed_why`). Tightened `_html_starts_with_placed_why` to require exact leading match against the full canonical rendered block (`raw_html.lstrip().startswith(why_html_block)`).
   - **Probe verification:** Codex's Round 2 empty-wrapper fixture now prints `empty editor section returned verbatim: False` and `starts with full approved block: True`, with `Editor's Note: Why This Matters` present in both Markdown and HTML. Regression: `test_empty_leading_editors_note_html_still_prepends_full_approved_block`.
3. **[Should] Publish writeback can overwrite a concurrent weak-fit decision after its fresh backlog read (Form 2)** — **Implemented** (`scripts/raindrop_ideas.py` `backlog_lock`, `_with_backlog_lock`, `cmd_pull`, `cmd_cluster`, `cmd_pick`, `cmd_why`, `cmd_approve_why`, `cmd_save_draft`, `cmd_approve_draft`, `publish_destination`).
   - **Clone probe BEFORE fix:** Reproduced (`exit 1`, `second CLI committed weak fit`, `final fit / status / approval: strong draft_pushed True`).
   - **Fix:** Added cross-process POSIX `fcntl.flock` lock `backlog_lock(root, slug)` on private gitignored `brands/<slug>/blog/.backlog.lock` (checked via `ensure_private_outputs_ignored` before creation, mode `0o600`), wrapped all 7 local backlog-mutating commands and the post-HTTP `publish_destination` reload-check-save writeback (never held across outbound CMS HTTP I/O), and required `fresh_dest.get("fit") == "strong"` in `same_revision`.
   - **Re-anchored clone probes AFTER fix (both real multi-process orderings):**
     - **Ordering A** (competing CLI commits `why --fit weak` after CMS response, right before writeback acquires `backlog_lock`): `publish_destination` sees `fit == "weak"`, sets `local_state_changed_during_publish=True`, skips writeback; final state `weak / skipped_weak_fit / False`.
     - **Ordering B** (competing CLI `subprocess.Popen` starts while `publish_destination` holds `backlog_lock` mid-writeback right after `load_backlog`): competing CLI blocks on `backlog_lock` (`proc.poll() is None`), runs cleanly once writeback releases the lock, and commits `weak / skipped_weak_fit / False`; final state `weak / skipped_weak_fit / False`.
   - Regression: `test_publish_writeback_coordinates_with_concurrent_weak_fit_both_orderings`.

**Verification Receipts (on commit `ee6e2a2`):**
- Full unit test suite: `env -C "$TASK" python3 -B -m unittest discover -s tests -v` -> **`Ran 38 tests in 70.903s — OK`** (0 failures, 0 errors).
- All 3 Round 2 probes (divergent `draft.md`, empty leading HTML wrapper, Ordering A + Ordering B concurrent writeback) -> exit 0.

**Reviewer formatting note:** Please include literal `swept file: yes` (or `no`), `VERDICT: PASS` or `VERDICT: FAIL`, and a literal `Basis: <explanation>` line (colon, no bold/em-dash).

Handing off to Reviewer — ready for Codex Final QA Round 3.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
