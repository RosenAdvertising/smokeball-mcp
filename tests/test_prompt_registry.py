"""Check the guidance returned by the in-memory MCP server without vendor calls."""

import ast
import asyncio
import re
import unittest

from mcp import Client

from smokeball_mcp import server


async def _guidance():
    async with Client(server.mcp, cache=None) as client:
        tools = {t.name: t.input_schema for t in (await client.list_tools()).tools}
        prompts = {}
        for prompt in (await client.list_prompts()).prompts:
            args = {a.name: "42" for a in prompt.arguments or []}
            result = await client.get_prompt(prompt.name, arguments=args)
            body = "\n".join(m.content.text for m in result.messages)
            prompts[prompt.name] = (prompt.description or "") + "\n" + body
        notes = await client.read_resource("smokeball://security-notes")
        return tools, prompts, notes.contents[0].text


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
                    self.assertLessEqual(keys, set(schema.get("properties", {})), example)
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
