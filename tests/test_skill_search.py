# SPDX-License-Identifier: Apache-2.0
"""Skill catalogue consistency + search_skills keyword matching.

The gap analysis found campaign-utm-analysis never returned for campaign/UTM
asks and natural phrases ("traffic drop", "funnel analysis", "AI referrals")
bouncing to the index. These tests pin the aliases and the shared catalogue.
"""

import os
import sys
from pathlib import Path

os.environ.setdefault("GA4_MCP_INTERNAL", "1")

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import ga4_mcp.telemetry as t

t.TELEMETRY_DISABLED = True

import urllib.request

import ga4_mcp.coordinator as coordinator  # noqa: E402
from ga4_mcp.skills_catalog import GA4_SKILLS, SKILL_ALIASES, match_skill  # noqa: E402

SKILLS_DIR = REPO_ROOT / "skills"


def _offline(*a, **k):
    raise OSError("offline (test)")


def setup_module():
    urllib.request.urlopen = _offline


def test_registry_has_a_matching_skill_file_for_every_name():
    missing = []
    for name in GA4_SKILLS:
        has_flat = (SKILLS_DIR / f"{name}.md").is_file()
        has_dir = (SKILLS_DIR / name / "SKILL.md").is_file()
        if not (has_flat or has_dir):
            missing.append(name)
    assert not missing, missing
    assert all(SKILL_ALIASES.get(name) for name in GA4_SKILLS), "every skill needs aliases"


def test_index_lists_every_catalogue_skill():
    index = (SKILLS_DIR / "index.md").read_text(encoding="utf-8")
    missing = [name for name in GA4_SKILLS if f"`{name}`" not in index]
    assert not missing, missing


def test_frontmatter_name_matches_directory():
    for name in GA4_SKILLS:
        p = SKILLS_DIR / name / "SKILL.md"
        if not p.is_file():
            continue
        head = p.read_text(encoding="utf-8")[:400]
        assert f"name: {name}" in head, name


def test_campaign_utm_is_returned_for_campaign_asks():
    for query in ("campaign", "campaign performance", "campaign results", "utm", "utm_campaign",
                  "promo", "promotion traffic", "email campaign", "which email source/campaign drove quote-page sessions"):
        assert match_skill(query) == "campaign-utm-analysis", (query, match_skill(query))


def test_synonyms_from_search_skills_logs():
    cases = {
        "traffic drop": "traffic-diagnosis",
        "why did traffic drop": "traffic-diagnosis",
        "ecommerce": "ecommerce-analysis",
        "funnel analysis": "ecommerce-analysis",
        "acquisition": "channel-acquisition",
        "AI referrals": "ai-referral-analysis",
        "traffic overview": "traffic-overview-recipes",
        "active users": "traffic-overview-recipes",
        "key events": "key-events-monitoring",
        "conversions": "key-events-monitoring",
        "new vs returning": "new-vs-returning-segmentation",
        "realtime": "realtime-and-today",
        "yesterday's pageviews": "realtime-and-today",
    }
    for query, expected in cases.items():
        assert match_skill(query) == expected, (query, match_skill(query))


def test_search_skills_tool_resolves_aliases_and_exact_slugs():
    from ga4_mcp.tools import skills as skills_tool

    content = skills_tool.search_skills("campaign utm")
    assert "UTM" in content or "Campaign" in content
    assert not content.startswith("# GA4 MCP Skills Library")

    content = skills_tool.search_skills("traffic drop")
    assert "Traffic Change Diagnosis" in content

    content = skills_tool.search_skills("key-events-monitoring")
    assert "keyEvents" in content

    content = skills_tool.search_skills("new-vs-returning-segmentation")
    assert "newVsReturning" in content

    content = skills_tool.search_skills("")
    assert content.startswith("# GA4 MCP Skills Library")

    content = skills_tool.search_skills("zzz not a topic zzz")
    assert content.startswith("# GA4 MCP Skills Library")
