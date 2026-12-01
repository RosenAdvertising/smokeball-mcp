"""Keep offline tests isolated from user credential stores."""

import os
from unittest.mock import Mock

import pytest

os.environ.setdefault("SMOKEBALL_MCP_USE_KEYRING", "0")
os.environ.setdefault("SMOKEBALL_CLIENT_ID", "offline-test-client")
os.environ.setdefault("SMOKEBALL_CLIENT_SECRET", "offline-test-secret")
os.environ.setdefault("SMOKEBALL_API_KEY", "offline-test-api-key")
os.environ.setdefault("SMOKEBALL_REGION", "us")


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
