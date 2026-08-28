#!/usr/bin/env python3
"""Resolve one public WeChat Channels sph link and verify its H.264 media URL."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


ENDPOINT = "https://v.mtotech.com/api/resolve"
SHARE_PATH_RE = re.compile(r"^/sph/[A-Za-z0-9_-]+/?$")
USER_AGENT = "Codex-Weixin-Sph-Resolver/1.0"


class ResolverError(RuntimeError):
    pass


def fetch_json(share_url: str, timeout: float) -> dict[str, Any]:
    body = json.dumps({"url": share_url}, separators=(",", ":")).encode("utf-8")
    request = Request(
        ENDPOINT,
        data=body,
        method="POST",
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": USER_AGENT,
        },
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            raw = response.read().decode("utf-8", errors="replace")
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:1000]
        raise ResolverError(f"resolver HTTP {exc.code}: {detail}") from exc
    except (URLError, TimeoutError) as exc:
        raise ResolverError(f"resolver network error: {exc}") from exc

    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ResolverError(f"resolver returned non-JSON data: {raw[:300]}") from exc

    if not isinstance(payload, dict) or not payload.get("ok"):
        message = payload.get("error") if isinstance(payload, dict) else None
        raise ResolverError(str(message or "resolver did not return a successful result"))
    data = payload.get("data")
    if not isinstance(data, dict):
        raise ResolverError("resolver response is missing data")
    if not data.get("h264_url") and not data.get("h265_url"):
        raise ResolverError("resolver response contains no media URL")
    return data


def verify_media(media_url: str, timeout: float) -> dict[str, Any]:
    request = Request(
        media_url,
        method="GET",
        headers={
            "Accept": "video/*,*/*;q=0.8",
            "Range": "bytes=0-1023",
            "User-Agent": USER_AGENT,
        },
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            prefix = response.read(32)
            headers = response.headers
            status = getattr(response, "status", None)
            final_url = response.geturl()
    except HTTPError as exc:
        raise ResolverError(f"media verification HTTP {exc.code}") from exc
    except (URLError, TimeoutError) as exc:
        raise ResolverError(f"media verification network error: {exc}") from exc

    content_type = headers.get("Content-Type", "")
    if "video/" not in content_type.lower() and b"ftyp" not in prefix:
        raise ResolverError(f"media verification returned unexpected content type: {content_type or 'unknown'}")
    content_range = headers.get("Content-Range", "")
    total_size_match = re.search(r"/(\d+)$", content_range)
    return {
        "ok": True,
        "status": status,
        "content_type": content_type,
        "content_length": headers.get("Content-Length", ""),
        "content_range": content_range,
        "total_size": int(total_size_match.group(1)) if total_size_match else None,
        "accept_ranges": headers.get("Accept-Ranges", ""),
        "final_url": final_url,
    }


def build_result(share_url: str, data: dict[str, Any], verification: dict[str, Any] | None) -> dict[str, Any]:
    scene_info = data.get("scene_info", {})
    expired_time = scene_info.get("expiredTime") if isinstance(scene_info, dict) else None
    expires_at = None
    if isinstance(expired_time, (int, float)):
        expires_at = dt.datetime.fromtimestamp(expired_time, dt.timezone.utc).isoformat()
    return {
        "ok": True,
        "resolver": ENDPOINT,
        "resolved_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "share_url": share_url,
        "author": data.get("author", ""),
        "description": data.get("description", ""),
        "media_type": data.get("media_type"),
        "created_at": data.get("created_at"),
        "cover_url": data.get("cover_url", ""),
        "h264_url": data.get("h264_url", ""),
        "h265_url": data.get("h265_url", ""),
        "stats": data.get("stats", {}),
        "scene_info": scene_info,
        "expires_at": expires_at,
        "verification": verification,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="public https://weixin.qq.com/sph/... share link")
    parser.add_argument("--timeout", type=float, default=30.0, help="network timeout in seconds")
    parser.add_argument("--no-verify", action="store_true", help="skip media byte-range verification")
    args = parser.parse_args()

    share_url = args.url.strip()
    parsed = urlparse(share_url)
    if parsed.scheme != "https" or parsed.hostname != "weixin.qq.com" or not SHARE_PATH_RE.fullmatch(parsed.path):
        parser.error("URL must match https://weixin.qq.com/sph/<share-id>")

    try:
        data = fetch_json(share_url, args.timeout)
        media_url = str(data.get("h264_url") or data.get("h265_url") or "")
        verification = None if args.no_verify else verify_media(media_url, args.timeout)
        print(json.dumps(build_result(share_url, data, verification), ensure_ascii=False, indent=2))
        return 0
    except ResolverError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
