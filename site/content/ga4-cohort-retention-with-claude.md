---
slug: /ga4-cohort-retention-with-claude/
title: "Analyze Repeat Users & Retention in GA4 with Claude"
description: "Measure DAU/WAU/MAU stickiness, new vs returning users, and repeat engagement in GA4 using Claude or ChatGPT without hitting Data API cohort limits."
group: playbooks
nav: "Retention & Stickiness"
order: 5
---

# Analyze Repeat Users & Retention in GA4 with Claude

**Because GA4 Data API `v1beta` has no `runCohortReport` endpoint, compute retention from three API-native signals: rolling stickiness (`active1DayUsers / active28DayUsers` and `active7DayUsers / active28DayUsers`), `newVsReturning` conversion splits, and fixed-window `sessions / activeUsers`.** Never sum daily `activeUsers` rows across days, since summing double-counts returning visitors.

| Retention Metric | Dimensions | Healthy Signal | API Constraint |
| --- | --- | --- | --- |
| DAU / MAU (`active1DayUsers / active28DayUsers`) | `date` (`60` days) | Rising trend after feature ships | Pre-computed rolling unique users |
| WAU / MAU (`active7DayUsers / active28DayUsers`) | `date` (`60` days) | `>0.35` for recurring utilities | Read directly from API rows |
| Repeat Share (`newVsReturning`) | `newVsReturning`, `sessionDefaultChannelGroup` | Higher `engagementRate` on `returning` | Check `keyEvents` per segment |
| Visit Frequency (`sessions / activeUsers`) | `landingPage` or `channel` (no `date`) | `>1.4` indicates repeat utility | Single fixed range prevents overlap |

## Which retention metrics does the GA4 Data API support accurately?

### 1. Stickiness ratio (`DAU / MAU` and `WAU / MAU`)
GA4 computes deduped rolling active user windows server-side:
- `active1DayUsers` (DAU)
- `active7DayUsers` (WAU)
- `active28DayUsers` (MAU)

```text
dimensions: ["date"]
metrics: ["active1DayUsers", "active7DayUsers", "active28DayUsers"]
date_range: last 60 days
```

Compute `active1DayUsers / active28DayUsers` (daily stickiness) and `active7DayUsers / active28DayUsers` (weekly stickiness). Never sum daily `activeUsers` rows across days—summing double-counts returning visitors.

### 2. New vs. Returning visitor quality
Split acquisition from retention with `newVsReturning` (`new`, `returning`, `(not set)`):

```text
dimensions: ["newVsReturning"]
metrics: ["activeUsers", "sessions", "engagedSessions", "engagementRate", "keyEvents"]
date_range: last 30 days
```

Check what share of `keyEvents` and `sessions` come from `returning` users compared to `new` users, and inspect `newVsReturning` × `sessionDefaultChannelGroup` to see which channels bring back repeat visitors instead of one-and-done bounces.

### 3. Sessions per active user by landing page or channel
Over a single fixed 30-day window (with no `date` dimension), request `sessions`, `activeUsers`, and `engagedSessions` by `sessionDefaultChannelGroup` or `landingPage` and compute `sessions / activeUsers`. Values near `1.0` are one-off visits; values above `1.4` indicate repeat utility.

## Copy-paste prompt for Claude or ChatGPT

```text
Analyze user retention and repeat usage in GA4 over the last 60 days (working within Data API limits—do not invent cohort tables):
1. Pull daily active1DayUsers, active7DayUsers, and active28DayUsers and calculate weekly DAU/MAU and WAU/MAU stickiness trends.
2. Break down the last 30 days by newVsReturning with activeUsers, sessions, engagementRate, and keyEvents.
3. Cross-tab newVsReturning by sessionDefaultChannelGroup to show which acquisition channels produce returning visitors.
If I need a true signup-date cohort matrix, remind me to open GA4 UI -> Explore -> Cohort exploration.
```

## FAQ

### Can any GA4 MCP server run the Cohort Exploration report from the GA4 UI?
No — Google limits Cohort Exploration grids to the GA4 web interface (`Explore -> Cohort exploration`) and raw BigQuery exports; Data API v1beta exposes rolling `active1DayUsers`, `active7DayUsers`, and `active28DayUsers` instead.

### Why should `sessions / activeUsers` be queried without a `date` dimension?
Leaving out `date` lets GA4 compute exact deduplicated `activeUsers` across the entire 30-day span so repeat visitors count once in the denominator.
