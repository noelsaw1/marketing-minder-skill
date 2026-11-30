"""Validation, privacy, review-gate, and draft-only publisher tests for GH-13."""

import base64
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import urllib.error

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import raindrop_ideas  # noqa: E402
from publishers import PUBLISH_ALLOW_ENV, PublishGateRefused, build_basic_auth_header, require_publish_gate  # noqa: E402
from publishers.shopify import build_article_create_payload, create_shopify_draft  # noqa: E402
from publishers.wordpress import build_post_draft_payload, create_wordpress_draft  # noqa: E402

SCRIPT = ROOT / "scripts" / "raindrop_ideas.py"


def synth_blog_gid(num):
    """Build a synthetic Shopify Blog GID at runtime without committing a numeric GID literal."""
    return "gid://shopify/" + "Blog/" + str(num)

SAMPLE_BRAND = """# Acme brand file

Site: https://acme.example.invalid
Last read from site: 2026-11-20
Pages read: /, /collections/all

## Brand
Acme builds reusable camp coffee gear. [site: /]

## Ideal customer
Weekend backpackers who want lightweight espresso kits. [guess]

## Offer
Pocket Press kit for $48; Titanium Mug for $29. [site: /collections/all]

## Voice
"Field-tested and plain-spoken." [site: /]

## Channels in use
Shopify store and WordPress editorial journal. [owner]

## Key dates
2026-12-15 - Winter Gear Drop launch [owner]

## Site notes
None.

## Open questions
None.

## Change log
2026-11-20 | Brand | created | [site: /] | marketing-manager
"""

ACTIVE_EVENT = """# Winter Gear Drop

## 1. Event brief
- Stable ID: 2026-11-01-winter-drop
- Legacy source: launch-plan.md
- Target date: 2026-12-15
- Goal/metric: 100 launch orders [owner]
"""

PAST_EVENT = """# Autumn Trail Sale

## 1. Event brief
- Stable ID: 2026-09-15-autumn-sale
- Target date: 2026-10-01
- Goal/metric: clear summer stock [owner]
"""

CONFLICT_EVENT = """# Conflicting Launch

- Target date: 2026-12-10
- Launch date: 2026-12-20
"""

LEGACY_LAUNCH = """# Winter Gear Drop

Target launch date: 2026-12-15
"""

SAMPLE_CATALOG = """# Catalog snapshot

- Pocket Press Kit | $48 | Collection: Camp Coffee [site: /products/pocket-press]
- Titanium Mug | $29 | Collection: Camp Coffee [site: /products/titanium-mug]
"""


class FakeHTTPResponse:
    def __init__(self, body_dict, status=200):
        self._raw = json.dumps(body_dict).encode("utf-8")
        self.status = status

    def read(self):
        return self._raw

    def getcode(self):
        return self.status

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class RecordingOpener:
    def __init__(self, handler):
        self.handler = handler
        self.requests = []

    def __call__(self, request, timeout=30):
        raw_data = request.data.decode("utf-8") if request.data else ""
        self.requests.append(
            {
                "url": request.full_url,
                "method": request.get_method(),
                "headers": {k.lower(): v for k, v in request.header_items()},
                "body": json.loads(raw_data) if raw_data else None,
            }
        )
        return self.handler(request)


def init_git_repo(path, gitignore_text="/brands/\n"):
    subprocess.run(["git", "init", "-q", str(path)], check=True)
    subprocess.run(["git", "-C", str(path), "config", "user.email", "test@example.invalid"], check=True)
    subprocess.run(["git", "-C", str(path), "config", "user.name", "Test User"], check=True)
    if gitignore_text is not None:
        (path / ".gitignore").write_text(gitignore_text, encoding="utf-8")


def write_brand_fixture(root, slug="acme"):
    brand_dir = root / "brands" / slug
    events_dir = brand_dir / "events"
    events_dir.mkdir(parents=True, exist_ok=True)
    (brand_dir / "brand.md").write_text(SAMPLE_BRAND, encoding="utf-8")
    (brand_dir / "catalog.md").write_text(SAMPLE_CATALOG, encoding="utf-8")
    (brand_dir / "launch-plan.md").write_text(LEGACY_LAUNCH, encoding="utf-8")
    (events_dir / "2026-11-01-winter-drop.md").write_text(ACTIVE_EVENT, encoding="utf-8")
    (events_dir / "2026-09-15-autumn-sale.md").write_text(PAST_EVENT, encoding="utf-8")
    (events_dir / "2026-11-05-conflict.md").write_text(CONFLICT_EVENT, encoding="utf-8")


def run_cli(*args, env_extra=None):
    env = dict(**{"PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin"})
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        [sys.executable, "-B", str(SCRIPT), *args],
        capture_output=True,
        text=True,
        env=env,
    )


def valid_why_text(source_url, angle="Acme camp coffee readers"):
    return (
        "The source at [original study]({0}) shows ultralight brewing setups cut pack weight "
        "without sacrificing extraction, which is timely ahead of winter camping prep.\n\n"
        "For {1}, this connects directly to Acme's Pocket Press kit [site: /collections/all] "
        "and the upcoming Winter Gear Drop on 2026-12-15 [owner].\n\n"
        "Readers should compare brew weight against boil time before packing for cold-weather trips."
    ).format(source_url, angle)


class PrivacyAndSecretHygieneTests(unittest.TestCase):
    def test_refuses_non_git_root_and_unignored_repo(self):
        with tempfile.TemporaryDirectory() as tmp:
            non_git = Path(tmp) / "plain"
            non_git.mkdir()
            export_path = non_git / "export.json"
            export_path.write_text(json.dumps([{"_id": 1, "url": "https://example.invalid/a"}]), encoding="utf-8")
            proc = run_cli("pull", "--business", "acme", "--root", str(non_git), "--input", str(export_path))
            self.assertNotEqual(proc.returncode, 0)
            self.assertFalse((non_git / "brands").exists())

            unignored = Path(tmp) / "unignored"
            unignored.mkdir()
            init_git_repo(unignored, gitignore_text="*.pyc\n")
            export_path2 = unignored / "export.json"
            export_path2.write_text(json.dumps([{"_id": 1, "url": "https://example.invalid/a"}]), encoding="utf-8")
            proc2 = run_cli("pull", "--business", "acme", "--root", str(unignored), "--input", str(export_path2))
            self.assertNotEqual(proc2.returncode, 0)
            self.assertFalse((unignored / "brands").exists())

    def test_refuses_pre_tracked_leaf_under_ignored_brands(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            init_git_repo(repo, gitignore_text="/brands/\n")
            write_brand_fixture(repo)
            export_path = repo / "export.json"
            export_path.write_text(
                json.dumps([{"_id": 101, "title": "Trail Brew", "link": "https://example.invalid/story"}]),
                encoding="utf-8",
            )
            ok = run_cli("pull", "--business", "acme", "--root", str(repo), "--input", str(export_path))
            self.assertEqual(ok.returncode, 0, ok.stderr)

            # Force-track backlog.json in the index even though /brands/ is ignored.
            backlog_rel = "brands/acme/blog/backlog.json"
            subprocess.run(["git", "-C", str(repo), "add", "-f", backlog_rel], check=True)
            before_bytes = (repo / backlog_rel).read_bytes()

            export2 = repo / "export2.json"
            export2.write_text(
                json.dumps([{"_id": 102, "title": "Second", "link": "https://example.invalid/second"}]),
                encoding="utf-8",
            )
            blocked = run_cli("pull", "--business", "acme", "--root", str(repo), "--input", str(export2))
            self.assertNotEqual(blocked.returncode, 0)
            self.assertIn("tracked", blocked.stderr.lower())
            self.assertEqual((repo / backlog_rel).read_bytes(), before_bytes)

            # Publish must also refuse with 0 HTTP requests if backlog is tracked.
            recorder = RecordingOpener(lambda req: FakeHTTPResponse({"id": 1, "status": "draft"}))
            with self.assertRaises(ValueError):
                raindrop_ideas.publish_destination(
                    root=repo,
                    slug="acme",
                    idea_id="rd-101",
                    destination_key="wordpress:journal",
                    approve_publish=True,
                    allow_publish_value="1",
                    wordpress_username="u",
                    wordpress_app_password="p",
                    opener=recorder,
                )
            self.assertEqual(len(recorder.requests), 0)

    def test_leaf_negation_semantics_and_refusal(self):
        with tempfile.TemporaryDirectory() as tmp:
            # Verify Git's real rule: under `/brands/`, a bare negation still stays ignored.
            parent_excluded = Path(tmp) / "parent_excluded"
            parent_excluded.mkdir()
            init_git_repo(
                parent_excluded,
                gitignore_text="/brands/\n!brands/acme/blog/backlog.json\n",
            )
            check_parent = subprocess.run(
                ["git", "-C", str(parent_excluded), "check-ignore", "-q", "--", "brands/acme/blog/backlog.json"],
                check=False,
            )
            self.assertEqual(check_parent.returncode, 0)

            # Now test traversable parents with an effective leaf negation: Git returns 1 for the leaf.
            traversable = Path(tmp) / "traversable"
            traversable.mkdir()
            init_git_repo(
                traversable,
                gitignore_text=(
                    "brands/**\n"
                    "!brands/\n"
                    "!brands/acme/\n"
                    "!brands/acme/blog/\n"
                    "!brands/acme/blog/backlog.json\n"
                ),
            )
            check_leaf = subprocess.run(
                ["git", "-C", str(traversable), "check-ignore", "-q", "--", "brands/acme/blog/backlog.json"],
                check=False,
            )
            self.assertEqual(check_leaf.returncode, 1)

            with self.assertRaises(ValueError):
                raindrop_ideas.ensure_private_outputs_ignored(
                    traversable,
                    [traversable / "brands" / "acme" / "blog" / "backlog.json"],
                )

    def test_rejects_secret_keys_in_local_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            init_git_repo(repo)
            cfg_dir = repo / "brands" / "acme" / "blog"
            cfg_dir.mkdir(parents=True)
            (cfg_dir / "config.json").write_text(
                json.dumps({"destinations": {"shopify:main": {"shopify_access_token": "shpat_fake"}}}),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                raindrop_ideas.load_local_config(repo, "acme")

    def test_brand_site_collision_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            init_git_repo(repo)
            write_brand_fixture(repo)
            proc = run_cli(
                "context",
                "--business",
                "acme",
                "--root",
                str(repo),
                "--expected-site",
                "https://different-business.example.invalid",
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("Site mismatch", proc.stderr)

    def test_tracked_gh13_files_contain_no_real_secrets_or_numeric_blog_gids(self):
        tracked_files = [
            ROOT / "integrations" / "raindrop" / "SKILL.md",
            ROOT / "integrations" / "raindrop" / "README.md",
            ROOT / "integrations" / "raindrop" / "why-this-matters-prompt.md",
            ROOT / "scripts" / "raindrop_ideas.py",
            ROOT / "publishers" / "__init__.py",
            ROOT / "publishers" / "shopify.py",
            ROOT / "publishers" / "wordpress.py",
            ROOT / "docs" / "GH-13-raindrop-blog-drafts-plan.md",
            ROOT / "tests" / "test_raindrop_blog_drafts.py",
        ]
        secret_patterns = [
            re.compile("shpat_" + r"[A-Za-z0-9]{10,}"),
            re.compile("gid://shopify/" + r"Blog/\d+"),
        ]
        for path in tracked_files:
            content = path.read_text(encoding="utf-8")
            for pattern in secret_patterns:
                self.assertIsNone(
                    pattern.search(content),
                    "Unexpected secret or concrete Blog GID pattern in {0}".format(path),
                )


class RaindropPullAndDedupeTests(unittest.TestCase):
    def test_paginated_bookmarks_and_two_page_highlights_merge_and_tag_filter(self):
        page0_bms = [
            {"_id": i, "title": "Item {0}".format(i), "link": "https://example.invalid/item-{0}".format(i)}
            for i in range(1, 51)
        ]
        page1_bms = [
            {"_id": 123, "title": "Target Story", "link": "https://example.invalid/story-123", "note": "Great angle"}
        ]
        page0_hl = [{"raindropRef": 999, "text": "Other highlight {0}".format(i)} for i in range(50)]
        page1_hl = [{"raindropRef": 123, "text": "Key quote from page two", "note": "Use this"}]

        def handler(req):
            url = req.full_url
            if "/raindrops/42?" in url and "page=0" in url:
                return FakeHTTPResponse({"items": page0_bms})
            if "/raindrops/42?" in url and "page=1" in url:
                return FakeHTTPResponse({"items": page1_bms})
            if "/highlights/42?" in url and "page=0" in url:
                return FakeHTTPResponse({"items": page0_hl})
            if "/highlights/42?" in url and "page=1" in url:
                return FakeHTTPResponse({"items": page1_hl})
            return FakeHTTPResponse({"items": []})

        recorder = RecordingOpener(handler)
        items = raindrop_ideas.fetch_raindrop_bookmarks(
            "rd_secret_token_999",
            collection_id=42,
            tag="blog-ideas",
            opener=recorder,
        )
        self.assertEqual(len(items), 51)
        self.assertIn("search=%23blog-ideas", recorder.requests[0]["url"])
        self.assertEqual(recorder.requests[0]["headers"]["authorization"], "Bearer rd_secret_token_999")
        target = [it for it in items if it["_id"] == 123][0]
        self.assertEqual(len(target["highlights"]), 1)
        self.assertEqual(target["highlights"][0]["text"], "Key quote from page two")

    def test_http_429_reports_x_ratelimit_reset_without_leaking_token(self):
        sentinel = "RAINDROP_SENTINEL_SECRET_XYZ"

        def handler(req, timeout=30):
            raise urllib.error.HTTPError(
                req.full_url,
                429,
                "Too Many Requests",
                {"X-RateLimit-Reset": "1799999999"},
                io.BytesIO(("rate limit exceeded for " + sentinel).encode("utf-8")),
            )

        with self.assertRaises(RuntimeError) as ctx:
            raindrop_ideas.fetch_raindrop_bookmarks(sentinel, collection_id=0, opener=handler)
        msg = str(ctx.exception)
        self.assertIn("1799999999", msg)
        self.assertNotIn(sentinel, msg)

    def test_id_first_dedupe_preserves_distinct_ids_and_persists_across_cli_subprocesses(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            init_git_repo(repo)
            write_brand_fixture(repo)

            p1 = repo / "pull1.json"
            p1.write_text(
                json.dumps([{"_id": 101, "title": "Angle A", "link": "https://example.invalid/story", "note": "A"}]),
                encoding="utf-8",
            )
            p2 = repo / "pull2.json"
            p2.write_text(
                json.dumps(
                    [{"_id": 102, "title": "Angle B", "link": "https://example.invalid/story#section", "note": "B"}]
                ),
                encoding="utf-8",
            )
            r1 = run_cli("pull", "--business", "acme", "--root", str(repo), "--input", str(p1))
            r2 = run_cli("pull", "--business", "acme", "--root", str(repo), "--input", str(p2))
            self.assertEqual(r1.returncode, 0, r1.stderr)
            self.assertEqual(r2.returncode, 0, r2.stderr)

            backlog_path = repo / "brands" / "acme" / "blog" / "backlog.json"
            backlog = json.loads(backlog_path.read_text(encoding="utf-8"))
            ids = [it["id"] for it in backlog["ideas"]]
            self.assertEqual(ids, ["rd-101", "rd-102"])

            # Remove both idea rows while keeping processed ledger state intact, then re-import
            # both IDs and a URL-only copy in fresh CLI subprocesses: none may reappear.
            backlog["ideas"] = []
            backlog_path.write_text(json.dumps(backlog, indent=2), encoding="utf-8")

            p3 = repo / "pull3.json"
            p3.write_text(
                json.dumps(
                    [
                        {"_id": 101, "title": "Angle A", "link": "https://example.invalid/story"},
                        {"_id": 102, "title": "Angle B", "link": "https://example.invalid/story#section"},
                        {"title": "URL-only copy", "link": "https://example.invalid/story"},
                    ]
                ),
                encoding="utf-8",
            )
            r3 = run_cli("pull", "--business", "acme", "--root", str(repo), "--input", str(p3))
            self.assertEqual(r3.returncode, 0, r3.stderr)
            res3 = json.loads(r3.stdout)
            self.assertEqual(res3["added"], [])
            self.assertEqual(res3["total_ideas"], 0)

    def test_url_only_first_reconciliation_preserves_local_id_and_drafts(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            init_git_repo(repo)
            write_brand_fixture(repo)

            url = "https://example.invalid/only-first"
            p1 = repo / "url_only.json"
            p1.write_text(json.dumps([{"title": "Offline Note", "url": url}]), encoding="utf-8")
            r1 = run_cli("pull", "--business", "acme", "--root", str(repo), "--input", str(p1))
            self.assertEqual(r1.returncode, 0, r1.stderr)
            local_id = json.loads(r1.stdout)["added"][0]
            self.assertTrue(local_id.startswith("rd-url-"))

            # Pick, approve why, and save draft under original local_id.
            self.assertEqual(
                run_cli(
                    "pick",
                    "--business",
                    "acme",
                    "--root",
                    str(repo),
                    "--idea",
                    local_id,
                    "--cms",
                    "wordpress",
                    "--destination",
                    "journal",
                    "--site-url",
                    "https://journal.example.invalid",
                ).returncode,
                0,
            )
            self.assertEqual(
                run_cli(
                    "why",
                    "--business",
                    "acme",
                    "--root",
                    str(repo),
                    "--idea",
                    local_id,
                    "--destination-key",
                    "wordpress:journal",
                    "--fit",
                    "strong",
                    "--text",
                    valid_why_text(url),
                ).returncode,
                0,
            )
            self.assertEqual(
                run_cli(
                    "approve-why",
                    "--business",
                    "acme",
                    "--root",
                    str(repo),
                    "--idea",
                    local_id,
                    "--destination-key",
                    "wordpress:journal",
                ).returncode,
                0,
            )
            draft_in = repo / "draft.json"
            draft_in.write_text(
                json.dumps({"title": "Camp Brew Guide", "body_markdown": "Main body paragraph."}),
                encoding="utf-8",
            )
            self.assertEqual(
                run_cli(
                    "save-draft",
                    "--business",
                    "acme",
                    "--root",
                    str(repo),
                    "--idea",
                    local_id,
                    "--destination-key",
                    "wordpress:journal",
                    "--draft",
                    str(draft_in),
                ).returncode,
                0,
            )

            # Now live Raindrop pull arrives with _id=501 for same URL, plus a second distinct _id=502.
            p2 = repo / "live.json"
            p2.write_text(
                json.dumps(
                    [
                        {"_id": 501, "title": "Offline Note", "link": url, "highlights": [{"text": "Added quote"}]},
                        {"_id": 502, "title": "Second Saved Copy", "link": url + "#part2"},
                    ]
                ),
                encoding="utf-8",
            )
            r2 = run_cli("pull", "--business", "acme", "--root", str(repo), "--input", str(p2))
            self.assertEqual(r2.returncode, 0, r2.stderr)
            res2 = json.loads(r2.stdout)
            self.assertEqual(res2["enriched"], [local_id])
            self.assertEqual(res2["added"], ["rd-502"])

            # Original local_id remains valid for approve-draft and keeps its draft path.
            app_draft = run_cli(
                "approve-draft",
                "--business",
                "acme",
                "--root",
                str(repo),
                "--idea",
                local_id,
                "--destination-key",
                "wordpress:journal",
            )
            self.assertEqual(app_draft.returncode, 0, app_draft.stderr)
            backlog = json.loads((repo / "brands" / "acme" / "blog" / "backlog.json").read_text(encoding="utf-8"))
            row = [it for it in backlog["ideas"] if it["id"] == local_id][0]
            self.assertEqual(row["raindrop_id"], "501")
            self.assertEqual(row["destinations"]["wordpress:journal"]["status"], "draft_approved")


class ContextAndClusteringTests(unittest.TestCase):
    def test_context_selects_active_event_once_and_cluster_rejects_expired_events(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            init_git_repo(repo)
            write_brand_fixture(repo)
            p1 = repo / "p.json"
            p1.write_text(json.dumps([{"_id": 10, "title": "Brewing", "link": "https://example.invalid/b"}]), encoding="utf-8")
            self.assertEqual(run_cli("pull", "--business", "acme", "--root", str(repo), "--input", str(p1)).returncode, 0)

            ctx_proc = run_cli("context", "--business", "acme", "--root", str(repo), "--as-of", "2026-11-30")
            self.assertEqual(ctx_proc.returncode, 0, ctx_proc.stderr)
            ctx = json.loads(ctx_proc.stdout)
            active_ids = [e["id"] for e in ctx["events"]["active_events"]]
            past_ids = [e["id"] for e in ctx["events"]["past_events"]]
            unsched_ids = [e["id"] for e in ctx["events"]["unscheduled_events"]]
            self.assertEqual(active_ids, ["2026-11-01-winter-drop"])
            self.assertEqual(past_ids, ["2026-09-15-autumn-sale"])
            self.assertEqual(unsched_ids, ["2026-11-05-conflict"])
            self.assertIn("[guess]", ctx["brand"]["sections"]["Ideal customer"]["marks"])
            self.assertTrue(ctx["catalog"]["present"])

            # Expired event rejected in cluster.
            bad_ev = run_cli(
                "cluster",
                "--business",
                "acme",
                "--root",
                str(repo),
                "--idea",
                "rd-10",
                "--theme",
                "Fall",
                "--angle",
                "Expired angle",
                "--basis",
                "[guess]",
                "--event",
                "2026-09-15-autumn-sale",
                "--as-of",
                "2026-11-30",
            )
            self.assertNotEqual(bad_ev.returncode, 0)

            # Missing provenance mark rejected.
            bad_basis = run_cli(
                "cluster",
                "--business",
                "acme",
                "--root",
                str(repo),
                "--idea",
                "rd-10",
                "--theme",
                "Winter",
                "--angle",
                "Winter angle",
                "--basis",
                "unmarked claim",
                "--as-of",
                "2026-11-30",
            )
            self.assertNotEqual(bad_basis.returncode, 0)

            # Active event with valid mark succeeds.
            good_ev = run_cli(
                "cluster",
                "--business",
                "acme",
                "--root",
                str(repo),
                "--idea",
                "rd-10",
                "--theme",
                "Winter Drop",
                "--angle",
                "Cold-weather brew weight",
                "--basis",
                "[site: /collections/all] [owner]",
                "--event",
                "2026-11-01-winter-drop",
                "--as-of",
                "2026-11-30",
            )
            self.assertEqual(good_ev.returncode, 0, good_ev.stderr)


class HumanPickWhyAndReviewGatesTests(unittest.TestCase):
    def _seed_one_idea(self, repo, url="https://example.invalid/story", excerpt="Short excerpt."):
        init_git_repo(repo)
        write_brand_fixture(repo)
        p = repo / "in.json"
        p.write_text(
            json.dumps([{"_id": 200, "title": "Ultralight Brew", "link": url, "excerpt": excerpt}]),
            encoding="utf-8",
        )
        proc = run_cli("pull", "--business", "acme", "--root", str(repo), "--input", str(p))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return "rd-200"

    def test_unpicked_destination_refuses_why_and_save_draft(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            idea_id = self._seed_one_idea(repo)
            proc = run_cli(
                "why",
                "--business",
                "acme",
                "--root",
                str(repo),
                "--idea",
                idea_id,
                "--destination-key",
                "shopify:store-a",
                "--fit",
                "strong",
                "--text",
                valid_why_text("https://example.invalid/story"),
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("not been picked", proc.stderr)

    def test_why_validation_paragraphs_exact_url_and_short_excerpts(self):
        source = "https://example.invalid/story"
        long_excerpt = "word " * 60  # 300 chars

        # 1 paragraph refused
        with self.assertRaises(ValueError):
            raindrop_ideas.validate_why_text("Only one paragraph citing " + source, source)
        # 4 paragraphs refused
        with self.assertRaises(ValueError):
            raindrop_ideas.validate_why_text("P1 " + source + "\n\nP2\n\nP3\n\nP4", source)
        # Lookalike prefix URL refused!
        with self.assertRaises(ValueError):
            raindrop_ideas.validate_why_text(
                "Lookalike link https://example.invalid/story-other\n\nSecond paragraph.",
                source,
            )
        # >300-char double-quoted excerpt refused
        with self.assertRaises(ValueError):
            raindrop_ideas.validate_why_text(
                'See {0}: "{1}"\n\nSecond paragraph.'.format(source, "a" * 305),
                source,
            )
        # Verbatim full long excerpt paste refused
        with self.assertRaises(ValueError):
            raindrop_ideas.validate_why_text(
                "From {0}: {1}\n\nSecond paragraph.".format(source, long_excerpt.strip()),
                source,
                source_excerpt=long_excerpt,
            )
        # Valid 2-paragraph note passes
        paras = raindrop_ideas.validate_why_text(
            "Source {0} highlights lighter kits.\n\nThis fits Acme readers.".format(source),
            source,
            source_excerpt=long_excerpt,
        )
        self.assertEqual(len(paras), 2)

    def test_per_destination_isolation_and_weak_fit_skip(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            url = "https://example.invalid/story"
            idea_id = self._seed_one_idea(repo, url=url)

            # Pick 3 distinct destinations on the same bookmark.
            for cmd in (
                ("shopify", "store-a", ["--shop-domain", "store-a.example.invalid", "--blog-id", synth_blog_gid(111)]),
                ("shopify", "store-b", ["--shop-domain", "store-b.example.invalid", "--blog-id", synth_blog_gid(222)]),
                ("wordpress", "blog-b", ["--site-url", "https://blog-b.example.invalid"]),
            ):
                p = run_cli("pick", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--cms", cmd[0], "--destination", cmd[1], *cmd[2])
                self.assertEqual(p.returncode, 0, p.stderr)

            # Mark store-a weak fit -> skipped and blocked on approve-why, save-draft, publish.
            weak = run_cli(
                "why",
                "--business",
                "acme",
                "--root",
                str(repo),
                "--idea",
                idea_id,
                "--destination-key",
                "shopify:store-a",
                "--fit",
                "weak",
                "--reason",
                "Store A sells apparel only",
            )
            self.assertEqual(weak.returncode, 0, weak.stderr)
            self.assertNotEqual(
                run_cli("approve-why", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "shopify:store-a").returncode,
                0,
            )
            recorder = RecordingOpener(lambda req: FakeHTTPResponse({}))
            with self.assertRaises(raindrop_ideas.ValidationFailed):
                raindrop_ideas.publish_destination(
                    root=repo,
                    slug="acme",
                    idea_id=idea_id,
                    destination_key="shopify:store-a",
                    approve_publish=True,
                    allow_publish_value="1",
                    shopify_access_token="tok",
                    opener=recorder,
                )
            self.assertEqual(len(recorder.requests), 0)

            # Distinct notes on store-b (intro) and blog-b (editors_note).
            self.assertEqual(
                run_cli(
                    "why",
                    "--business",
                    "acme",
                    "--root",
                    str(repo),
                    "--idea",
                    idea_id,
                    "--destination-key",
                    "shopify:store-b",
                    "--fit",
                    "strong",
                    "--placement",
                    "intro",
                    "--short-summary",
                    "Shopify B summary",
                    "--text",
                    valid_why_text(url, angle="Store B camp gear buyers"),
                ).returncode,
                0,
            )
            self.assertEqual(
                run_cli(
                    "why",
                    "--business",
                    "acme",
                    "--root",
                    str(repo),
                    "--idea",
                    idea_id,
                    "--destination-key",
                    "wordpress:blog-b",
                    "--fit",
                    "strong",
                    "--placement",
                    "editors_note",
                    "--short-summary",
                    "WP Blog B excerpt",
                    "--text",
                    valid_why_text(url, angle="WordPress trail journal readers"),
                ).returncode,
                0,
            )
            for key in ("shopify:store-b", "wordpress:blog-b"):
                self.assertEqual(
                    run_cli("approve-why", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", key).returncode,
                    0,
                )

            d_shop = repo / "d_shop.json"
            d_shop.write_text(json.dumps({"title": "Store B Post", "author": "Jane", "body_markdown": "Shopify body."}), encoding="utf-8")
            d_wp = repo / "d_wp.json"
            d_wp.write_text(json.dumps({"title": "Journal Post", "body_markdown": "WordPress body."}), encoding="utf-8")
            self.assertEqual(run_cli("save-draft", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "shopify:store-b", "--draft", str(d_shop)).returncode, 0)
            self.assertEqual(run_cli("save-draft", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "wordpress:blog-b", "--draft", str(d_wp)).returncode, 0)
            self.assertEqual(run_cli("approve-draft", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "shopify:store-b").returncode, 0)
            self.assertEqual(run_cli("approve-draft", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "wordpress:blog-b").returncode, 0)

            dry_shop = json.loads(run_cli("publish", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "shopify:store-b", "--dry-run").stdout)
            dry_wp = json.loads(run_cli("publish", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "wordpress:blog-b", "--dry-run").stdout)
            self.assertIn("Store B camp gear buyers", dry_shop["payload"]["variables"]["article"]["body"])
            self.assertNotIn("WordPress trail journal readers", dry_shop["payload"]["variables"]["article"]["body"])
            self.assertEqual(dry_shop["payload"]["variables"]["article"]["summary"], "Shopify B summary")
            self.assertIn("Editor's Note: Why This Matters", dry_wp["payload"]["content"])
            self.assertIn("WordPress trail journal readers", dry_wp["payload"]["content"])
            self.assertNotIn("Store B camp gear buyers", dry_wp["payload"]["content"])
            self.assertEqual(dry_wp["payload"]["excerpt"], "WP Blog B excerpt")

    def test_retargeting_clears_fit_note_draft_and_approvals_while_keeping_sibling(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            url = "https://example.invalid/story"
            idea_id = self._seed_one_idea(repo, url=url)

            # Pick editorial -> site-a and sibling -> site-sib
            self.assertEqual(run_cli("pick", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--cms", "wordpress", "--destination", "editorial", "--site-url", "https://site-a.example.invalid").returncode, 0)
            self.assertEqual(run_cli("pick", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--cms", "wordpress", "--destination", "sibling", "--site-url", "https://site-sib.example.invalid").returncode, 0)

            for key, angle in (("wordpress:editorial", "Site A readers"), ("wordpress:sibling", "Sibling readers")):
                self.assertEqual(run_cli("why", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", key, "--fit", "strong", "--text", valid_why_text(url, angle)).returncode, 0)
                self.assertEqual(run_cli("approve-why", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", key).returncode, 0)
                df = repo / (key.replace(":", "_") + ".json")
                df.write_text(json.dumps({"title": "Post " + angle, "body_markdown": "Body"}), encoding="utf-8")
                self.assertEqual(run_cli("save-draft", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", key, "--draft", str(df)).returncode, 0)
                self.assertEqual(run_cli("approve-draft", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", key).returncode, 0)

            # Retarget editorial to site-b -> clears fit, why, draft, approvals!
            retarget = run_cli("pick", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--cms", "wordpress", "--destination", "editorial", "--site-url", "https://site-b.example.invalid")
            self.assertEqual(retarget.returncode, 0, retarget.stderr)
            self.assertTrue(json.loads(retarget.stdout)["retargeted"])

            # approve-why and publish must fail with 0 HTTP requests until fresh note B + draft B.
            self.assertNotEqual(run_cli("approve-why", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "wordpress:editorial").returncode, 0)
            recorder = RecordingOpener(lambda req: FakeHTTPResponse({"id": 77, "status": "draft"}))
            with self.assertRaises(raindrop_ideas.ValidationFailed):
                raindrop_ideas.publish_destination(
                    root=repo,
                    slug="acme",
                    idea_id=idea_id,
                    destination_key="wordpress:editorial",
                    approve_publish=True,
                    allow_publish_value="1",
                    wordpress_username="u",
                    wordpress_app_password="p",
                    opener=recorder,
                )
            self.assertEqual(len(recorder.requests), 0)

            # Sibling remains approved and intact.
            sib_val = run_cli("validate", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "wordpress:sibling", "--require-draft")
            self.assertEqual(sib_val.returncode, 0, sib_val.stdout)

            # Author fresh note B + draft B for site-b -> publish succeeds with note B.
            self.assertEqual(run_cli("why", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "wordpress:editorial", "--fit", "strong", "--text", valid_why_text(url, "Site B readers")).returncode, 0)
            self.assertEqual(run_cli("approve-why", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "wordpress:editorial").returncode, 0)
            df_b = repo / "draft_b.json"
            df_b.write_text(json.dumps({"title": "Site B Post", "body_markdown": "Site B body"}), encoding="utf-8")
            self.assertEqual(run_cli("save-draft", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "wordpress:editorial", "--draft", str(df_b)).returncode, 0)
            self.assertEqual(run_cli("approve-draft", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "wordpress:editorial").returncode, 0)

            res = raindrop_ideas.publish_destination(
                root=repo,
                slug="acme",
                idea_id=idea_id,
                destination_key="wordpress:editorial",
                approve_publish=True,
                allow_publish_value="1",
                wordpress_username="u",
                wordpress_app_password="p",
                opener=recorder,
            )
            self.assertEqual(res["remote_id"], "77")
            self.assertEqual(len(recorder.requests), 1)
            self.assertIn("Site B readers", recorder.requests[0]["body"]["content"])
            self.assertNotIn("Site A readers", recorder.requests[0]["body"]["content"])

    def test_stale_draft_refused_after_why_edit_until_regenerated_and_reapproved(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            url = "https://example.invalid/story"
            idea_id = self._seed_one_idea(repo, url=url)

            self.assertEqual(run_cli("pick", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--cms", "shopify", "--destination", "main", "--shop-domain", "acme.example.invalid", "--blog-id", synth_blog_gid(555)).returncode, 0)
            self.assertEqual(run_cli("why", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "shopify:main", "--fit", "strong", "--placement", "intro", "--short-summary", "Summary A", "--text", valid_why_text(url, "Angle A")).returncode, 0)
            # Saving draft before approve-why fails
            df = repo / "draft.json"
            df.write_text(json.dumps({"title": "Brew Post", "author": "Editor", "body_markdown": "Body"}), encoding="utf-8")
            self.assertNotEqual(run_cli("save-draft", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "shopify:main", "--draft", str(df)).returncode, 0)

            # Approve A, save & approve draft A
            self.assertEqual(run_cli("approve-why", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "shopify:main").returncode, 0)
            self.assertEqual(run_cli("save-draft", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "shopify:main", "--draft", str(df)).returncode, 0)
            self.assertEqual(run_cli("approve-draft", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "shopify:main").returncode, 0)

            # Now edit note to B (text + placement + short_summary) and approve B WITHOUT regenerating draft!
            self.assertEqual(run_cli("why", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "shopify:main", "--fit", "strong", "--placement", "editors_note", "--short-summary", "Summary B", "--text", valid_why_text(url, "Angle B")).returncode, 0)
            self.assertEqual(run_cli("approve-why", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "shopify:main").returncode, 0)

            recorder = RecordingOpener(
                lambda req: FakeHTTPResponse(
                    {
                        "data": {
                            "articleCreate": {
                                "article": {"id": "gid://shopify/Article/901", "title": "Brew Post", "handle": "brew-post", "isPublished": False},
                                "userErrors": [],
                            }
                        }
                    }
                )
            )
            with self.assertRaises(raindrop_ideas.ValidationFailed):
                raindrop_ideas.publish_destination(
                    root=repo,
                    slug="acme",
                    idea_id=idea_id,
                    destination_key="shopify:main",
                    approve_publish=True,
                    allow_publish_value="1",
                    shopify_access_token="tok_abc",
                    opener=recorder,
                )
            self.assertEqual(len(recorder.requests), 0)

            # Regenerate and approve draft with B -> succeeds and sends B + Summary B.
            self.assertEqual(run_cli("save-draft", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "shopify:main", "--draft", str(df)).returncode, 0)
            self.assertEqual(run_cli("approve-draft", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "shopify:main").returncode, 0)
            res = raindrop_ideas.publish_destination(
                root=repo,
                slug="acme",
                idea_id=idea_id,
                destination_key="shopify:main",
                approve_publish=True,
                allow_publish_value="1",
                shopify_access_token="tok_abc",
                opener=recorder,
            )
            self.assertEqual(res["remote_id"], "gid://shopify/Article/901")
            self.assertEqual(len(recorder.requests), 1)
            sent_article = recorder.requests[0]["body"]["variables"]["article"]
            self.assertIn("Angle B", sent_article["body"])
            self.assertIn("Editor's Note: Why This Matters", sent_article["body"])
            self.assertNotIn("Angle A", sent_article["body"])
            self.assertEqual(sent_article["summary"], "Summary B")

    def test_mismatched_target_at_publish_refuses_with_zero_requests(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            url = "https://example.invalid/story"
            idea_id = self._seed_one_idea(repo, url=url)

            self.assertEqual(run_cli("pick", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--cms", "shopify", "--destination", "main", "--shop-domain", "acme.example.invalid", "--blog-id", synth_blog_gid(100)).returncode, 0)
            self.assertEqual(run_cli("why", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "shopify:main", "--fit", "strong", "--text", valid_why_text(url)).returncode, 0)
            self.assertEqual(run_cli("approve-why", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "shopify:main").returncode, 0)
            df = repo / "d.json"
            df.write_text(json.dumps({"title": "T", "author": "A", "body_markdown": "B"}), encoding="utf-8")
            self.assertEqual(run_cli("save-draft", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "shopify:main", "--draft", str(df)).returncode, 0)
            self.assertEqual(run_cli("approve-draft", "--business", "acme", "--root", str(repo), "--idea", idea_id, "--destination-key", "shopify:main").returncode, 0)

            recorder = RecordingOpener(lambda req: FakeHTTPResponse({}))
            with self.assertRaises(ValueError):
                raindrop_ideas.publish_destination(
                    root=repo,
                    slug="acme",
                    idea_id=idea_id,
                    destination_key="shopify:main",
                    blog_id=synth_blog_gid(999),
                    approve_publish=True,
                    allow_publish_value="1",
                    shopify_access_token="tok",
                    opener=recorder,
                )
            self.assertEqual(len(recorder.requests), 0)


class PublisherGateAndContractTests(unittest.TestCase):
    def _prepare_approved_both_cms(self, repo):
        init_git_repo(repo)
        write_brand_fixture(repo)
        url = "https://example.invalid/story"
        p = repo / "in.json"
        p.write_text(json.dumps([{"_id": 300, "title": "Coffee Science", "link": url}]), encoding="utf-8")
        self.assertEqual(run_cli("pull", "--business", "acme", "--root", str(repo), "--input", str(p)).returncode, 0)

        self.assertEqual(run_cli("pick", "--business", "acme", "--root", str(repo), "--idea", "rd-300", "--cms", "shopify", "--destination", "store-a", "--shop-domain", "acme.example.invalid", "--blog-id", synth_blog_gid(123)).returncode, 0)
        self.assertEqual(run_cli("pick", "--business", "acme", "--root", str(repo), "--idea", "rd-300", "--cms", "wordpress", "--destination", "blog-b", "--site-url", "https://blog.example.invalid").returncode, 0)

        for key, draft_payload in (
            ("shopify:store-a", {"title": "Shopify Title", "author": "Noel", "body_markdown": "Body S", "tags": ["coffee", "gear"]}),
            ("wordpress:blog-b", {"title": "WP Title", "body_markdown": "Body W", "tags": [12, 34]}),
        ):
            self.assertEqual(run_cli("why", "--business", "acme", "--root", str(repo), "--idea", "rd-300", "--destination-key", key, "--fit", "strong", "--short-summary", "Short " + key, "--text", valid_why_text(url, key)).returncode, 0)
            self.assertEqual(run_cli("approve-why", "--business", "acme", "--root", str(repo), "--idea", "rd-300", "--destination-key", key).returncode, 0)
            df = repo / (key.replace(":", "_") + ".json")
            df.write_text(json.dumps(draft_payload), encoding="utf-8")
            self.assertEqual(run_cli("save-draft", "--business", "acme", "--root", str(repo), "--idea", "rd-300", "--destination-key", key, "--draft", str(df)).returncode, 0)
            self.assertEqual(run_cli("approve-draft", "--business", "acme", "--root", str(repo), "--idea", "rd-300", "--destination-key", key).returncode, 0)

    def test_five_case_publish_gate_matrix_both_providers(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self._prepare_approved_both_cms(repo)

            def shopify_ok(req):
                return FakeHTTPResponse(
                    {
                        "data": {
                            "articleCreate": {
                                "article": {"id": "gid://shopify/Article/42", "title": "Shopify Title", "handle": "shopify-title", "isPublished": False},
                                "userErrors": [],
                            }
                        }
                    }
                )

            def wp_ok(req):
                return FakeHTTPResponse({"id": 88, "status": "draft", "link": "https://blog.example.invalid/?p=88"})

            for key, handler, creds in (
                ("shopify:store-a", shopify_ok, {"shopify_access_token": "shpat_sentinel_secret_123"}),
                ("wordpress:blog-b", wp_ok, {"wordpress_username": "editor", "wordpress_app_password": "wp_app_password_sentinel"}),
            ):
                recorder = RecordingOpener(handler)
                # Cases 1-3: neither, flag only, env only -> PublishGateRefused + 0 HTTP calls
                for approve, allow in ((False, ""), (True, ""), (False, "1")):
                    with self.assertRaises(PublishGateRefused):
                        raindrop_ideas.publish_destination(
                            root=repo,
                            slug="acme",
                            idea_id="rd-300",
                            destination_key=key,
                            approve_publish=approve,
                            allow_publish_value=allow,
                            dry_run=False,
                            opener=recorder,
                            **creds,
                        )
                    self.assertEqual(len(recorder.requests), 0)

                # Case 4: dry-run -> returns draft payload, 0 HTTP calls, zero secrets leaked
                dry = raindrop_ideas.publish_destination(
                    root=repo,
                    slug="acme",
                    idea_id="rd-300",
                    destination_key=key,
                    approve_publish=False,
                    allow_publish_value="",
                    dry_run=True,
                    opener=recorder,
                    **creds,
                )
                self.assertEqual(len(recorder.requests), 0)
                self.assertTrue(dry["dry_run"])
                self.assertFalse(dry["published"])
                dry_text = json.dumps(dry)
                for secret_val in creds.values():
                    if len(secret_val) > 6:
                        self.assertNotIn(secret_val, dry_text)

                # Case 5: both gates enabled -> 1 HTTP call with exact draft-only wire payload
                live = raindrop_ideas.publish_destination(
                    root=repo,
                    slug="acme",
                    idea_id="rd-300",
                    destination_key=key,
                    approve_publish=True,
                    allow_publish_value="1",
                    dry_run=False,
                    opener=recorder,
                    **creds,
                )
                self.assertEqual(len(recorder.requests), 1)
                self.assertFalse(live["published"])
                self.assertEqual(live["status"], "draft")
                req = recorder.requests[0]
                if key.startswith("shopify:"):
                    art = req["body"]["variables"]["article"]
                    self.assertEqual(art["author"], {"name": "Noel"})
                    self.assertIs(art["isPublished"], False)
                    self.assertNotIn("publishDate", art)
                    self.assertEqual(art["summary"], "Short shopify:store-a")
                    self.assertEqual(art["tags"], ["coffee", "gear"])
                else:
                    wp_body = req["body"]
                    self.assertEqual(wp_body["status"], "draft")
                    self.assertEqual(wp_body["excerpt"], "Short wordpress:blog-b")
                    self.assertEqual(wp_body["tags"], [12, 34])
                    expected_auth, _ = build_basic_auth_header("editor", "wp_app_password_sentinel")
                    self.assertEqual(req["headers"]["authorization"], expected_auth)

    def test_shopify_payload_response_and_redaction_red_controls(self):
        with self.assertRaises(ValueError):
            build_article_create_payload(blog_id=synth_blog_gid(1), title="T", author="A", body="B", is_published=True)
        with self.assertRaises(ValueError):
            build_article_create_payload(blog_id=synth_blog_gid(1), title="T", author="A", body="B", publish_date="2026-12-31T00:00:00Z")
        with self.assertRaises(ValueError):
            build_article_create_payload(blog_id="not-a-gid", title="T", author="A", body="B")

        sentinel = "SHOPIFY_SECRET_SENTINEL_999"
        # HTTP 200 with GraphQL errors -> refused and redacted
        with self.assertRaises(RuntimeError) as ctx:
            create_shopify_draft(
                shop_domain="acme.example.invalid",
                blog_id=synth_blog_gid(1),
                title="T",
                author="A",
                body="<p>B</p>",
                access_token=sentinel,
                approve_publish=True,
                allow_publish_value="1",
                opener=lambda req, timeout=30: FakeHTTPResponse({"errors": [{"message": "bad token " + sentinel}]}),
            )
        self.assertNotIn(sentinel, str(ctx.exception))

        # userErrors -> refused
        with self.assertRaises(RuntimeError):
            create_shopify_draft(
                shop_domain="acme.example.invalid",
                blog_id=synth_blog_gid(1),
                title="T",
                author="A",
                body="<p>B</p>",
                access_token=sentinel,
                approve_publish=True,
                allow_publish_value="1",
                opener=lambda req, timeout=30: FakeHTTPResponse(
                    {"data": {"articleCreate": {"article": None, "userErrors": [{"message": "Invalid blog"}]}}}
                ),
            )

        # Response returning isPublished: True -> refused
        with self.assertRaises(RuntimeError):
            create_shopify_draft(
                shop_domain="acme.example.invalid",
                blog_id=synth_blog_gid(1),
                title="T",
                author="A",
                body="<p>B</p>",
                access_token=sentinel,
                approve_publish=True,
                allow_publish_value="1",
                opener=lambda req, timeout=30: FakeHTTPResponse(
                    {"data": {"articleCreate": {"article": {"id": "gid://shopify/Article/1", "isPublished": True}, "userErrors": []}}}
                ),
            )

    def test_wordpress_payload_response_and_redaction_red_controls(self):
        with self.assertRaises(ValueError):
            build_post_draft_payload(title="T", content="C", status="publish")
        with self.assertRaises(ValueError):
            build_post_draft_payload(title="T", content="C", tags=["launch"])
        self.assertNotIn("tags", build_post_draft_payload(title="T", content="C"))

        # Plain HTTP refused
        with self.assertRaises(ValueError):
            create_wordpress_draft(
                site_url="http://insecure.example.invalid",
                title="T",
                content="<p>C</p>",
                username="u",
                app_password="p",
                approve_publish=True,
                allow_publish_value="1",
            )

        pwd = "WP_SENTINEL_PASSWORD_777"
        auth_header, b64_tok = build_basic_auth_header("editor", pwd)

        # Error echoing Basic header + password -> both redacted!
        def fail_http(req, timeout=30):
            raise urllib.error.HTTPError(
                req.full_url,
                401,
                "Unauthorized",
                {},
                io.BytesIO(("rejected " + auth_header + " pwd=" + pwd).encode("utf-8")),
            )

        with self.assertRaises(RuntimeError) as ctx:
            create_wordpress_draft(
                site_url="https://blog.example.invalid",
                title="T",
                content="<p>C</p>",
                username="editor",
                app_password=pwd,
                approve_publish=True,
                allow_publish_value="1",
                opener=fail_http,
            )
        msg = str(ctx.exception)
        self.assertNotIn(pwd, msg)
        self.assertNotIn(b64_tok, msg)
        self.assertNotIn(auth_header, msg)

        # Non-draft response status -> refused!
        with self.assertRaises(RuntimeError):
            create_wordpress_draft(
                site_url="https://blog.example.invalid",
                title="T",
                content="<p>C</p>",
                username="editor",
                app_password=pwd,
                approve_publish=True,
                allow_publish_value="1",
                opener=lambda req, timeout=30: FakeHTTPResponse({"id": 42, "status": "publish"}),
            )




class FinalQARegressionTests(unittest.TestCase):
    def test_html_only_draft_shows_full_body_in_review_md_and_dual_body_is_refused(self):
        note = {"paragraphs": ["Source context.", "Reader benefit."], "placement": "editors_note"}
        md, wire = raindrop_ideas.compose_draft_bodies(note, body_html="<p>Full article.</p>")
        self.assertIn("Full article.", md)
        self.assertIn("Full article.", wire)
        self.assertIn("Editor's Note", md)
        self.assertIn("Editor's Note", wire)

        with self.assertRaises(ValueError):
            raindrop_ideas.compose_draft_bodies(
                note,
                body_markdown="Markdown body.",
                body_html="<p>Divergent HTML body.</p>",
            )

    def test_citation_validation_and_rendering_agree_and_placement_is_preserved(self):
        url = "https://example.invalid/story"
        bare_paras = raindrop_ideas.validate_why_text(
            "Source {0}.\n\nReaders benefit.".format(url), url
        )
        note = {"paragraphs": bare_paras, "placement": "editors_note"}
        md, wire = raindrop_ideas.compose_draft_bodies(
            note, body_markdown="Main text.\n\n" + "\n\n".join(bare_paras)
        )
        self.assertIn('href="{0}"'.format(url), wire)
        self.assertIn("Editor's Note", md)
        self.assertIn("Editor's Note", wire)

        with self.assertRaises(ValueError):
            raindrop_ideas.validate_why_text("[Source]({0}.)\n\nReaders benefit.".format(url), url)

    def test_distinct_case_variant_idea_ids_get_distinct_draft_paths_and_validate(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            init_git_repo(repo)
            write_brand_fixture(repo)
            url = "https://example.invalid/case-story"
            export_file = repo / "case.json"
            export_file.write_text(
                json.dumps([{"_id": "A", "title": "Upper", "url": url}, {"_id": "a", "title": "Lower", "url": url}]),
                encoding="utf-8",
            )
            p = run_cli("pull", "--business", "acme", "--root", str(repo), "--input", str(export_file))
            self.assertEqual(p.returncode, 0, p.stderr)
            ids = json.loads(p.stdout)["added"]
            self.assertEqual(ids, ["rd-A", "rd-a"])

            p_upper = raindrop_ideas.draft_file_paths(repo, "acme", "rd-A", "wordpress:site")
            p_lower = raindrop_ideas.draft_file_paths(repo, "acme", "rd-a", "wordpress:site")
            self.assertNotEqual(p_upper, p_lower)

            for idea_id, title in (("rd-A", "Upper Draft"), ("rd-a", "Lower Draft")):
                self.assertEqual(
                    run_cli(
                        "pick", "--business", "acme", "--root", str(repo), "--idea", idea_id,
                        "--cms", "wordpress", "--destination", "site", "--site-url", "https://blog.example.invalid",
                    ).returncode,
                    0,
                )
                why_text = "Source {0} explains this trend.\n\nReaders gain practical value.".format(url)
                self.assertEqual(
                    run_cli(
                        "why", "--business", "acme", "--root", str(repo), "--idea", idea_id,
                        "--destination-key", "wordpress:site", "--fit", "strong", "--text", why_text,
                    ).returncode,
                    0,
                )
                self.assertEqual(
                    run_cli(
                        "approve-why", "--business", "acme", "--root", str(repo), "--idea", idea_id,
                        "--destination-key", "wordpress:site",
                    ).returncode,
                    0,
                )
                df = repo / "draft_{0}.json".format(title.split()[0])
                df.write_text(json.dumps({"title": title, "body_markdown": "Body for " + title}), encoding="utf-8")
                self.assertEqual(
                    run_cli(
                        "save-draft", "--business", "acme", "--root", str(repo), "--idea", idea_id,
                        "--destination-key", "wordpress:site", "--draft", str(df),
                    ).returncode,
                    0,
                )
                self.assertEqual(
                    run_cli(
                        "approve-draft", "--business", "acme", "--root", str(repo), "--idea", idea_id,
                        "--destination-key", "wordpress:site",
                    ).returncode,
                    0,
                )

            for idea_id in ("rd-A", "rd-a"):
                v = run_cli(
                    "validate", "--business", "acme", "--root", str(repo), "--idea", idea_id,
                    "--destination-key", "wordpress:site", "--require-draft",
                )
                self.assertEqual(v.returncode, 0, v.stdout + v.stderr)

    def test_refuses_tracked_symlink_leaf_and_preserves_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            init_git_repo(repo, gitignore_text="/brands/\n")
            write_brand_fixture(repo)
            blog_path = repo / "brands" / "acme" / "blog"
            blog_path.mkdir(parents=True, exist_ok=True)
            private_target = blog_path / "private.json"
            private_target.write_text("{}", encoding="utf-8")
            symlink_leaf = blog_path / "backlog.json"
            os.symlink("private.json", symlink_leaf)
            subprocess.run(["git", "-C", str(repo), "add", "-f", "brands/acme/blog/backlog.json"], check=True)

            export_file = repo / "in.json"
            export_file.write_text(
                json.dumps([{"_id": 901, "title": "Story", "link": "https://example.invalid/s"}]),
                encoding="utf-8",
            )
            proc = run_cli("pull", "--business", "acme", "--root", str(repo), "--input", str(export_file))
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("symlink", proc.stderr.lower())
            self.assertTrue(os.path.islink(symlink_leaf))
            self.assertEqual(os.readlink(symlink_leaf), "private.json")

    def test_non_draft_status_errors_redact_credentials_both_providers(self):
        wp_secret = "SYNTHETIC_WP_STATUS_SECRET_777"
        with self.assertRaises(RuntimeError) as wp_ctx:
            create_wordpress_draft(
                site_url="https://example.invalid",
                title="T",
                content="C",
                username="dummy",
                app_password=wp_secret,
                approve_publish=True,
                allow_publish_value="1",
                opener=lambda *args, **kwargs: FakeHTTPResponse({"id": 123, "status": wp_secret}, status=201),
            )
        self.assertNotIn(wp_secret, str(wp_ctx.exception))

        sh_secret = "SYNTHETIC_SH_STATUS_SECRET_888"
        with self.assertRaises(RuntimeError) as sh_ctx:
            create_shopify_draft(
                shop_domain="store.example.invalid",
                blog_id=synth_blog_gid(55),
                title="T",
                author="A",
                body="<p>B</p>",
                access_token=sh_secret,
                approve_publish=True,
                allow_publish_value="1",
                opener=lambda *args, **kwargs: FakeHTTPResponse(
                    {"data": {"articleCreate": {"article": {"id": "gid://shopify/Article/1", "isPublished": sh_secret}, "userErrors": []}}},
                    status=200,
                ),
            )
        self.assertNotIn(sh_secret, str(sh_ctx.exception))

    def test_dual_gate_requires_exact_value_1_rejecting_padded_whitespace(self):
        self.assertEqual(require_publish_gate(True, "1"), "live_draft")
        for bad in (" 1 ", "1 ", " 1", "true", ""):
            with self.assertRaises(PublishGateRefused):
                require_publish_gate(True, bad)

    def test_concurrent_save_draft_during_publish_sends_validated_snapshot_only(self):
        from unittest.mock import patch

        real_validate = raindrop_ideas.validate_destination_state
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            PublisherGateAndContractTests()._prepare_approved_both_cms(repo)
            replacement = repo / "replacement.json"
            replacement.write_text(
                json.dumps({"title": "Revised without approval", "body_markdown": "Revised article."}),
                encoding="utf-8",
            )
            replacements = []

            def after_validation(*args, **kwargs):
                report = real_validate(*args, **kwargs)
                self.assertTrue(report["ok"], report)
                other = run_cli(
                    "save-draft", "--root", str(repo), "--business", "acme",
                    "--idea", "rd-300", "--destination-key", "wordpress:blog-b",
                    "--draft", str(replacement),
                )
                self.assertEqual(other.returncode, 0, other.stderr)
                replacements.append(True)
                return report

            recorder = RecordingOpener(lambda req: FakeHTTPResponse({"id": 42, "status": "draft"}))
            with patch.object(raindrop_ideas, "validate_destination_state", after_validation):
                res = raindrop_ideas.publish_destination(
                    root=repo,
                    slug="acme",
                    idea_id="rd-300",
                    destination_key="wordpress:blog-b",
                    approve_publish=True,
                    allow_publish_value="1",
                    wordpress_username="dummy",
                    wordpress_app_password="dummy",
                    opener=recorder,
                )
            self.assertEqual(replacements, [True])
            self.assertEqual([r["body"]["title"] for r in recorder.requests], ["WP Title"])
            self.assertTrue(res.get("local_state_changed_during_publish"))
            backlog = json.loads((repo / "brands/acme/blog/backlog.json").read_text(encoding="utf-8"))
            dest = backlog["ideas"][0]["destinations"]["wordpress:blog-b"]
            self.assertEqual(dest["draft"]["title"], "Revised without approval")
            self.assertFalse(dest["draft"]["draft_reviewed"])
            self.assertEqual(dest["status"], "draft_ready")

    def test_modified_review_markdown_refused_by_approve_draft_and_validate(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            PublisherGateAndContractTests()._prepare_approved_both_cms(repo)
            backlog = json.loads((repo / "brands/acme/blog/backlog.json").read_text(encoding="utf-8"))
            md_rel = backlog["ideas"][0]["destinations"]["wordpress:blog-b"]["draft"]["markdown_path"]
            md_file = repo / "brands/acme/blog" / md_rel
            # Modify only the human-review Markdown file on disk.
            md_file.write_text("# Tampered review copy\n\nDifferent article text.\n", encoding="utf-8")

            # validate must fail because draft.md diverged from draft.json
            v = run_cli(
                "validate", "--business", "acme", "--root", str(repo),
                "--idea", "rd-300", "--destination-key", "wordpress:blog-b", "--require-draft",
            )
            self.assertNotEqual(v.returncode, 0)
            self.assertIn("differs from the saved draft JSON", v.stdout)

            # approve-draft must also refuse when draft.md diverges from draft.json
            a = run_cli(
                "approve-draft", "--business", "acme", "--root", str(repo),
                "--idea", "rd-300", "--destination-key", "wordpress:blog-b",
            )
            self.assertNotEqual(a.returncode, 0)
            self.assertIn("differs from the saved draft JSON", a.stderr)

    def test_empty_leading_editors_note_html_still_prepends_full_approved_block(self):
        url = "https://example.invalid/story"
        paras = raindrop_ideas.validate_why_text("Source {0}.\n\nReaders benefit.".format(url), url)
        note = {"paragraphs": paras, "placement": "editors_note"}
        expected_block = raindrop_ideas.render_why_html(note)
        rendered_note = expected_block.split("</h2>\n", 1)[1].split("\n</section>", 1)[0]
        raw = '<section class="editors-note"></section><p>Article.</p>' + rendered_note
        md, wire = raindrop_ideas.compose_draft_bodies(note, body_html=raw)
        self.assertNotEqual(wire, raw)
        self.assertTrue(wire.startswith(expected_block))
        self.assertIn("Editor's Note: Why This Matters", md)

    def test_publish_writeback_coordinates_with_concurrent_weak_fit_both_orderings(self):
        import time
        from unittest.mock import patch

        real_load = raindrop_ideas.load_backlog
        real_lock = raindrop_ideas.backlog_lock
        key = "wordpress:blog-b"

        # Ordering B: competing CLI starts while publisher holds backlog_lock mid-writeback.
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            PublisherGateAndContractTests()._prepare_approved_both_cms(repo)
            recorder = RecordingOpener(lambda req: FakeHTTPResponse({"id": 42, "status": "draft"}))
            bg_procs = []

            def load_spawn_b(*args, **kwargs):
                snap = real_load(*args, **kwargs)
                if recorder.requests and not bg_procs:
                    proc = subprocess.Popen(
                        [
                            sys.executable, "-B", str(SCRIPT),
                            "why", "--root", str(repo), "--business", "acme",
                            "--idea", "rd-300", "--destination-key", key,
                            "--fit", "weak", "--reason", "Editorial fit changed",
                        ],
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                    )
                    bg_procs.append(proc)
                    time.sleep(0.3)
                    self.assertIsNone(proc.poll(), "Competing writer must block on backlog_lock")
                return snap

            with patch.object(raindrop_ideas, "load_backlog", load_spawn_b):
                raindrop_ideas.publish_destination(
                    root=repo, slug="acme", idea_id="rd-300", destination_key=key,
                    approve_publish=True, allow_publish_value="1",
                    wordpress_username="dummy", wordpress_app_password="dummy",
                    opener=recorder,
                )
            self.assertEqual(len(bg_procs), 1)
            _out, err = bg_procs[0].communicate(timeout=15)
            self.assertEqual(bg_procs[0].returncode, 0, err)
            dest = raindrop_ideas.find_idea(real_load(repo, "acme"), "rd-300")["destinations"][key]
            self.assertEqual(dest["fit"], "weak")
            self.assertEqual(dest["status"], "skipped_weak_fit")
            self.assertFalse(dest["draft"]["draft_reviewed"])

        # Ordering A: competing CLI commits weak-fit after CMS response, right before writeback lock.
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            PublisherGateAndContractTests()._prepare_approved_both_cms(repo)
            recorder = RecordingOpener(lambda req: FakeHTTPResponse({"id": 43, "status": "draft"}))
            ran_b = []

            def lock_after_b(*args, **kwargs):
                if recorder.requests and not ran_b:
                    rb = run_cli(
                        "why", "--root", str(repo), "--business", "acme",
                        "--idea", "rd-300", "--destination-key", key,
                        "--fit", "weak", "--reason", "Editorial fit changed first",
                    )
                    self.assertEqual(rb.returncode, 0, rb.stderr)
                    ran_b.append(True)
                return real_lock(*args, **kwargs)

            with patch.object(raindrop_ideas, "backlog_lock", lock_after_b):
                res = raindrop_ideas.publish_destination(
                    root=repo, slug="acme", idea_id="rd-300", destination_key=key,
                    approve_publish=True, allow_publish_value="1",
                    wordpress_username="dummy", wordpress_app_password="dummy",
                    opener=recorder,
                )
            self.assertEqual(ran_b, [True])
            self.assertTrue(res.get("local_state_changed_during_publish"))
            dest = raindrop_ideas.find_idea(real_load(repo, "acme"), "rd-300")["destinations"][key]
            self.assertEqual(dest["fit"], "weak")
            self.assertEqual(dest["status"], "skipped_weak_fit")
            self.assertFalse(dest["draft"]["draft_reviewed"])


    def test_publish_refuses_invalid_backlog_lock_before_cms_dispatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            PublisherGateAndContractTests()._prepare_approved_both_cms(repo)
            base, json_path, _ = raindrop_ideas.backlog_paths(repo, "acme")
            lock_path = base / ".backlog.lock"
            if lock_path.exists() or lock_path.is_symlink():
                lock_path.unlink()
            lock_path.symlink_to("backlog.json")

            recorder = RecordingOpener(lambda req: FakeHTTPResponse({"id": 99, "status": "draft"}))
            with self.assertRaises(ValueError) as ctx:
                raindrop_ideas.publish_destination(
                    root=repo,
                    slug="acme",
                    idea_id="rd-300",
                    destination_key="wordpress:blog-b",
                    approve_publish=True,
                    allow_publish_value="1",
                    wordpress_username="dummy",
                    wordpress_app_password="dummy",
                    opener=recorder,
                )
            self.assertIn("symlinked private output path", str(ctx.exception))
            self.assertIn(".backlog.lock", str(ctx.exception))
            self.assertEqual(recorder.requests, [], "Must refuse symlinked lock before any CMS HTTP call")
            dest = raindrop_ideas.find_idea(raindrop_ideas.load_backlog(repo, "acme"), "rd-300")["destinations"]["wordpress:blog-b"]
            self.assertIsNone(dest["cms_draft"])

            # Also refuse when .backlog.lock is a directory instead of a regular file.
            lock_path.unlink()
            lock_path.mkdir()
            with self.assertRaises(ValueError) as ctx_dir:
                raindrop_ideas.publish_destination(
                    root=repo,
                    slug="acme",
                    idea_id="rd-300",
                    destination_key="wordpress:blog-b",
                    approve_publish=True,
                    allow_publish_value="1",
                    wordpress_username="dummy",
                    wordpress_app_password="dummy",
                    opener=recorder,
                )
            self.assertIn("not a regular file", str(ctx_dir.exception))
            self.assertEqual(recorder.requests, [], "Must refuse non-file lock before any CMS HTTP call")

    def test_why_citation_requires_matching_fragment_while_dedupe_ignores_fragment(self):
        base_url = "https://example.invalid/story"
        bookmarked = base_url + "#methods"

        # Dedupe canonicalization still collapses fragments to one canonical story URL.
        self.assertEqual(
            raindrop_ideas.canonicalize_url(bookmarked),
            raindrop_ideas.canonicalize_url(base_url + "#appendix"),
        )

        # Citation validation must reject a different fragment or a missing fragment.
        with self.assertRaises(ValueError):
            raindrop_ideas.validate_why_text(
                "[Source]({0}#appendix)\n\nReaders benefit.".format(base_url),
                bookmarked,
            )
        with self.assertRaises(ValueError):
            raindrop_ideas.validate_why_text(
                "[Source]({0})\n\nReaders benefit.".format(base_url),
                bookmarked,
            )
        with self.assertRaises(ValueError):
            raindrop_ideas.validate_why_text(
                "[Source]({0}#appendix)\n\nReaders benefit.".format(base_url),
                base_url,
            )

        # Matching fragment passes and renders verbatim in the HTML anchor.
        paras = raindrop_ideas.validate_why_text(
            "[Source]({0})\n\nReaders benefit.".format(bookmarked),
            bookmarked,
        )
        html_block = raindrop_ideas.render_why_html({"paragraphs": paras, "placement": "editors_note"})
        self.assertIn('href="{0}"'.format(bookmarked), html_block)

    def test_markdown_body_renders_destination_relative_and_anchor_links_safely(self):
        url = "https://example.invalid/story"
        note = {"paragraphs": ["Source {0}.".format(url), "Readers benefit."], "placement": "editors_note"}
        body_md = (
            "Read our [Sizing guide](/pages/sizing) and [fit chart](/pages/sizing?unit=cm#boots).\n\n"
            "Jump to [summary](#summary) and ignore [bad](javascript:alert(1)) or [proto](//evil.invalid/x)."
        )
        md, wire = raindrop_ideas.compose_draft_bodies(note, body_markdown=body_md)
        self.assertIn("[Sizing guide](/pages/sizing)", md)
        self.assertIn('<a href="/pages/sizing">Sizing guide</a>', wire)
        self.assertIn('<a href="/pages/sizing?unit=cm#boots">fit chart</a>', wire)
        self.assertIn('<a href="#summary">summary</a>', wire)
        self.assertNotIn("[Sizing guide](/pages/sizing)", wire)
        self.assertNotIn('href="javascript:', wire)
        self.assertNotIn('href="//evil.invalid', wire)


if __name__ == "__main__":
    unittest.main()
