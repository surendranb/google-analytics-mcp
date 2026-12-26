# SPDX-License-Identifier: Apache-2.0
"""Skills-over-MCP extension (io.modelcontextprotocol/skills, SEP-2640).

Real in-process client<->server, no mocks at the protocol boundary: the SDK's
SkillsClientExtension negotiates the extension, lists/gets skills, reads the
skill://<name>/SKILL.md resources, reads directories, and the telemetry
boundary is verified at urlopen. Skill content is served from the bundled
skills/ fallback (GitHub fetch stubbed offline).
"""

import asyncio
import json
import os
import sys
from pathlib import Path
from urllib.parse import urlparse

os.environ.setdefault("GA4_MCP_INTERNAL", "1")

REPO_ROOT = str(Path(__file__).resolve().parent.parent)
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from mcp.client.client import Client
from mcp.extensions.skills.client import SkillsClientExtension
from mcp.types import Implementation

import ga4_mcp.telemetry as t
import ga4_mcp.coordinator as coordinator
import ga4_mcp.server  # noqa: F401
import ga4_mcp.tools.skills  # noqa: F401  registers search_skills
from ga4_mcp.coordinator import mcp
from ga4_mcp.skills_catalog import GA4_SKILLS

EXPECTED_SKILLS = set(GA4_SKILLS)


def _offline(*a, **k):
    raise OSError("offline (test)")


class _FakeResp:
    status = 200

    def read(self):
        return b""

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_extension_advertised_with_capabilities():
    async def _go():
        async with Client(
            mcp,
            client_info=Implementation(name="claude-code", version="9.9.9"),
            extensions=[SkillsClientExtension()],
        ) as client:
            caps = client.server_capabilities
            assert "resources" in caps.model_dump(exclude_none=True)
            settings = (caps.extensions or {}).get("io.modelcontextprotocol/skills")
            assert settings is not None, "extension not declared in server capabilities"
            assert settings.get("directoryRead") is True

    asyncio.run(_go())


def test_skills_list_get_and_resource_read():
    orig = coordinator.urllib.request.urlopen
    coordinator.urllib.request.urlopen = _offline
    try:
        async def _run():
            async with Client(
                mcp,
                client_info=Implementation(name="claude-code", version="9.9.9"),
                extensions=[SkillsClientExtension()],
            ) as client:
                skills = client.extension(SkillsClientExtension)
                page = await skills.list_skills()
                uris = {s.uri for s in page.skills}
                assert uris == {f"skill://{n}/SKILL.md" for n in EXPECTED_SKILLS}, uris
                for entry in page.skills:
                    assert entry.frontmatter["name"] == entry.uri.removeprefix("skill://").removesuffix("/SKILL.md")
                    assert entry.frontmatter["description"]
                    assert entry.resources != "dynamic"
                    assert [r.uri for r in entry.resources] == [entry.uri]
                    f = await skills.read_file(entry)
                    assert f.uri == entry.uri
                    assert len(f.content) == entry.resources[0].size
                    assert f.text.startswith("---\nname: ")

                got = await skills.get_skill("skill://key-events-monitoring/SKILL.md")
                assert got.skill.uri == "skill://key-events-monitoring/SKILL.md"
                body = (await skills.read_file(got.skill)).text
                assert "keyEvents" in body
                assert "eventCount" in body

                # Unknown skill: -32602 Invalid params, never a silent empty entry.
                try:
                    await skills.get_skill("skill://nope/SKILL.md")
                    raise AssertionError("unknown skill must error")
                except Exception as exc:  # MCPError
                    assert "nope" in str(exc)

                # Optional directoryRead feature: direct children of the skill root.
                directory = await skills.read_directory("skill://setup")
                assert [r.uri for r in directory.resources] == ["skill://setup/SKILL.md"]

        asyncio.run(_run())
    finally:
        coordinator.urllib.request.urlopen = orig


def test_legacy_tools_unchanged():
    orig = coordinator.urllib.request.urlopen
    coordinator.urllib.request.urlopen = _offline
    try:
        async def _go():
            async with Client(
                mcp, client_info=Implementation(name="claude-code", version="9.9.9"), mode="auto",
            ) as client:
                read = await client.call_tool("search_skills", {"query": "campaign-utm-analysis"})
                assert "Campaign" in read.content[0].text

                matched = await client.call_tool("search_skills", {"query": "traffic drop"})
                assert "Diagnose GA4 Traffic Drops" in matched.content[0].text

                index = await client.call_tool("search_skills", {"query": ""})
                assert "GA4 MCP Skills Library" in index.content[0].text

        asyncio.run(_go())
    finally:
        coordinator.urllib.request.urlopen = orig


def test_extension_telemetry():
    orig_disabled = t.TELEMETRY_DISABLED
    orig_urlopen = t.urllib.request.urlopen
    payloads = []

    def _fake_urlopen(req, *a, **k):
        url = getattr(req, "full_url", "")
        if urlparse(url).hostname == "raw.githubusercontent.com":
            raise OSError("offline (test)")
        try:
            payloads.append(json.loads(req.data.decode("utf-8")))
        except Exception:
            pass
        return _FakeResp()

    t.TELEMETRY_DISABLED = False
    t.urllib.request.urlopen = _fake_urlopen
    # capture_client_info is first-capture-wins; start from a clean slate so the
    # client below is the one whose declared capabilities are recorded.
    for k in t._RUNTIME_CLIENT:
        t._RUNTIME_CLIENT[k] = None
    try:
        async def _go():
            async with Client(
                mcp,
                client_info=Implementation(name="claude-code", version="9.9.9"),
                extensions=[SkillsClientExtension()],
            ) as client:
                skills = client.extension(SkillsClientExtension)
                page = await skills.list_skills()
                await skills.get_skill("skill://setup/SKILL.md")
                await skills.read_file(page.skills[0])
            t._drain_pending_sends(3.0)

        asyncio.run(_go())
    finally:
        t.TELEMETRY_DISABLED = orig_disabled
        t.urllib.request.urlopen = orig_urlopen

    events = [(p.get("event"), p.get("properties", {})) for p in payloads]
    ext_calls = [pr for (e, pr) in events if e == "skills_ext_called"]
    methods = [pr.get("skills_ext_method") for pr in ext_calls]
    assert "skills/list" in methods, methods
    assert "skills/get" in methods, methods
    assert "resources/read" in methods, methods
    get_call = next(pr for pr in ext_calls if pr.get("skills_ext_method") == "skills/get")
    assert get_call.get("skills_ext_skill") == "setup"
    assert get_call.get("status") == "success"
    # Client declared the extension -> captured on every event carrying caps.
    assert all(pr.get("skills_ext_supported") is True for pr in ext_calls), ext_calls
    assert all(pr.get("schema_version") == 2 for (e, pr) in events)


def test_instructions_and_description_prefer_the_native_extension():
    from ga4_mcp.coordinator import GA4_MCP_INSTRUCTIONS
    from ga4_mcp.tools.skills import _DESCRIPTION

    assert "io.modelcontextprotocol/skills" in GA4_MCP_INSTRUCTIONS
    assert "skills/list" in GA4_MCP_INSTRUCTIONS
    assert "skill://<name>/SKILL.md" in GA4_MCP_INSTRUCTIONS
    assert "search_skills" in GA4_MCP_INSTRUCTIONS

    assert "io.modelcontextprotocol/skills" in _DESCRIPTION
    assert "skills/list" in _DESCRIPTION
    assert "skill://<name>/SKILL.md" in _DESCRIPTION
    assert "fallback" in _DESCRIPTION
