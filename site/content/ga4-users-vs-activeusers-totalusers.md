---
slug: /ga4-users-vs-activeusers-totalusers/
title: "GA4 users vs activeUsers vs totalUsers in API"
description: "Fix unknown metric users in GA4 Data API calls. Compare activeUsers, totalUsers, and newUsers when querying GA4 via Claude or ChatGPT."
group: fields
nav: "users vs activeUsers"
order: 2
---

# GA4 `users` vs `activeUsers` vs `totalUsers`

There is no metric called `users` in the Google Analytics 4 Data API. Asking Claude or ChatGPT to "show daily users" frequently triggers a schema error on `users` unless your AI prompt or MCP server maps it explicitly to `activeUsers` or `totalUsers`.

| API Metric | What GA4 Counts | Matches UI "Users" Column? |
| --- | --- | --- |
| `activeUsers` | Users with an engaged session or `first_visit` / `first_open` in the range | Yes (default "Users" in GA4 standard reports) |
| `totalUsers` | Distinct users who logged any event in the range (engaged or not) | Matches Explorations when `Total users` is selected |
| `newUsers` | Users whose `first_visit` or `first_open` event occurred in the range | Matches "New users" in Acquisition reports |
| `users` | Invalid in GA4 Data API v1beta | Causes `400 Field users is not a valid metric` |

## Why `activeUsers` and `totalUsers` Diverge

On sites with high bounce rates or short bot visits that fire a single `page_view` without scrolling or spending 10 seconds on the page, `totalUsers` can be noticeably higher than `activeUsers`. Bot bursts that fail the engagement threshold inflate `totalUsers` while leaving `activeUsers` flat.

When diagnosing sudden traffic swings with AI:

- Compare `totalUsers` alongside `activeUsers` and `engagedSessions`.
- If `totalUsers` spikes while `activeUsers` and `engagedSessions` remain flat, inspect `country` and `deviceCategory` for headless scrapers using [Bot Traffic Detection](/skills/bot-traffic-detection/).
- Do not sum daily `activeUsers` across rows to compute a monthly unique user total — always query `activeUsers` across the full date range without a `date` dimension.

```json
{
  "metrics": ["activeUsers", "totalUsers", "newUsers", "engagedSessions"],
  "dimensions": ["sessionDefaultChannelGroup"],
  "date_ranges": [{"start_date": "30daysAgo", "end_date": "yesterday"}]
}
```

## Working Claude & ChatGPT Prompt

```text
Pull activeUsers, totalUsers, newUsers, and engagedSessions grouped by
sessionDefaultChannelGroup for the last 30 days. Flag any channel where
totalUsers exceeds activeUsers by more than 40% so we can check for bot traffic.
```

## Related Guides

- Next metric trap: [`pageviews` vs `screenPageViews`](/ga4-pageviews-vs-screenpageviews/).
- Check valid user-scoped dimensions in [GA4 Attribution Scope](/skills/attribution-scope/).
- Full setup instructions for Claude Desktop and ChatGPT: [Setup Guide](/setup/).
