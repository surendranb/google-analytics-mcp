---
name: realtime-and-today
titleTag: "GA4 Realtime & Today's Traffic with Claude & ChatGPT"
description: "Get today's and yesterday's traffic correctly, including realtime limits and partial-day caveats."
---

# GA4 Realtime and Today's Traffic

**This server queries the GA4 Data API, which has no realtime report. "Today" in the Data API is a partial day: it covers only the hours processed so far, in the property's reporting timezone.** Any number for today is a snapshot that will change — say so instead of comparing it to a full day. It works with `google-analytics-mcp` and Google's official `analytics-mcp`.

## When to use
- "How many visitors today?"
- "Yesterday's pageviews"
- "Daily report: yesterday vs the prior 7-day average"
- "What is traffic doing right now?"

## What the API can and cannot do

| Ask | Answer |
|---|---|
| Yesterday's complete day | Yes — `date_range_end="yesterday"`. |
| Last 7 / 28 complete days | Yes — `7daysAgo` / `28daysAgo` → `yesterday`. |
| Today so far | Partially — `date_range_end="today"`, but only processed hours. |
| Right now / last 30 minutes | No. The Data API has no realtime endpoint. GA4's Realtime report (last 30 minutes) is only in the GA4 UI. |
| Per-hour intraday | No hour dimension in the Data API. Daily granularity only. |

If the human asks "right now", tell them the API cannot answer it, and offer today-so-far with the caveat, or point them at GA4 → Reports → Realtime.

## Partial-day rules

1. **Never compare `today` to a full `yesterday`.** Today has fewer hours; the drop is an artefact of the clock.
2. **A same-time-of-day comparison is the only fair one.** Compare today-so-far to yesterday's total only when today is almost over, and state the caveat.
3. **Data lands late.** Processing lag is typically a few hours and up to ~48 hours for some dimensions, so today's number is a lower bound.
4. **Timezone is the property's reporting timezone**, not UTC and not your machine's. "Today" and "yesterday" resolve in the property timezone (GA4 Admin → Property settings → Reporting time zone). A property set to `America/Los_Angeles` rolls over to a new day while it is still morning in Asia.

## Recipe 1 — Today's traffic so far

```json
{
  "dimensions": [],
  "metrics": ["sessions", "totalUsers", "screenPageViews", "eventCount"],
  "date_range_start": "today",
  "date_range_end": "today"
}
```

Label the answer "today so far (through <property timezone>, partial day)". It is not comparable to a full day.

## Recipe 2 — Yesterday's totals

```json
{
  "dimensions": [],
  "metrics": ["sessions", "totalUsers", "newUsers", "screenPageViews"],
  "date_range_start": "yesterday",
  "date_range_end": "yesterday"
}
```

With no dimensions GA4 returns one aggregate row. For a split by page, add `dimensions: ["pagePath"]` and a `limit`.

## Recipe 3 — Daily report: yesterday vs the prior 7-day average

```json
{
  "dimensions": ["date"],
  "metrics": ["sessions", "totalUsers", "newUsers", "screenPageViews"],
  "date_range_start": "8daysAgo",
  "date_range_end": "yesterday"
}
```

The last row is yesterday; average the seven rows before it. Report the percent difference and name yesterday's weekday — weekend traffic is usually lower, so a Monday compared to a seven-day average including weekends will look high.

For "this week so far vs the same weekdays last week", stop at `yesterday` and pull two equal windows (see `traffic-overview-recipes`).

## Recipe 4 — Today's top pages so far

```json
{
  "dimensions": ["pagePath"],
  "metrics": ["screenPageViews", "sessions"],
  "date_range_start": "today",
  "date_range_end": "today",
  "limit": 20
}
```

Again a partial day: the ranking is indicative, not final. For a stable "top pages" answer use `yesterday` or `28daysAgo → yesterday`.

## Scope and host filters

`totalUsers`, `sessions`, `screenPageViews` and `eventCount` are safe with `date`, `pagePath`, `hostName`, `deviceCategory`, `country`. Add a `hostName` filter to drop staging and `(not set)` hosts (see `traffic-overview-recipes`). Avoid `sessionSource` + `eventCount` or `eventName` + `sessions` — those 400.

## Check before you answer

- Did you end the window at `yesterday` for a complete day?
- Did you state the property timezone when the answer says "today" or "yesterday"?
- Did you label a `today` figure as partial?
- Did you read `totals` for the period figure rather than summing rows?

## FAQ

### Can this MCP pull realtime data?
No. The GA4 Data API is the reporting API and has no realtime report. The Realtime report (last 30 minutes) is a separate GA4 UI feature.

### Why is today's number so low?
Because it is a partial day and processing lags. The number will grow over the day and may still change after midnight in the property timezone.

### Why did "yesterday" change when I pulled it twice?
The Data API reprocesses recent days; a pull taken just after midnight in the property timezone can still be incomplete. Re-pull later in the day for a stable figure.
