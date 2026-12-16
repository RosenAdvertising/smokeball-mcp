"""Check public documentation and Smokeball-specific discovery guarantees offline."""

import ast
import json
import re
import shlex
from collections import Counter
from hashlib import sha256
from pathlib import Path

import pytest
from mcp import Client
from mcp_text import require_text

from smokeball_mcp import __version__, server

try:
    import tomllib
except ImportError:  # Python 3.10
    import tomli as tomllib

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")


def _rows(section):
    body = README.split(f"<!-- BEGIN {section} -->")[1].split(
        f"<!-- END {section} -->"
    )[0]
    rows = [
        line.split("|")[1:-1] for line in body.splitlines() if line.startswith("| `")
    ]
    entries = {
        name.strip(" `"): [item.strip() for item in fields] for name, *fields in rows
    }
    assert len(entries) == len(rows)
    return entries


@pytest.mark.asyncio
async def test_discovery_matches_documented_inventory(vendor):
    async with Client(server.mcp, cache=None) as client:
        tools = {t.name: t for t in (await client.list_tools()).tools}
        prompts = {p.name: p for p in (await client.list_prompts()).prompts}
        resources = {str(r.uri) for r in (await client.list_resources()).resources}
        templates = {
            t.uri_template
            for t in (await client.list_resource_templates()).resource_templates
        }
        raw = await client.read_resource("smokeball://capabilities")
        data = json.loads(require_text(raw.contents[0]))
        schema = await client.read_resource("smokeball://schema/matter")
        writable = json.loads(require_text(schema.contents[0]))["operations"]
    assert writable == {
        n: tools[n].input_schema
        for n in ("create_matter", "update_matter", "patch_matter")
    }
    assert not vendor.reads and not vendor.mutations
    assert data["counts"] == {
        "R": 89,
        "W": 73,
        "D": 27,
        "U": 0,
        "prompts": 3,
        "resources": 6,
    }
    assert len(tools) == 189 and templates == {"smokeball://schema/{entity}"}
    assert set(_rows("RESOURCES")) == resources | templates
    prompt_rows = _rows("PROMPTS")
    assert set(prompt_rows) == set(prompts)
    for name, prompt in prompts.items():
        assert [a.name for a in prompt.arguments or []] == re.findall(
            r"`(\w+)`", prompt_rows[name][0]
        )
        assert all(a.description for a in prompt.arguments or [])
    tool_rows = _rows("TOOLS")
    assert tool_rows.keys() == tools.keys()
    assert Counter(row[1] for row in tool_rows.values()) == {
        "Read": 89,
        "Write": 73,
        "Delete": 27,
    }
    for name, tool in tools.items():
        entry = data["tools"][name]
        assert tool_rows[name][1][0] == entry["class"]
        assert tool_rows[name][0].lower().replace(" ", "-") == entry["group"]
        props = tool.input_schema["properties"]
        assert tool.title and all(field.get("description") for field in props.values())
        assert "confirm" not in props
        hints = tool.annotations
        assert hints is not None, name
        assert hints.open_world_hint is True
        if name.startswith(("get_", "list_", "search_")):
            assert (
                hints.read_only_hint
                and hints.idempotent_hint
                and not hints.destructive_hint
            )
        elif name.startswith(("delete_", "remove_", "unsubscribe_")):
            assert entry["class"] == "D" and hints.destructive_hint
        elif name.startswith(("patch_", "update_", "archive_", "unarchive_")):
            assert (
                entry["class"] == "W"
                and hints.destructive_hint
                and hints.idempotent_hint
            )
        else:
            assert entry["class"] == "W" and not hints.idempotent_hint
    for name in (
        "send_portal_message",
        "resend_user_invitation",
        "test_webhook_subscription",
        "create_transaction",
        "protect_funds",
        "unprotect_funds",
        "create_requisition",
    ):
        hints = tools[name].annotations
        assert hints is not None and hints.destructive_hint, name
    create = tools["create_matter"].annotations
    assert create is not None and not create.destructive_hint


@pytest.mark.asyncio
async def test_worked_read_replays_against_matter_files(vendor):
    match = re.search(r"```python\n(.*?)\n```.*?```json\n(.*?)\n```", README, re.S)
    assert match and len(README[: match.end()].split()) <= 150
    call = ast.parse(match[1], mode="eval").body
    assert isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
    assert call.func.id == "list_files_on_matter"
    args = {}
    for kw in call.keywords:
        assert kw.arg is not None
        args[kw.arg] = ast.literal_eval(kw.value)
    vendor.pages["/matters/demo-42/files", 0] = {
        "value": [{"id": "file-7", "name": "Intake checklist.pdf"}]
    }
    async with Client(server.mcp, cache=None) as client:
        result = await client.call_tool(call.func.id, args)
    assert not result.is_error
    assert json.loads(require_text(result.content[0])) == json.loads(match[2])
    assert vendor.reads == [
        ("GET", "/matters/demo-42/files", {"offset": 0, "limit": 2})
    ]
    assert not vendor.mutations


def test_package_identity_and_install_examples():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    lock = tomllib.loads((ROOT / "uv.lock").read_text())["package"]
    registry = json.loads((ROOT / "server.json").read_text())
    (package,) = registry["packages"]
    (locked,) = [p for p in lock if p["name"] == project["name"]]
    assert project["name"] == package["identifier"] == server.mcp.name
    assert registry["name"] == "io.github.rosenadvertising/" + project["name"]
    assert {
        __version__,
        server.mcp.version,
        project["version"],
        locked["version"],
        registry["version"],
        package["version"],
    } == {"0.3.0"}
    assert package["transport"]["type"] == "stdio"
    env = set(re.findall(r"^(\w+)=", (ROOT / ".env.example").read_text(), re.M))
    assert env == {e["name"] for e in package["environmentVariables"]}
    assert env == set(
        re.findall(
            r"^\| `(\w+)` +\|",
            README.partition("## Install")[2].partition("## Connect")[0],
            re.M,
        )
    )
    examples = README.partition("## Connect a client")[2].partition("## Verify")[0]
    blocks = re.findall(r"```(\w+)\n(.*?)\n```", examples, re.S)
    assert [kind for kind, _ in blocks] == ["json", "bash", "json", "toml"]
    expected = [
        "uv",
        "run",
        "--locked",
        "--directory",
        "/absolute/path/to/smokeball-mcp",
        "smokeball-mcp",
    ]
    assert expected[-1] in project["scripts"]
    for kind, block in blocks:
        if kind == "bash":
            assert shlex.split(block) == [
                "claude",
                "mcp",
                "add",
                "--transport",
                "stdio",
                "smokeball",
                "--",
                *expected,
            ]
        else:
            settings = (
                json.loads(block)["mcpServers"]
                if kind == "json"
                else tomllib.loads(block)["mcp_servers"]
            )
            assert settings["smokeball"] == {
                "command": expected[0],
                "args": expected[1:],
            }


def test_shared_contract_fingerprint():
    raw = Path(__file__).with_name("test_gold_standard_contract.py").read_bytes()
    _, marker, body = raw.partition(b"# ----- Shared contract below this line -----\n")
    assert marker and body.startswith(b"DIGESTS =")
    assert (
        sha256(body).hexdigest()
        == "7c350d7b9ab90aa163e6f971b3d1e1d46532f301ef8c30174afccd96fc092b1c"
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("uri", "path"),
    [
        ("smokeball://matter_types", "/mattertypes"),
        ("smokeball://activity_codes", "/activitycodes"),
    ],
)
async def test_live_reference_is_a_bounded_read(vendor, uri, path):
    vendor.pages[path, 0] = {"value": list(range(51)), "totalCount": 51}
    async with Client(server.mcp, cache=None) as client:
        resources = {str(r.uri): r for r in (await client.list_resources()).resources}
        description = resources[uri].description
        assert description and "up to 50" in description
        response = await client.read_resource(uri)
    assert json.loads(require_text(response.contents[0])) == {
        "value": list(range(50)),
        "totalCount": 51,
    }
    assert vendor.reads == [("GET", path, {"limit": 50, "offset": 0})]
    assert not vendor.mutations
