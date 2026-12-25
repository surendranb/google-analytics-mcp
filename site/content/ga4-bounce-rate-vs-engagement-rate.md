---
slug: /ga4-bounce-rate-vs-engagement-rate/
title: "GA4 bounceRate vs engagementRate in Data API"
description: "Understand why GA4 bounceRate differs from Universal Analytics and how engagementRate and averageSessionDuration work in Claude MCP queries."
group: fields
nav: "bounceRate vs engagementRate"
order: 4
---

# GA4 `bounceRate` vs `engagementRate`

**In GA4, `bounceRate` equals `1 - engagementRate`, and the Data API returns both as `0`–`1` decimals (`0.4215` = `42.15%`) alongside `averageSessionDuration` in seconds.** A session counts as engaged (`engagementRate`) if it lasts at least 10 seconds, triggers a Key Event, or logs `2+` pageviews — making GA4 `bounceRate` systematically lower than Universal Analytics.

| GA4 API Metric | Raw Format | Definition | Weighted Rule |
| --- | --- | --- | --- |
| `engagementRate` | `0.0` to `1.0` float | `engagedSessions / sessions` | Always read overall total from server `totals` |
| `bounceRate` | `0.0` to `1.0` float | `1 - engagementRate` (single non-engaged hit) | Never arithmetic-average across rows |
| `engagedSessions` | Integer | Sessions lasting `>=10s`, `2+` views, or key event | Safe additive count |
| `averageSessionDuration` | Seconds float (`142.8` = `2m 23s`) | Total engaged time divided by `sessions` | Weight by `sessions` |

## Why do AI summaries miscalculate `bounceRate` across landing pages?

Models frequently average daily or page-level percentages equally instead of weighting by `sessions`: a dead test URL with `2` sessions and `100%` bounce rate skews an unweighted mean against a `10,000`-session page. Always query `sessions` alongside `bounceRate` and `engagementRate`, read overall figures from server `totals`, and multiply decimals by `100` for display.

```json
{
  "metrics": ["sessions", "engagedSessions", "engagementRate", "bounceRate", "averageSessionDuration"],
  "dimensions": ["landingPagePlusQueryString"],
  "limit": 20,
  "date_range_start": "30daysAgo",
  "date_range_end": "yesterday"
}
```

```text
Pull sessions, engagedSessions, engagementRate, bounceRate, and averageSessionDuration for the top 20 landingPagePlusQueryString URLs over the last 30 days. Convert rates to percentages, convert duration to minutes and seconds, exclude rows below 50 sessions, and report overall site rates from server totals only.
```

## FAQ

### Why is my GA4 bounce rate 35% when Universal Analytics showed 75%?
In GA4, anyone who reads a page for 10+ seconds (or triggers `scroll` / a key event) counts as engaged (`0%` bounced), whereas Universal Analytics counted single-page reads as bounces regardless of dwell time.

### What units does `averageSessionDuration` return in the API?
Seconds as a decimal float (`185.4` means `3 minutes 5 seconds`), whereas the GA4 Data API returns `engagementRate` and `bounceRate` as `0`–`1` proportions.

### Can I change the 10-second engagement timer?
Yes — under GA4 Admin > Data Streams > Configure tag settings > Adjust session timeout, you can raise the engaged session threshold up to `60` seconds.

## Related Guides

- Query both rates side by side: [Google Analytics MCP server](/)
- Traffic drop checks: [Traffic Diagnosis Skill](/skills/traffic-diagnosis/)
- Checking valid session metrics: [Incompatible Dimensions & Metrics](/ga4-incompatible-dimensions-metrics/)
- All standard field aliases: [Common GA4 Metric Names](/skills/common-metric-names/)
