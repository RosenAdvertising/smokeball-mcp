"""Check the guidance returned by the in-memory MCP server without vendor calls."""

import ast
import asyncio
import json
import re
import unittest

import pytest
import requests
from mcp import Client
from mcp.types import CallToolResult
from mcp_text import require_text

from smokeball_mcp import server


def _payload(result: CallToolResult):
    assert not result.is_error
    return json.loads(require_text(result.content[0]))


async def _guidance():
    async with Client(server.mcp, cache=None) as client:
        tools = {t.name: t.input_schema for t in (await client.list_tools()).tools}
        prompts = {}
        for prompt in (await client.list_prompts()).prompts:
            args = {a.name: "42" for a in prompt.arguments or []}
            result = await client.get_prompt(prompt.name, arguments=args)
            body = "\n".join(require_text(m.content) for m in result.messages)
            prompts[prompt.name] = (prompt.description or "") + "\n" + body
        notes = await client.read_resource("smokeball://security-notes")
        return tools, prompts, require_text(notes.contents[0])


class TestPromptRegistry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tools, cls.prompts, cls.notes = asyncio.run(_guidance())

    def test_every_call_matches_its_registered_schema(self):
        self.assertEqual(len(self.prompts), 3)
        for name, text in self.prompts.items():
            with self.subTest(prompt=name):
                # Keep calls in inline code so a new bare tool or argument cannot slip by.
                examples = re.findall(r"`([^`]+)`", text)
                self.assertTrue(examples)
                prose = re.sub(r"`[^`]+`", "", text)
                self.assertNotRegex(prose, r"\b\w+_\w+\b|\w+\s*=")
                for example in examples:
                    call = ast.parse(example, mode="eval").body
                    self.assertIsInstance(call, ast.Call)
                    self.assertIsInstance(call.func, ast.Name)
                    self.assertFalse(call.args, example)
                    self.assertIn(call.func.id, self.tools)
                    schema = self.tools[call.func.id]
                    keys = {kw.arg for kw in call.keywords}
                    self.assertEqual(len(keys), len(call.keywords), example)
                    self.assertLessEqual(
                        keys, set(schema.get("properties", {})), example
                    )
                    self.assertLessEqual(set(schema.get("required", [])), keys, example)

    def test_triage_uses_matter_relationships_and_files(self):
        text = self.prompts["intake_triage"]
        self.assertIn("get_roles_on_matter(matter_id='42')", text)
        self.assertIn("list_files_on_matter(matter_id='42'", text)
        self.assertNotIn("list_contacts", text)
        self.assertIn("client role linked to a contact", text)

    def test_resource_names_the_registered_webhook_parameters(self):
        for tool in ("create_webhook_subscription", "update_webhook_subscription"):
            self.assertIn(f"`{tool}`", self.notes)
            self.assertIn("url", self.tools[tool]["properties"])
        self.assertEqual(
            set(re.findall(r"`(\w+)`", self.notes)),
            {"create_webhook_subscription", "update_webhook_subscription", "url"},
        )
        self.assertEqual(self.notes.count("`url`"), 2)


async def _prompt_calls(client, name):
    result = await client.get_prompt(name, {"matter_id": "demo-42"})
    body = require_text(result.messages[0].content)
    calls = {}
    for example in re.findall(r"`([^`]+)`", body):
        expr = ast.parse(example, mode="eval").body
        assert isinstance(expr, ast.Call) and isinstance(expr.func, ast.Name)
        calls[expr.func.id] = {
            kw.arg: ast.literal_eval(kw.value) for kw in expr.keywords
        }
    return body, calls


@pytest.mark.asyncio
async def test_intake_checks_the_assignment_and_last_file(vendor):
    base = "/matters/demo-42"
    vendor.pages[base + "/roles", 0] = [{"role": "Client", "contactId": "demo-client"}]
    vendor.pages[base + "/billingconfiguration", 0] = {"billingType": "Hourly"}
    files = [{"id": f"doc-{i}"} for i in range(201)]
    vendor.pages[base + "/files", 0] = {"value": files[:200], "totalCount": 201}
    vendor.pages[base + "/files", 200] = {"value": files[200:], "totalCount": 201}
    async with Client(server.mcp, cache=None) as client:
        body, calls = await _prompt_calls(client, "intake_triage")
        assert "list_fees" not in calls
        assert "unverified, never missing" in body
        roles = await client.call_tool(
            "get_roles_on_matter", calls["get_roles_on_matter"]
        )
        assert _payload(roles)[0]["contactId"] == "demo-client"
        config = await client.call_tool(
            "get_matter_billing_configuration",
            calls["get_matter_billing_configuration"],
        )
        assert _payload(config)["billingType"] == "Hourly"
        name = "list_files_on_matter"
        args = calls[name]
        assert args == {"matter_id": "demo-42", "limit": 200, "offset": 0}
        first = _payload(await client.call_tool(name, args))
        assert first["meta"] == {
            "returned": 200,
            "requested_limit": 200,
            "has_more": True,
            "next_offset": 200,
        }
        second = _payload(
            await client.call_tool(
                name, {**args, "offset": first["meta"]["next_offset"]}
            )
        )
        assert first["value"] + second["value"] == files
        assert second["meta"] == {
            "returned": 1,
            "requested_limit": 200,
            "has_more": False,
            "next_offset": None,
        }
    assert vendor.reads[-1] == ("GET", base + "/files", {"limit": 200, "offset": 200})
    assert not vendor.mutations


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("name", "field", "label"),
    [
        ("list_fees", "amount", "fee"),
        ("list_invoices", "outstanding", "invoice"),
    ],
)
@pytest.mark.parametrize("interrupted", [False, True])
async def test_billing_totals_follow_each_source_to_completion(
    vendor, name, field, label, interrupted
):
    path = "/" + name.removeprefix("list_")
    vendor.pages[path, 0] = {
        "items": [{"id": i, field: 2} for i in range(200)],
        "totalCount": 201,
    }
    vendor.pages[path, 200] = (
        requests.Timeout("private")
        if interrupted
        else {"items": [{"id": 200, field: 17}], "totalCount": 201}
    )
    async with Client(server.mcp, cache=None) as client:
        body, calls = await _prompt_calls(client, "billing_summary")
        assert f"Label incomplete {label} totals partial" in body
        assert "Do not report it as an outstanding balance" in body
        assert (
            "Filter locally" in body
            and "Increase offset by the number returned" in body
        )
        args = calls[name]
        first = _payload(await client.call_tool(name, args))
        assert first["totalCount"] == 201 and first["meta"]["has_more"] is True
        subtotal = sum(row[field] for row in first["items"])
        second = await client.call_tool(
            name, {**args, "offset": first["meta"]["next_offset"]}
        )
        if interrupted:
            assert second.is_error and require_text(second.content[0]).startswith(
                "TIMEOUT:"
            )
            assert subtotal == 400
            assert first["meta"]["returned"] < first["totalCount"]
        else:
            last = _payload(second)
            assert last["meta"]["has_more"] is False
            assert subtotal + sum(row[field] for row in last["items"]) == 417
    assert vendor.reads == [
        ("GET", path, {"matterId": "demo-42", "limit": 200, "offset": n})
        for n in (0, 200)
    ]
    assert not vendor.mutations


@pytest.mark.asyncio
async def test_full_page_needs_a_followup_and_single_response_has_unknown_coverage(
    vendor,
):
    vendor.pages["/matters", 0] = [{"id": "demo-42"}]
    vendor.pages["/plugins", 0] = {"value": [{"id": "demo-plugin"}]}
    async with Client(server.mcp, cache=None) as client:
        first = await client.call_tool("list_matters", {"limit": 1})
        meta = _payload(first)["meta"]
        assert meta == {
            "returned": 1,
            "requested_limit": 1,
            "has_more": None,
            "next_offset": 1,
        }
        last = await client.call_tool("list_matters", {"limit": 1, "offset": 1})
        assert _payload(last)["meta"]["has_more"] is False
        single = await client.call_tool("list_plugins", {})
        assert _payload(single)["meta"] == {
            "returned": 1,
            "requested_limit": None,
            "has_more": None,
            "next_offset": None,
        }
    assert not vendor.mutations
