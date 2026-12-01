#!/usr/bin/env python3
"""Raindrop.io ideation to blog draft workflow CLI (Shopify Phase 1, WordPress Phase 2).

Single operator-facing entrypoint for:
- Pulling bookmarks, notes, and paginated highlights from Raindrop.io (or offline JSON)
- Deduplicating processed bookmarks across runs (ID-first, URL-only fallback)
- Reading private brand.md, optional catalog.md, and Event Minder files without inventing facts
- Recording human-picked ideas and concrete non-secret destination targets
- Validating per-destination 2-3 paragraph "Why this matters" notes and weak-fit skips
- Hash-binding human reviews of both the note and rendered draft
- Pushing unpublished drafts only to Shopify or WordPress behind the dual publish gate
"""

import argparse
import contextlib
import datetime
import fcntl
import hashlib
import html
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from publishers import (  # noqa: E402
    PUBLISH_ALLOW_ENV,
    PublishGateRefused,
    normalize_shopify_api_version,
    normalize_shopify_blog_id,
    normalize_shopify_shop_domain,
    normalize_wordpress_site_url,
    redact_secrets,
)
from publishers.shopify import (  # noqa: E402
    DEFAULT_API_VERSION,
    build_article_create_payload,
    create_shopify_draft,
)
from publishers.wordpress import (  # noqa: E402
    build_post_draft_payload,
    create_wordpress_draft,
)

RAINDROP_API_BASE = "https://api.raindrop.io/rest/v1"
RAINDROP_PER_PAGE = 50
MAX_QUOTE_CHARS = 300
MAX_VERBATIM_EXCERPT_CHARS = 200

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
H2_RE = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)
DATE_RE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")
MARKDOWN_LINK_RE = re.compile(
    r"\[[^\]]*\]\(((?:https?://[^)\s]+|/(?!/)[^)\s]*|#[A-Za-z0-9._~:/?@!$&'*+,;=-]+))\)",
    re.IGNORECASE,
)
BARE_URL_RE = re.compile(r"https?://[^\s<>)\]]+", re.IGNORECASE)
DOUBLE_QUOTE_RE = re.compile(r'"([^"]+)"|\u201c([^\u201d]+)\u201d')
PROVENANCE_MARK_RE = re.compile(r"\[(?:site:[^\]]+|owner|guess|unknown)\]")
SECRET_KEY_RE = re.compile(
    r"(?:^|_|-)(?:token|password|passwd|secret|api_?key|access_?key|authorization|cookie)(?:$|_|-)",
    re.IGNORECASE,
)
TRAILING_URL_PUNCT = ".,!?:;\"'`"
TARGET_DATE_LINE_RE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:Target(?:\s+launch)?\s+date|Launch\s+date|Event\s+date|Date(?:/timezone)?)\s*:\s*(.+)$",
    re.IGNORECASE | re.MULTILINE,
)
STABLE_ID_RE = re.compile(r"^\s*(?:[-*]\s*)?Stable\s+ID\s*:\s*(.+)$", re.IGNORECASE | re.MULTILINE)
LEGACY_SOURCE_RE = re.compile(r"^\s*(?:[-*]\s*)?Legacy\s+source\s*:\s*(.+)$", re.IGNORECASE | re.MULTILINE)
GOAL_LINE_RE = re.compile(r"^\s*(?:[-*]\s*)?Goal(?:/metric)?\s*:\s*(.+)$", re.IGNORECASE | re.MULTILINE)
SITE_LINE_RE = re.compile(r"^\s*Site\s*:\s*(.+)$", re.IGNORECASE | re.MULTILINE)
LAST_READ_RE = re.compile(r"^\s*Last\s+read\s+from\s+site\s*:\s*(.+)$", re.IGNORECASE | re.MULTILINE)


class ValidationFailed(ValueError):
    def __init__(self, report):
        super().__init__("validation failed")
        self.report = report


def utc_now_iso():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def today_date():
    return datetime.date.today()


def require_slug(slug, label="Business"):
    if not isinstance(slug, str) or SLUG_RE.fullmatch(slug) is None:
        raise ValueError(
            "{0} must be a lowercase slug with letters, digits, and hyphens, e.g. example".format(label)
        )
    return slug


def parse_iso_date(value):
    try:
        return datetime.datetime.strptime(value.strip(), "%Y-%m-%d").date()
    except (AttributeError, TypeError, ValueError):
        raise ValueError("Expected YYYY-MM-DD date, got {0!r}".format(value))


def canonicalize_url(url, preserve_fragment=False):
    if not isinstance(url, str) or not url.strip():
        raise ValueError("URL must be a non-empty http(s) URL")
    raw = url.strip()
    parsed = urllib.parse.urlparse(raw)
    scheme = parsed.scheme.lower()
    if scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("URL must be a valid http(s) URL, got {0!r}".format(url))
    if parsed.username or parsed.password:
        raise ValueError("URL must not contain embedded credentials")
    host = parsed.hostname.lower()
    port = parsed.port
    default_port = (scheme == "http" and port == 80) or (scheme == "https" and port == 443)
    netloc = host if (port is None or default_port) else "{0}:{1}".format(host, port)
    path = parsed.path or ""
    if path == "/":
        path = ""
    else:
        path = path.rstrip("/")
    query = parsed.query
    rebuilt = "{0}://{1}{2}".format(scheme, netloc, path)
    if query:
        rebuilt += "?" + query
    if preserve_fragment and parsed.fragment:
        rebuilt += "#" + parsed.fragment
    return rebuilt


def _tokenize_inline_links(text):
    """Split text into ('text', chunk, ''), ('md_link', label, href), and ('bare_url', url, url)."""
    if not isinstance(text, str) or not text:
        return []
    tokens = []

    def emit_plain_with_bare_urls(segment):
        pos = 0
        for bmatch in BARE_URL_RE.finditer(segment):
            if bmatch.start() > pos:
                tokens.append(("text", segment[pos : bmatch.start()], ""))
            raw_url = bmatch.group(0)
            clean_url = raw_url.rstrip(TRAILING_URL_PUNCT)
            trailing = raw_url[len(clean_url) :]
            if clean_url:
                tokens.append(("bare_url", clean_url, clean_url))
            if trailing:
                tokens.append(("text", trailing, ""))
            pos = bmatch.end()
        if pos < len(segment):
            tokens.append(("text", segment[pos:], ""))

    cursor = 0
    for match in MARKDOWN_LINK_RE.finditer(text):
        if match.start() > cursor:
            emit_plain_with_bare_urls(text[cursor : match.start()])
        full = match.group(0)
        label_end = full.index("](")
        label = full[1:label_end]
        href = match.group(1)
        tokens.append(("md_link", label, href))
        cursor = match.end()
    if cursor < len(text):
        emit_plain_with_bare_urls(text[cursor:])
    return tokens


def extract_urls(text, preserve_fragment=False):
    """Extract canonicalized HTTP(S) URLs using the same link rules as HTML rendering.

    Explicit markdown links [label](href) are checked verbatim (no punctuation
    stripping on href); bare URLs outside markdown links strip trailing
    sentence punctuation identically to auto-linking. Non-HTTP(S) relative links
    (e.g. /pages/sizing) are skipped here because source citations require the
    bookmarked HTTP(S) URL.
    """
    found = set()
    for kind, _label, href in _tokenize_inline_links(text):
        if kind in ("md_link", "bare_url"):
            try:
                found.add(canonicalize_url(href, preserve_fragment=preserve_fragment))
            except ValueError:
                pass
    return found


def blog_dir(root, slug):
    require_slug(slug)
    root_path = Path(root).resolve()
    brand_root = (root_path / "brands" / slug).resolve()
    target = (brand_root / "blog").resolve()
    try:
        brand_root.relative_to((root_path / "brands").resolve())
        target.relative_to(brand_root)
    except ValueError:
        raise ValueError("Refusing to access path outside brands/<business>/blog")
    if target.parent.name != slug or target.name != "blog":
        raise ValueError("Refusing to access path outside brands/<business>/blog")
    return target


def assert_inside(parent, path):
    parent_res = Path(parent).resolve()
    path_res = Path(path).resolve()
    if path_res != parent_res and parent_res not in path_res.parents:
        raise ValueError("Refusing to write outside {0}".format(parent_res))


def ensure_private_outputs_ignored(root, output_paths=()):
    """Fail-closed Git privacy guard on brands/ and every concrete output leaf."""
    root_path = Path(root).resolve()
    git_dir_check = subprocess.run(
        ["git", "-C", str(root_path), "rev-parse", "--is-inside-work-tree"],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if git_dir_check.returncode != 0 or git_dir_check.stdout.strip() != "true":
        raise ValueError(
            "Refusing to write private business files: {0} is not a Git repository with brands/ gitignored".format(
                root_path
            )
        )

    dir_ignore = subprocess.run(
        ["git", "-C", str(root_path), "check-ignore", "-q", "--no-index", "--", "brands/"],
        check=False,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if dir_ignore.returncode != 0:
        raise ValueError("brands/ is not gitignored; refusing to write or publish business content")

    raw_root_abs = Path(os.path.abspath(str(root)))

    def _check_git_leaf(rel_path):
        tracked = subprocess.run(
            ["git", "-C", str(root_path), "ls-files", "--error-unmatch", "--", rel_path],
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if tracked.returncode == 0:
            raise ValueError(
                "Refusing to write or publish: {0} is tracked in the Git index".format(rel_path)
            )

        leaf_ignore = subprocess.run(
            ["git", "-C", str(root_path), "check-ignore", "-q", "--", rel_path],
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if leaf_ignore.returncode != 0:
            raise ValueError(
                "Refusing to write or publish: {0} is not ignored by Git".format(rel_path)
            )

    for raw_path in output_paths:
        raw_p = Path(raw_path)
        if raw_p.is_absolute():
            lexical = Path(os.path.normpath(str(raw_p)))
        else:
            lexical = Path(os.path.normpath(str(root_path / raw_p)))

        try:
            lexical_rel = lexical.relative_to(root_path).as_posix()
        except ValueError:
            try:
                lexical_rel = lexical.relative_to(raw_root_abs).as_posix()
                lexical = root_path / lexical_rel
            except ValueError:
                raise ValueError("Refusing to write outside repository root: {0}".format(lexical))

        if os.path.islink(lexical):
            raise ValueError(
                "Refusing to write or publish through symlinked private output path: {0}".format(
                    lexical_rel
                )
            )
        probe_dir = lexical.parent
        while probe_dir != root_path and root_path in probe_dir.parents:
            if os.path.islink(probe_dir):
                raise ValueError(
                    "Refusing to write or publish through symlinked directory: {0}".format(
                        probe_dir.relative_to(root_path).as_posix()
                    )
                )
            probe_dir = probe_dir.parent

        _check_git_leaf(lexical_rel)

        target = lexical.resolve()
        try:
            resolved_rel = target.relative_to(root_path).as_posix()
        except ValueError:
            raise ValueError("Refusing to write outside repository root: {0}".format(target))
        if resolved_rel != lexical_rel:
            _check_git_leaf(resolved_rel)


def ensure_private_dir(path):
    path.mkdir(parents=True, exist_ok=True)
    os.chmod(path, 0o700)


@contextlib.contextmanager
def backlog_lock(root, slug):
    """Serialize read-modify-write mutations to brands/<slug>/blog/backlog.json across processes."""
    base, _json_path, _md_path = backlog_paths(root, slug)
    lock_path = base / ".backlog.lock"
    ensure_private_outputs_ignored(root, [lock_path])
    if lock_path.exists() and not lock_path.is_file():
        raise ValueError(
            "Refusing to write or publish: lock path is not a regular file: {0}".format(
                lock_path.relative_to(Path(root).resolve()).as_posix()
            )
        )
    ensure_private_dir(base)
    flags = os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(str(lock_path), flags, 0o600)
    try:
        os.fchmod(fd, 0o600)
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield lock_path
    finally:
        try:
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


def write_private_text(root, base_dir, path, text):
    target = Path(path)
    assert_inside(base_dir, target)
    ensure_private_outputs_ignored(root, [target])
    ensure_private_dir(target.parent)
    fd, tmp_name = tempfile.mkstemp(dir=str(target.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_name, 0o600)
        os.replace(tmp_name, target)
        os.chmod(target, 0o600)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def write_private_json(root, base_dir, path, payload):
    write_private_text(root, base_dir, path, json.dumps(payload, indent=2, ensure_ascii=False) + "\n")


def _assert_no_secret_keys(obj, prefix=""):
    if isinstance(obj, dict):
        for key, value in obj.items():
            full = "{0}.{1}".format(prefix, key) if prefix else str(key)
            if SECRET_KEY_RE.search(str(key)):
                raise ValueError(
                    "Refusing to load secret key {0!r} from config.json; keep credentials in environment variables only".format(
                        full
                    )
                )
            _assert_no_secret_keys(value, full)
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            _assert_no_secret_keys(item, "{0}[{1}]".format(prefix, idx))


def load_local_config(root, slug):
    cfg_path = blog_dir(root, slug) / "config.json"
    if not cfg_path.exists():
        return {}
    data = json.loads(cfg_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("config.json must be a JSON object")
    _assert_no_secret_keys(data)
    return data


def normalize_site_host(site_value):
    if not isinstance(site_value, str) or not site_value.strip():
        return ""
    raw = site_value.strip()
    if "://" not in raw:
        raw = "https://" + raw
    parsed = urllib.parse.urlparse(raw)
    host = (parsed.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return host


def parse_brand_file(text):
    site_match = SITE_LINE_RE.search(text)
    last_read_match = LAST_READ_RE.search(text)
    site_raw = site_match.group(1).strip() if site_match else ""
    last_read = last_read_match.group(1).strip() if last_read_match else ""
    sections = {}
    matches = list(H2_RE.finditer(text))
    for index, match in enumerate(matches):
        name = match.group(1).strip()
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        lines = [line.strip() for line in body.splitlines() if line.strip()]
        marks = sorted(set(PROVENANCE_MARK_RE.findall(body)))
        sections[name] = {
            "text": body,
            "lines": lines,
            "marks": marks,
        }
    return {
        "site": site_raw,
        "site_host": normalize_site_host(site_raw),
        "last_read_from_site": last_read,
        "sections": sections,
    }


def check_brand_site_collision(backlog, brand_data, expected_site=""):
    brand_host = (brand_data or {}).get("site_host", "")
    expected_host = normalize_site_host(expected_site) if expected_site else ""
    if expected_host and brand_host and expected_host != brand_host:
        raise ValueError(
            "Brand folder Site mismatch: brand.md has {0!r}, expected {1!r}. "
            "Do not merge distinct businesses into one folder.".format(brand_host, expected_host)
        )
    stored_host = normalize_site_host((backlog or {}).get("brand_site", ""))
    if stored_host and brand_host and stored_host != brand_host:
        raise ValueError(
            "Backlog brand_site ({0!r}) conflicts with brand.md Site ({1!r}). "
            "Use a distinct business slug instead of reusing this folder.".format(stored_host, brand_host)
        )


def parse_event_document(text, stem, filename_date=""):
    """Parse an Event Minder file using in-file dates (never filename date)."""
    title_match = re.search(r"^#\s+(.+?)\s*$", text, re.MULTILINE)
    title = title_match.group(1).strip() if title_match else stem
    stable_match = STABLE_ID_RE.search(text)
    stable_id = stable_match.group(1).strip() if stable_match else stem
    legacy_match = LEGACY_SOURCE_RE.search(text)
    legacy_source = legacy_match.group(1).strip() if legacy_match else ""
    goal_match = GOAL_LINE_RE.search(text)
    goal = goal_match.group(1).strip() if goal_match else ""

    found_dates = []
    saw_tbd = False
    for match in TARGET_DATE_LINE_RE.finditer(text):
        rhs = match.group(1).strip()
        dates_in_line = DATE_RE.findall(rhs)
        if dates_in_line:
            for d in dates_in_line:
                if d not in found_dates:
                    found_dates.append(d)
        elif re.search(r"\b(?:tbd|unknown|unscheduled|pending)\b", rhs, re.IGNORECASE):
            saw_tbd = True

    conflicts = []
    if len(found_dates) > 1:
        conflicts = list(found_dates)
        target_date = ""
        date_unknown = False
    elif len(found_dates) == 1:
        target_date = found_dates[0]
        date_unknown = False
    else:
        target_date = ""
        date_unknown = True or saw_tbd

    return {
        "id": stable_id,
        "stem": stem,
        "filename_date": filename_date,
        "title": title,
        "target_date": target_date,
        "date_unknown": date_unknown,
        "conflicts": conflicts,
        "legacy_source": legacy_source,
        "goal": goal,
        "marks": sorted(set(PROVENANCE_MARK_RE.findall(text))),
    }


def load_events_for_business(root, slug, as_of):
    brand_root = Path(root).resolve() / "brands" / slug
    events_dir = brand_root / "events"
    parsed_events = []
    represented_legacy = False

    if events_dir.is_dir():
        for path in sorted(events_dir.glob("*.md")):
            stem = path.stem
            fn_match = re.match(r"^(\d{4}-\d{2}-\d{2})-", stem)
            fn_date = fn_match.group(1) if fn_match else ""
            doc = parse_event_document(path.read_text(encoding="utf-8"), stem, fn_date)
            doc["source_file"] = "events/{0}".format(path.name)
            parsed_events.append(doc)
            if "launch-plan.md" in doc["legacy_source"].lower():
                represented_legacy = True

    legacy_path = brand_root / "launch-plan.md"
    if legacy_path.is_file() and not represented_legacy:
        legacy_doc = parse_event_document(legacy_path.read_text(encoding="utf-8"), "launch-plan", "")
        legacy_doc["source_file"] = "launch-plan.md"
        duplicate = False
        for existing in parsed_events:
            if (
                legacy_doc["target_date"]
                and existing["target_date"] == legacy_doc["target_date"]
                and existing["title"].lower() == legacy_doc["title"].lower()
            ):
                duplicate = True
                break
        if not duplicate:
            parsed_events.append(legacy_doc)

    active = []
    past = []
    unscheduled = []
    as_of_iso = as_of.isoformat()
    for ev in parsed_events:
        if ev["conflicts"] or not ev["target_date"]:
            unscheduled.append(ev)
        elif ev["target_date"] >= as_of_iso:
            active.append(ev)
        else:
            past.append(ev)

    return {
        "as_of": as_of_iso,
        "active_events": active,
        "past_events": past,
        "unscheduled_events": unscheduled,
    }


def load_catalog_snapshot(root, slug):
    catalog_path = Path(root).resolve() / "brands" / slug / "catalog.md"
    if not catalog_path.is_file():
        return {"present": False, "path": "", "lines": []}
    lines = [line.strip() for line in catalog_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return {
        "present": True,
        "path": "brands/{0}/catalog.md".format(slug),
        "lines": lines,
    }


def empty_backlog(slug, brand_site=""):
    return {
        "schema_version": 1,
        "business": slug,
        "brand_site": brand_site,
        "updated_at": utc_now_iso(),
        "processed_raindrop_ids": [],
        "processed_urls": [],
        "processed_url_only_urls": [],
        "ideas": [],
    }


def backlog_paths(root, slug):
    base = blog_dir(root, slug)
    return base, base / "backlog.json", base / "backlog.md"


def load_backlog(root, slug):
    _, json_path, _ = backlog_paths(root, slug)
    if not json_path.exists():
        return empty_backlog(slug)
    data = json.loads(json_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("backlog.json is corrupt: expected a JSON object")
    if data.get("business") not in (None, slug):
        raise ValueError("backlog.json belongs to business {0!r}, not {1!r}".format(data.get("business"), slug))
    data.setdefault("schema_version", 1)
    data.setdefault("business", slug)
    data.setdefault("brand_site", "")
    data.setdefault("processed_raindrop_ids", [])
    data.setdefault("processed_urls", [])
    data.setdefault("processed_url_only_urls", [])
    data.setdefault("ideas", [])
    return data


def render_backlog_markdown(backlog):
    lines = [
        "# Blog Idea Backlog — {0}".format(backlog.get("business", "")),
        "",
        "Updated: {0}".format(backlog.get("updated_at", "")),
        "Total ideas: {0} | Processed IDs: {1} | Processed URLs: {2}".format(
            len(backlog.get("ideas") or []),
            len(backlog.get("processed_raindrop_ids") or []),
            len(backlog.get("processed_urls") or []),
        ),
        "",
    ]
    ideas = backlog.get("ideas") or []
    if not ideas:
        lines.append("_No ideas yet._")
        return "\n".join(lines) + "\n"

    for idea in ideas:
        lines.append("## {0} — {1}".format(idea["id"], idea.get("title") or "(untitled)"))
        lines.append("- Source: {0}".format(idea.get("url", "")))
        if idea.get("raindrop_id"):
            lines.append("- Raindrop ID: `{0}`".format(idea["raindrop_id"]))
        if idea.get("tags"):
            lines.append("- Tags: {0}".format(", ".join(idea["tags"])))
        if idea.get("note"):
            lines.append("- Owner note: {0}".format(idea["note"]))
        if idea.get("highlights"):
            lines.append("- Highlights ({0}):".format(len(idea["highlights"])))
            for hl in idea["highlights"]:
                hl_line = "  - \"{0}\"".format(hl.get("text", "").replace("\n", " "))
                if hl.get("note"):
                    hl_line += " — Note: {0}".format(hl["note"])
                lines.append(hl_line)
        cluster = idea.get("cluster")
        if cluster:
            lines.append(
                "- Cluster: **{0}** — {1} ({2})".format(
                    cluster.get("theme", ""),
                    cluster.get("angle", ""),
                    cluster.get("basis", ""),
                )
            )
            if cluster.get("matched_events"):
                lines.append("- Matched events: {0}".format(", ".join(cluster["matched_events"])))

        dests = idea.get("destinations") or {}
        if dests:
            lines.append("- Destinations:")
            for key in sorted(dests):
                d = dests[key]
                lines.append(
                    "  - `{0}` | status=`{1}` | fit=`{2}` | why_reviewed=`{3}`".format(
                        key,
                        d.get("status", "picked"),
                        d.get("fit", "pending"),
                        d.get("why_reviewed", False),
                    )
                )
                if d.get("fit") == "weak" and d.get("weak_fit_reason"):
                    lines.append("    - Weak fit reason: {0}".format(d["weak_fit_reason"]))
                wtm = d.get("why_this_matters")
                if wtm:
                    lines.append(
                        "    - Why this matters (`placement={0}`):".format(wtm.get("placement", "intro"))
                    )
                    for para in wtm.get("paragraphs") or []:
                        lines.append("      > {0}".format(para))
                    if wtm.get("short_summary"):
                        lines.append("    - Short summary: {0}".format(wtm["short_summary"]))
                draft = d.get("draft")
                if draft:
                    lines.append(
                        "    - Draft: `{0}` (reviewed=`{1}`)".format(
                            draft.get("markdown_path") or draft.get("path", ""),
                            draft.get("draft_reviewed", False),
                        )
                    )
                cms_draft = d.get("cms_draft")
                if cms_draft:
                    lines.append(
                        "    - CMS Draft: `{0}` id=`{1}` status=`{2}`".format(
                            cms_draft.get("cms", ""),
                            cms_draft.get("remote_id", ""),
                            cms_draft.get("status", ""),
                        )
                    )
        lines.append("")
    return "\n".join(lines) + "\n"


def save_backlog(root, slug, backlog):
    base, json_path, md_path = backlog_paths(root, slug)
    backlog["updated_at"] = utc_now_iso()
    ensure_private_outputs_ignored(root, [json_path, md_path])
    write_private_json(root, base, json_path, backlog)
    write_private_text(root, base, md_path, render_backlog_markdown(backlog))


def _raindrop_get_json(url, token, opener=None, timeout=30):
    secrets = [token]
    request = urllib.request.Request(
        url,
        headers={
            "Authorization": "Bearer {0}".format(token),
            "Accept": "application/json",
        },
        method="GET",
    )
    transport = opener or urllib.request.urlopen
    try:
        with transport(request, timeout=timeout) as response:
            body = response.read().decode("utf-8", errors="replace")
            return json.loads(body)
    except urllib.error.HTTPError as exc:
        headers = exc.headers or {}
        if exc.code == 429:
            reset = (
                headers.get("X-RateLimit-Reset")
                or headers.get("RateLimit-Reset")
                or headers.get("Retry-After")
                or "unknown"
            )
            raise RuntimeError(
                "Raindrop API rate limited (HTTP 429); reset={0}".format(
                    redact_secrets(reset, secrets)
                )
            ) from None
        err_body = ""
        try:
            err_body = exc.read().decode("utf-8", errors="replace")
        except Exception:
            err_body = ""
        raise RuntimeError(
            "Raindrop API HTTP {0}: {1}".format(
                exc.code, redact_secrets(err_body or str(exc), secrets)[:400]
            )
        ) from None
    except Exception as exc:
        raise RuntimeError(
            "Raindrop API request failed: {0}".format(redact_secrets(exc, secrets))
        ) from None


def _normalize_highlights_list(raw_highlights):
    seen = set()
    cleaned = []
    for hl in raw_highlights or []:
        if not isinstance(hl, dict):
            continue
        text = str(hl.get("text") or "").strip()
        note = str(hl.get("note") or "").strip()
        created = str(hl.get("created") or "").strip()
        if not text and not note:
            continue
        sig = (text, note)
        if sig in seen:
            continue
        seen.add(sig)
        cleaned.append({"text": text, "note": note, "created": created})
    return cleaned


def fetch_raindrop_bookmarks(token, collection_id=0, tag="", opener=None, timeout=30):
    """Fetch paginated bookmarks and paginated highlights from Raindrop REST v1."""
    clean_token = (token or "").strip()
    if not clean_token:
        raise ValueError("RAINDROP_TOKEN is not set")
    try:
        col_id = int(collection_id)
    except (TypeError, ValueError):
        raise ValueError("collection_id must be an integer (0 for all non-Trash)")

    bookmarks = []
    page = 0
    while True:
        params = {"perpage": str(RAINDROP_PER_PAGE), "page": str(page)}
        if tag and tag.strip():
            clean_tag = tag.strip().lstrip("#")
            params["search"] = "#{0}".format(clean_tag)
        query = urllib.parse.urlencode(params)
        url = "{0}/raindrops/{1}?{2}".format(RAINDROP_API_BASE, col_id, query)
        payload = _raindrop_get_json(url, clean_token, opener=opener, timeout=timeout)
        items = payload.get("items") if isinstance(payload, dict) else None
        if not isinstance(items, list) or not items:
            break
        bookmarks.extend(items)
        if len(items) < RAINDROP_PER_PAGE:
            break
        page += 1

    highlights_by_ref = {}
    hl_page = 0
    hl_base = (
        "{0}/highlights".format(RAINDROP_API_BASE)
        if col_id == 0
        else "{0}/highlights/{1}".format(RAINDROP_API_BASE, col_id)
    )
    while True:
        hl_url = "{0}?{1}".format(
            hl_base,
            urllib.parse.urlencode({"perpage": str(RAINDROP_PER_PAGE), "page": str(hl_page)}),
        )
        hl_payload = _raindrop_get_json(hl_url, clean_token, opener=opener, timeout=timeout)
        hl_items = hl_payload.get("items") if isinstance(hl_payload, dict) else None
        if not isinstance(hl_items, list) or not hl_items:
            break
        for hl in hl_items:
            if not isinstance(hl, dict):
                continue
            ref = str(hl.get("raindropRef") or "").strip()
            if not ref:
                continue
            highlights_by_ref.setdefault(ref, []).append(hl)
        if len(hl_items) < RAINDROP_PER_PAGE:
            break
        hl_page += 1

    merged = []
    for bm in bookmarks:
        if not isinstance(bm, dict):
            continue
        item = dict(bm)
        ref = str(item.get("_id") or item.get("raindrop_id") or "").strip()
        existing_hl = list(item.get("highlights") or [])
        if ref and ref in highlights_by_ref:
            existing_hl.extend(highlights_by_ref[ref])
        item["highlights"] = _normalize_highlights_list(existing_hl)
        merged.append(item)
    return merged


def ingest_bookmarks(backlog, raw_items):
    """Merge Raindrop bookmarks with strict ID-first identity and URL-only fallback."""
    processed_ids = set(str(x) for x in (backlog.get("processed_raindrop_ids") or []) if str(x))
    processed_urls = set(str(x) for x in (backlog.get("processed_urls") or []) if str(x))
    url_only_urls = set(str(x) for x in (backlog.get("processed_url_only_urls") or []) if str(x))

    ideas = backlog.setdefault("ideas", [])
    ideas_by_rd_id = {}
    url_only_idea_by_url = {}
    all_idea_urls = set()

    for idea in ideas:
        rd_id = str(idea.get("raindrop_id") or "").strip()
        c_url = str(idea.get("canonical_url") or "").strip()
        if rd_id:
            ideas_by_rd_id[rd_id] = idea
            processed_ids.add(rd_id)
        elif c_url:
            url_only_idea_by_url[c_url] = idea
        if c_url:
            all_idea_urls.add(c_url)
            processed_urls.add(c_url)

    added = []
    enriched = []
    skipped = 0

    for raw in raw_items:
        if not isinstance(raw, dict):
            skipped += 1
            continue
        raw_url = str(raw.get("link") or raw.get("url") or "").strip()
        if not raw_url:
            skipped += 1
            continue
        canonical_url = canonicalize_url(raw_url)
        raw_id = raw.get("_id")
        if raw_id is None:
            raw_id = raw.get("raindrop_id")
        rd_id = "" if raw_id is None else str(raw_id).strip()

        tags = [str(t).strip() for t in (raw.get("tags") or []) if str(t).strip()]
        highlights = _normalize_highlights_list(raw.get("highlights") or [])
        title = str(raw.get("title") or "").strip() or canonical_url
        excerpt = str(raw.get("excerpt") or "").strip()
        note = str(raw.get("note") or "").strip()
        collection_raw = raw.get("collectionId")
        if collection_raw is None and isinstance(raw.get("collection"), dict):
            collection_raw = raw["collection"].get("$id")
        collection_id = "" if collection_raw is None else str(collection_raw)
        created = str(raw.get("created") or "").strip()

        if rd_id:
            if rd_id in processed_ids or rd_id in ideas_by_rd_id:
                skipped += 1
                continue
            if canonical_url in url_only_urls:
                # Reconcile URL-only-first item with its live Raindrop ID while preserving
                # the original creation-time local CLI ID, destinations, approvals, and drafts.
                processed_ids.add(rd_id)
                url_only_urls.discard(canonical_url)
                processed_urls.add(canonical_url)
                existing_row = url_only_idea_by_url.pop(canonical_url, None)
                if existing_row is not None:
                    existing_row["raindrop_id"] = rd_id
                    if not existing_row.get("excerpt") and excerpt:
                        existing_row["excerpt"] = excerpt
                    if not existing_row.get("note") and note:
                        existing_row["note"] = note
                    if not existing_row.get("collection_id") and collection_id:
                        existing_row["collection_id"] = collection_id
                    if not existing_row.get("created") and created:
                        existing_row["created"] = created
                    existing_row["tags"] = sorted(set((existing_row.get("tags") or []) + tags))
                    existing_row["highlights"] = _normalize_highlights_list(
                        (existing_row.get("highlights") or []) + highlights
                    )
                    ideas_by_rd_id[rd_id] = existing_row
                    enriched.append(existing_row["id"])
                else:
                    skipped += 1
                continue

            idea_id = "rd-{0}".format(rd_id)
            record = {
                "id": idea_id,
                "raindrop_id": rd_id,
                "canonical_url": canonical_url,
                "url": raw_url,
                "title": title,
                "excerpt": excerpt,
                "note": note,
                "tags": sorted(set(tags)),
                "collection_id": collection_id,
                "created": created,
                "highlights": highlights,
                "cluster": None,
                "destinations": {},
            }
            ideas.append(record)
            ideas_by_rd_id[rd_id] = record
            processed_ids.add(rd_id)
            processed_urls.add(canonical_url)
            all_idea_urls.add(canonical_url)
            added.append(idea_id)
        else:
            if canonical_url in processed_urls or canonical_url in url_only_urls or canonical_url in all_idea_urls:
                skipped += 1
                continue
            digest = hashlib.sha1(canonical_url.encode("utf-8")).hexdigest()[:12]
            idea_id = "rd-url-{0}".format(digest)
            record = {
                "id": idea_id,
                "raindrop_id": "",
                "canonical_url": canonical_url,
                "url": raw_url,
                "title": title,
                "excerpt": excerpt,
                "note": note,
                "tags": sorted(set(tags)),
                "collection_id": collection_id,
                "created": created,
                "highlights": highlights,
                "cluster": None,
                "destinations": {},
            }
            ideas.append(record)
            url_only_idea_by_url[canonical_url] = record
            processed_urls.add(canonical_url)
            url_only_urls.add(canonical_url)
            all_idea_urls.add(canonical_url)
            added.append(idea_id)

    backlog["processed_raindrop_ids"] = sorted(processed_ids)
    backlog["processed_urls"] = sorted(processed_urls)
    backlog["processed_url_only_urls"] = sorted(url_only_urls)
    return {
        "added": added,
        "enriched": enriched,
        "skipped": skipped,
        "total_ideas": len(ideas),
    }


def find_idea(backlog, idea_id):
    for idea in backlog.get("ideas") or []:
        if idea.get("id") == idea_id:
            return idea
    raise ValueError("Idea not found in backlog: {0!r}".format(idea_id))


def find_destination(idea, destination_key):
    dests = idea.get("destinations") or {}
    if destination_key not in dests:
        raise ValueError(
            "Destination {0!r} has not been picked for idea {1!r}. "
            "Run 'pick' first so a human selects the idea and destination site.".format(
                destination_key, idea.get("id")
            )
        )
    return dests[destination_key]


def resolve_target(cms, destination_key, config, *, shop_domain="", blog_id="", site_url=""):
    dest_cfg = ((config or {}).get("destinations") or {}).get(destination_key) or {}
    if cms == "shopify":
        raw_shop = (
            shop_domain
            or dest_cfg.get("shopify_shop_domain")
            or os.environ.get("SHOPIFY_SHOP_DOMAIN", "")
        )
        raw_blog = (
            blog_id
            or dest_cfg.get("shopify_blog_id")
            or os.environ.get("SHOPIFY_BLOG_ID", "")
        )
        return {
            "cms": "shopify",
            "shop_domain": normalize_shopify_shop_domain(raw_shop),
            "blog_id": normalize_shopify_blog_id(raw_blog),
        }
    if cms == "wordpress":
        raw_site = (
            site_url
            or dest_cfg.get("wordpress_site_url")
            or os.environ.get("WORDPRESS_SITE_URL", "")
        )
        return {
            "cms": "wordpress",
            "site_url": normalize_wordpress_site_url(raw_site),
        }
    raise ValueError("Unsupported CMS {0!r}; expected 'shopify' or 'wordpress'".format(cms))


def compute_why_hash(note):
    if not isinstance(note, dict):
        return ""
    canonical = {
        "target": note.get("target") or {},
        "paragraphs": list(note.get("paragraphs") or []),
        "placement": str(note.get("placement") or ""),
        "short_summary": str(note.get("short_summary") or ""),
        "source_url": str(note.get("source_url") or ""),
    }
    encoded = json.dumps(canonical, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def compute_draft_hash(draft_doc):
    if not isinstance(draft_doc, dict):
        return ""
    canonical = {
        "title": str(draft_doc.get("title") or ""),
        "body_html": str(draft_doc.get("body_html") or ""),
        "body_markdown": str(draft_doc.get("body_markdown") or ""),
        "author": str(draft_doc.get("author") or ""),
        "summary": str(draft_doc.get("summary") or ""),
        "tags": draft_doc.get("tags"),
        "placement": str(draft_doc.get("placement") or ""),
        "why_hash": str(draft_doc.get("why_hash") or ""),
        "target": draft_doc.get("target") or {},
    }
    encoded = json.dumps(canonical, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def split_paragraphs(text):
    if not isinstance(text, str):
        return []
    blocks = re.split(r"\n\s*\n+", text.strip())
    return [re.sub(r"[ \t]+", " ", b.strip()) for b in blocks if b.strip()]


def validate_why_text(text, source_url, source_excerpt=""):
    paragraphs = split_paragraphs(text)
    if not (2 <= len(paragraphs) <= 3):
        raise ValueError(
            "'Why this matters' note must have 2 to 3 non-empty paragraphs (got {0})".format(
                len(paragraphs)
            )
        )
    expected_canonical = canonicalize_url(source_url, preserve_fragment=True)
    cited_urls = extract_urls(text, preserve_fragment=True)
    if expected_canonical not in cited_urls:
        raise ValueError(
            "'Why this matters' note must cite and link the exact source URL ({0})".format(
                source_url
            )
        )

    for match in DOUBLE_QUOTE_RE.finditer(text):
        quoted = match.group(1) or match.group(2) or ""
        if len(quoted.strip()) > MAX_QUOTE_CHARS:
            raise ValueError(
                "Quoted excerpt is too long ({0} chars > {1}); quote only short excerpts".format(
                    len(quoted.strip()), MAX_QUOTE_CHARS
                )
            )

    quote_run = []
    for line in text.splitlines():
        if line.lstrip().startswith(">"):
            quote_run.append(line.lstrip()[1:].strip())
        else:
            if quote_run:
                joined = " ".join(quote_run).strip()
                if len(joined) > MAX_QUOTE_CHARS:
                    raise ValueError(
                        "Blockquote excerpt is too long ({0} chars > {1}); quote only short excerpts".format(
                            len(joined), MAX_QUOTE_CHARS
                        )
                    )
                quote_run = []
    if quote_run:
        joined = " ".join(quote_run).strip()
        if len(joined) > MAX_QUOTE_CHARS:
            raise ValueError(
                "Blockquote excerpt is too long ({0} chars > {1}); quote only short excerpts".format(
                    len(joined), MAX_QUOTE_CHARS
                )
            )

    norm_excerpt = re.sub(r"\s+", " ", (source_excerpt or "").strip())
    norm_text = re.sub(r"\s+", " ", text.strip())
    if len(norm_excerpt) > MAX_VERBATIM_EXCERPT_CHARS and norm_excerpt in norm_text:
        raise ValueError(
            "Do not paste the full source excerpt verbatim; summarize in your own words with short excerpts"
        )

    return paragraphs


def _inline_markdown_to_html(text):
    parts = []
    for kind, label, href in _tokenize_inline_links(text):
        if kind in ("md_link", "bare_url"):
            parts.append(
                '<a href="{0}">{1}</a>'.format(
                    html.escape(href, quote=True), html.escape(label)
                )
            )
        else:
            parts.append(html.escape(label))
    return "".join(parts)


def render_why_markdown(why_note):
    body = "\n\n".join(why_note["paragraphs"])
    if why_note.get("placement") == "editors_note":
        return "## Editor's Note: Why This Matters\n\n{0}".format(body)
    return body


def render_why_html(why_note):
    paras_html = "\n".join("<p>{0}</p>".format(_inline_markdown_to_html(p)) for p in why_note["paragraphs"])
    if why_note.get("placement") == "editors_note":
        return '<section class="editors-note">\n<h2>Editor\'s Note: Why This Matters</h2>\n{0}\n</section>'.format(
            paras_html
        )
    return '<div class="why-this-matters-intro">\n{0}\n</div>'.format(paras_html)


def _markdown_blocks_to_html(blocks):
    rendered = []
    for block in blocks:
        if block.startswith("### "):
            rendered.append("<h3>{0}</h3>".format(_inline_markdown_to_html(block[4:].strip())))
        elif block.startswith("## "):
            rendered.append("<h2>{0}</h2>".format(_inline_markdown_to_html(block[3:].strip())))
        elif block.startswith("# "):
            rendered.append("<h1>{0}</h1>".format(_inline_markdown_to_html(block[2:].strip())))
        else:
            rendered.append("<p>{0}</p>".format(_inline_markdown_to_html(block)))
    return "\n".join(rendered)


def _md_starts_with_placed_why(raw_md, why_note):
    """Return remaining body blocks if raw_md already starts with the exact placed note."""
    blocks = split_paragraphs(raw_md)
    expected_paras = [re.sub(r"[ \t]+", " ", p.strip()) for p in why_note["paragraphs"]]
    if why_note.get("placement") == "editors_note":
        if (
            len(blocks) >= 1 + len(expected_paras)
            and re.match(r"^##\s+editor's\s+note\b", blocks[0], re.IGNORECASE)
            and blocks[1 : 1 + len(expected_paras)] == expected_paras
        ):
            return blocks[1 + len(expected_paras) :]
        return None
    if len(blocks) >= len(expected_paras) and blocks[: len(expected_paras)] == expected_paras:
        return blocks[len(expected_paras) :]
    return None


def _html_starts_with_placed_why(raw_html, why_note, why_html_block):
    return raw_html.lstrip().startswith(why_html_block)


def compose_draft_bodies(why_note, body_markdown="", body_html=""):
    """Embed the approved 'Why this matters' note as intro or editor's-note section.

    Accepts a single body source (body_markdown OR body_html, never both) so the
    human-reviewed Markdown file and the CMS-bound HTML payload always carry the
    exact same article copy and placement.
    """
    why_md = render_why_markdown(why_note)
    why_html_block = render_why_html(why_note)

    raw_md = (body_markdown or "").strip()
    raw_html = (body_html or "").strip()
    if not raw_md and not raw_html:
        raise ValueError("Draft requires non-empty body_markdown or body_html")
    if raw_md and raw_html:
        raise ValueError(
            "Provide either 'body_markdown' or 'body_html', not both, so the review file and CMS payload cannot diverge"
        )

    if raw_md:
        remaining = _md_starts_with_placed_why(raw_md, why_note)
        if remaining is not None:
            final_md = raw_md
            rest_html = _markdown_blocks_to_html(remaining)
            final_html = "{0}\n\n{1}".format(why_html_block, rest_html) if rest_html else why_html_block
        else:
            final_md = "{0}\n\n{1}".format(why_md, raw_md)
            rest_html = _markdown_blocks_to_html(split_paragraphs(raw_md))
            final_html = "{0}\n\n{1}".format(why_html_block, rest_html)
        return final_md, final_html

    # HTML-only source: place the note in HTML and include the complete CMS-bound
    # HTML in the Markdown review file so the reviewer sees every word sent.
    if _html_starts_with_placed_why(raw_html, why_note, why_html_block):
        final_html = raw_html
        final_md = raw_html
    else:
        final_html = "{0}\n\n{1}".format(why_html_block, raw_html)
        final_md = "{0}\n\n{1}".format(why_md, raw_html)

    return final_md, final_html


def draft_file_paths(root, slug, idea_id, destination_key):
    base = blog_dir(root, slug)
    safe_key = re.sub(r"[^a-z0-9_-]+", "-", destination_key.lower())
    safe_idea = re.sub(r"[^a-z0-9_-]+", "-", idea_id.lower())
    id_hash = hashlib.sha256(idea_id.encode("utf-8")).hexdigest()[:8]
    stem = "{0}-{1}--{2}".format(safe_idea, id_hash, safe_key)
    drafts_dir = base / "drafts"
    return drafts_dir / "{0}.json".format(stem), drafts_dir / "{0}.md".format(stem)


def render_draft_review_markdown(draft_doc):
    """Render the canonical human-review Markdown copy from a draft JSON document."""
    lines = [
        "# {0}".format(str(draft_doc.get("title") or "")),
        "",
        "- Destination: `{0}`".format(str(draft_doc.get("destination_key") or "")),
        "- Source: {0}".format(str(draft_doc.get("source_url") or "")),
    ]
    author = str(draft_doc.get("author") or "")
    if author:
        lines.append("- Author: {0}".format(author))
    summary = str(draft_doc.get("summary") or "")
    if summary:
        lines.append("- Summary: {0}".format(summary))
    lines.extend(["", str(draft_doc.get("body_markdown") or ""), ""])
    return "\n".join(lines)


def verify_draft_review_markdown(base, draft_meta, draft_doc):
    """Ensure the rendered review Markdown copy on disk matches the canonical draft JSON."""
    md_rel = str(draft_meta.get("markdown_path") or "").strip()
    if not md_rel:
        raise ValueError("Saved draft is missing its rendered review Markdown path; re-run save-draft")
    draft_md_path = base / md_rel
    if not draft_md_path.is_file():
        raise ValueError("Rendered review Markdown file missing on disk: {0}".format(md_rel))
    actual_md = draft_md_path.read_text(encoding="utf-8")
    expected_md = render_draft_review_markdown(draft_doc)
    if actual_md != expected_md:
        raise ValueError(
            "Rendered review Markdown file ({0}) differs from the saved draft JSON; "
            "re-run save-draft so the review copy matches the CMS payload".format(md_rel)
        )


def validate_destination_state(root, slug, idea, destination_key, *, require_draft=False, include_draft_doc=False):
    """Validate destination pick, why-this-matters, review hashes, and CMS draft payload."""
    errors = []
    warnings = []
    dests = idea.get("destinations") or {}
    if destination_key not in dests:
        return {"ok": False, "errors": ["Destination {0!r} is not picked".format(destination_key)], "warnings": []}

    dest = dests[destination_key]
    cms = dest.get("cms")
    target = dest.get("target") or {}
    if not dest.get("picked_by_human"):
        errors.append("Destination {0!r} was not explicitly picked by a human".format(destination_key))
    if cms not in ("shopify", "wordpress") or target.get("cms") != cms:
        errors.append("Destination {0!r} has invalid or missing bound target".format(destination_key))

    fit = dest.get("fit")
    if fit == "weak":
        errors.append(
            "Destination {0!r} is marked weak fit and skipped: {1}".format(
                destination_key, dest.get("weak_fit_reason") or "(no reason)"
            )
        )
        return {"ok": False, "errors": errors, "warnings": warnings}
    if fit != "strong":
        errors.append("Destination {0!r} has no 'Why this matters' assessment yet (fit={1!r})".format(destination_key, fit))
        return {"ok": False, "errors": errors, "warnings": warnings}

    wtm = dest.get("why_this_matters")
    if not isinstance(wtm, dict):
        errors.append("Destination {0!r} is missing why_this_matters".format(destination_key))
        return {"ok": False, "errors": errors, "warnings": warnings}

    if wtm.get("target") != target:
        errors.append("why_this_matters target does not match picked destination target")
    try:
        validate_why_text(
            "\n\n".join(wtm.get("paragraphs") or []),
            idea.get("url") or idea.get("canonical_url") or "",
            idea.get("excerpt") or "",
        )
    except ValueError as exc:
        errors.append(str(exc))

    current_why_hash = compute_why_hash(wtm)
    if not dest.get("why_reviewed") or dest.get("why_approved_hash") != current_why_hash:
        errors.append("why_this_matters requires fresh human approval (run approve-why)")

    draft_meta = dest.get("draft")
    if not draft_meta:
        if require_draft:
            errors.append("No saved draft found (run save-draft and approve-draft)")
        return {"ok": not errors, "errors": errors, "warnings": warnings}

    base = blog_dir(root, slug)
    draft_json_path = base / draft_meta.get("path", "")
    if not draft_json_path.is_file():
        errors.append("Draft file missing on disk: {0}".format(draft_meta.get("path", "")))
        return {"ok": False, "errors": errors, "warnings": warnings}

    draft_doc = json.loads(draft_json_path.read_text(encoding="utf-8"))
    if draft_doc.get("why_hash") != current_why_hash:
        errors.append("Saved draft is stale after 'Why this matters' edit; re-run save-draft and approve-draft")
    if draft_doc.get("target") != target:
        errors.append("Saved draft target does not match picked destination target")

    try:
        verify_draft_review_markdown(base, draft_meta, draft_doc)
    except ValueError as exc:
        errors.append(str(exc))

    current_draft_hash = compute_draft_hash(draft_doc)
    if not draft_meta.get("draft_reviewed") or draft_meta.get("draft_approved_hash") != current_draft_hash:
        errors.append("Saved draft requires human review approval (run approve-draft)")

    try:
        if cms == "shopify":
            build_article_create_payload(
                blog_id=target.get("blog_id", ""),
                title=draft_doc.get("title", ""),
                author=draft_doc.get("author", ""),
                body=draft_doc.get("body_html", ""),
                summary=draft_doc.get("summary", ""),
                tags=draft_doc.get("tags"),
                is_published=False,
                publish_date=None,
            )
        elif cms == "wordpress":
            build_post_draft_payload(
                title=draft_doc.get("title", ""),
                content=draft_doc.get("body_html", ""),
                excerpt=draft_doc.get("summary", ""),
                status="draft",
                tags=draft_doc.get("tags"),
            )
    except ValueError as exc:
        errors.append(str(exc))

    result = {"ok": not errors, "errors": errors, "warnings": warnings}
    if include_draft_doc and not errors:
        result["_validated_draft"] = draft_doc
        result["_validated_draft_hash"] = current_draft_hash
    return result


# ---------------------------------------------------------------------------
# Subcommand handlers
# ---------------------------------------------------------------------------


def cmd_pull(args, opener=None):
    slug = require_slug(args.business)
    root = Path(args.root).resolve()
    base, json_path, md_path = backlog_paths(root, slug)
    ensure_private_outputs_ignored(root, [json_path, md_path])

    config = load_local_config(root, slug)
    brand_path = root / "brands" / slug / "brand.md"
    brand_data = parse_brand_file(brand_path.read_text(encoding="utf-8")) if brand_path.is_file() else None
    if brand_data is not None:
        check_brand_site_collision(load_backlog(root, slug), brand_data, expected_site=args.expected_site or "")

    if args.input:
        raw_payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
        if isinstance(raw_payload, dict):
            items = raw_payload.get("items") or []
            highlights = raw_payload.get("highlights") or []
            if highlights:
                hl_by_ref = {}
                for hl in highlights:
                    ref = str((hl or {}).get("raindropRef") or "").strip()
                    if ref:
                        hl_by_ref.setdefault(ref, []).append(hl)
                merged_items = []
                for bm in items:
                    bm_copy = dict(bm)
                    ref = str(bm_copy.get("_id") or bm_copy.get("raindrop_id") or "").strip()
                    bm_copy["highlights"] = _normalize_highlights_list(
                        list(bm_copy.get("highlights") or []) + hl_by_ref.get(ref, [])
                    )
                    merged_items.append(bm_copy)
                items = merged_items
        elif isinstance(raw_payload, list):
            items = raw_payload
        else:
            raise ValueError("--input JSON must be a list of bookmarks or an object with 'items'")
    else:
        collection_id = (
            args.collection
            if args.collection is not None
            else config.get("collection_id", 0)
        )
        tag = args.tag if args.tag is not None else config.get("tag", "")
        token = os.environ.get("RAINDROP_TOKEN", "")
        items = fetch_raindrop_bookmarks(
            token,
            collection_id=collection_id,
            tag=tag,
            opener=opener,
        )

    with backlog_lock(root, slug):
        backlog = load_backlog(root, slug)
        if brand_data is not None:
            check_brand_site_collision(backlog, brand_data, expected_site=args.expected_site or "")
            if brand_data.get("site") and not backlog.get("brand_site"):
                backlog["brand_site"] = brand_data["site"]
        summary = ingest_bookmarks(backlog, items)
        save_backlog(root, slug, backlog)
    output = {
        "command": "pull",
        "business": slug,
        "backlog": "brands/{0}/blog/backlog.json".format(slug),
        **summary,
    }
    print(json.dumps(output, indent=2, ensure_ascii=False))
    return 0


def cmd_context(args):
    slug = require_slug(args.business)
    root = Path(args.root).resolve()
    as_of = parse_iso_date(args.as_of) if args.as_of else today_date()

    brand_path = root / "brands" / slug / "brand.md"
    if not brand_path.is_file():
        raise ValueError("Missing brand file: brands/{0}/brand.md (run marketing-manager first)".format(slug))

    brand_data = parse_brand_file(brand_path.read_text(encoding="utf-8"))
    backlog = load_backlog(root, slug)
    check_brand_site_collision(backlog, brand_data, expected_site=args.expected_site or "")

    events = load_events_for_business(root, slug, as_of)
    catalog = load_catalog_snapshot(root, slug)
    unpicked = [
        {
            "id": idea["id"],
            "title": idea.get("title", ""),
            "url": idea.get("url", ""),
            "excerpt": idea.get("excerpt", ""),
            "note": idea.get("note", ""),
            "tags": idea.get("tags") or [],
            "highlights": idea.get("highlights") or [],
            "cluster": idea.get("cluster"),
        }
        for idea in backlog.get("ideas") or []
        if not idea.get("destinations")
    ]
    payload = {
        "command": "context",
        "business": slug,
        "brand_file": "brands/{0}/brand.md".format(slug),
        "brand": brand_data,
        "catalog": catalog,
        "events": events,
        "unpicked_ideas": unpicked,
    }
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


def _with_backlog_lock(fn):
    """Run a local backlog-mutating subcommand while holding backlog_lock(root, business)."""
    def wrapped(args, *extra, **kwargs):
        slug = require_slug(args.business)
        root = Path(args.root).resolve()
        with backlog_lock(root, slug):
            return fn(args, *extra, **kwargs)
    wrapped.__name__ = fn.__name__
    wrapped.__doc__ = fn.__doc__
    return wrapped


@_with_backlog_lock
def cmd_cluster(args):
    slug = require_slug(args.business)
    root = Path(args.root).resolve()
    as_of = parse_iso_date(args.as_of) if args.as_of else today_date()
    _, json_path, md_path = backlog_paths(root, slug)
    ensure_private_outputs_ignored(root, [json_path, md_path])

    backlog = load_backlog(root, slug)
    idea = find_idea(backlog, args.idea)

    basis = (args.basis or "").strip()
    if not PROVENANCE_MARK_RE.search(basis):
        raise ValueError(
            "Cluster --basis must include a valid provenance mark ([site: /path], [owner], [guess], or [unknown])"
        )

    matched_events = [e.strip() for e in (args.event or []) if e and e.strip()]
    if matched_events:
        events = load_events_for_business(root, slug, as_of)
        active_ids = {ev["id"] for ev in events["active_events"]}
        invalid = [eid for eid in matched_events if eid not in active_ids]
        if invalid:
            raise ValueError(
                "Cluster references inactive, expired, conflicting, or unknown event ID(s): {0}".format(
                    ", ".join(invalid)
                )
            )

    idea["cluster"] = {
        "theme": args.theme.strip(),
        "angle": args.angle.strip(),
        "matched_events": matched_events,
        "basis": basis,
        "updated_at": utc_now_iso(),
    }
    save_backlog(root, slug, backlog)
    print(json.dumps({"command": "cluster", "idea": idea["id"], "cluster": idea["cluster"]}, indent=2))
    return 0


@_with_backlog_lock
def cmd_pick(args):
    slug = require_slug(args.business)
    root = Path(args.root).resolve()
    _, json_path, md_path = backlog_paths(root, slug)
    ensure_private_outputs_ignored(root, [json_path, md_path])

    config = load_local_config(root, slug)
    backlog = load_backlog(root, slug)
    brand_path = root / "brands" / slug / "brand.md"
    if brand_path.is_file():
        brand_data = parse_brand_file(brand_path.read_text(encoding="utf-8"))
        check_brand_site_collision(backlog, brand_data, expected_site=args.expected_site or "")
        if brand_data.get("site") and not backlog.get("brand_site"):
            backlog["brand_site"] = brand_data["site"]

    idea = find_idea(backlog, args.idea)
    dest_slug = require_slug(args.destination, label="Destination")
    destination_key = "{0}:{1}".format(args.cms, dest_slug)
    target = resolve_target(
        args.cms,
        destination_key,
        config,
        shop_domain=args.shop_domain or "",
        blog_id=args.blog_id or "",
        site_url=args.site_url or "",
    )

    dests = idea.setdefault("destinations", {})
    existing = dests.get(destination_key)
    retargeted = False
    if existing is not None and existing.get("target") == target:
        dest_record = existing
    else:
        retargeted = existing is not None
        dest_record = {
            "destination_key": destination_key,
            "cms": args.cms,
            "site_slug": dest_slug,
            "site_label": (args.label or dest_slug).strip(),
            "target": target,
            "picked_by_human": True,
            "picked_at": utc_now_iso(),
            "fit": "pending",
            "weak_fit_reason": "",
            "why_this_matters": None,
            "why_reviewed": False,
            "why_approved_hash": "",
            "why_reviewed_at": "",
            "draft": None,
            "cms_draft": None,
            "status": "picked",
        }
        dests[destination_key] = dest_record

    save_backlog(root, slug, backlog)
    print(
        json.dumps(
            {
                "command": "pick",
                "idea": idea["id"],
                "destination_key": destination_key,
                "target": target,
                "retargeted": retargeted,
                "status": dest_record["status"],
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


@_with_backlog_lock
def cmd_why(args):
    slug = require_slug(args.business)
    root = Path(args.root).resolve()
    _, json_path, md_path = backlog_paths(root, slug)
    ensure_private_outputs_ignored(root, [json_path, md_path])

    backlog = load_backlog(root, slug)
    idea = find_idea(backlog, args.idea)
    dest = find_destination(idea, args.destination_key)

    if args.fit == "weak":
        reason = (args.reason or "").strip()
        if not reason:
            raise ValueError("--fit weak requires a non-empty --reason explaining the weak fit")
        dest["fit"] = "weak"
        dest["weak_fit_reason"] = reason
        dest["why_this_matters"] = None
        dest["why_reviewed"] = False
        dest["why_approved_hash"] = ""
        dest["why_reviewed_at"] = ""
        if isinstance(dest.get("draft"), dict):
            dest["draft"]["draft_reviewed"] = False
            dest["draft"]["draft_approved_hash"] = ""
        dest["status"] = "skipped_weak_fit"
        save_backlog(root, slug, backlog)
        print(
            json.dumps(
                {
                    "command": "why",
                    "idea": idea["id"],
                    "destination_key": args.destination_key,
                    "fit": "weak",
                    "status": "skipped_weak_fit",
                    "reason": reason,
                },
                indent=2,
                ensure_ascii=False,
            )
        )
        return 0

    note_text = ""
    short_summary = (args.short_summary or "").strip()
    placement = args.placement
    if args.file:
        raw_file = Path(args.file).read_text(encoding="utf-8")
        if str(args.file).lower().endswith(".json"):
            parsed = json.loads(raw_file)
            if isinstance(parsed.get("paragraphs"), list):
                note_text = "\n\n".join(str(p).strip() for p in parsed["paragraphs"] if str(p).strip())
            else:
                note_text = str(parsed.get("text") or "")
            if not short_summary and parsed.get("short_summary"):
                short_summary = str(parsed["short_summary"]).strip()
            if parsed.get("placement") and not args.placement_explicit:
                placement = parsed["placement"]
        else:
            note_text = raw_file
    elif args.text:
        note_text = args.text
    else:
        raise ValueError("Provide --file or --text for --fit strong")

    if placement not in ("intro", "editors_note"):
        raise ValueError("placement must be 'intro' or 'editors_note'")

    source_url = idea.get("url") or idea.get("canonical_url") or ""
    paragraphs = validate_why_text(note_text, source_url, idea.get("excerpt") or "")
    marks = sorted(set(PROVENANCE_MARK_RE.findall(note_text)))

    note_record = {
        "target": dict(dest["target"]),
        "paragraphs": paragraphs,
        "text": "\n\n".join(paragraphs),
        "placement": placement,
        "short_summary": short_summary,
        "source_url": source_url,
        "basis_marks": marks,
        "updated_at": utc_now_iso(),
    }
    note_record["content_hash"] = compute_why_hash(note_record)

    dest["fit"] = "strong"
    dest["weak_fit_reason"] = ""
    dest["why_this_matters"] = note_record
    dest["why_reviewed"] = False
    dest["why_approved_hash"] = ""
    dest["why_reviewed_at"] = ""
    if isinstance(dest.get("draft"), dict):
        dest["draft"]["draft_reviewed"] = False
        dest["draft"]["draft_approved_hash"] = ""
    dest["status"] = "why_drafted"

    save_backlog(root, slug, backlog)
    print(
        json.dumps(
            {
                "command": "why",
                "idea": idea["id"],
                "destination_key": args.destination_key,
                "fit": "strong",
                "paragraphs": len(paragraphs),
                "placement": placement,
                "why_reviewed": False,
                "content_hash": note_record["content_hash"],
                "status": dest["status"],
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


@_with_backlog_lock
def cmd_approve_why(args):
    slug = require_slug(args.business)
    root = Path(args.root).resolve()
    _, json_path, md_path = backlog_paths(root, slug)
    ensure_private_outputs_ignored(root, [json_path, md_path])

    backlog = load_backlog(root, slug)
    idea = find_idea(backlog, args.idea)
    dest = find_destination(idea, args.destination_key)

    if dest.get("fit") != "strong" or not isinstance(dest.get("why_this_matters"), dict):
        raise ValueError(
            "Cannot approve 'Why this matters' for {0!r}: destination must have a strong-fit write-up first".format(
                args.destination_key
            )
        )
    wtm = dest["why_this_matters"]
    if wtm.get("target") != dest.get("target"):
        raise ValueError("Cannot approve 'Why this matters': note target does not match picked destination target")

    validate_why_text(
        "\n\n".join(wtm.get("paragraphs") or []),
        idea.get("url") or idea.get("canonical_url") or "",
        idea.get("excerpt") or "",
    )
    current_hash = compute_why_hash(wtm)
    wtm["content_hash"] = current_hash
    dest["why_reviewed"] = True
    dest["why_approved_hash"] = current_hash
    dest["why_reviewed_at"] = utc_now_iso()
    dest["status"] = "why_approved"

    save_backlog(root, slug, backlog)
    print(
        json.dumps(
            {
                "command": "approve-why",
                "idea": idea["id"],
                "destination_key": args.destination_key,
                "why_reviewed": True,
                "why_approved_hash": current_hash,
                "status": dest["status"],
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


@_with_backlog_lock
def cmd_save_draft(args):
    slug = require_slug(args.business)
    root = Path(args.root).resolve()
    base, json_path, md_path = backlog_paths(root, slug)

    backlog = load_backlog(root, slug)
    idea = find_idea(backlog, args.idea)
    dest = find_destination(idea, args.destination_key)

    if dest.get("fit") != "strong" or not isinstance(dest.get("why_this_matters"), dict):
        raise ValueError("Refusing to save draft: destination requires a strong-fit 'Why this matters' note")
    wtm = dest["why_this_matters"]
    if wtm.get("target") != dest.get("target"):
        raise ValueError("Refusing to save draft: note target does not match picked destination target")
    current_why_hash = compute_why_hash(wtm)
    if not dest.get("why_reviewed") or dest.get("why_approved_hash") != current_why_hash:
        raise ValueError(
            "Refusing to save draft before human review of the current 'Why this matters' note (run approve-why)"
        )

    draft_in = json.loads(Path(args.draft).read_text(encoding="utf-8"))
    if not isinstance(draft_in, dict):
        raise ValueError("--draft file must be a JSON object")

    title = str(draft_in.get("title") or "").strip()
    if not title:
        raise ValueError("Draft title is required")

    config = load_local_config(root, slug)
    dest_cfg = (config.get("destinations") or {}).get(args.destination_key) or {}
    author = str(draft_in.get("author") or dest_cfg.get("shopify_author") or "").strip()
    outline = draft_in.get("outline") or []
    tags = draft_in.get("tags")

    note_summary = str(wtm.get("short_summary") or "").strip()
    draft_summary = str(draft_in.get("summary") or "").strip()
    if note_summary and draft_summary and draft_summary != note_summary:
        raise ValueError(
            "Draft summary differs from the approved 'Why this matters' short_summary; update via 'why' and re-approve"
        )
    summary = note_summary or draft_summary

    final_md, final_html = compose_draft_bodies(
        wtm,
        body_markdown=draft_in.get("body_markdown") or "",
        body_html=draft_in.get("body_html") or "",
    )

    cms = dest["cms"]
    target = dest["target"]
    if cms == "shopify":
        build_article_create_payload(
            blog_id=target["blog_id"],
            title=title,
            author=author,
            body=final_html,
            summary=summary,
            tags=tags,
            is_published=False,
            publish_date=None,
        )
    elif cms == "wordpress":
        build_post_draft_payload(
            title=title,
            content=final_html,
            excerpt=summary,
            status="draft",
            tags=tags,
        )

    draft_json_path, draft_md_path = draft_file_paths(root, slug, idea["id"], args.destination_key)
    ensure_private_outputs_ignored(root, [json_path, md_path, draft_json_path, draft_md_path])

    draft_doc = {
        "schema_version": 1,
        "business": slug,
        "idea_id": idea["id"],
        "destination_key": args.destination_key,
        "cms": cms,
        "target": dict(target),
        "title": title,
        "author": author,
        "summary": summary,
        "tags": tags,
        "placement": wtm.get("placement", "intro"),
        "why_hash": current_why_hash,
        "outline": outline,
        "body_markdown": final_md,
        "body_html": final_html,
        "source_url": idea.get("url") or idea.get("canonical_url") or "",
        "updated_at": utc_now_iso(),
    }
    draft_hash = compute_draft_hash(draft_doc)
    draft_doc["content_hash"] = draft_hash

    write_private_json(root, base, draft_json_path, draft_doc)
    write_private_text(root, base, draft_md_path, render_draft_review_markdown(draft_doc))

    rel_json = draft_json_path.relative_to(base).as_posix()
    rel_md = draft_md_path.relative_to(base).as_posix()
    dest["draft"] = {
        "path": rel_json,
        "markdown_path": rel_md,
        "title": title,
        "author": author,
        "tags": tags,
        "summary": summary,
        "why_hash": current_why_hash,
        "content_hash": draft_hash,
        "target": dict(target),
        "draft_reviewed": False,
        "draft_approved_hash": "",
        "draft_reviewed_at": "",
        "updated_at": draft_doc["updated_at"],
    }
    dest["status"] = "draft_ready"
    save_backlog(root, slug, backlog)

    print(
        json.dumps(
            {
                "command": "save-draft",
                "idea": idea["id"],
                "destination_key": args.destination_key,
                "draft_path": "brands/{0}/blog/{1}".format(slug, rel_json),
                "content_hash": draft_hash,
                "draft_reviewed": False,
                "status": dest["status"],
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


@_with_backlog_lock
def cmd_approve_draft(args):
    slug = require_slug(args.business)
    root = Path(args.root).resolve()
    base, json_path, md_path = backlog_paths(root, slug)

    backlog = load_backlog(root, slug)
    idea = find_idea(backlog, args.idea)
    dest = find_destination(idea, args.destination_key)

    if dest.get("fit") != "strong" or not isinstance(dest.get("why_this_matters"), dict):
        raise ValueError("Cannot approve draft: destination has no strong-fit 'Why this matters' note")
    wtm = dest["why_this_matters"]
    current_why_hash = compute_why_hash(wtm)
    if wtm.get("target") != dest.get("target") or not dest.get("why_reviewed") or dest.get("why_approved_hash") != current_why_hash:
        raise ValueError("Cannot approve draft: 'Why this matters' is not currently approved for this target")

    draft_meta = dest.get("draft")
    if not isinstance(draft_meta, dict) or not draft_meta.get("path"):
        raise ValueError("Cannot approve draft: no saved draft found (run save-draft first)")

    draft_json_path = base / draft_meta["path"]
    draft_md_path = base / draft_meta.get("markdown_path", "") if draft_meta.get("markdown_path") else None
    paths_to_check = [json_path, md_path, draft_json_path]
    if draft_md_path is not None:
        paths_to_check.append(draft_md_path)
    ensure_private_outputs_ignored(root, paths_to_check)

    if not draft_json_path.is_file():
        raise ValueError("Draft file missing on disk: {0}".format(draft_meta["path"]))
    draft_doc = json.loads(draft_json_path.read_text(encoding="utf-8"))

    if draft_doc.get("why_hash") != current_why_hash:
        raise ValueError("Cannot approve draft: draft predates the latest 'Why this matters' note; re-run save-draft")
    if draft_doc.get("target") != dest.get("target"):
        raise ValueError("Cannot approve draft: draft target does not match picked destination target")

    verify_draft_review_markdown(base, draft_meta, draft_doc)

    current_draft_hash = compute_draft_hash(draft_doc)
    if current_draft_hash != draft_meta.get("content_hash"):
        raise ValueError("Cannot approve draft: on-disk draft changed since save-draft; re-run save-draft")

    draft_meta["draft_reviewed"] = True
    draft_meta["draft_approved_hash"] = current_draft_hash
    draft_meta["draft_reviewed_at"] = utc_now_iso()
    dest["status"] = "draft_approved"
    save_backlog(root, slug, backlog)

    print(
        json.dumps(
            {
                "command": "approve-draft",
                "idea": idea["id"],
                "destination_key": args.destination_key,
                "draft_reviewed": True,
                "draft_approved_hash": current_draft_hash,
                "status": dest["status"],
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


def cmd_validate(args):
    slug = require_slug(args.business)
    root = Path(args.root).resolve()
    backlog = load_backlog(root, slug)

    results = []
    if args.idea:
        idea = find_idea(backlog, args.idea)
        keys = [args.destination_key] if args.destination_key else sorted((idea.get("destinations") or {}).keys())
        if not keys:
            results.append({"idea": idea["id"], "destination_key": "", "ok": False, "errors": ["No destination picked"], "warnings": []})
        for key in keys:
            rep = validate_destination_state(root, slug, idea, key, require_draft=args.require_draft)
            results.append({"idea": idea["id"], "destination_key": key, **rep})
    else:
        for idea in backlog.get("ideas") or []:
            for key in sorted((idea.get("destinations") or {}).keys()):
                rep = validate_destination_state(root, slug, idea, key, require_draft=args.require_draft)
                results.append({"idea": idea["id"], "destination_key": key, **rep})

    ok = all(r["ok"] for r in results) if results else False
    report = {"command": "validate", "business": slug, "ok": ok, "results": results}
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if ok else 1


def publish_destination(
    *,
    root,
    slug,
    idea_id,
    destination_key,
    approve_publish=False,
    allow_publish_value="",
    dry_run=False,
    shop_domain="",
    blog_id="",
    site_url="",
    api_version="",
    shopify_access_token="",
    wordpress_username="",
    wordpress_app_password="",
    opener=None,
):
    """Sole operator-facing CMS write dispatcher enforcing privacy, approval, target, and publish gates."""
    slug = require_slug(slug)
    root_path = Path(root).resolve()
    base, json_path, md_path = backlog_paths(root_path, slug)

    backlog = load_backlog(root_path, slug)
    idea = find_idea(backlog, idea_id)
    dest = find_destination(idea, destination_key)

    draft_meta = dest.get("draft") or {}
    lock_path = base / ".backlog.lock"
    paths_to_check = [json_path, md_path, lock_path]
    if draft_meta.get("path"):
        paths_to_check.append(base / draft_meta["path"])
    if draft_meta.get("markdown_path"):
        paths_to_check.append(base / draft_meta["markdown_path"])
    ensure_private_outputs_ignored(root_path, paths_to_check)
    if lock_path.exists() and not lock_path.is_file():
        raise ValueError(
            "Refusing to write or publish: lock path is not a regular file: {0}".format(
                lock_path.relative_to(root_path).as_posix()
            )
        )

    report = validate_destination_state(
        root_path, slug, idea, destination_key, require_draft=True, include_draft_doc=True
    )
    if not report["ok"]:
        raise ValidationFailed(report)
    validated_draft_doc = report.pop("_validated_draft", None)
    validated_draft_hash = report.pop("_validated_draft_hash", "")

    config = load_local_config(root_path, slug)
    cms = dest["cms"]
    persisted_target = dest["target"]

    # Check if caller/config/env resolves a target that disagrees with the picked target.
    dest_cfg = (config.get("destinations") or {}).get(destination_key) or {}
    if cms == "shopify":
        cand_shop = (
            shop_domain
            or dest_cfg.get("shopify_shop_domain")
            or os.environ.get("SHOPIFY_SHOP_DOMAIN", "")
            or persisted_target["shop_domain"]
        )
        cand_blog = (
            blog_id
            or dest_cfg.get("shopify_blog_id")
            or os.environ.get("SHOPIFY_BLOG_ID", "")
            or persisted_target["blog_id"]
        )
        resolved_target = {
            "cms": "shopify",
            "shop_domain": normalize_shopify_shop_domain(cand_shop),
            "blog_id": normalize_shopify_blog_id(cand_blog),
        }
    else:
        cand_site = (
            site_url
            or dest_cfg.get("wordpress_site_url")
            or os.environ.get("WORDPRESS_SITE_URL", "")
            or persisted_target["site_url"]
        )
        resolved_target = {
            "cms": "wordpress",
            "site_url": normalize_wordpress_site_url(cand_site),
        }

    if resolved_target != persisted_target:
        raise ValueError(
            "Refusing to publish: resolved target {0} does not match picked destination target {1}. "
            "Re-pick the new destination and author/approve a site-specific note first.".format(
                json.dumps(resolved_target, sort_keys=True),
                json.dumps(persisted_target, sort_keys=True),
            )
        )

    if not isinstance(validated_draft_doc, dict):
        raise ValueError("Refusing to publish: validated draft snapshot unavailable")
    draft_doc = validated_draft_doc

    if cms == "shopify":
        version = normalize_shopify_api_version(
            api_version
            or dest_cfg.get("shopify_api_version")
            or os.environ.get("SHOPIFY_API_VERSION", "")
            or DEFAULT_API_VERSION
        )
        result = create_shopify_draft(
            shop_domain=persisted_target["shop_domain"],
            blog_id=persisted_target["blog_id"],
            title=draft_doc["title"],
            author=draft_doc["author"],
            body=draft_doc["body_html"],
            summary=draft_doc.get("summary", ""),
            tags=draft_doc.get("tags"),
            api_version=version,
            access_token=shopify_access_token,
            approve_publish=approve_publish,
            allow_publish_value=allow_publish_value,
            dry_run=dry_run,
            opener=opener,
        )
    else:
        result = create_wordpress_draft(
            site_url=persisted_target["site_url"],
            title=draft_doc["title"],
            content=draft_doc["body_html"],
            excerpt=draft_doc.get("summary", ""),
            tags=draft_doc.get("tags"),
            username=wordpress_username,
            app_password=wordpress_app_password,
            approve_publish=approve_publish,
            allow_publish_value=allow_publish_value,
            dry_run=dry_run,
            opener=opener,
        )

    if not dry_run:
        # Hold the per-business backlog lock across reload-check-save (never across
        # the outbound CMS HTTP request) so concurrent local edits serialize cleanly.
        with backlog_lock(root_path, slug):
            fresh_backlog = load_backlog(root_path, slug)
            try:
                fresh_idea = find_idea(fresh_backlog, idea_id)
                fresh_dest = find_destination(fresh_idea, destination_key)
            except ValueError:
                fresh_dest = None

            same_revision = (
                isinstance(fresh_dest, dict)
                and fresh_dest.get("fit") == "strong"
                and fresh_dest.get("target") == persisted_target
                and isinstance(fresh_dest.get("draft"), dict)
                and fresh_dest["draft"].get("content_hash") == validated_draft_hash
                and fresh_dest["draft"].get("draft_reviewed") is True
                and fresh_dest["draft"].get("draft_approved_hash") == validated_draft_hash
            )
            if same_revision:
                fresh_dest["cms_draft"] = {
                    "cms": cms,
                    "remote_id": result.get("remote_id", ""),
                    "remote_url": result.get("remote_url") or result.get("handle", ""),
                    "status": "draft",
                    "target": dict(persisted_target),
                    "pushed_at": utc_now_iso(),
                }
                fresh_dest["status"] = "draft_pushed"
                save_backlog(root_path, slug, fresh_backlog)
            else:
                result["local_state_changed_during_publish"] = True

    return result


def cmd_publish(args, opener=None):
    result = publish_destination(
        root=args.root,
        slug=args.business,
        idea_id=args.idea,
        destination_key=args.destination_key,
        approve_publish=args.approve_publish,
        allow_publish_value=os.environ.get(PUBLISH_ALLOW_ENV, ""),
        dry_run=args.dry_run,
        shop_domain=args.shop_domain or "",
        blog_id=args.blog_id or "",
        site_url=args.site_url or "",
        api_version=args.api_version or "",
        shopify_access_token=os.environ.get("SHOPIFY_ACCESS_TOKEN", ""),
        wordpress_username=os.environ.get("WORDPRESS_USERNAME", ""),
        wordpress_app_password=os.environ.get("WORDPRESS_APP_PASSWORD", ""),
        opener=opener,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


def add_common(subparser):
    subparser.add_argument("--business", required=True, help="Lowercase business slug under brands/")
    subparser.add_argument("--root", type=Path, default=REPO_ROOT, help="Repository root containing brands/")


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_pull = sub.add_parser("pull", help="Pull bookmarks and highlights from Raindrop (or --input JSON)")
    add_common(p_pull)
    p_pull.add_argument("--collection", type=int, default=None, help="Raindrop collection ID (default 0 = all non-Trash)")
    p_pull.add_argument("--tag", default=None, help="Raindrop tag filter, e.g. blog-ideas")
    p_pull.add_argument("--input", type=Path, default=None, help="Offline JSON bookmark export (skips Raindrop network)")
    p_pull.add_argument("--expected-site", default="", help="Optional Site check against brand.md")
    p_pull.set_defaults(func=cmd_pull)

    p_ctx = sub.add_parser("context", help="Load brand.md, optional catalog.md, and Event Minder context for clustering")
    add_common(p_ctx)
    p_ctx.add_argument("--as-of", default="", help="Reference YYYY-MM-DD date for active vs past events (default today)")
    p_ctx.add_argument("--expected-site", default="", help="Optional Site check against brand.md")
    p_ctx.set_defaults(func=cmd_context)

    p_cluster = sub.add_parser("cluster", help="Record a brand/event-grounded cluster theme and angle on an idea")
    add_common(p_cluster)
    p_cluster.add_argument("--idea", required=True, help="Idea ID in backlog.json")
    p_cluster.add_argument("--theme", required=True)
    p_cluster.add_argument("--angle", required=True)
    p_cluster.add_argument("--basis", required=True, help="Provenance basis including [site: ...], [owner], [guess], or [unknown]")
    p_cluster.add_argument("--event", action="append", default=[], help="Active Event Minder event ID (repeatable)")
    p_cluster.add_argument("--as-of", default="", help="Reference YYYY-MM-DD date for active event check")
    p_cluster.set_defaults(func=cmd_cluster)

    p_pick = sub.add_parser("pick", help="Record human selection of an idea and concrete destination target")
    add_common(p_pick)
    p_pick.add_argument("--idea", required=True)
    p_pick.add_argument("--cms", required=True, choices=("shopify", "wordpress"))
    p_pick.add_argument("--destination", required=True, help="Destination site slug, e.g. main-store")
    p_pick.add_argument("--label", default="", help="Human-readable destination label")
    p_pick.add_argument("--shop-domain", default="", help="Shopify store hostname (non-secret)")
    p_pick.add_argument("--blog-id", default="", help="Shopify Blog GID gid://shopify/Blog/<digits>")
    p_pick.add_argument("--site-url", default="", help="WordPress HTTPS base URL")
    p_pick.add_argument("--expected-site", default="", help="Optional Site check against brand.md")
    p_pick.set_defaults(func=cmd_pick)

    p_why = sub.add_parser("why", help="Store destination-specific 'Why this matters' note or flag weak fit")
    add_common(p_why)
    p_why.add_argument("--idea", required=True)
    p_why.add_argument("--destination-key", required=True, help="Picked key such as shopify:main-store")
    p_why.add_argument("--fit", required=True, choices=("strong", "weak"))
    p_why.add_argument("--file", type=Path, default=None, help="Markdown or JSON file with 2-3 paragraph note")
    p_why.add_argument("--text", default="", help="Inline 2-3 paragraph note text")
    p_why.add_argument("--reason", default="", help="Required reason when --fit weak")
    p_why.add_argument("--placement", default=None, choices=("intro", "editors_note"))
    p_why.add_argument("--short-summary", default="", help="Optional short summary for Shopify summary / WP excerpt")
    p_why.set_defaults(func=cmd_why)

    p_app_why = sub.add_parser("approve-why", help="Record human review approval of the current 'Why this matters' note")
    add_common(p_app_why)
    p_app_why.add_argument("--idea", required=True)
    p_app_why.add_argument("--destination-key", required=True)
    p_app_why.set_defaults(func=cmd_approve_why)

    p_draft = sub.add_parser("save-draft", help="Save local outline/article draft embedding the approved note")
    add_common(p_draft)
    p_draft.add_argument("--idea", required=True)
    p_draft.add_argument("--destination-key", required=True)
    p_draft.add_argument("--draft", type=Path, required=True, help="JSON draft payload")
    p_draft.set_defaults(func=cmd_save_draft)

    p_app_draft = sub.add_parser("approve-draft", help="Record human review approval of the current rendered draft")
    add_common(p_app_draft)
    p_app_draft.add_argument("--idea", required=True)
    p_app_draft.add_argument("--destination-key", required=True)
    p_app_draft.set_defaults(func=cmd_approve_draft)

    p_val = sub.add_parser("validate", help="Validate picked destination entries and drafts")
    add_common(p_val)
    p_val.add_argument("--idea", default="")
    p_val.add_argument("--destination-key", default="")
    p_val.add_argument("--require-draft", action="store_true")
    p_val.set_defaults(func=cmd_validate)

    p_pub = sub.add_parser("publish", help="Push an approved unpublished draft to Shopify or WordPress")
    add_common(p_pub)
    p_pub.add_argument("--idea", required=True)
    p_pub.add_argument("--destination-key", required=True)
    p_pub.add_argument("--dry-run", action="store_true", help="Print draft payload without contacting CMS")
    p_pub.add_argument("--approve-publish", action="store_true", help="Required alongside BLOG_DRAFT_ALLOW_PUBLISH=1")
    p_pub.add_argument("--shop-domain", default="", help="Optional explicit verification against picked shop_domain")
    p_pub.add_argument("--blog-id", default="", help="Optional explicit verification against picked blog_id")
    p_pub.add_argument("--site-url", default="", help="Optional explicit verification against picked site_url")
    p_pub.add_argument("--api-version", default="", help="Shopify Admin GraphQL API version (default 2025-10)")
    p_pub.set_defaults(func=cmd_publish)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "why":
        args.placement_explicit = args.placement is not None
        if args.placement is None:
            args.placement = "intro"
    try:
        code = args.func(args) or 0
    except ValidationFailed as exc:
        print(json.dumps(exc.report, indent=2, ensure_ascii=False))
        return 1
    except (PublishGateRefused, ValueError, RuntimeError, OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
        parser.exit(1, "{0} failed: {1}\n".format(args.command, exc))
    return code


if __name__ == "__main__":
    sys.exit(main())
