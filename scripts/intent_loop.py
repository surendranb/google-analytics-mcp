#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Incremental self-growing intent discovery loop across PostHog and Amplitude.

Tracks watermark cursors instead of fixed N-day windows so every new question
asked of google-analytics-mcp or google-search-console-mcp accumulates into an
uncovered-topic backlog for ga4mcp.com how-to articles.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIR = ROOT / "site" / "content"
SKILLS_DIR = ROOT / "skills"
DEFAULT_STATE = Path.home() / ".ga4_mcp" / "intent_loop_state.json"

FUZZ_RE = re.compile(
    r"(\.\.<path>|path traversal|win\.ini|/etc/passwd|process\.exit|"
    r"fd leaks|resource exhaustion|fuzz|^[a]{20,}$|^[\"'\\[\]{}\d\W]+$|\x65\x2f\x70|支捴瀯)",
    re.I,
)
NOISE_SET = {"", "none", "(none)", "null", "other", "test", "debugging", "placeholder"}

# Maps intent keywords to existing canonical ga4mcp.com topic slugs.
# Kept declarative so new articles immediately suppress redundant backlog alerts.
COVERAGE_RULES: list[tuple[str, re.Pattern[str]]] = [
    ("/verify-ga4-property-hostnames-claude/", re.compile(r"\b(hostname|which site|which website|which host|which property|which ga4|which domain|接続先プロパティ)\b", re.I)),
    ("/audit-ga4-events-and-funnels-claude/", re.compile(r"\b(list all events|event inventory|which events|events tracked|events exist|events are key|marked as key|event breakdown|configurator rate|form_start|form_submit|イベント一覧|所有事件)\b", re.I)),
    ("/ga4-daily-brief-anomaly-check-ai/", re.compile(r"\b(morning brief|daily brief|anomaly|baseline|yesterday|24h|today-so-far|daily pulse|overview metrics|daily trend|日別|昨日)\b", re.I)),
    ("/reconcile-ga4-vs-meta-google-ads-ai/", re.compile(r"\b(meta claim|paid social.*vs|safari/ios|attribution gap|actual db orders|discrepancy|媒体側cv|媒体)\b", re.I)),
    ("/measure-release-title-change-ga4-gsc-ai/", re.compile(r"\b(before and after|before the|after the|title change|release|migration|experiment|ab test)\b", re.I)),
    ("/find-404-pages-301-redirects-ga4-gsc/", re.compile(r"\b(404|not found|retired url|301|redirect|slug change)\b", re.I)),
    ("/track-scroll-site-search-clicks-ga4-ai/", re.compile(r"\b(scroll|view_search_results|internal site search|site search|file_download|outbound|affiliate_click)\b", re.I)),
    ("/ga4-weekday-hourly-app-version-ai/", re.compile(r"\b(day of week|dayofweek|hour of day|weekday|weekend|appversion|app_exception|app version|曜日|時間帯)\b", re.I)),
    ("/gsc-brand-vs-nonbrand-faq-keywords-claude/", re.compile(r"\b(brand|non-brand|nonbrand|secondary keyword|faq|published|latest available|newest day|data is available)\b", re.I)),
    ("/compare-multiple-ga4-gsc-sites-ai/", re.compile(r"\b(portfolio|across.*sites|comparatif des sites|multiple sites|all properties)\b", re.I)),
    ("/ga4-and-search-console-with-claude/", re.compile(r"\b(search console.*ga4|ga4.*search console|connect.*search console)\b", re.I)),
    ("/find-keyword-cannibalization-gsc-claude/", re.compile(r"\b(cannibal|competing urls|multiple urls)\b", re.I)),
    ("/audit-content-decay-ga4-gsc-ai/", re.compile(r"\b(decay|declining pages|losing traffic|traffic loss)\b", re.I)),
    ("/compare-chatgpt-vs-google-search-ga4/", re.compile(r"\b(chatgpt.*google|ai referral|perplexity|claude\.ai|llm traffic)\b", re.I)),
    ("/ga4-cohort-retention-with-claude/", re.compile(r"\b(cohort|retention|repeat user|returning|stickiness|dau|wau|mau)\b", re.I)),
    ("/ga4-paid-campaign-roi-with-claude/", re.compile(r"\b(utm|campaign|cpc|paid search|roas|unassigned|kampagne)\b", re.I)),
    ("/ga4-realtime-monitoring-with-ai/", re.compile(r"\b(realtime|real-time|live traffic|last 30 minutes)\b", re.I)),
    ("/gsc-ai-search-ctr-audit-claude/", re.compile(r"\b(ctr drop|impression.*ctr|average position)\b", re.I)),
    ("/skills/channel-acquisition/", re.compile(r"\b(channel|acquisition|source|medium|traffic sources|流入元|流量來源)\b", re.I)),
    ("/skills/content-performance/", re.compile(r"\b(landing page|top pages|top landing|content|article|blog|page performance|ランディングページ|頁面)\b", re.I)),
    ("/skills/geo-device-segmentation/", re.compile(r"\b(country|countries|city|geo|device|mobile|desktop|browser|デバイス)\b", re.I)),
    ("/skills/ecommerce-analysis/", re.compile(r"\b(ecommerce|revenue|purchase|product|cart|checkout|aov|売上|購入)\b", re.I)),
    ("/skills/bot-traffic-detection/", re.compile(r"\b(bot|spam|ghost|direct spike)\b", re.I)),
    ("/setup/", re.compile(r"\b(connect|connectivity|connection test|connection check|health check|connector|ping|setup|接続確認)\b", re.I)),
]


def _keychain(service: str, account: str | None = None) -> str:
    cmd = ["security", "find-generic-password", "-s", service, "-w"]
    if account:
        cmd.extend(["-a", account])
    return subprocess.check_output(cmd, stderr=subprocess.DEVNULL).decode().strip()


def _is_noise(intent: str) -> bool:
    s = (intent or "").strip()
    if s.lower() in NOISE_SET or len(s) < 4 or len(s) > 260:
        return True
    return bool(FUZZ_RE.search(s))


def _load_existing_slugs() -> set[str]:
    slugs: set[str] = set()
    for md in CONTENT_DIR.glob("*.md"):
        for line in md.read_text(encoding="utf-8", errors="ignore").splitlines()[:15]:
            if line.startswith("slug:"):
                slugs.add(line.split(":", 1)[1].strip().strip("\"'"))
                break
    for sk in SKILLS_DIR.glob("*/SKILL.md"):
        slugs.add(f"/skills/{sk.parent.name}/")
    return slugs


def _fetch_posthog_since(since_ts: str | None, ph_pat: str) -> tuple[list[dict], str | None]:
    where_ts = f"AND timestamp > parseDateTimeBestEffort('{since_ts}')" if since_ts else ""
    query = f"""
        SELECT
            properties.mcp_server_name AS srv,
            properties.intent AS intent_text,
            count(DISTINCT distinct_id) AS users,
            count() AS calls,
            countIf(properties.status != 'success') AS fails,
            countIf(properties.status = 'success' AND toInt64OrZero(toString(properties.rows_returned)) = 0) AS zeros,
            max(timestamp) AS latest_ts
        FROM events
        WHERE event = 'tool_executed'
          AND properties.mcp_server_name IN ('google-analytics', 'google-search-console', 'google-search-console-mcp')
          AND properties.intent IS NOT NULL AND properties.intent != ''
          AND coalesce(properties.traffic_class, '') != 'internal'
          {where_ts}
        GROUP BY srv, intent_text
        ORDER BY users DESC, calls DESC
        LIMIT 5000
    """
    req = urllib.request.Request(
        "https://us.i.posthog.com/api/projects/489528/query",
        data=json.dumps({"query": {"kind": "HogQLQuery", "query": query}}).encode(),
        headers={"Authorization": f"Bearer {ph_pat}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        rows = json.loads(resp.read().decode()).get("results", [])

    items: list[dict] = []
    max_ts = since_ts
    for srv, txt, users, calls, fails, zeros, latest in rows:
        if latest and (not max_ts or latest > max_ts):
            max_ts = latest
        if _is_noise(txt):
            continue
        items.append({
            "source": f"posthog:{srv}",
            "intent": txt.strip(),
            "users": int(users),
            "calls": int(calls),
            "fails": int(fails),
            "zeros": int(zeros),
        })
    return items, max_ts


def _amp_seg(auth: str, start_ymd: str, end_ymd: str, metric: str = "uniques", filters: list | None = None) -> dict[str, int]:
    ev: dict = {"event_type": "tool_executed", "group_by": [{"type": "event", "value": "intent"}]}
    if filters:
        ev["filters"] = filters
    params = urllib.parse.urlencode({"e": json.dumps(ev), "start": start_ymd, "end": end_ymd, "m": metric})
    req = urllib.request.Request(
        "https://amplitude.com/api/2/events/segmentation?" + params,
        headers={"Authorization": f"Basic {auth}"},
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode()).get("data", {})
            out: dict[str, int] = {}
            for lbl, val in zip(data.get("seriesLabels", []), data.get("seriesCollapsed", [])):
                txt = lbl[1] if isinstance(lbl, list) and len(lbl) > 1 else str(lbl)
                if _is_noise(txt):
                    continue
                v = val[0].get("value", 0) if isinstance(val, list) and val else val
                out[txt.strip()] = int(v or 0)
            return out
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 2:
                time.sleep(3 * (attempt + 1))
                continue
            raise
    return {}


def _fetch_amplitude_since(since_ymd: str, end_ymd: str, amp_key: str, amp_sec: str) -> tuple[list[dict], str]:
    auth = base64.b64encode(f"{amp_key}:{amp_sec}".encode()).decode()
    fail_flt = [{"subprop_type": "event", "subprop_key": "status", "subprop_op": "is not", "subprop_value": ["success"]}]
    zero_flt = [
        {"subprop_type": "event", "subprop_key": "status", "subprop_op": "is", "subprop_value": ["success"]},
        {"subprop_type": "event", "subprop_key": "rows_returned", "subprop_op": "is", "subprop_value": ["0"]},
    ]

    # Slice long windows into <=14-day windows so Amplitude's 1000-series cap does not hide tail intents.
    start_dt = datetime.strptime(since_ymd, "%Y%m%d")
    end_dt = datetime.strptime(end_ymd, "%Y%m%d")
    agg_u: Counter[str] = Counter()
    agg_c: Counter[str] = Counter()
    agg_f: Counter[str] = Counter()
    agg_z: Counter[str] = Counter()

    cur = start_dt
    while cur <= end_dt:
        nxt = min(cur + timedelta(days=13), end_dt)
        s_str, e_str = cur.strftime("%Y%m%d"), nxt.strftime("%Y%m%d")
        for k, v in _amp_seg(auth, s_str, e_str, "uniques").items():
            agg_u[k] = max(agg_u[k], v)
        time.sleep(1.2)
        for k, v in _amp_seg(auth, s_str, e_str, "totals").items():
            agg_c[k] += v
        time.sleep(1.2)
        for k, v in _amp_seg(auth, s_str, e_str, "uniques", fail_flt).items():
            agg_f[k] += v
        time.sleep(1.2)
        for k, v in _amp_seg(auth, s_str, e_str, "uniques", zero_flt).items():
            agg_z[k] += v
        time.sleep(1.2)
        cur = nxt + timedelta(days=1)

    items = [
        {
            "source": "amplitude:google-analytics",
            "intent": txt,
            "users": agg_u[txt],
            "calls": agg_c[txt] or agg_u[txt],
            "fails": agg_f[txt],
            "zeros": agg_z[txt],
        }
        for txt in agg_u
    ]
    return items, end_ymd


def classify_items(items: list[dict], live_slugs: set[str]) -> tuple[dict, list[dict], list[dict]]:
    covered: dict[str, dict] = defaultdict(lambda: {"users": 0, "calls": 0, "fails": 0, "zeros": 0, "examples": []})
    uncovered: list[dict] = []
    pain_hotspots: list[dict] = []

    for it in items:
        txt = it["intent"]
        matched_slug = None
        for slug, rx in COVERAGE_RULES:
            if rx.search(txt) and slug in live_slugs:
                matched_slug = slug
                break
        if matched_slug:
            bucket = covered[matched_slug]
            bucket["users"] += it["users"]
            bucket["calls"] += it["calls"]
            bucket["fails"] += it["fails"]
            bucket["zeros"] += it["zeros"]
            if len(bucket["examples"]) < 5:
                bucket["examples"].append(txt)
            if (it["fails"] + it["zeros"]) >= 2:
                pain_hotspots.append({**it, "slug": matched_slug})
        else:
            uncovered.append(it)

    uncovered.sort(key=lambda x: (-x["users"], -x["calls"]))
    pain_hotspots.sort(key=lambda x: (-(x["fails"] + x["zeros"]), -x["users"]))
    return dict(covered), uncovered, pain_hotspots


def main() -> int:
    parser = argparse.ArgumentParser(description="Incremental self-growing intent discovery across PostHog & Amplitude.")
    parser.add_argument("--state", type=Path, default=DEFAULT_STATE, help="Cursor state JSON path.")
    parser.add_argument("--out", type=Path, default=None, help="Optional JSON/Markdown report output path.")
    parser.add_argument("--commit-cursor", action="store_true", help="Advance saved watermarks after successful run.")
    args = parser.parse_args()

    state = {}
    if args.state.exists():
        state = json.loads(args.state.read_text(encoding="utf-8"))

    ph_since = state.get("posthog_cursor")
    amp_since = state.get("amplitude_cursor_date", "20260915")
    today_ymd = datetime.now(timezone.utc).strftime("%Y%m%d")

    live_slugs = _load_existing_slugs()
    ph_items, new_ph_cursor = _fetch_posthog_since(ph_since, _keychain("PostHog-PAT"))
    amp_items, new_amp_cursor = _fetch_amplitude_since(
        amp_since,
        today_ymd,
        _keychain("agent-core", "AMPLITUDE_API_KEY"),
        _keychain("agent-core", "AMPLITUDE_SECRET_KEY"),
    )

    all_items = ph_items + amp_items
    covered, uncovered, pain_hotspots = classify_items(all_items, live_slugs)

    summary = {
        "window": {"posthog_since": ph_since or "all_time", "posthog_new_cursor": new_ph_cursor, "amplitude_since": amp_since, "amplitude_end": new_amp_cursor},
        "total_clean_intents": len(all_items),
        "covered_slugs_matched": len(covered),
        "uncovered_count": len(uncovered),
        "pain_hotspots_count": len(pain_hotspots),
        "top_uncovered": uncovered[:50],
        "top_pain_hotspots": pain_hotspots[:30],
    }

    print(f"Clean intents fetched: {len(all_items)} (PostHog since={ph_since or 'all_time'}, Amplitude {amp_since}..{new_amp_cursor})")
    print(f"Covered clusters matched: {len(covered)} | Uncovered long-tail intents: {len(uncovered)} | Pain hotspots: {len(pain_hotspots)}")
    print("\nTop 15 uncovered intents:")
    for row in uncovered[:15]:
        print(f"  [{row['source']} u={row['users']} c={row['calls']}] {row['intent'][:100]}")

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    if args.commit_cursor:
        args.state.parent.mkdir(parents=True, exist_ok=True)
        args.state.write_text(json.dumps({"posthog_cursor": new_ph_cursor, "amplitude_cursor_date": new_amp_cursor}, indent=2), encoding="utf-8")
        print("Updated cursor state at", args.state)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
