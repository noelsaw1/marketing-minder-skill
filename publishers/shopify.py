"""Phase 1 Shopify Admin GraphQL unpublished article draft writer.

Internal library module invoked by scripts/raindrop_ideas.py publish so all
operator writes pass through human pick, review, and destination binding.
"""

import json
import urllib.error
import urllib.request

from publishers import (
    normalize_shopify_api_version,
    normalize_shopify_blog_id,
    normalize_shopify_shop_domain,
    redact_secrets,
    require_publish_gate,
)

DEFAULT_API_VERSION = "2025-10"

ARTICLE_CREATE_MUTATION = """mutation ArticleCreate($article: ArticleCreateInput!) {
  articleCreate(article: $article) {
    article {
      id
      title
      handle
      isPublished
    }
    userErrors {
      code
      field
      message
    }
  }
}"""


def build_article_create_payload(
    *,
    blog_id,
    title,
    author,
    body,
    summary="",
    tags=None,
    is_published=False,
    publish_date=None,
):
    """Build and validate a draft-only Shopify Admin GraphQL articleCreate payload."""
    normalized_blog_id = normalize_shopify_blog_id(blog_id)
    if is_published is not False:
        raise ValueError("Shopify publisher creates unpublished drafts only (isPublished must be False)")
    if publish_date not in (None, ""):
        raise ValueError("Scheduling publishDate is out of scope for v1; leave publishDate unset")

    if not isinstance(title, str) or not title.strip():
        raise ValueError("Shopify article title is required")
    if not isinstance(author, str) or not author.strip():
        raise ValueError("Shopify article author name is required")
    if not isinstance(body, str) or not body.strip():
        raise ValueError("Shopify article body is required")

    article_input = {
        "blogId": normalized_blog_id,
        "title": title.strip(),
        "author": {"name": author.strip()},
        "body": body.strip(),
        "isPublished": False,
    }

    if summary is not None and str(summary).strip():
        if not isinstance(summary, str):
            raise ValueError("Shopify article summary must be a string")
        article_input["summary"] = summary.strip()

    if tags is not None:
        if not isinstance(tags, list):
            raise ValueError("Shopify article tags must be a list of non-empty strings")
        cleaned_tags = []
        for tag in tags:
            if isinstance(tag, bool) or not isinstance(tag, str) or not tag.strip():
                raise ValueError("Each Shopify tag must be a non-empty string")
            cleaned_tags.append(tag.strip())
        if cleaned_tags:
            article_input["tags"] = cleaned_tags

    return {
        "query": ARTICLE_CREATE_MUTATION,
        "variables": {"article": article_input},
    }


def create_shopify_draft(
    *,
    shop_domain,
    blog_id,
    title,
    author,
    body,
    summary="",
    tags=None,
    api_version=DEFAULT_API_VERSION,
    access_token="",
    approve_publish=False,
    allow_publish_value="",
    dry_run=False,
    opener=None,
    timeout=30,
):
    """Create an unpublished Shopify blog article draft (isPublished: false)."""
    host = normalize_shopify_shop_domain(shop_domain)
    version = normalize_shopify_api_version(api_version or DEFAULT_API_VERSION)
    payload = build_article_create_payload(
        blog_id=blog_id,
        title=title,
        author=author,
        body=body,
        summary=summary,
        tags=tags,
        is_published=False,
        publish_date=None,
    )
    endpoint = "https://{0}/admin/api/{1}/graphql.json".format(host, version)

    gate_mode = require_publish_gate(approve_publish, allow_publish_value, dry_run=dry_run)
    if gate_mode == "dry_run":
        return {
            "dry_run": True,
            "published": False,
            "status": "draft",
            "cms": "shopify",
            "endpoint": endpoint,
            "payload": payload,
        }

    token = (access_token or "").strip()
    if not token:
        raise ValueError("SHOPIFY_ACCESS_TOKEN is not set")

    secrets = [token]
    raw_body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        endpoint,
        data=raw_body,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "X-Shopify-Access-Token": token,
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
            "Shopify articleCreate HTTP {0}: {1}".format(exc.code, detail[:400])
        ) from None
    except Exception as exc:
        raise RuntimeError(
            "Shopify articleCreate request failed: {0}".format(redact_secrets(exc, secrets))
        ) from None

    if status_code is not None and not (200 <= int(status_code) < 300):
        raise RuntimeError(
            "Shopify articleCreate unexpected HTTP {0}: {1}".format(
                status_code, redact_secrets(body_text, secrets)[:400]
            )
        )

    try:
        parsed = json.loads(body_text)
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            "Shopify articleCreate returned invalid JSON: {0}".format(
                redact_secrets(exc, secrets)
            )
        ) from None

    if not isinstance(parsed, dict):
        raise RuntimeError("Shopify articleCreate returned a non-object JSON payload")

    if parsed.get("errors"):
        msg = redact_secrets(json.dumps(parsed["errors"], ensure_ascii=False), secrets)
        raise RuntimeError("Shopify GraphQL errors: {0}".format(msg[:500]))

    create_data = (parsed.get("data") or {}).get("articleCreate")
    if not isinstance(create_data, dict):
        raise RuntimeError("Shopify response missing data.articleCreate")

    user_errors = create_data.get("userErrors") or []
    if user_errors:
        msg = redact_secrets(json.dumps(user_errors, ensure_ascii=False), secrets)
        raise RuntimeError("Shopify articleCreate userErrors: {0}".format(msg[:500]))

    article = create_data.get("article")
    if not isinstance(article, dict) or not article.get("id"):
        raise RuntimeError("Shopify articleCreate succeeded without an article id")
    if article.get("isPublished") is not False:
        safe_pub = redact_secrets(repr(article.get("isPublished")), secrets)
        raise RuntimeError(
            "Shopify articleCreate returned unexpected isPublished={0}; refusing to record draft".format(
                safe_pub[:200]
            )
        )

    return {
        "dry_run": False,
        "published": False,
        "status": "draft",
        "cms": "shopify",
        "endpoint": endpoint,
        "remote_id": str(article["id"]),
        "handle": str(article.get("handle") or ""),
        "title": str(article.get("title") or title.strip()),
        "is_published": False,
    }
