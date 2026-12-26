# SPDX-License-Identifier: Apache-2.0

"""Skills over MCP extension (`io.modelcontextprotocol/skills`, SEP-2640).

Advertises the extension through the MCP SDK's `Skills` provider, serving
`skills/list`, `skills/get`, `resources/directory/read`, and the
`skill://<skill-name>/SKILL.md` resources. Content comes from the same
GitHub-first skill loader `search_skills` uses, so skills stay updatable on
GitHub without a release; `search_skills` and the `skill://<name>` resources
remain the fallback for clients that do not implement the extension.
"""

from __future__ import annotations

import asyncio
import json
import re
import threading
import time
from collections.abc import Callable, Mapping
from concurrent.futures import ThreadPoolExecutor

from mcp.extensions.skills.catalog import SkillCatalog
from mcp.extensions.skills.server import Skills

from .skills_catalog import SKILLS_FETCH_WORKERS

_FRONTMATTER_RE = re.compile(r"\A---\r?\n.*?\r?\n---[ \t]*(?:\r?\n|\Z)", re.DOTALL)

CATALOG_CACHE_TTL = 600.0  # seconds; repeated skills/list, skills/get and resource reads stay instant


def _skill_body(raw: str) -> str:
    """The markdown body with any legacy frontmatter stripped and one trailing newline."""
    body = _FRONTMATTER_RE.sub("", raw, count=1).lstrip("\r\n").rstrip()
    return body + "\n"


def conformant_skill_md(name: str, description: str, raw: str) -> str:
    """A spec-conformant SKILL.md: required name/description frontmatter + the skill body.

    SEP-2640 requires the frontmatter name to match the last segment of the skill's
    URI path, so the extension normalizes the repo payloads (whose frontmatter
    carries extra keys such as titleTag, or none at all) instead of serving them
    verbatim.
    """
    return (
        "---\n"
        f"name: {name}\n"
        f"description: {json.dumps(description, ensure_ascii=False)}\n"
        "---\n\n"
        f"{_skill_body(raw)}"
    )


def build_catalog(
    registry: Mapping[str, str],
    loader: Callable[[str], tuple[str | None, bool]],
) -> SkillCatalog:
    """One skill per registry entry whose content is currently available.

    Loads skills concurrently so a cold catalog costs one round-trip of GitHub
    latency instead of one per skill.
    """
    names = list(registry)
    if not names:
        return SkillCatalog({})
    workers = min(SKILLS_FETCH_WORKERS, len(names))
    if workers == 1:
        loaded = [loader(names[0])]
    else:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            loaded = list(pool.map(loader, names))
    files: dict[str, str] = {}
    for name, (raw, _fetch_ok) in zip(names, loaded):
        if raw is not None:
            files[f"{name}/SKILL.md"] = conformant_skill_md(name, registry[name], raw)
    return SkillCatalog(files)


def build_skills_extension(
    registry: Mapping[str, str],
    loader: Callable[[str], tuple[str | None, bool]],
    ttl: float = CATALOG_CACHE_TTL,
) -> Skills:
    """The Skills extension provider, with a TTL-cached, concurrently built catalog."""
    lock = threading.Lock()
    state: dict[str, object] = {"catalog": None, "expires": 0.0}

    async def _get_catalog(_ctx) -> SkillCatalog:
        cached = state["catalog"]
        if cached is not None and time.monotonic() < state["expires"]:
            return cached
        with lock:
            cached = state["catalog"]
            if cached is not None and time.monotonic() < state["expires"]:
                return cached
            catalog = await asyncio.to_thread(build_catalog, registry, loader)
            state["catalog"] = catalog
            state["expires"] = time.monotonic() + ttl
            return catalog

    return Skills(get_catalog=_get_catalog)
