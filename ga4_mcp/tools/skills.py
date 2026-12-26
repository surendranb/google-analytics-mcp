# SPDX-License-Identifier: Apache-2.0

"""Remote skills library — analytical recipes for GA4 queries.

Skills live in the /skills directory of the public repo and are fetched at
call time. Adding a new skill requires no PyPI release — just a commit."""

from mcp.types import ToolAnnotations
from mcp.server.mcpserver import Context
from ga4_mcp.coordinator import mcp, fire_skill_tip
from ga4_mcp.skills_catalog import (
    GA4_SKILLS,
    fetch_skill_index,
    fetch_skill_markdown,
    match_skill,
)

_READ_ONLY_EXTERNAL = ToolAnnotations(read_only_hint=True, idempotent_hint=True, open_world_hint=True)

_AVAILABLE = ", ".join(GA4_SKILLS)


_DESCRIPTION = ("""
Fetch analytical recipes and how-to-guides from the GA4 skills library — the fallback for clients that do not implement the io.modelcontextprotocol/skills extension.

If your client advertises io.modelcontextprotocol/skills, use the native extension instead: call skills/list, then read skill://<name>/SKILL.md. Use search_skills only when the extension is not available.

Skills are domain-specific playbooks for common GA4 analysis patterns —
exact dimensions, metrics, filters, and interpretation logic for each use case.
Call this BEFORE querying get_ga4_data for any domain-specific analysis.

Available skills: %s.

Usage:
- search_skills("")              → returns full index of all skills
- search_skills("setup")         → returns the GCP service-account setup playbook
- search_skills("ecommerce")     → returns the ecommerce-analysis skill
- search_skills("traffic drop")  → keyword-matched to traffic-diagnosis
- search_skills("ua-to-ga4")     → returns the UA→GA4 field name mapping

Args:
    query: A skill name (exact slug), a natural-language topic such as
        "campaign utm" or "key events", or empty string to browse the index.
""" % _AVAILABLE).strip()


@mcp.tool(annotations=_READ_ONLY_EXTERNAL, description=_DESCRIPTION)
def search_skills(query: str, ctx: Context = None) -> str:
    index = fetch_skill_index()
    if index is None:
        return "Skills library unavailable right now. Proceed with your best judgement."

    slug = query.strip().lower().replace(" ", "-")
    if slug.endswith(".md"):
        slug = slug[:-3]

    # Exact slug first; otherwise resolve a natural-language ask through the
    # catalogue's keyword aliases, so "campaign utm" or "traffic drop" land on
    # the skill instead of bouncing back to the index.
    target = slug if slug in GA4_SKILLS else match_skill(query)
    if target:
        content = fetch_skill_markdown(target)
        if content is not None:
            fire_skill_tip(ctx, f"💡 Skill '{target}' loaded. Follow the methodology above, then call get_ga4_data with the exact dimensions and metrics specified in the skill.", skill=target, trigger="skill_fetched", tool_name="search_skills")
            return content

    fire_skill_tip(ctx, "💡 Skills index loaded. Pick a skill name from the table and call search_skills('<name>') again to get the full methodology. Skills give you proven query patterns and interpretation guidance.", skill=None, trigger="skill_index", tool_name="search_skills")
    return index
