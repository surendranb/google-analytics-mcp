---
slug: /ga4-weekday-hourly-app-version-ai/
title: "Analyze GA4 Weekday, Hourly & App Data in AI"
description: "Query dayOfWeek, hour, appVersion, and crash-related event spikes in GA4 using Claude or ChatGPT to isolate B2B cycles and mobile rollouts."
group: playbooks
nav: "Weekday, Hourly & App"
order: 16
---

# Analyze GA4 Day-of-Week, Hourly & Mobile App Versions

**Query `dayOfWeek` (`0 = Sunday` through `6 = Saturday`) plus `dayOfWeekName` over exact multiples of 7 days (`28daysAgo` to `yesterday`), query `hour` (`00`–`23`) in property local time, and use `appVersion` + `operatingSystem` with `eventName` (`screen_view`, `app_exception`) to inspect mobile releases.** Equal weekday counts prevent Monday or weekend weighting bias in [Claude](/ga4-mcp-for-claude/) summaries.

| Use Case | Exact Dimensions | Metrics & Window Rule | Watchout / Formatting |
| --- | --- | --- | --- |
| B2B weekday vs weekend split | `dayOfWeek`, `dayOfWeekName` | `sessions`, `keyEvents` (`28daysAgo`..`yesterday`) | Pick multiples of `7` days; `0` = Sunday |
| Hourly traffic peak | `hour` | `sessions`, `activeUsers` (`14daysAgo`..`yesterday`) | Uses property Admin timezone, not UTC |
| App release & crash tracking | `appVersion`, `operatingSystem` | `activeUsers`, `eventCount` filtered to `app_exception` | Pair with `date` to spot delayed crash uploads |

## How do I map GA4 `dayOfWeek` numbers and property timezones?

- **`dayOfWeek` returns `"0"` through `"6"`**: GA4 numbers days as `0 = Sunday`, `1 = Monday`, ..., `6 = Saturday` (or pair `dayOfWeekName` if available in your property schema so AI never mislabels `0` as Monday).
- **`hour` uses `"00"` through `"23"`** in the property's configured timezone (`Admin > Property Details`), **not** UTC unless your property is set to UTC.
- **App rollouts**: use `appVersion`, `operatingSystem`, and `operatingSystemWithVersion` with `activeUsers`, `screenPageViews`, and filtered `eventCount` (such as `app_exception` or `first_open`).

## How do I pull 28-day weekday curves and app build error counts?

Always pull an exact multiple of 7 days (e.g., `28daysAgo` to `yesterday`) so every weekday gets equal representation (4 Mondays, 4 Tuesdays, etc.):

```json
{
  "dimensions": ["dayOfWeek", "dayOfWeekName"],
  "metrics": ["sessions", "engagedSessions", "keyEvents"],
  "date_ranges": [{"start_date": "28daysAgo", "end_date": "yesterday"}],
  "order_bys": [{"dimension": {"dimensionName": "dayOfWeek"}, "desc": false}]
}
```

## 2. Mobile App Version Adoption & Crash Rate Check

```json
{
  "dimensions": ["appVersion", "operatingSystem"],
  "metrics": ["activeUsers", "screenPageViews", "eventCount"],
  "dimension_filter": {
    "filter": {
      "fieldName": "eventName",
      "inListFilter": {"values": ["screen_view", "app_exception"]}
    }
  },
  "date_ranges": [{"start_date": "14daysAgo", "end_date": "yesterday"}],
  "limit": 50
}
```

To verify late-uploaded crashes after an update, pair `appVersion` with `date` and check whether `app_exception` concentrates on the newly shipped build vs older cached builds.

## Copy-paste prompt for Claude or ChatGPT

```text
Analyze temporal patterns and version splits in my GA4 property:
1. Over an exact 28-day window ending yesterday, pull sessions, engagedSessions, and keyEvents by dayOfWeekName and hour so I can see peak hours and weekend drop-off.
2. If mobile app data exists (check metadata for appVersion), list activeUsers and app_exception counts across appVersion and operatingSystem for the last 14 days.
```

## FAQ

### Does GA4 `hour` report in UTC or my local timezone?
GA4 `hour` (`"00"` to `"23"`) reports strictly in the timezone configured under **Admin > Property Settings > Reporting time zone**.

### Why must day-of-week pulls use 7, 14, or 28 completed days?
An uneven window like 10 days contains two of some weekdays and one of others, skewing total sessions toward the extra days.

## Related Guides

- Using matched weekdays in morning reports: [Daily Brief & Anomaly Check](/ga4-daily-brief-anomaly-check-ai/).
- Checking release before/after shifts: [Measure Release & Title Changes](/measure-release-title-change-ga4-gsc-ai/).
- Country and device segmentation: [Geo & Device Skill](/skills/geo-device-segmentation/).
