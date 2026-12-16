"""Keep offline tests isolated from user credential stores."""

import json
import os
from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import Mock
from urllib.parse import urlsplit

import pytest
import requests
from mcp import Client
from mcp_text import require_text

_TEST_ENV = {
    "SMOKEBALL_MCP_USE_KEYRING": "0",
    "SMOKEBALL_CLIENT_ID": "offline-test-client",
    "SMOKEBALL_CLIENT_SECRET": "offline-test-secret",
    "SMOKEBALL_API_KEY": "offline-test-api-key",
    "SMOKEBALL_REGION": "us",
}
os.environ.update(_TEST_ENV)


@pytest.fixture
def vendor(monkeypatch, tmp_path):
    """Run the real HTTP client against synthetic responses at the transport boundary."""
    from smokeball_mcp import client

    monkeypatch.setattr(client, "CONFIG_DIR", tmp_path)
    (tmp_path / "tokens.json").write_text('{"access_token":"offline-token"}')
    state = SimpleNamespace(reads=[], mutations=[], status=200, pages={}, marker="")

    def request(session, method, url, **kwargs):
        path = urlsplit(url).path
        params = kwargs.get("params") or {}
        log = state.reads if method in {"GET", "HEAD"} else state.mutations
        log.append((method, path, params))
        assert url.startswith(client.BASE_URL + "/")
        response = requests.Response()
        response.status_code = state.status
        if state.status == 408:
            raise requests.Timeout(state.marker)
        if state.status == 429:
            response.headers["Retry-After"] = "120"
        if state.status != 200:
            data = {"message": state.marker}
        else:
            data = state.pages.get((path, params.get("offset", 0)), {"value": []})
            if isinstance(data, Exception):
                raise data
        response._content = json.dumps(data).encode()
        return response

    monkeypatch.setattr(client.TokenManager, "refresh", lambda self: None)
    monkeypatch.setattr(requests.Session, "request", request)
    return state


@pytest.fixture
def gold_adapter(vendor, tmp_path):
    from smokeball_mcp import server
    from smokeball_mcp.paging import PAGINATION

    @asynccontextmanager
    async def factory(contract):
        async with Client(server.mcp, cache=None) as client:
            tools = await server.mcp.list_tools()
            metadata = {}
            for tool in tools:
                assert tool.meta is not None, tool.name
                metadata[tool.name] = {
                    "group": tool.meta["group"],
                    "pagination": PAGINATION.get(tool.name),
                }

            async def error_probe(code, marker):
                vendor.marker = marker
                vendor.status = {
                    "AUTH_FAILED": 401,
                    "PERMISSION_DENIED": 403,
                    "NOT_FOUND": 404,
                    "VALIDATION_ERROR": 400,
                    "RATE_LIMITED": 429,
                    "UPSTREAM_ERROR": 503,
                    "TIMEOUT": 408,
                    "UNSUPPORTED": 501,
                }[code]
                try:
                    result = await client.call_tool("get_firm", {})
                    assert result.is_error
                    return require_text(result.content[0])
                finally:
                    vendor.status = 200

            yield SimpleNamespace(
                server=server.mcp,
                client=client,
                prompt_samples={
                    "daily_briefing": {},
                    "intake_triage": {"matter_id": "demo-42"},
                    "billing_summary": {"matter_id": "demo-42"},
                },
                tool_samples={
                    tool.name: {
                        key: "demo-42" for key in tool.input_schema.get("required", [])
                    }
                    for tool in tools
                    if tool.name.startswith(("get_", "list_", "search_"))
                },
                metadata=metadata,
                mutations=vendor.mutations,
                error_probe=error_probe,
                stdio="smokeball_mcp.server:main",
                stdio_env={**_TEST_ENV, "HOME": str(tmp_path)},
            )

    return factory


@pytest.fixture
def api(monkeypatch):
    from smokeball_mcp import client, server

    monkeypatch.setenv(
        "SMOKEBALL_ALLOWED_DESTINATION_HOSTS",
        ".example.com,8.8.8.8,2606:4700:4700::1111",
    )
    instance = object.__new__(client.SmokeBallClient)
    instance.post = Mock(return_value={"ok": True})
    instance.put = Mock(return_value={"ok": True})
    monkeypatch.setattr(server, "SmokeBallClient", lambda: instance)
    return instance
