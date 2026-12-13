---
slug: /ga4-bounce-rate-vs-engagement-rate/
title: "GA4 bounceRate vs engagementRate in Data API"
description: "Understand why GA4 bounceRate differs from Universal Analytics and how engagementRate and averageSessionDuration work in Claude MCP queries."
group: fields
nav: "bounceRate vs engagementRate"
order: 4
---

# GA4 `bounceRate` vs `engagementRate`

In Universal Analytics, bounce rate meant single-page sessions with zero interaction hits. In Google Analytics 4, `bounceRate` is simply the inverse of `engagementRate` (`bounceRate = 1 - engagementRate`).

A GA4 session is counted as **engaged** when any one of three conditions is met:
- The session lasted longer than 10 seconds (configurable up to 60 seconds in Admin).
- A key event fired.
- Two or more pageviews or screen views occurred.

Because a user reading a long technical tutorial for two minutes counts as **engaged** even if they never click a second link, GA4 `bounceRate` is normally much lower than Universal Analytics bounce rate.

## API Formatting Details That Trip Up AI Prompts

1. **Decimal scale (`0` to `1`)**: The GA4 Data API returns `bounceRate` and `engagementRate` as decimals (`0.4215`, meaning `42.15%`), not `42.15`. Tell Claude or ChatGPT whether to format as percentages before summarizing.
2. **`averageSessionDuration` is in seconds**: Wait times like `142.8` represent seconds (`2m 23s`), not milliseconds.
3. **Never average percentages across rows**: A low-traffic landing page with 2 sessions and `100%` bounce rate should never be averaged equally with a 10,000-session page. Always query `sessions` alongside `bounceRate` so weighted totals match the GA4 UI.

```json
{
  "metrics": ["sessions", "engagedSessions", "engagementRate", "bounceRate", "averageSessionDuration"],
  "dimensions": ["landingPagePlusQueryString"],
  "date_ranges": [{"start_date": "30daysAgo", "end_date": "yesterday"}],
  "limit": 20
}
```

## Working Claude & ChatGPT Prompt

```text
Pull sessions, engagedSessions, engagementRate, bounceRate, and averageSessionDuration
for our top 20 landingPagePlusQueryString URLs over the last 30 days. Multiply rates
by 100 for display, convert averageSessionDuration to minutes and seconds, and filter
out landing pages with fewer than 50 sessions.
```

## Related Guides

- Diagnosing sudden engagement changes? See [GA4 Traffic Diagnosis Playbook](/skills/traffic-diagnosis/).
- Checking compatible session metrics? Read [Incompatible Dimensions & Metrics](/ga4-incompatible-dimensions-metrics/).
- Full list of safe API field names: [Common GA4 Metric Names](/skills/common-metric-names/).
