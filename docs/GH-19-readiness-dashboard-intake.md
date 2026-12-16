# GH-19 RLC + Marketing Minder Readiness Dashboard — Intake & Prototype

[Tracking issue](https://github.com/noelsaw1/marketing-minder-skill/issues/19) · [Interactive HTML mockup](GH-19-readiness-dashboard-mockup.html) · Updated for UX Round 2 (progressive disclosure, circular domain gauges, refiled D, cadence-gated E).

This intake captures the grounded design, canonical schema (v2 UX Round 2), progressive disclosure hierarchy, cross-model EGM consult dispositions, and standalone interactive mockup for adding an offline Readiness Dashboard to Marketing Minder aligned with RankLifecycle (RLC).

## Problem & Goals

Marketing Minder produces structured audit outputs across a business's private workspace (`brands/<business-slug>/`), including `brand.md`, `catalog.md`, `consistency-check.md`, `market-fit.md`, `ecommerce.md`, `events/`, `weekly/`, `results/`, `blog/`, `linkedin-research.md`, and local paid-social notes. Today those findings remain scattered across separate Markdown and JSON files with no single visual rollup showing overall readiness, domain-level gaps, or snapshot-over-snapshot progress.

This feature adds:
- A companion skill (`skills/readiness-dashboard/SKILL.md`) with explicit pass/warn/fail/unknown/na rubrics.
- A Python 3.8+ standard-library-only CLI (`scripts/marketing_dashboard.py`) with `validate`, `record`, and `render` subcommands.
- Private per-brand outputs saved strictly under gitignored `brands/<business-slug>/`: `scorecard.json` (dated snapshot ledger) and `dashboard.html` (offline, zero-dependency static dashboard).

## UX Round 2: Progressive Disclosure & Information Architecture

The dashboard separates glanceable operator decisions from deep audit provenance across three strict disclosure levels:

1. **Level 1 — Glanceable Surface (always visible on open):**
   - **"Biggest task to move the needle today" banner + CTA:** Top-of-page hero card highlighting the single highest-priority readiness blocker (stale verified failure → verified failure → warning → unknown → guess) with an immediate CTA that jumps straight to the check and its target skill.
   - **Critical Top-Level Alerts strip:** Verified failures and stale (>90 day) checks are surfaced immediately at Level 1 as clickable pills so urgent issues are never buried two levels deep.
   - **Compact Overall Readiness ring + 4-node Audit Timeline:** Overall score, RLC health chip, verified coverage, and snapshot-to-snapshot delta alongside keyboard-navigable (`←` / `→`) historical snapshots.
   - **Grouped A–D Circular Domain Graphs:** 2×2 grid of circular progress rings with each domain's main sub-score and status word centered directly inside the circle (`A. Products` at `90%` / `Good` in green).
   - **Cadence-Gated Domain E strip:** Quiet, de-emphasized strip for early stores (`< 4 hrs/day`) noting that `E. Conversion & Retention Rates` unlocks once the operator hits a **4–5 hrs/day** operating cadence (with a one-click preview toggle in the prototype).
2. **Level 2 — On-Demand Domain Inspector (click any domain circle, alert chip, or hero CTA):**
   - Opens the domain's check list showing plain-English status pills (`Pass`, `Warn`, `Fail`, `Unknown`, `Advisory`, `N/A`) and concise summaries without flooding the screen on initial load.
3. **Level 3 — Technical Provenance & What-If Simulator (click `Details ▾` on any check, or expand footer):**
   - Reveals evidence markers (`[site: ...]`, `[owner]`, `[workspace]`, `[guess]`, `[unknown]`), workspace source file paths, `last_checked` timestamps, `next_skill` pointers, live what-if simulation controls, and the collapsed scoring formula & ranked 5-item action queue.

## Canonical Schema (A–D Core + Cadence-Gated E)

Five domains, 25 total checks (21 core checks in A–D for early stores; 25 checks once E unlocks at 4–5 hrs/day cadence):

| Domain | Letter | ID | Active Gate | Checks |
| :--- | :---: | :--- | :--- | :--- |
| **Products** | `A` | `products` | Always active | `price`, `titles`, `descriptions`, `variants_images`, `bundles` |
| **Blog / Articles & Home** | `B` | `content_home` | Always active | `blog_presence`, `cadence_freshness`, `drafts_backlog`, `value_proposition`, `section_order`, `catalog_alignment` |
| **Ads** | `C` | `ads` | Always active | `google_ads`, `meta_ads`, `reddit_ads`, `paid_attribution_results` |
| **Operations & Policies** | `D` | `operations_policies` | Always active | `fulfillment_window`, `support_inquiries`, `shipping_consistency`, `returns_and_copy`, `inventory_checkout_ops`, `operator_cadence` |
| **Conversion & Retention Rates** | `E` | `conversion_retention` | Unlocks at `4–5 hrs/day` cadence | `checkout_conversion`, `repeat_purchase_rate`, `cart_recovery_flow`, `post_purchase_retention` |

### Domain Highlights
- **`C. Ads`:** Covers **Google Ads**, **Facebook / Meta Ads**, **Reddit Ads**, and cross-channel **Paid Attribution**. Absence of local `brands/<business-slug>/paid-social/` files never implies a channel is inactive: unused channels require `status: "na"` with an explicit `na_reason`; active or planned-but-unaudited channels remain `status: "unknown"`.
- **`D. Operations & Policies`:** Refiled from *Policies & Cadence* to encompass store-operator fundamentals including **Fulfillment Window** (24–48h dispatch benchmark), **Support Inquiries SLA** (first-response target + contact consistency), **Shipping Claims**, **Returns & Policy Clarity**, **Inventory & Checkout Ops**, and **Operator Cadence**.
- **`E. Conversion & Retention Rates`:** Tracks **Checkout Conversion**, **Repeat Purchase Rate**, **Cart Recovery Flow**, and **Post-Purchase Retention**. Intentionally de-emphasized and excluded from the top-level overall score for newer stores (`< 4 hrs/day`) so early operators stay focused on product, storefront, traffic, and fulfillment foundations without getting demoralized by premature conversion benchmarks. Automatically joins the active domain grid once operating cadence reaches **4–5 hrs/day**.
- **`next_skill` pointers:** Resolve strictly to existing files in this repository (e.g., [market-fit](../skills/market-fit/SKILL.md), [marketing-manager](../skills/marketing-manager/SKILL.md), [content-finder](../skills/content-finder/SKILL.md), [event-minder](../skills/event-minder/SKILL.md), [paid-social-cost-calibration](../skills/paid-social-cost-calibration/SKILL.md), [results-review](../skills/results-review/SKILL.md), [weekly-plan](../skills/weekly-plan/SKILL.md), [ecommerce recipe](../recipes/ecommerce.md), and [raindrop integration](../integrations/raindrop/SKILL.md)).

## Scoring, Provenance & Health Rules

- **Verified credit:** `pass = 1.0`, `warn = 0.5`, `fail = 0.0`.
- **Strict exclusion of guesses and gaps:** `[guess]` (`evidence_kind: "guess"`) and `[unknown]` (`status: "unknown"` or `evidence_kind: "unknown"`) are excluded from both the readiness score and verified coverage. `[guess]` items render as advisory notes only.
- **Not applicable (`na`):** Excluded from both the readiness score and coverage denominator; requires a non-empty `na_reason`.
- **Cadence gating (`cadence_gated: true`):** While `operating_cadence.daily_hours < unlock_threshold_hours` (default `4.0`, representing the `4–5 hrs/day` threshold), Domain `E` is excluded from top-level overall scoring and alerts so early stores see a clean A–D foundation score. Unlocking `E` recalculates the overall score and coverage across A–E.
- **Zero-verified / zero-applicable handling:** Returns `null` (`—` in HTML) rather than inventing `0%` or `100%`.
- **Overall health reading (RLC-aligned):** Derived from active verified checks (`fail` → `Off track`, `warn` → `Needs attention`, all `pass` → `On track`, none verified → `No data yet`).
- **Domain circle health reading:** Domains with zero verified failures and a sub-score of `>= 90%` (or all `pass`) display `Good` in green (`var(--success)`), e.g., `A. Products` at `90%` (`Good`) in the [interactive mockup](GH-19-readiness-dashboard-mockup.html).
- **Snapshot history & basis-change deltas:** Same-day `record` upserts that date's snapshot; new dates append while preserving historical snapshots. Deltas are qualified `(basis changed)` whenever the verified check set or weights change between adjacent snapshots.
- **Freshness warnings:** Checks or `brand.md` reads older than 90 days raise a concrete Level 1 staleness alert.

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

- [GH-19-readiness-dashboard-mockup.html](GH-19-readiness-dashboard-mockup.html): Self-contained, offline interactive prototype using purely synthetic data (*Northwind Moto Goods*), demonstrating the 3-level progressive disclosure UX, "Biggest task to move the needle today" banner + CTA, Level 1 critical alerts strip, compact Overall ring + 4-snapshot milestone timeline, grouped `A–D` circular domain graphs (with `A. Products` at `90%` / `Good` in green and `D` refiled as `Operations & Policies`), cadence-gated `E. Conversion & Retention Rates` (unlocking at `4–5 hrs/day`), on-demand check drawer, and Level 3 technical evidence + live what-if simulator.

## Next Implementation Steps (Tracked in #19)

1. Implement `skills/readiness-dashboard/SKILL.md` and `scripts/marketing_dashboard.py`.
2. Add synthetic offline unit tests in `tests/test_marketing_dashboard.py`.
3. Wire routing in [skills/marketing-manager/SKILL.md](../skills/marketing-manager/SKILL.md), [README.md](../README.md), and [CHANGELOG.md](../CHANGELOG.md).
