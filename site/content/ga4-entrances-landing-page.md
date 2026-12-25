---
slug: /ga4-entrances-landing-page/
title: "Entrances in GA4: What the Metric Counts and the API Equivalent"
description: "Entrances counts sessions that began on a page. It exists in the GA4 interface but not in the Data API. Use sessions by landingPage to get the same number."
group: fields
nav: "Entrances and landing page"
order: 10
---

# Entrances in GA4: What It Counts and How to Get It from the API

**Entrances is the number of times the first event of a session happened on a page or screen. It is available in the GA4 interface, in reports and Explorations. The Data API has no `entrances` metric.** In the API, read `sessions` by `landingPage` to answer the same question.

| Question | In the GA4 interface | In the Data API |
| --- | --- | --- |
| How many visits started on this page? | Entrances, with the Page path dimension | `sessions` by `landingPage` or `landingPagePlusQueryString` |
| How many visits ended on this page? | Exits, with the Page path dimension | No direct metric |
| How many times was this page viewed? | Views | `screenPageViews` by `pagePath` |
| How many pages per visit? | Views per session | `screenPageViewsPerSession` |

## Why can entrances and landing-page sessions differ slightly?

They are built from different things. Entrances counts the first event of the session, whatever it is. `landingPage` is the page path of the first `page_view` in the session. A session whose first event is not a page view has an entrance and a landing page of `(not set)`. On a normal website the two numbers are close.

## Entrances, sessions and views: which do I use?

- **Views** (`screenPageViews`) counts every load of the page, including repeat views in one visit. Use it for content consumption.
- **Sessions by landing page** counts visits that started there. Use it for acquisition: which pages bring people in.
- **Entrance rate** is entrances divided by views for one page. A high value means the page is mostly a front door. In the API, divide landing-page `sessions` by `screenPageViews` for the same path.

```json
{
  "dimensions": ["landingPage"],
  "metrics": ["sessions", "engagedSessions", "engagementRate", "keyEvents"],
  "date_range_start": "28daysAgo",
  "date_range_end": "yesterday",
  "limit": 50
}
```

```text
Request 1: sessions, engagedSessions and keyEvents by landingPage for the last 28 days, top 50.
Request 2: screenPageViews by pagePath for the same dates, top 50.
Join the two on the path. For each page show views, sessions that started there, and sessions divided by views. List the pages that are mostly entry points and the pages people reach only from inside the site.
```

## How do I review pages per session?

Read `screenPageViewsPerSession` with a session dimension such as `sessionDefaultChannelGroup` or `deviceCategory`. Take the site-wide value from the response totals, not from an average of the rows.

## FAQ

### What are entrances in GA4?
The number of times the first event recorded in a session occurred on a page or screen.

### Is there an entrances metric in the GA4 Data API?
No. Use `sessions` with the `landingPage` dimension.

### What is the difference between entrances and sessions?
For the whole site they are almost the same count. Entrances is reported per page; a session is credited to the page where it started.

### Is there an exits metric in the API?
No. Exits is available in the GA4 interface only.

## Related Guides

- Ask for the landing page report: [Google Analytics MCP server](/)
- Rank pages by results: [Content performance skill](/skills/content-performance/)
- Views vs pageviews: [pageviews vs screenPageViews](/ga4-pageviews-vs-screenpageviews/)
- Empty landing page values: [(not set) and Unassigned](/ga4-not-set-unassigned-other/)

Sources: Google Analytics Help, "Analytics dimensions and metrics"; Google Analytics Data API schema, checked 19 Dec 2026.
