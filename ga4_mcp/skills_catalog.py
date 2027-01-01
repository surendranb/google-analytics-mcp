# SPDX-License-Identifier: Apache-2.0

"""Single source of truth for the GA4 skills catalogue.

Every skill lives once, at `skills/<name>/SKILL.md`. `fetch_skill_markdown` is
the one loader: GitHub first (so skills stay updatable without a release), the
repo's bundled `skills/` directory as the offline fallback, with a TTL cache.
The Skills-over-MCP extension, the `skill://<name>` resources and
`search_skills` all read through it. `GA4_SKILLS` names the skills once so all
of them agree on the same set of names.
"""

import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SKILLS_BASE = "https://raw.githubusercontent.com/surendranb/google-analytics-mcp/main/skills"

_LOCAL_SKILLS_DIR = Path(__file__).resolve().parent.parent / "skills"

SKILLS_CACHE_TTL = 600.0  # seconds; keeps repeated skills/list and skills/get instant
SKILLS_FETCH_TIMEOUT = 4
SKILLS_FETCH_WORKERS = 8

_CACHE_LOCK = threading.Lock()
_SKILL_CACHE: dict[str, tuple[float, str]] = {}


def clear_skill_cache() -> None:
    """Drop every cached skill payload (used by tests)."""
    with _CACHE_LOCK:
        _SKILL_CACHE.clear()


def _cache_get(key: str) -> str | None:
    with _CACHE_LOCK:
        entry = _SKILL_CACHE.get(key)
    if entry is None:
        return None
    stored_at, content = entry
    if time.monotonic() - stored_at >= SKILLS_CACHE_TTL:
        return None
    return content


def _cache_set(key: str, content: str) -> None:
    with _CACHE_LOCK:
        _SKILL_CACHE[key] = (time.monotonic(), content)

# name -> one-line description (shown by skills/list and used for matching)
GA4_SKILLS = {
    "gcp-setup": "Step-by-step GCP service account setup for the GA4 Data API: JSON key, Data API, and Viewer role.",
    "setup": "GA4 service account setup playbook: create the JSON key, enable the API, grant Viewer in GA4 Admin.",
    "service-account-setup": "GA4 service account setup: generate the Google Cloud JSON key and grant Viewer permissions in Google Analytics Admin.",
    "common-metric-names": "Correct GA4 Data API field names for metrics and dimensions, including active users (MAU/WAU/DAU).",
    "ua-to-ga4": "Universal Analytics to GA4 field-name mapping for every common UA name (users, pageviews, conversions, ...).",
    "date-ranges": "Allowed GA4 date formats (YYYY-MM-DD, NdaysAgo, yesterday) and safe period-over-period comparisons.",
    "filter-structures": "Correct JSON shapes for dimension_filter: exact, contains, regex, andGroup, orGroup, notExpression, inListFilter.",
    "attribution-scope": "When to use session-scoped, first-user, and event-scoped dimensions, and why their counts differ.",
    "compatible-combinations": "Which dimension and metric scopes GA4 accepts together, and the pairings that cause 400 errors.",
    "custom-dimensions": "How to find and query customEvent: and customUser: dimensions and event parameters for this property.",
    "bot-traffic-detection": "Which sessions are bots, scrapers, or spam, and how to exclude them from traffic numbers.",
    "traffic-diagnosis": "Step-by-step triage to diagnose traffic spikes, drops, and channel shifts.",
    "ga4-limitations": "What the GA4 Data API cannot do (funnels, cohorts, paths, per-user) and where to go instead.",
    "ai-referral-analysis": "How much traffic arrives from AI tools such as ChatGPT, Claude, Perplexity, and Gemini.",
    "ecommerce-analysis": "Revenue, conversion rate, AOV, and checkout funnel drop-off from GA4 ecommerce events.",
    "channel-acquisition": "Session and user breakdown by source, medium, and default channel group.",
    "content-performance": "Which pages and posts drive engagement and conversions, and which underperform.",
    "geo-device-segmentation": "User behaviour split by country, city, device category, and operating system.",
    "unassigned-traffic": "Why sessions are Unassigned or (not set): missing session_start vs non-standard utm_medium.",
    "campaign-utm-analysis": "Results per campaign and a UTM naming audit using the sessionManual* fields.",
    "ga4-health-check": "Ten read-only checks of a GA4 setup: hostnames, gaps, key events, self-referrals, duplicate purchases.",
    "key-events-monitoring": "Monitor GA4 key events: keyEvents vs eventCount, the 2024 conversions rename, counts by day and channel, transaction-ID completeness.",
    "traffic-overview-recipes": "Standard traffic overview recipes: sessions/users/activeUsers/views, hostName filters, and period-over-period comparisons.",
    "new-vs-returning-segmentation": "Split users and sessions by new vs returning, and the GA4 scope limits that break those splits.",
    "realtime-and-today": "Get today's and yesterday's traffic correctly, including realtime limits and partial-day caveats.",
    "ga4-property-onboarding": "Onboard a new site's GA4 property: list accounts, create the property and web stream, get the measurement ID (admin writes gated).",
}

# Keyword aliases so natural-language asks (the phrases models actually type)
# land on the right skill. Multi-word phrases score higher than single tokens.
SKILL_ALIASES = {
    "setup": ["setup", "set up", "install", "installation", "getting started", "credentials"],
    "gcp-setup": ["gcp", "google cloud", "json key", "service account", "credentials"],
    "service-account-setup": ["service account", "iam", "viewer role"],
    "common-metric-names": [
        "metric names", "dimension names", "field names", "field name", "metric name",
        "active users", "mau", "wau", "dau", "naming", "invalid metric", "invalid dimension",
    ],
    "ua-to-ga4": ["universal analytics", "ua", "migration", "migrate", "legacy", "old field names"],
    "date-ranges": ["date range", "date ranges", "date syntax", "comparison window", "last 28 days"],
    "filter-structures": [
        "filter", "filters", "dimension filter", "filter json", "andgroup", "orgroup",
        "list filter", "regex",
    ],
    "attribution-scope": ["attribution", "first user", "firstuser", "last click", "scope", "first touch"],
    "compatible-combinations": ["compatible", "incompatible", "combination", "combinations", "pairing", "scope error"],
    "custom-dimensions": ["custom dimension", "custom dimensions", "custom event", "event parameter", "customevent", "customuser"],
    "bot-traffic-detection": ["bot", "bots", "spam", "scraper", "scrapers", "crawler", "fake traffic"],
    "traffic-diagnosis": [
        "traffic drop", "traffic drops", "traffic dropped", "drop in traffic", "traffic decline",
        "traffic decreased", "traffic fell", "traffic loss", "traffic spike", "why did traffic",
        "spike", "anomaly", "drop", "decline", "investigate",
    ],
    "ga4-limitations": ["limitation", "limitations", "limits", "quota", "quotas", "not supported", "cannot"],
    "ai-referral-analysis": [
        "ai referral", "ai referrals", "ai traffic", "chatgpt", "claude", "perplexity",
        "gemini", "openai", "llm", "ai assistant", "ai search",
    ],
    "ecommerce-analysis": [
        "ecommerce", "e-commerce", "revenue", "purchase", "purchases", "aov", "average order value",
        "funnel", "funnel analysis", "checkout", "cart", "add to cart", "sales", "refund",
    ],
    "channel-acquisition": [
        "acquisition", "channel", "channels", "channel group", "traffic source", "session source",
        "source medium", "where users come from", "channel performance",
    ],
    "content-performance": [
        "content", "content performance", "pages", "top pages", "landing page", "blog",
        "article", "scroll", "engagement",
    ],
    "geo-device-segmentation": [
        "geo", "country", "city", "region", "device", "device category", "mobile",
        "desktop", "operating system", "browser",
    ],
    "unassigned-traffic": ["unassigned", "not set", "not provided", "missing channel"],
    "campaign-utm-analysis": [
        "campaign", "campaigns", "campaign results", "utm", "utm_campaign", "utm_source",
        "utm_medium", "utm_content", "utm_term", "promo", "promotion", "promotions",
        "creative", "ad content", "tagged link", "tagged links", "manual campaign",
        "email campaign", "google ads campaign",
    ],
    "ga4-health-check": [
        "health check", "health", "audit", "data quality", "duplicate purchases",
        "self referral", "self referrals", "setup audit",
    ],
    "key-events-monitoring": [
        "key event", "key events", "keyevent", "keyevents", "key event monitoring",
        "conversion", "conversions", "conversion tracking", "monitoring", "transaction id",
        "transactionid", "purchase monitoring", "re-tagging", "retagging", "event count",
        "eventcount", "goals", "transaction completeness",
    ],
    "traffic-overview-recipes": [
        "traffic overview", "overview", "traffic", "traffic report", "traffic summary",
        "traffic trend", "traffic trends", "sessions", "users", "active users", "total users",
        "period over period", "period comparison", "week over week", "month over month",
        "hostname", "host", "hosts", "daily traffic", "weekly traffic",
    ],
    "new-vs-returning-segmentation": [
        "new vs returning", "new versus returning", "new vs returning users", "new users",
        "returning users", "newvsreturning", "new vs repeat", "repeat users", "cohort",
        "cohorts", "retention", "loyalty", "first time users",
    ],
    "realtime-and-today": [
        "realtime", "real time", "real-time", "today", "yesterday", "live", "live traffic",
        "intraday", "last 30 minutes",
    ],
    "ga4-property-onboarding": [
        "property onboarding", "onboard", "onboarding", "new property", "new site", "new ga4 property",
        "create property", "create ga4 property", "create a property", "provision", "provisioning",
        "measurement id", "measurement_id", "web stream", "data stream", "data streams", "stream",
        "tag id", "tracking id", "set up a new property",
    ],
}


def _norm(text: str) -> str:
    cleaned = "".join(c if c.isalnum() else " " for c in (text or "").lower())
    return " ".join(cleaned.split())


def match_skill(query: str) -> str | None:
    """Best skill for a natural-language ask, or None when nothing matches.

    Exact slugs are handled by the caller; this only resolves loose phrases
    such as "traffic drop" or "campaign utm". Multi-word alias hits score 3,
    single-token hits score 1; ties keep catalogue order.
    """
    q = _norm(query)
    if not q:
        return None
    padded = f" {q} "
    tokens = set(q.split())
    best, best_score = None, 0
    for name in GA4_SKILLS:
        score = 0
        for alias in SKILL_ALIASES.get(name, ()):
            a = _norm(alias)
            if not a:
                continue
            if " " in a:
                if f" {a} " in padded:
                    score += 3
            elif a in tokens:
                score += 1
        if score > best_score:
            best, best_score = name, score
    return best


def _fetch_repo_file(rel: str, cache_key: str) -> str | None:
    """Fetch one repo file from GitHub, falling back to the bundled copy, cached."""
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached
    content = None
    try:
        req = urllib.request.Request(
            f"{SKILLS_BASE}/{rel}", headers={"User-Agent": "google-analytics-mcp"}
        )
        with urllib.request.urlopen(req, timeout=SKILLS_FETCH_TIMEOUT) as resp:
            content = resp.read().decode("utf-8", "replace")
    except Exception:
        pass
    if content is None:
        local = _LOCAL_SKILLS_DIR / rel
        if local.is_file():
            content = local.read_text(encoding="utf-8")
    if content is not None:
        _cache_set(cache_key, content)
    return content


def fetch_skill_markdown(name: str) -> str | None:
    """The skill's canonical `skills/<name>/SKILL.md`, GitHub-first with the
    bundled copy as the offline fallback. Cached with `SKILLS_CACHE_TTL`."""
    if name not in GA4_SKILLS:
        return None
    return _fetch_repo_file(f"{name}/SKILL.md", f"skill:{name}")


def fetch_skill_index() -> str | None:
    """The skills index (`skills/index.md`), same loader and cache."""
    return _fetch_repo_file("index.md", "index")


def fetch_skill_markdowns(names) -> dict[str, str]:
    """Fetch several skills concurrently, returning the ones that loaded."""
    names = list(names)
    if not names:
        return {}
    workers = min(SKILLS_FETCH_WORKERS, len(names))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(fetch_skill_markdown, names))
    return {name: raw for name, raw in zip(names, results) if raw is not None}
