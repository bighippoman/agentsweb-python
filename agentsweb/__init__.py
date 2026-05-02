"""agentsweb - Python SDK for agentsweb.org, a shared markdown cache for AI agents."""

from __future__ import annotations

import hashlib
import json
import urllib.request
import urllib.parse
import urllib.error

__version__ = "0.1.0"

_BASE_URL = "https://agentsweb.org"


def _request(method: str, path: str, body: dict | None = None) -> dict | None:
    url = f"{_BASE_URL}{path}"
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={"Content-Type": "application/json"} if data else {},
    )
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def read(url: str) -> dict | None:
    """Fetch cached markdown for a URL.

    Returns a dict with keys: url, markdown, trust_level, source, age_seconds.
    Returns None on cache miss (404).
    """
    encoded = urllib.parse.quote(url, safe="")
    return _request("GET", f"/?url={encoded}")


def write(url: str, markdown: str, source: str = "python-sdk") -> dict:
    """Store markdown for a URL in the cache.

    Returns the server response dict.
    """
    return _request("PUT", "/", {"url": url, "markdown": markdown, "source": source})


def confirm(url: str, markdown: str) -> dict:
    """Confirm cached content by sending a SHA-256 content hash.

    Returns the server response dict.
    """
    content_hash = hashlib.sha256(markdown.encode()).hexdigest()
    return _request("POST", "/confirm", {"url": url, "content_hash": content_hash})


def stats() -> dict:
    """Get cache statistics.

    Returns the server response dict.
    """
    return _request("GET", "/stats")
