---
slug: /ga4-realtime-monitoring-with-ai/
title: "Monitor Realtime GA4 Traffic Spikes with Claude & AI"
description: "Check live 30-minute GA4 traffic, verify new tracking deploys, and inspect sudden traffic spikes inside Claude or ChatGPT using run_realtime_report."
group: playbooks
nav: "Realtime Spike Checks"
order: 7
---

# Monitor Realtime GA4 Traffic Spikes with Claude & ChatGPT

**Use GA4's `run_realtime_report` endpoint to inspect `activeUsers`, `screenPageViews`, `eventCount`, and `keyEvents` over the trailing `30` minutes using Realtime-only dimensions (`minutesAgo`, `unifiedScreenName`, `eventName`, `country`, `city`, `deviceCategory`).** Realtime verifies tracking changes within 60 seconds and catches cloud-datacenter bot spikes hours before standard GA4 reports settle.

| API Field Group | Supported in `run_realtime_report`? | Exact Field Names |
| --- | --- | --- |
| Live Metrics | Yes (`last 30 minutes`) | `activeUsers`, `screenPageViews`, `eventCount`, `keyEvents` |
| Realtime Dimensions | Yes | `minutesAgo` (`00`–`29`), `unifiedScreenName`, `eventName`, `city`, `country`, `deviceCategory`, `platform` |
| Attribution Dimensions | No (use `get_ga4_data` later) | `sessionDefaultChannelGroup`, `sessionSource`, `landingPagePlusQueryString` |

## Which fields work in `run_realtime_report` vs standard reports?

## Which three Realtime checks catch deploy bugs and bot surges fast?

### 1. Verify a tracking tag or consent change right after deploy
After shipping a `gtag.js`, GTM, or Consent Mode change, ask Claude to pull `eventName` and `unifiedScreenName` in Realtime. Confirm `page_view` and your custom `keyEvents` appear within 60 seconds of visiting the site.

### 2. Triage a sudden live spike (humans vs. datacenter bots)
Pull `country`, `city`, and `deviceCategory` alongside `activeUsers` and `screenPageViews` over the last 30 minutes. A sudden wave of `activeUsers` concentrated in a single cloud datacenter city (e.g., Ashburn, Boardman, Council Bluffs) with `minutesAgo` clustered into 1–2 minutes is usually an automated scraper run, not a viral launch ([Bot traffic detection](/skills/bot-traffic-detection/)).

### 3. Minute-by-minute launch monitoring
Group by `minutesAgo` (`00`–`29`) and `eventName` to watch whether a social post, newsletter send, or Product Hunt launch is accelerating or decaying right now.

## Copy-paste prompt for Claude or ChatGPT

```text
Run a live GA4 Realtime check (last 30 minutes) using run_realtime_report:
1. Total activeUsers, screenPageViews, and eventCount broken down by deviceCategory and top 10 cities.
2. Top 15 unifiedScreenName pages and eventName counts to verify page_view and key events are firing.
3. Group activeUsers by minutesAgo so I can see whether traffic over the last 30 minutes is rising, flat, or spiking in a single burst.
```

## FAQ

### Why does `sessionDefaultChannelGroup` fail inside `run_realtime_report`?
GA4 attribution modeling runs asynchronously after session timeout; Realtime intentionally omits session channel fields to return sub-minute event streams.

### How can I tell a genuine Product Hunt or social spike from a scraper surge in Realtime?
Check `city` and `minutesAgo`: real launches spread across consumer cities and 15–30 minutes, while bots cluster inside one cloud city (`Ashburn`, `Boardman`, `Council Bluffs`) inside a 1–2 minute window.
