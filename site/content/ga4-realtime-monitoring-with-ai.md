---
slug: /ga4-realtime-monitoring-with-ai/
title: "Monitor Realtime GA4 Traffic Spikes with Claude & AI"
description: "Check live 30-minute GA4 traffic, verify new tracking deploys, and inspect sudden traffic spikes inside Claude or ChatGPT using run_realtime_report."
group: playbooks
nav: "Realtime Spike Checks"
order: 7
---

# Monitor Realtime GA4 Traffic Spikes with Claude & ChatGPT

Standard GA4 reporting queries take hours to settle and can lag 24–48 hours during heavy processing. When you launch a campaign, push a site change, or spot a sudden surge, use GA4's **Realtime API** (`run_realtime_report`) in Claude or ChatGPT to inspect the **last 30 minutes** immediately.

## What `run_realtime_report` can and cannot read

Realtime uses a **different schema** than standard historical reports (`get_ga4_data`):
- **Supported dimensions:** `country`, `city`, `deviceCategory`, `unifiedScreenName`, `eventName`, `minutesAgo`, `platform`
- **Supported metrics:** `activeUsers`, `screenPageViews`, `eventCount`, `keyEvents`
- **Not supported in Realtime:** `sessionDefaultChannelGroup`, `sessionSource`, `landingPage`, or multi-day ranges. For channel attribution, wait for settled standard reports.

## Three practical checks in Claude or ChatGPT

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
