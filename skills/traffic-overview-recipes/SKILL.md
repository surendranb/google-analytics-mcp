---
name: traffic-overview-recipes
titleTag: "GA4 Traffic Overview Recipes for Claude & ChatGPT"
description: "Standard GA4 traffic overview recipes: sessions/users/activeUsers/views, hostName filters, and period-over-period comparisons."
---

# GA4 Traffic Overview Recipes

**The "how is traffic doing" question has one correct recipe: pick the right count (users, new users, sessions, views), scope it to your real hostname, and compare equal-length windows ending `yesterday`.** People, sessions, active users and views are not interchangeable, and GA4 will happily return whichever you name — so this skill fixes the definitions first. It works with `google-analytics-mcp` and Google's official `analytics-mcp`.

## When to use
- "How much traffic did we get this week / month?"
- "Show me daily traffic for the last 28 days"
- "Compare this week to last week"
- "How many active users do we have?"

## Pick the right metric

| Question | Metric | What it really counts |
|---|---|---|
| People who visited | `totalUsers` | Distinct users with any event in the window (includes non-engaged sessions). |
| People who engaged / triggered | `activeUsers` | Distinct users who had an engaged session, first visit or key event. |
| First-time visitors | `newUsers` | Users whose first visit was in the window. |
| Visits | `sessions` | Visits; one user can have several. |
| Pageviews | `screenPageViews` | Views of app screens and web pages. |
| Engaged visits | `engagedSessions` | Sessions with ≥10s engagement, a conversion or ≥2 pageviews. |
| Engagement rate | `engagementRate` | Engaged sessions ÷ sessions. |

Rules of thumb:
- Report **users or sessions, never both added together**. `totalUsers` and `sessions` answer different questions.
- `activeUsers` is the GA4 Home-card "active users" figure; the UI also shows 1-day / 7-day / 28-day active users, but the Data API returns the active users **in the requested date window**.
- "Users" in a weekly report usually means `totalUsers`; "visitors" usually means `activeUsers`. State which one you used.

## Recipe 1 — Daily traffic overview

```json
{
  "dimensions": ["date"],
  "metrics": ["sessions", "totalUsers", "newUsers", "engagedSessions", "screenPageViews", "engagementRate"],
  "date_range_start": "28daysAgo",
  "date_range_end": "yesterday"
}
```

Use the `totals` object in the response for the period figure. Do not sum the daily rows yourself — GA4 computes the period totals server-side, and summing users double-counts.

## Recipe 2 — Scope to the production hostname

A property often collects staging, preview or `(not set)` hosts whose traffic silently inflates the overview. First list what is being collected:

```json
{
  "dimensions": ["hostName"],
  "metrics": ["sessions", "screenPageViews"],
  "date_range_start": "28daysAgo",
  "date_range_end": "yesterday"
}
```

Then add the host filter to every overview query:

```json
{
  "dimensions": ["date"],
  "metrics": ["sessions", "totalUsers", "screenPageViews"],
  "date_range_start": "28daysAgo",
  "date_range_end": "yesterday",
  "dimension_filter": {"filter": {"fieldName": "hostName", "stringFilter": {"matchType": "EXACT", "value": "www.example.com"}}}
}
```

Use `CONTAINS` instead of `EXACT` when both `example.com` and `www.example.com` should count.

## Recipe 3 — Week over week, or any period-over-period

The Data API has no built-in comparison in one call. Run two calls with equal-length, non-overlapping windows that end on the same weekday:

```json
{
  "dimensions": [],
  "metrics": ["sessions", "totalUsers", "newUsers", "screenPageViews"],
  "date_range_start": "7daysAgo",
  "date_range_end": "yesterday"
}
```

```json
{
  "dimensions": [],
  "metrics": ["sessions", "totalUsers", "newUsers", "screenPageViews"],
  "date_range_start": "14daysAgo",
  "date_range_end": "8daysAgo"
}
```

- Change: `((current - prior) / prior) * 100`.
- `7daysAgo` → `yesterday` is seven complete days; the prior window is `14daysAgo` → `8daysAgo`.
- Never compare a partial `today` window against a full prior day.
- Compare like with like: Monday to Monday, full weeks to full weeks. Weekend and weekday traffic differs enough to dominate a small change.

## Recipe 4 — Daily report: yesterday vs the prior 7-day average

```json
{
  "dimensions": ["date"],
  "metrics": ["sessions", "totalUsers", "newUsers", "screenPageViews"],
  "date_range_start": "8daysAgo",
  "date_range_end": "yesterday"
}
```

Take the last row as yesterday and average the seven rows before it. Report the percent difference and say whether yesterday was a weekday or weekend day; aggregate `totals` for the whole window only if you need the period figure.

## Recipe 5 — Breakdown by channel, device or country

```json
{
  "dimensions": ["sessionDefaultChannelGroup"],
  "metrics": ["sessions", "engagedSessions", "engagementRate", "totalUsers"],
  "date_range_start": "28daysAgo",
  "date_range_end": "yesterday"
}
```

Swap `sessionDefaultChannelGroup` for `deviceCategory` or `country`, or add it as a second dimension (`["date", "sessionDefaultChannelGroup"]` for a daily split). For per-page traffic use `pagePath` with `screenPageViews` and `engagementRate` (see `content-performance`).

## Safe combinations

`date`, `hostName`, `deviceCategory`, `country`, `city`, `pagePath` are universally compatible with `sessions`, `totalUsers`, `newUsers`, `activeUsers`, `engagedSessions`, `screenPageViews`, `engagementRate`. Session-scoped dimensions (`sessionDefaultChannelGroup`, `sessionSource`, `sessionMedium`) pair with session metrics (`sessions`, `engagedSessions`, `engagementRate`, `averageSessionDuration`) and `totalUsers` — not with `eventCount`. If GA4 answers with "please add/remove … to make the request compatible", drop the metric it names rather than retrying.

## FAQ

### Why do users and sessions not add up?
They count different things. One user can have many sessions. A period's `totalUsers` can be lower than the sum of its daily users because the same person visits on several days — which is why the `totals` object is the period figure.

### Why is the total smaller than the sum of my daily rows?
Because `totalUsers` is de-duplicated across the whole window. Always read `totals`.

### Is this realtime?
No. The Data API returns processed data with a lag of hours to ~48 hours for some dimensions. For "today so far" and realtime limits see the `realtime-and-today` skill.
