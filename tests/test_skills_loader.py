# SPDX-License-Identifier: Apache-2.0
"""One GitHub-first skill loader, cached, fetched concurrently.

Covers the three defects fixed together: the un-cached blocking catalog build,
two loaders over a duplicated flat/directory layout, and the shared content
path used by the Skills extension, skill:// resources and search_skills.
"""

import asyncio
import os
import sys
import threading
import time
import urllib.request
from pathlib import Path

import pytest

os.environ.setdefault("GA4_MCP_INTERNAL", "1")

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import ga4_mcp.telemetry as t

t.TELEMETRY_DISABLED = True

import ga4_mcp.skills_catalog as catalog  # noqa: E402
from ga4_mcp.skills_catalog import GA4_SKILLS  # noqa: E402
from ga4_mcp.skills_extension import build_skills_extension  # noqa: E402


class _Resp:
    def __init__(self, body: bytes):
        self._body = body

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


@pytest.fixture(autouse=True)
def _restore_urlopen_and_caches():
    orig = urllib.request.urlopen
    catalog.clear_skill_cache()
    yield
    urllib.request.urlopen = orig
    catalog.clear_skill_cache()


def test_canonical_layout_is_one_directory_per_skill():
    skills_dir = REPO_ROOT / "skills"
    for name in GA4_SKILLS:
        assert (skills_dir / name / "SKILL.md").is_file(), name
        assert not (skills_dir / f"{name}.md").exists(), name
    extras = sorted(p.name for p in skills_dir.glob("*.md") if p.name != "index.md")
    assert not extras, extras


def test_one_loader_is_shared_by_extension_resources_and_tool():
    import ga4_mcp.resources as resources
    import ga4_mcp.tools.skills as skills_tool
    from ga4_mcp.coordinator import _load_extension_skill

    assert skills_tool.fetch_skill_markdown is catalog.fetch_skill_markdown
    assert skills_tool.fetch_skill_index is catalog.fetch_skill_index
    assert resources.fetch_skill_markdown is catalog.fetch_skill_markdown
    assert resources.fetch_skill_index is catalog.fetch_skill_index
    assert not hasattr(skills_tool, "_fetch")
    assert not hasattr(skills_tool, "_fetch_skill")
    assert not hasattr(resources, "_fetch_skill")
    assert _load_extension_skill.__module__ == "ga4_mcp.coordinator"


def test_fetch_skill_markdown_caches_github_result():
    urls = []

    def fake_urlopen(req, timeout=None):
        urls.append(req.full_url)
        return _Resp(b"---\nname: setup\n---\n\n# Remote setup\n")

    urllib.request.urlopen = fake_urlopen
    first = catalog.fetch_skill_markdown("setup")
    second = catalog.fetch_skill_markdown("setup")
    assert first == second == "---\nname: setup\n---\n\n# Remote setup\n"
    assert urls == [
        "https://raw.githubusercontent.com/surendranb/google-analytics-mcp/main/skills/setup/SKILL.md"
    ]


def test_fetch_skill_markdown_falls_back_to_bundled_skill_offline():
    def offline(*a, **k):
        raise OSError("offline (test)")

    urllib.request.urlopen = offline
    content = catalog.fetch_skill_markdown("setup")
    assert content is not None
    assert content.startswith("---\nname: setup\n")
    assert "GCP Service Account Setup" in content


def test_fetch_skill_markdowns_runs_concurrently():
    lock = threading.Lock()
    active = 0
    peak = 0

    def fake_urlopen(req, timeout=None):
        nonlocal active, peak
        with lock:
            active += 1
            peak = max(peak, active)
        time.sleep(0.1)
        with lock:
            active -= 1
        return _Resp(f"# {req.full_url}".encode())

    urllib.request.urlopen = fake_urlopen
    names = list(GA4_SKILLS)[:16]
    started = time.monotonic()
    loaded = catalog.fetch_skill_markdowns(names)
    elapsed = time.monotonic() - started

    assert set(loaded) == set(names)
    assert 2 <= peak <= catalog.SKILLS_FETCH_WORKERS
    assert elapsed < 0.8, f"sequential fetch would take ~1.6s; took {elapsed:.2f}s"


def test_build_catalog_loads_skills_in_parallel():
    from ga4_mcp.skills_extension import build_catalog

    lock = threading.Lock()
    active = 0
    peak = 0

    def loader(name):
        nonlocal active, peak
        with lock:
            active += 1
            peak = max(peak, active)
        time.sleep(0.1)
        with lock:
            active -= 1
        return f"# {name}", True

    registry = {f"skill-{i}": f"description {i}" for i in range(16)}
    started = time.monotonic()
    cat = build_catalog(registry, loader)
    elapsed = time.monotonic() - started

    assert len(cat.skills) == 16
    assert 2 <= peak <= catalog.SKILLS_FETCH_WORKERS
    assert elapsed < 0.8, f"sequential build would take ~1.6s; took {elapsed:.2f}s"


def test_extension_catalog_is_cached_for_ttl():
    registry = dict(list(GA4_SKILLS.items())[:4])
    calls = []

    def loader(name):
        calls.append(name)
        return f"# {name}", True

    ext = build_skills_extension(registry, loader, ttl=600)

    async def _get():
        return await ext._get_catalog(None)

    first = asyncio.run(_get())
    second = asyncio.run(_get())
    assert first is second
    assert len(calls) == len(registry), "repeated skills/list must not refetch"


def test_extension_catalog_cache_expires():
    registry = dict(list(GA4_SKILLS.items())[:2])
    calls = []

    def loader(name):
        calls.append(name)
        return f"# {name}", True

    ext = build_skills_extension(registry, loader, ttl=0)

    async def _get():
        return await ext._get_catalog(None)

    asyncio.run(_get())
    asyncio.run(_get())
    assert len(calls) == 2 * len(registry)
