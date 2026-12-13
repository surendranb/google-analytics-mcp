---
slug: /ga4-and-search-console-with-claude/
title: "Combine GA4 & Search Console in Claude or ChatGPT"
description: "Query Google Analytics 4 and Google Search Console together in Claude or ChatGPT to separate tracking failures from ranking drops and spot CTR leaks."
group: playbooks
nav: "GA4 + Search Console"
order: 1
---

# Combine GA4 & Search Console in Claude or ChatGPT

**Connect [`google-analytics-mcp`](/setup/) (or Google's official `analytics-mcp`) alongside [`google-search-console-mcp`](https://gsc.builditwithai.xyz) to query both APIs across matched 28-day settled windows (anchoring GSC `2–3` days prior to `yesterday`).** Cross-checking `clicks` and `position` against `sessions`, `engagementRate`, and `keyEvents` immediately distinguishes broken tags from Google ranking drops and low-converting traffic.

## When should I combine GA4 and Search Console queries?

- Organic traffic dropped in GA4 and you need to know whether the tag broke or Google rankings moved
- Search Console impressions jumped while GA4 sessions stayed flat
- You want to prioritize SEO fixes on pages that actually convert in GA4 (`keyEvents`) instead of chasing vanity clicks

## How do I separate tracking failures from ranking drops?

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

## How do I find high-click SEO pages that fail to convert?

Join top landing URLs across both tools so you stop optimizing low-value posts:

```text
Prompt for Claude or ChatGPT:
"Pull my top 25 pages by clicks from Search Console over the last 28 settled days, along with impressions, CTR, and position.
Then pull GA4 sessions, engagementRate, and keyEvents by landingPage for Organic Search over the exact same dates.
Join them by URL path and flag pages with strong search clicks but engagementRate below 40% or zero keyEvents."
```

## How do I spot page-2 rankings that convert well in GA4?

Flip the direction: ask the agent to sort by GA4 `keyEvents` per organic session first, then pull Search Console positions `8–20` for those exact URLs. Moving a high-converting page from position 12 to position 4 produces immediate revenue or installs without publishing anything new.

## Copy-paste prompt for Claude or ChatGPT

```text
Connect to my GA4 and Search Console MCP servers for the last 28 settled days vs the prior 28 days:
1. In Search Console, list the top 15 pages by absolute click change and top 15 by impression change.
2. In GA4, filter to Organic Search and pull sessions, engagedSessions, engagementRate, and keyEvents for those same landingPage paths.
3. Classify every major mover as: (a) tracking gap, (b) ranking shift, (c) CTR/title problem, or (d) post-click engagement problem.
```

## FAQ

### Why do Search Console clicks differ from GA4 Organic Search sessions?
Search Console counts Google Search click events immediately, while GA4 sessions depend on client-side JS execution, consent acceptance, and session timeout boundaries; expect a `5%`–`20%` difference even on healthy sites.

### Why can I not pull exact search keywords directly from GA4 Data API?
Google keeps query strings inside Google Search Console; the GA4 Data API exposes `landingPagePlusQueryString` and coarse `organicGoogleSearchClicks`, never raw keyword `query` rows.
