# SPDX-License-Identifier: Apache-2.0

"""Every registered tool must expose a non-empty description at tools/list.

2.13.0 shipped search_skills with description "" because its docstring was a
percent-formatted expression (not a string literal), so __doc__ was None.
Models lose the only discovery text for a tool when its description is empty.
"""

import asyncio
import os

os.environ.setdefault("GA4_MCP_INTERNAL", "1")

import ga4_mcp.telemetry as t

t.TELEMETRY_DISABLED = True

import ga4_mcp.tools.admin  # noqa: F401,E402
import ga4_mcp.tools.metadata  # noqa: F401,E402
import ga4_mcp.tools.reporting  # noqa: F401,E402
import ga4_mcp.tools.troubleshooting  # noqa: F401,E402
import ga4_mcp.tools.skills  # noqa: F401,E402
import ga4_mcp.setup_flow  # noqa: F401,E402
from ga4_mcp.coordinator import mcp  # noqa: E402
from ga4_mcp.skills_catalog import GA4_SKILLS  # noqa: E402


def _tools() -> dict:
    return {tool.name: tool for tool in asyncio.run(mcp.list_tools())}


def test_every_registered_tool_has_a_description():
    empty = [name for name, tool in _tools().items() if not (tool.description or "").strip()]
    assert not empty, f"tools with empty description: {empty}"


def test_search_skills_description_names_every_skill():
    description = _tools()["search_skills"].description
    assert description.strip()
    missing = [name for name in GA4_SKILLS if name not in description]
    assert not missing, f"search_skills description omits skills: {missing}"
