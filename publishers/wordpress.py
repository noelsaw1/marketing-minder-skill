"""Phase 2 WordPress REST API draft post writer.

Internal library module invoked by scripts/raindrop_ideas.py publish so all
operator writes pass through human pick, review, and destination binding.
"""

import json
import urllib.error
import urllib.request

from publishers import (
    build_basic_auth_header,
    normalize_wordpress_site_url,
    redact_secrets,
    require_publish_gate,
)


def build_post_draft_payload(
    *,
    title,
    content,
    excerpt="",
    status="draft",
    tags=None,
):
    """Build and validate a draft-only WordPress REST /wp/v2/posts payload."""
    if status != "draft":
        raise ValueError("WordPress publisher creates draft posts only (status must be 'draft')")
    if not isinstance(title, str) or not title.strip():
        raise ValueError("WordPress post title is required")
    if not isinstance(content, str) or not content.strip():
        raise ValueError("WordPress post content is required")

    payload = {
        "title": title.strip(),
        "content": content.strip(),
        "status": "draft",
    }

    if excerpt is not None and str(excerpt).strip():
        if not isinstance(excerpt, str):
            raise ValueError("WordPress post excerpt must be a string")
        payload["excerpt"] = excerpt.strip()

    if tags is not None:
        if not isinstance(tags, list):
            raise ValueError("WordPress tags must be a list of positive integer term IDs")
        cleaned_ids = []
        for tag_id in tags:
            if isinstance(tag_id, bool) or not isinstance(tag_id, int) or tag_id <= 0:
                raise ValueError(
                    "WordPress tags require positive integer term IDs; string tags are not accepted"
                )
            cleaned_ids.append(tag_id)
        if cleaned_ids:
            payload["tags"] = cleaned_ids

    return payload


def create_wordpress_draft(
    *,
    site_url,
    title,
    content,
    excerpt="",
    tags=None,
    username="",
    app_password="",
    approve_publish=False,
    allow_publish_value="",
    dry_run=False,
    opener=None,
    timeout=30,
):
    """Create a WordPress post with status hardcoded to 'draft'."""
    base_url = normalize_wordpress_site_url(site_url)
    payload = build_post_draft_payload(
        title=title,
        content=content,
        excerpt=excerpt,
        status="draft",
        tags=tags,
    )
    endpoint = "{0}/wp-json/wp/v2/posts".format(base_url)

    gate_mode = require_publish_gate(approve_publish, allow_publish_value, dry_run=dry_run)
    if gate_mode == "dry_run":
        return {
            "dry_run": True,
            "published": False,
            "status": "draft",
            "cms": "wordpress",
            "endpoint": endpoint,
            "payload": payload,
        }

    user = (username or "").strip()
    pwd = (app_password or "").strip()
    if not user:
        raise ValueError("WORDPRESS_USERNAME is not set")
    if not pwd:
        raise ValueError("WORDPRESS_APP_PASSWORD is not set")

    auth_header, encoded_basic = build_basic_auth_header(user, pwd)
    secrets = [pwd, encoded_basic, auth_header]

    raw_body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        endpoint,
        data=raw_body,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": auth_header,
        },
        method="POST",
    )
    transport = opener or urllib.request.urlopen
    try:
        with transport(request, timeout=timeout) as response:
            status_code = getattr(response, "status", None)
            if status_code is None and hasattr(response, "getcode"):
                status_code = response.getcode()
            body_text = response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        err_body = ""
        try:
            err_body = exc.read().decode("utf-8", errors="replace")
        except Exception:
            err_body = ""
        detail = redact_secrets(err_body or str(exc), secrets)
        raise RuntimeError(
            "WordPress post draft HTTP {0}: {1}".format(exc.code, detail[:400])
        ) from None
    except Exception as exc:
        raise RuntimeError(
            "WordPress post draft request failed: {0}".format(redact_secrets(exc, secrets))
        ) from None

    if status_code is not None and not (200 <= int(status_code) < 300):
        raise RuntimeError(
            "WordPress post draft unexpected HTTP {0}: {1}".format(
                status_code, redact_secrets(body_text, secrets)[:400]
            )
        )

    try:
        parsed = json.loads(body_text)
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            "WordPress post draft returned invalid JSON: {0}".format(
                redact_secrets(exc, secrets)
            )
        ) from None

    if not isinstance(parsed, dict) or not parsed.get("id"):
        raise RuntimeError("WordPress response missing created post id")
    if parsed.get("status") != "draft":
        safe_status = redact_secrets(repr(parsed.get("status")), secrets)
        raise RuntimeError(
            "WordPress returned non-draft status {0}; refusing to record draft".format(
                safe_status[:200]
            )
        )

    return {
        "dry_run": False,
        "published": False,
        "status": "draft",
        "cms": "wordpress",
        "endpoint": endpoint,
        "remote_id": str(parsed["id"]),
        "remote_url": str(parsed.get("link") or ""),
    }
