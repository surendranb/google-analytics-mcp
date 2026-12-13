---
slug: /ga4-cohort-retention-with-claude/
title: "Analyze Repeat Users & Retention in GA4 with Claude"
description: "Measure DAU/WAU/MAU stickiness, new vs returning users, and repeat engagement in GA4 using Claude or ChatGPT without hitting Data API cohort limits."
group: playbooks
nav: "Retention & Stickiness"
order: 5
---

# Analyze Repeat Users & Retention in GA4 with Claude

The Google Analytics 4 Data API (`v1beta`) does **not** expose an automated `runCohortReport` endpoint for classic weekly cohort grids (see [GA4 API Limits](/skills/ga4-limitations/)). Asking an AI agent for *"a weekly retention cohort table"* directly will either fail or force the model to fabricate retention math.

Instead, ask Claude or ChatGPT to pull the exact **repeat-user and rolling active-user signals** the GA4 Data API *does* support accurately.

## Three retention signals the GA4 API serves reliably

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
