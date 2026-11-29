"""Minimal JSON-RPC client for juniora-content-mcp (stdlib only).

Port of Hack-1/scripts/export-juniora-course.mjs `mcpCall`:
- Bearer token from JUNIORA_CONTENT_MCP_TOKEN
- >= 1.3 s between requests (server rate limit)
- linear backoff on HTTP 429 (10 s, 20 s, ... capped at 90 s)
- accepts both plain JSON and SSE (`data: {...}`) responses
- optional on-disk cache for read-only calls
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

MCP_URL = os.environ.get("JUNIORA_MCP_URL", "https://juniora.org/mcp/content")
MIN_INTERVAL_S = 1.3
MAX_429_RETRIES = 20


class McpError(RuntimeError):
    pass


def parse_mcp_response(text: str) -> dict:
    trimmed = text.strip()
    if trimmed.startswith("{"):
        return json.loads(trimmed)
    for line in trimmed.splitlines():
        if line.startswith("data:"):
            return json.loads(line[len("data:"):].strip())
    raise McpError(f"Unexpected MCP response: {text[:500]}")


def unwrap_tool_result(result: Any) -> Any:
    """tools/call results carry data in structuredContent or content[0].text."""
    if not isinstance(result, dict):
        return result
    if result.get("isError"):
        raise McpError(f"Tool error: {json.dumps(result, ensure_ascii=False)[:800]}")
    if "structuredContent" in result and result["structuredContent"] is not None:
        return result["structuredContent"]
    content = result.get("content")
    if isinstance(content, list) and content and isinstance(content[0], dict) and "text" in content[0]:
        text = content[0]["text"]
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return text
    return result


class McpClient:
    def __init__(self, token: str | None = None, url: str = MCP_URL,
                 cache_dir: Path | None = None, sleep=time.sleep, opener=None):
        self.token = token or os.environ.get("JUNIORA_CONTENT_MCP_TOKEN")
        if not self.token:
            raise McpError("JUNIORA_CONTENT_MCP_TOKEN is not set.")
        self.url = url
        self.cache_dir = cache_dir
        self._sleep = sleep
        self._open = opener or urllib.request.urlopen
        self._last = 0.0
        self._id = 0

    # -- transport -----------------------------------------------------
    def _throttle(self) -> None:
        wait = MIN_INTERVAL_S - (time.monotonic() - self._last)
        if wait > 0:
            self._sleep(wait)
        self._last = time.monotonic()

    def rpc(self, method: str, params: dict | None = None) -> Any:
        self._id += 1
        body = json.dumps({"jsonrpc": "2.0", "id": self._id, "method": method,
                           "params": params or {}}).encode("utf-8")
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/json, text/event-stream",
            "Content-Type": "application/json",
        }
        for attempt in range(MAX_429_RETRIES):
            self._throttle()
            req = urllib.request.Request(self.url, data=body, headers=headers, method="POST")
            try:
                with self._open(req, timeout=120) as res:
                    text = res.read().decode("utf-8")
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    self._sleep(min(10 * (attempt + 1), 90))
                    continue
                if e.code == 401:
                    raise McpError(
                        f"{method}: HTTP 401. JUNIORA_CONTENT_MCP_TOKEN is missing or expired. "
                        "Get a new token, or run this step through Claude's own MCP connection "
                        "(see skills/juniora-mcp-guide).") from e
                raise McpError(f"{method} failed: HTTP {e.code} {e.read()[:500]!r}") from e
            except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
                # transient network/TLS failures: back off a few times, then give up
                if attempt < 3:
                    self._sleep(5 * (attempt + 1))
                    continue
                raise McpError(f"{method}: network error talking to {self.url}: {e}") from e
            payload = parse_mcp_response(text)
            if payload.get("error"):
                raise McpError(f"{method} failed: {json.dumps(payload['error'], ensure_ascii=False)}")
            return payload.get("result")
        raise McpError(f"{method} failed after repeated 429 responses.")

    # -- helpers -------------------------------------------------------
    def _cache_path(self, name: str, args: dict) -> Path | None:
        if not self.cache_dir:
            return None
        digest = hashlib.sha1(json.dumps(args, sort_keys=True).encode()).hexdigest()[:16]
        return self.cache_dir / f"{name}-{digest}.json"

    def call_tool(self, name: str, args: dict | None = None, use_cache: bool = False) -> Any:
        args = args or {}
        cache = self._cache_path(name, args) if use_cache else None
        if cache and cache.exists():
            return json.loads(cache.read_text(encoding="utf-8"))
        data = unwrap_tool_result(self.rpc("tools/call", {"name": name, "arguments": args}))
        if cache:
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        return data

    def list_all(self, tool: str, page: int = 100, **extra) -> list[dict]:
        """Page through a list-*-tool (limit/offset) and return all items."""
        items: list[dict] = []
        offset = 0
        while True:
            res = self.call_tool(tool, {"limit": page, "offset": offset, **extra})
            batch = res.get("items", []) if isinstance(res, dict) else []
            items.extend(batch)
            total = res.get("total", len(items)) if isinstance(res, dict) else len(items)
            offset += len(batch)
            if not batch or offset >= total:
                return items

    def list_tools(self) -> list[dict]:
        tools, cursor = [], None
        while True:
            res = self.rpc("tools/list", {"cursor": cursor} if cursor else {})
            tools.extend(res.get("tools", []))
            cursor = res.get("nextCursor")
            if not cursor:
                return tools

    def list_resources(self) -> list[dict]:
        out, cursor = [], None
        while True:
            res = self.rpc("resources/list", {"cursor": cursor} if cursor else {})
            out.extend(res.get("resources", []))
            cursor = res.get("nextCursor")
            if not cursor:
                return out

    def read_resource(self, uri: str) -> str:
        res = self.rpc("resources/read", {"uri": uri})
        parts = []
        for c in res.get("contents", []):
            if "text" in c:
                parts.append(c["text"])
            elif "blob" in c:
                parts.append(base64.b64decode(c["blob"]).decode("utf-8", "replace"))
        return "\n".join(parts)
