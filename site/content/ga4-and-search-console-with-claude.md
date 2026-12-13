---
slug: /ga4-and-search-console-with-claude/
title: "Combine GA4 & Search Console in Claude or ChatGPT"
description: "Query Google Analytics 4 and Google Search Console together in Claude or ChatGPT to separate tracking failures from ranking drops and spot CTR leaks."
group: playbooks
nav: "GA4 + Search Console"
order: 1
---

# Combine GA4 & Search Console in Claude or ChatGPT

Google Analytics 4 tells you what visitors do after landing. Google Search Console tells you how often pages appeared in Google Search and which queries won clicks. Keeping them in separate tabs leaves half of every traffic diagnosis unverified.

Connect both [`google-analytics-mcp`](https://ga4mcp.com/setup/) (or Google's official `analytics-mcp`) and [`google-search-console-mcp`](https://gsc.builditwithai.xyz) inside Claude, ChatGPT, or Cursor so the agent cross-checks both sources in one turn.

## When to run the combined workflow

- Organic traffic dropped in GA4 and you need to know whether the tag broke or Google rankings moved
- Search Console impressions jumped while GA4 sessions stayed flat
- You want to prioritize SEO fixes on pages that actually convert in GA4 (`keyEvents`) instead of chasing vanity clicks

## Step 1 — Separate tracking breaks from ranking drops

Run two parallel checks for the same 28-day window (ending `yesterday` in GA4 and the latest settled GSC date, typically 2–3 days back):

```text
1. Search Console: query `compare_performance` (or daily totals) for `clicks`, `impressions`, `ctr`, and `position` by `date` and `page`.
2. GA4: query `get_ga4_data` with dimensions `["date", "landingPage"]` and metrics `["sessions", "engagedSessions", "keyEvents"]` filtered to `sessionDefaultChannelGroup == "Organic Search"`.
```

| What GSC shows | What GA4 Organic shows | Root cause |
|---|---|---|
| Clicks flat or rising | Sessions fell to ~0 overnight | Tracking snippet, GTM, or Consent Mode broke ([Traffic diagnosis](/skills/traffic-diagnosis/)) |
| Clicks fell alongside rank | Sessions fell proportionally | Real Google ranking or SERP shift |
| Impressions surged, CTR fell | Sessions flat | New deep URLs entered on pages 3–5, diluting averages |
| Clicks steady | Engaged sessions & `keyEvents` fell | Landing-page UX regression or wrong intent traffic |

## Step 2 — Find pages with high GSC clicks and weak GA4 conversion

Join top landing URLs across both tools so you stop optimizing low-value posts:

```text
Prompt for Claude or ChatGPT:
"Pull my top 25 pages by clicks from Search Console over the last 28 settled days, along with impressions, CTR, and position.
Then pull GA4 sessions, engagementRate, and keyEvents by landingPage for Organic Search over the exact same dates.
Join them by URL path and flag pages with strong search clicks but engagementRate below 40% or zero keyEvents."
```

## Step 3 — Find pages that convert in GA4 but sit on page 2 of Google

Flip the direction: ask the agent to sort by GA4 `keyEvents` per organic session first, then pull Search Console positions `8–20` for those exact URLs. Moving a high-converting page from position 12 to position 4 produces immediate revenue or installs without publishing anything new.

## Copy-paste prompt for Claude or ChatGPT

```text
Connect to my GA4 and Search Console MCP servers for the last 28 settled days vs the prior 28 days:
1. In Search Console, list the top 15 pages by absolute click change and top 15 by impression change.
2. In GA4, filter to Organic Search and pull sessions, engagedSessions, engagementRate, and keyEvents for those same landingPage paths.
3. Classify every major mover as: (a) tracking gap, (b) ranking shift, (c) CTR/title problem, or (d) post-click engagement problem.
```
