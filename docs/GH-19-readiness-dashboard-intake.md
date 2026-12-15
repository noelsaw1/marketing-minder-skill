# GH-19 RLC + Marketing Minder Readiness Dashboard — Intake & Prototype

[Tracking issue](https://github.com/noelsaw1/marketing-minder-skill/issues/19) · [Interactive HTML mockup](GH-19-readiness-dashboard-mockup.html) · Base `4c13457` on `main`.

This intake captures the grounded design, canonical v1 schema, cross-model EGM consult dispositions, and standalone interactive mockup for adding an offline Readiness Dashboard to Marketing Minder aligned with RankLifecycle (RLC).

## Problem & Goals

Marketing Minder produces structured audit outputs across a business's private workspace (`brands/<business-slug>/`), including `brand.md`, `catalog.md`, `consistency-check.md`, `market-fit.md`, `ecommerce.md`, `events/`, `weekly/`, `results/`, `blog/`, `linkedin-research.md`, and local paid-social notes. Today those findings remain scattered across separate Markdown and JSON files with no single visual rollup showing overall readiness, pillar-level gaps, or snapshot-over-snapshot progress.

This feature adds:
- A companion skill (`skills/readiness-dashboard/SKILL.md`) with explicit pass/warn/fail/unknown/na rubrics.
- A Python 3.8+ standard-library-only CLI (`scripts/marketing_dashboard.py`) with `validate`, `record`, and `render` subcommands.
- Private per-brand outputs saved strictly under gitignored `brands/<business-slug>/`: `scorecard.json` (dated snapshot ledger) and `dashboard.html` (offline, zero-dependency static dashboard).

## Canonical v1 Schema (A / B / C Trinity + Supporting D)

Four pillars, 20 checks:

| Pillar | Letter | ID | Checks |
| :--- | :---: | :--- | :--- |
| **Products** | `A` | `products` | `price`, `titles`, `descriptions`, `variants_images`, `bundles` |
| **Blog / Articles & Home** | `B` | `content_home` | `blog_presence`, `cadence_freshness`, `drafts_backlog`, `value_proposition`, `section_order`, `catalog_alignment` |
| **Ads** | `C` | `ads` | `google_ads`, `meta_ads`, `reddit_ads`, `paid_attribution_results` |
| **Policies & Cadence** | `D` | `policies_cadence` | `contact_details`, `shipping_consistency`, `returns_and_copy`, `event_readiness`, `weekly_cadence` |

### Paid-Channel Evidence Rules (`C. Ads`)
- Covers **Google Ads**, **Facebook / Meta Ads**, **Reddit Ads**, and cross-channel **Paid Attribution & Results**.
- Absence of local `brands/<business-slug>/paid-social/` files never implies a channel is inactive. Unused channels require `status: "na"` with an explicit `na_reason`; active or planned-but-unaudited channels remain `status: "unknown"` until backed by owner or export evidence.
- `next_skill` pointers resolve only to real files in this repository (e.g., [paid-social-cost-calibration](../skills/paid-social-cost-calibration/SKILL.md) and [results-review](../skills/results-review/SKILL.md)).

## Scoring, Provenance & Health Rules

- **Verified credit:** `pass = 1.0`, `warn = 0.5`, `fail = 0.0`.
- **Strict exclusion of guesses and gaps:** `[guess]` (`evidence_kind: "guess"`) and `[unknown]` (`status: "unknown"` or `evidence_kind: "unknown"`) are excluded from both the readiness score and verified coverage. `[guess]` items render as advisory notes only.
- **Not applicable (`na`):** Excluded from both the readiness score and coverage denominator; requires a non-empty `na_reason`.
- **Zero-verified / zero-applicable handling:** Returns `null` (`—` in HTML) rather than inventing `0%` or `100%`.
- **Overall health reading (RLC-aligned):** Derived from verified checks (`fail` → `Off track`, `warn` → `Needs attention`, all `pass` → `On track`, none verified → `No data yet`).
- **Pillar row health reading:** Pillars with zero verified failures and a sub-score of `>= 90%` (or all `pass`) display `Good` in green (`var(--success)`), e.g., `A. Products` at `90%` (`Good`) in the [interactive mockup](GH-19-readiness-dashboard-mockup.html).
- **Snapshot history & basis-change deltas:** Same-day `record` upserts that date's snapshot; new dates append while preserving historical snapshots. Deltas are qualified `(basis changed)` whenever the verified check set or weights change between adjacent snapshots.
- **Freshness warnings:** Checks or `brand.md` reads older than 90 days raise a concrete staleness notice.

## Security, Privacy & Hygiene Invariants

- **Fail-closed privacy guard:** Reuse or mirror the private-output boundary checks in [scripts/raindrop_ideas.py](../scripts/raindrop_ideas.py) (`git check-ignore`, symlink rejection, repo-root confinement) at leaf path level (`brands/<slug>/scorecard.json` and `brands/<slug>/dashboard.html`) before writing any file.
- **Business identity verification:** Require non-empty `Site:` in `brands/<slug>/brand.md` matching the candidate snapshot's `site_url` (normalized); reject missing or conflicting identity before writes.
- **Offline HTML hardening (production generator):** Hash-authorized offline CSP (`default-src 'none'; style-src 'unsafe-inline'; script-src 'sha256-<hash>'; img-src data:; base-uri 'none'; form-action 'none';`), safe JSON-in-script escaping (`<`, `>`, `&`, `\u2028`, `\u2029`), `textContent`-only DOM updates (no `innerHTML` or inline handlers), `http://`/`https://` allowlist on `site_url`, and zero external asset requests.
- **Read-only toward existing workspace files:** Never edits `brand.md`, never crawls live storefronts or ad APIs, never reads personal LinkedIn data from `temp/<account>/`, and never publishes to a CMS.

## Cross-Model EGM Consult Summary

Anchored to `origin/main@4c13457` with Codex (`gpt-6.3-astra`) and Gemini (`gemini-4-neon`); full table logged in [Issue #19 comment #7750570744](https://github.com/noelsaw1/marketing-minder-skill/issues/19#issuecomment-7750570744):
1. Locked exact scoring/coverage/health math (`pass`/`warn`/`fail`/`unknown`/`na`, `[guess]` exclusion, `null`/`—` display).
2. Required fail-closed leaf-level gitignore and symlink checks on first run before any file creation.
3. Separated CLI into read-only `validate`, guarded stdin `record`, and JSON-preserving `render`.
4. Covered all existing workspace sources (`catalog.md`, `consistency-check.md`, `events/`, `paid-social/`, `linkedin-research.md`, etc.) with latest-run precedence.
5. Required non-empty `brand.md` `Site:` identity check rather than silent fallback.
6. Preserved historical snapshots on `render` without mutating stored JSON.
7. Hardened generated offline HTML with hash-authorized CSP, JSON escaping, and `textContent`-only DOM rendering.
8. Locked RLC visual terminology (`On track` / `Needs attention` / `Off track` / `No data yet`) without coupling to live RLC services.
9. Validated regular-file `next_skill` paths and synthetic unit-test coverage.

## Prototype Artifact

- [GH-19-readiness-dashboard-mockup.html](GH-19-readiness-dashboard-mockup.html): Self-contained, offline interactive prototype using purely synthetic data (*Northwind Moto Goods*), demonstrating the 4-snapshot milestone timeline, central Overall ring, `A / B / C / D` surface stack (with `A. Products` at `90%` / `Good` in green), evidence ledger with live what-if simulator, and prioritized top-3 next actions.

## Next Implementation Steps (Tracked in #19)

1. Implement `skills/readiness-dashboard/SKILL.md` and `scripts/marketing_dashboard.py`.
2. Add synthetic offline unit tests in `tests/test_marketing_dashboard.py`.
3. Wire routing in [skills/marketing-manager/SKILL.md](../skills/marketing-manager/SKILL.md), [README.md](../README.md), and [CHANGELOG.md](../CHANGELOG.md).
