import io
import json
import urllib.error

import pytest

from jcs.mcp_client import McpClient, McpError, parse_mcp_response, unwrap_tool_result


class FakeResp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def make_opener(responses):
    calls = []

    def opener(req, timeout=None):
        calls.append(json.loads(req.data))
        r = responses.pop(0)
        if isinstance(r, Exception):
            raise r
        return FakeResp(r.encode("utf-8"))
    opener.calls = calls
    return opener


def http_error(code, body=b"{}"):
    return urllib.error.HTTPError("u", code, "x", {}, io.BytesIO(body))


def test_parse_sse_and_json():
    assert parse_mcp_response('{"result": 1}') == {"result": 1}
    assert parse_mcp_response('event: message\ndata: {"result": 2}\n') == {"result": 2}


def test_unwrap_prefers_structured_then_text():
    assert unwrap_tool_result({"structuredContent": {"a": 1}}) == {"a": 1}
    assert unwrap_tool_result({"content": [{"type": "text", "text": '{"b": 2}'}]}) == {"b": 2}
    with pytest.raises(McpError):
        unwrap_tool_result({"isError": True, "content": []})


def test_429_then_success_and_throttle():
    sleeps = []
    ok = json.dumps({"result": {"structuredContent": {"items": [], "total": 0}}})
    client = McpClient(token="t", sleep=sleeps.append, opener=make_opener([http_error(429), ok]))
    assert client.call_tool("list-tracks-tool") == {"items": [], "total": 0}
    assert 10 in sleeps  # first 429 backoff


def test_401_explains_token():
    client = McpClient(token="t", sleep=lambda s: None, opener=make_opener([http_error(401)]))
    with pytest.raises(McpError, match="JUNIORA_CONTENT_MCP_TOKEN"):
        client.list_tools()


def test_list_all_pages():
    pages = [
        json.dumps({"result": {"structuredContent": {"items": [{"id": 1}, {"id": 2}], "total": 3}}}),
        json.dumps({"result": {"structuredContent": {"items": [{"id": 3}], "total": 3}}}),
    ]
    opener = make_opener(pages)
    client = McpClient(token="t", sleep=lambda s: None, opener=opener)
    assert [i["id"] for i in client.list_all("list-courses-tool", page=2)] == [1, 2, 3]
    assert opener.calls[1]["params"]["arguments"]["offset"] == 2


def test_missing_token(monkeypatch):
    monkeypatch.delenv("JUNIORA_CONTENT_MCP_TOKEN", raising=False)
    with pytest.raises(McpError):
        McpClient()
