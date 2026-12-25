---
name: new-vs-returning-segmentation
titleTag: "GA4 New vs Returning Users with Claude & ChatGPT"
description: "Split users and sessions by new vs returning, and the GA4 scope limits that break those splits."
---

# New vs Returning Segmentation in GA4

**GA4's `newVsReturning` dimension is convenient but restricted: it is user-scoped, its values are `new` and `returning`, and it refuses most metric and date combinations with a 400.** This skill gives the queries that work, the order-of-magnitude approximations that survive the API's limits, and where `firstUser` dimensions and cohorts are the right tool instead. It works with `google-analytics-mcp` and Google's official `analytics-mcp`.

## When to use
- "How many of this week's users are new vs returning?"
- "Are returning users more engaged than new users?"
- "Is growth coming from new or repeat visits?"
- "Show new vs returning by weekday"

## The dimension and what it allows

| Field | Values | Notes |
|---|---|---|
| `newVsReturning` | `new`, `returning` | User-scoped audience dimension. A user is `new` only on the date of their first visit, `returning` on every later visit. |
| `newUsers` | count | Users whose first visit was in the window. Compatible with `date` and most dimensions. |
| `totalUsers` | count | All distinct users in the window. |
| `activeUsers` | count | Distinct users with an engaged session, first visit or key event. |
| `firstUserSource`, `firstUserMedium`, `firstUserDefaultChannelGroup`, `firstUserCampaignName` | text | How the user FIRST arrived (acquisition), not how they arrived this session. |
| `sessionSource`, `sessionMedium` | text | How THIS visit arrived. |

`newVsReturning` works with the basic user/session metrics (`activeUsers`, `sessions`, `engagedSessions`, `engagementRate`). It commonly fails with event-scoped metrics (`eventCount`, `keyEvents`), `newUsers`, and `date` — GA4 answers with "the request's dimensions & metrics are incompatible". When that happens, use one of the recipes below.

## Recipe 1 — Split a period by new vs returning

```json
{
  "dimensions": ["newVsReturning"],
  "metrics": ["activeUsers", "sessions", "engagedSessions", "engagementRate"],
  "date_range_start": "28daysAgo",
  "date_range_end": "yesterday"
}
```

This is the one combination `newVsReturning` reliably accepts. The two rows sum to the period's users and sessions. `engagementRate` tells you whether returning visitors are more or less engaged than new ones.

If this query returns an incompatibility error on your property (some properties restrict the dimension further), fall back to Recipe 2.

## Recipe 2 — The approximation that always works

Do not add `date` to a `newVsReturning` query. Pull daily new and active users instead and derive returning:

```json
{
  "dimensions": ["date"],
  "metrics": ["newUsers", "activeUsers"],
  "date_range_start": "28daysAgo",
  "date_range_end": "yesterday"
}
```

`returning ≈ activeUsers − newUsers` **for the same day**. Read it as a direction, not an exact count: a user who first visited today and came back later the same day is counted once in `activeUsers` and once in `newUsers`, which is correct, but the definition of `activeUsers` differs slightly from `newVsReturning`. Say in the answer that the split is approximate.

For a period total, use `totals` rather than summing daily rows; summing daily `newUsers` double-counts nobody (a user is new on one day only), but summing `activeUsers` does.

## Recipe 3 — Weekday pattern of new vs returning

Combine Recipe 2 with a weekday read-out: pull 8–12 weeks of daily `newUsers` and `activeUsers`, then average by day of week (Monday … Sunday) instead of comparing raw days. Traffic on Mondays differs substantially from Saturdays, so a weekday average is the only fair baseline for "is this week normal?".

## Recipe 4 — Segment by acquisition source (first-touch, not last-touch)

To answer "which channels bring new users", use `firstUser` dimensions — they describe the user's first arrival and pair with user metrics only:

```json
{
  "dimensions": ["firstUserDefaultChannelGroup"],
  "metrics": ["totalUsers", "newUsers"],
  "date_range_start": "28daysAgo",
  "date_range_end": "yesterday"
}
```

Do not pair `firstUserSource` / `firstUserMedium` with `sessions` — that is a 400 (`firstUserSource` with `sessions` is the most common attribution error). If you need sessions per channel this period, use `sessionDefaultChannelGroup` with `sessions` (see `channel-acquisition`).

For "how did this user arrive this visit", use `sessionSource` / `sessionMedium` with `sessions` instead.

## Cohorts and retention

The GA4 Data API does not expose cohort or retention reports (`ga4-limitations`). This MCP cannot pull "users who returned in week 4". What you can do:
- Approximate retention with daily `newUsers` and `activeUsers` (Recipe 2) across aligned weeks.
- Use `firstUser*` dimensions to segment the acquisition cohort, then re-pull the same segment in the next period to see whether it is still active.
- For true cohort tables, export to BigQuery and use the GA4 export schema, or use the GA4 UI's cohort exploration.

## What not to do

- Do not put `newVsReturning` with `date`, `eventName`, `eventCount` or `keyEvents`; it will 400.
- Do not call `totalUsers − newUsers` "returning users" for a multi-week total without saying it is approximate: in a period total, a visitor who arrived in week 1 and returned in week 3 is one active user and one new user.
- Do not use `firstUserSource` for the channel that brought this week's traffic — that is the last-touch, session-scoped view.

## Three prompts to ask your AI agent

```text
1. "For the last 28 days, split active users and sessions into new vs returning, with engagement rate for each."

2. "Show daily newUsers and activeUsers for the last 8 weeks, average them by weekday, and tell me whether this week is above or below the usual weekday pattern."

3. "Which first-touch channel groups bring the most new users this month? Use firstUser dimensions with user metrics."
```
