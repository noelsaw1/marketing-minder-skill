"""Draft-only CMS publisher helpers for Marketing Minder blog workflows."""

import base64
import re
from urllib.parse import urlparse

PUBLISH_ALLOW_ENV = "BLOG_DRAFT_ALLOW_PUBLISH"
SHOPIFY_BLOG_GID_RE = re.compile(r"^gid://shopify/Blog/\d+$")
SHOP_DOMAIN_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+$")
API_VERSION_RE = re.compile(r"^\d{4}-\d{2}$")


class PublishGateRefused(ValueError):
    """Raised when a CMS write is attempted without both explicit publish gates."""


def require_publish_gate(approve_publish, allow_publish_value, dry_run=False):
    """Enforce the dual publish gate before any outbound CMS write.

    Returns "dry_run" when dry_run is True (no network call allowed),
    returns "live_draft" when both approve_publish is True and
    allow_publish_value == "1", and otherwise raises PublishGateRefused.
    """
    if dry_run:
        return "dry_run"
    if approve_publish is True and str(allow_publish_value or "").strip() == "1":
        return "live_draft"
    raise PublishGateRefused(
        "Refusing to contact CMS. Pass --approve-publish and set "
        "{0}=1 (or pass --dry-run to inspect the draft payload). "
        "This command creates unpublished drafts only.".format(PUBLISH_ALLOW_ENV)
    )


def redact_secrets(text, secrets):
    """Remove secret strings and derived Basic auth encodings from error text."""
    cleaned = str(text)
    for secret in secrets or ():
        if not secret:
            continue
        s = str(secret)
        if len(s) >= 2:
            cleaned = cleaned.replace(s, "[REDACTED]")
    return cleaned


def build_basic_auth_header(username, app_password):
    """Return (header_value, encoded_token) for HTTP Basic Auth."""
    raw = "{0}:{1}".format(username, app_password).encode("utf-8")
    encoded = base64.b64encode(raw).decode("ascii")
    return "Basic {0}".format(encoded), encoded


def normalize_shopify_shop_domain(shop_domain):
    """Validate and normalize a Shopify store hostname without scheme or path."""
    if not isinstance(shop_domain, str) or not shop_domain.strip():
        raise ValueError("Shopify shop_domain is required")
    value = shop_domain.strip()
    if "://" in value:
        parsed = urlparse(value)
        if parsed.scheme.lower() != "https" or not parsed.hostname:
            raise ValueError("Shopify shop_domain must be a valid HTTPS hostname")
        if parsed.path not in ("", "/") or parsed.query or parsed.fragment or parsed.username or parsed.password:
            raise ValueError("Shopify shop_domain must not include a path, query, or credentials")
        host = parsed.hostname.lower()
    else:
        if "/" in value or "@" in value or "?" in value or "#" in value or ":" in value:
            raise ValueError("Shopify shop_domain must be a bare hostname, e.g. store.myshopify.com")
        host = value.lower()
    if SHOP_DOMAIN_RE.fullmatch(host) is None:
        raise ValueError("Invalid Shopify shop_domain: {0!r}".format(shop_domain))
    return host


def normalize_shopify_blog_id(blog_id):
    """Validate a Shopify Admin GraphQL Blog GID (gid://shopify/Blog/<digits>)."""
    if not isinstance(blog_id, str) or SHOPIFY_BLOG_GID_RE.fullmatch(blog_id.strip()) is None:
        raise ValueError("Shopify blog_id must match gid://shopify/Blog/<digits>")
    return blog_id.strip()


def normalize_shopify_api_version(api_version):
    """Validate a Shopify Admin GraphQL API version such as 2025-10."""
    if not isinstance(api_version, str) or API_VERSION_RE.fullmatch(api_version.strip()) is None:
        raise ValueError("Shopify api_version must look like YYYY-MM, e.g. 2025-10")
    return api_version.strip()


def normalize_wordpress_site_url(site_url):
    """Validate and normalize an HTTPS WordPress base URL without credentials."""
    if not isinstance(site_url, str) or not site_url.strip():
        raise ValueError("WordPress site_url is required")
    parsed = urlparse(site_url.strip())
    if parsed.scheme.lower() != "https":
        raise ValueError("WordPress site_url must use https://")
    if not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("WordPress site_url must be a valid HTTPS URL without embedded credentials")
    if parsed.query or parsed.fragment:
        raise ValueError("WordPress site_url must not contain query parameters or fragments")
    netloc = parsed.hostname.lower()
    if parsed.port is not None:
        netloc = "{0}:{1}".format(netloc, parsed.port)
    path = parsed.path.rstrip("/")
    return "https://{0}{1}".format(netloc, path)
