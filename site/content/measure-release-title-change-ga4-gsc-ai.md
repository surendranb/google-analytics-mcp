---
slug: /measure-release-title-change-ga4-gsc-ai/
title: "Measure SEO Title & Release Changes in GA4 & GSC"
description: "Run clean before/after evaluations of SEO title edits, page redesigns, and product releases in GA4 and Search Console using Claude or ChatGPT."
group: playbooks
nav: "Before/After Releases"
order: 13
---

# Measure SEO Title Edits, Page Redesigns & Releases in GA4 & GSC

One of the highest-signal patterns in telemetry logs is before/after evaluation: *"Compare Search Console CTR before and after the October title update"* or *"Compare homepage calculator engagement before and after our November release."*

Comparing uneven day counts (e.g., 12 days after launch vs 30 days before) or ignoring Search Console's 2–3 day settlement delay corrupts the verdict. Here is the clean two-window protocol.

## Step 1 — Enforce Equal-Length Matched-Weekday Windows

Pick exact matching day counts starting on the **same day of the week** on both sides of the change date, excluding deployment day if the rollout went out mid-day.

- Example for a release on Wednesday Nov 5 (measured through Tuesday Nov 18 = **14 days**):
  - **After window:** `2026-11-05` to `2026-11-18` (Wed–Tue, 14 days)
  - **Before window:** `2026-10-22` to `2026-11-04` (Wed–Tue, 14 days)

## Step 2 — Run Parallel GA4 + Search Console Checks

| What changed | Query in Search Console | Query in GA4 |
| --- | --- | --- |
| `<title>` or `<meta>` edit | `clicks`, `impressions`, `ctr`, `position` for that exact `page` URL across before/after windows | `sessions`, `engagementRate`, `keyEvents` filtered to `landingPagePlusQueryString` matching that URL and `Organic Search` |
| Onboarding / UX redesign | Optional (ensure organic rankings didn't coincidentally drop) | `sessions`, `engagedSessions`, `averageSessionDuration`, `keyEvents` by `landingPagePlusQueryString` and `deviceCategory` |
| Mobile app version release | Not applicable | `activeUsers`, `screenPageViews`, and `eventCount` for error/milestone events by `appVersion` and `operatingSystem` |

```json
{
  "dimensions": ["landingPagePlusQueryString", "deviceCategory"],
  "metrics": ["sessions", "engagedSessions", "engagementRate", "keyEvents"],
  "dimension_filter": {
    "filter": {
      "fieldName": "landingPagePlusQueryString",
      "stringFilter": {"matchType": "BEGINS_WITH", "value": "/calculator/"}
    }
  },
  "date_ranges": [{"start_date": "2026-11-05", "end_date": "2026-11-18"}]
}
```

## Copy-paste prompt for Claude or ChatGPT

```text
Evaluate the impact of our change shipped on [YYYY-MM-DD]:
1. Use equal-length day windows starting on the same weekday before and after the release date, respecting Google Search Console's 3-day lag for GSC pulls.
2. In Search Console (for the target URL), compare clicks, impressions, average CTR, and average position before vs after, plus top query movers.
3. In GA4, filter landingPagePlusQueryString to that URL and compare sessions, engagementRate, averageSessionDuration, and keyEvents split by deviceCategory (mobile vs desktop).
```

## Related Guides

- Diagnosing CTR drops from rank dilution? Read [GSC CTR & Rank Diagnosis](/gsc-ai-search-ctr-audit-claude/).
- Checking mobile release versions? Read [Weekday, Hourly & App Versions](/ga4-weekday-hourly-app-version-ai/).
- Full cross-tool setup: [GA4 & Search Console Workflow](/ga4-and-search-console-with-claude/).
