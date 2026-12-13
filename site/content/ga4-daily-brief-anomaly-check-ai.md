---
slug: /ga4-daily-brief-anomaly-check-ai/
title: "Run Daily GA4 Briefs & Anomaly Checks in AI"
description: "Automate a daily GA4 + Search Console morning brief and 14-day traffic anomaly baseline in Claude or ChatGPT without rate math errors."
group: playbooks
nav: "Daily Brief & Anomalies"
order: 11
---

# Run a Daily GA4 Brief & 14-Day Anomaly Check

**Pull 14 settled days (`15daysAgo` through `yesterday`, excluding incomplete `today`) with `sessions`, `activeUsers`, `engagedSessions`, and `keyEvents`, then compare `yesterday` against `8daysAgo` (same weekday prior week) by `sessionDefaultChannelGroup`.** Always read `engagementRate` from server `totals` rather than averaging daily rates manually.

| Daily Check | Date Window | Dimensions & Metrics | Why It Prevents False Alerts |
| --- | --- | --- | --- |
| 14-day anomaly baseline | `15daysAgo`..`yesterday` | `date` + `sessions`, `activeUsers`, `engagedSessions`, `keyEvents` | Excludes partial `today` intraday lag |
| Same-weekday channel diff | `yesterday` vs `8daysAgo` | `sessionDefaultChannelGroup` + `sessions`, `engagementRate`, `keyEvents` | Neutralizes Monday-vs-Sunday swings |
| Landing URL mover triage | `yesterday` vs `8daysAgo` | `landingPagePlusQueryString` (filtered to moved channel) | Pinpoints exact URL behind a `>20%` shift |

## How do I pull the 14-day baseline and same-weekday channel diff?

### 1. 14-day settled daily trend (`15daysAgo` to `yesterday`)

Exclude `today` because intraday GA4 events lag and bias comparisons downward. Fetch `15daysAgo` through `yesterday` so you always have 14 full days to spot weekday vs weekend spikes:

```json
{
  "dimensions": ["date"],
  "metrics": ["sessions", "activeUsers", "engagedSessions", "keyEvents"],
  "date_ranges": [{"start_date": "15daysAgo", "end_date": "yesterday"}],
  "order_bys": [{"dimension": {"dimensionName": "date"}, "desc": false}]
}
```

### 2. Yesterday vs Same-Weekday-Last-Week (`8daysAgo`)

Do **not** compare Monday against Sunday — B2B and ecommerce sites swing heavily between weekdays and weekends. Run two channel queries for `yesterday` and `8daysAgo` so you compare Monday vs prior Monday (or Tuesday vs prior Tuesday):

```json
{
  "dimensions": ["sessionDefaultChannelGroup"],
  "metrics": ["sessions", "engagedSessions", "engagementRate", "keyEvents"],
  "date_ranges": [{"start_date": "yesterday", "end_date": "yesterday"}]
}
```

### 3. Top moving landing pages (when a channel shifts >20%)

Only when a channel moves significantly, pull `landingPagePlusQueryString` for `yesterday` vs `8daysAgo` filtered to that channel so your morning brief explains *which URL* caused the swing.

## How do I combine a daily GA4 brief with Search Console data?

Remember that **Google Search Console settles 2 to 3 days later than GA4**. Ask the assistant to report the latest complete GSC date alongside GA4 yesterday instead of assuming yesterday's GSC clicks are final.

## Copy-paste prompt for Claude or ChatGPT

```text
Run a daily GA4 morning brief and anomaly check:
1. Pull daily sessions, activeUsers, engagedSessions, and keyEvents from 15daysAgo to yesterday (exclude today). Flag yesterday vs the 14-day mean and standard deviation.
2. Compare yesterday against the exact same weekday 7 days prior (8daysAgo to 8daysAgo) by sessionDefaultChannelGroup. Read engagementRate from server totals rather than averaging daily rates.
3. For any channel that changed by more than 20%, list the top 10 landingPagePlusQueryString movers.
```

## FAQ

### Why should automated morning briefs exclude `today`?
GA4 processes intraday hits with up to 4–24 hour latency; including `today` makes the latest date look artificially depressed compared to completed days.

### Why compare `yesterday` with `8daysAgo` instead of `2daysAgo`?
Many B2B and ecommerce sites swing `30%`–`60%` between weekdays and weekends; `yesterday` vs `8daysAgo` always compares matching days of the week.

## Related Guides

- Need full weekday/hour seasonality? Read [Analyze GA4 Weekday, Hourly & App Data](/ga4-weekday-hourly-app-version-ai/).
- Spotting bot surges in daily checks? See [Bot Traffic Detection Skill](/skills/bot-traffic-detection/).
- Checking live traffic right after a deploy? Use [Realtime Spike Checks](/ga4-realtime-monitoring-with-ai/).
