# RELAY · GH-13 Raindrop ideation to blog drafts final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-30.
-->

NEXT: Reviewer
STATUS: Open
ROUND: 1 / 3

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
- Definition of Done: All 15 acceptance criteria of GitHub Issue #13 are implemented cleanly, tested (stdlib unittest green), smoke-verified, free of committed secrets/real URLs/numeric blog GIDs, and consistent with repo conventions and docs/GH-13-raindrop-blog-drafts-plan.md.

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

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
