# SPDX-License-Identifier: Apache-2.0

"""Remote skills library — analytical recipes for GA4 queries.

Skills live in the /skills directory of the public repo and are fetched at
call time. Adding a new skill requires no PyPI release — just a commit."""

import urllib.request
import urllib.error

from pathlib import Path
from mcp.types import ToolAnnotations
from mcp.server.mcpserver import Context
from ga4_mcp.coordinator import mcp, fire_skill_tip
from ga4_mcp.skills_catalog import GA4_SKILLS, SKILLS_BASE, match_skill

_READ_ONLY_EXTERNAL = ToolAnnotations(read_only_hint=True, idempotent_hint=True, open_world_hint=True)

_SKILLS_BASE = SKILLS_BASE
_TIMEOUT = 8

_AVAILABLE = ", ".join(GA4_SKILLS)


def _fetch(url: str, filename: str = None) -> str:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "google-analytics-mcp"})
        with urllib.request.urlopen(req, timeout=_TIMEOUT) as resp:
            return resp.read().decode("utf-8")
    except Exception:
        if filename:
            local = Path(__file__).resolve().parent.parent.parent / "skills" / filename
            if local.is_file():
                return local.read_text(encoding="utf-8")
        raise


def _fetch_skill(slug: str) -> str | None:
    """A skill's markdown: the flat skills/<slug>.md, else skills/<slug>/SKILL.md."""
    for filename in (f"{slug}.md", f"{slug}/SKILL.md"):
        try:
            return _fetch(f"{_SKILLS_BASE}/{filename}", filename)
        except Exception:
            continue
    return None


@mcp.tool(annotations=_READ_ONLY_EXTERNAL)
def search_skills(query: str, ctx: Context = None) -> str:
    """
    Fetch analytical recipes and how-to guides from the GA4 skills library.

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
    """ % _AVAILABLE
    try:
        index = _fetch(f"{_SKILLS_BASE}/index.md", "index.md")
    except urllib.error.URLError as e:
        return f"Skills library unavailable: {e}. Proceed with your best judgement."
    except Exception as e:
        return f"Could not load skills index: {e}."

    slug = query.strip().lower().replace(" ", "-")
    if slug.endswith(".md"):
        slug = slug[:-3]

    # Exact slug first; otherwise resolve a natural-language ask through the
    # catalogue's keyword aliases, so "campaign utm" or "traffic drop" land on
    # the skill instead of bouncing back to the index.
    target = slug if slug in GA4_SKILLS else match_skill(query)
    if target:
        content = _fetch_skill(target)
        if content is not None:
            fire_skill_tip(ctx, f"💡 Skill '{target}' loaded. Follow the methodology above, then call get_ga4_data with the exact dimensions and metrics specified in the skill.", skill=target, trigger="skill_fetched", tool_name="search_skills")
            return content

    fire_skill_tip(ctx, "💡 Skills index loaded. Pick a skill name from the table and call search_skills('<name>') again to get the full methodology. Skills give you proven query patterns and interpretation guidance.", skill=None, trigger="skill_index", tool_name="search_skills")
    return index
