---
slug: /ga4-weekday-hourly-app-version-ai/
title: "Analyze GA4 Weekday, Hourly & App Data in AI"
description: "Query dayOfWeek, hour, appVersion, and crash-related event spikes in GA4 using Claude or ChatGPT to isolate B2B cycles and mobile rollouts."
group: playbooks
nav: "Weekday, Hourly & App"
order: 16
---

# Analyze GA4 Day-of-Week, Hourly & Mobile App Versions

Telemetry shows two specialized time and release patterns that analysts query repeatedly:
1. **Day-of-week & hourly timing** (*"Day of week distribution"*, *"hourly traffic pattern"*) — vital for B2B products whose traffic drops 60% on weekends and news/developer sites checking regional timezones.
2. **Mobile app releases & crashes** (*"active users by app version"*, *"check whether `app_exception` events spike on Android 2.10.x"*).

## Exact Dimensions & Indexing Rules

- **`dayOfWeek` returns `"0"` through `"6"`**: GA4 numbers days as `0 = Sunday`, `1 = Monday`, ..., `6 = Saturday` (or pair `dayOfWeekName` if available in your property schema so AI never mislabels `0` as Monday).
- **`hour` uses `"00"` through `"23"`** in the property's configured timezone (`Admin > Property Details`), **not** UTC unless your property is set to UTC.
- **App rollouts**: use `appVersion`, `operatingSystem`, and `operatingSystemWithVersion` with `activeUsers`, `screenPageViews`, and filtered `eventCount` (such as `app_exception` or `first_open`).

## 1. Day-of-Week Traffic Distribution (28 complete days = 4 full weeks)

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

## Related Guides

- Using matched weekdays in morning reports: [Daily Brief & Anomaly Check](/ga4-daily-brief-anomaly-check-ai/).
- Checking release before/after shifts: [Measure Release & Title Changes](/measure-release-title-change-ga4-gsc-ai/).
- Country and device segmentation: [Geo & Device Skill](/skills/geo-device-segmentation/).
