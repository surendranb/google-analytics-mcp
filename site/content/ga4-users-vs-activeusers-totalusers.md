---
slug: /ga4-users-vs-activeusers-totalusers/
title: "GA4 users vs activeUsers vs totalUsers in API"
description: "Fix unknown metric users in GA4 Data API calls. Compare activeUsers, totalUsers, and newUsers when querying GA4 via Claude or ChatGPT."
group: fields
nav: "users vs activeUsers"
order: 2
---

# GA4 `users` vs `activeUsers` vs `totalUsers`

**The GA4 Data API v1beta has no `users` metric — queries must specify `activeUsers` (the default UI "Users" column), `totalUsers` (all users including single-hit bounces), or `newUsers`.** Asking Claude or ChatGPT for "users" often fails with `400 Field users is not a valid metric`, or mismatches the GA4 UI when `totalUsers` is picked over `activeUsers`.

| API Metric | What GA4 Counts | Matches UI Default? | Best Used For |
| --- | --- | --- | --- |
| `activeUsers` | Users with an engaged session (`>10s`, key event, or `2+` views) or `first_visit` | Yes ("Users" in standard reports) | Headline audience reporting |
| `totalUsers` | Distinct user IDs/cookies that fired any event in range | Explorations (`Total users`) | Bot surge audits vs `activeUsers` |
| `newUsers` | Users firing `first_visit` or `first_open` in range | Yes ("New users") | Acquisition channel growth |
| `users` | Invalid in GA4 Data API v1beta | Fails `400` | Replace with `activeUsers` |

## Why do `activeUsers` and `totalUsers` numbers diverge?

High bounce rates and automated headless hits inflate `totalUsers` while leaving `activeUsers` flat, because a bot firing a single `page_view` under 10 seconds logs `totalUsers` without becoming engaged. Never sum daily `activeUsers` rows to compute a monthly unique audience; query `activeUsers` across the full range without `date` so GA4 deduplicates visitors server-side.

```json
{
  "metrics": ["activeUsers", "totalUsers", "newUsers", "engagedSessions"],
  "dimensions": ["sessionDefaultChannelGroup"],
  "date_range_start": "30daysAgo",
  "date_range_end": "yesterday"
}
```

```text
Pull activeUsers, totalUsers, newUsers, and engagedSessions grouped by sessionDefaultChannelGroup for the last 30 days (read overall uniques from server totals without summing daily rows). Flag any channel where totalUsers exceeds activeUsers by more than 40% so we can inspect for bot traffic.
```

## FAQ

### Which user metric matches the main "Users" column in GA4?
`activeUsers` matches the standard GA4 UI "Users" column; `totalUsers` counts every visitor regardless of engagement time.

### Why can I not sum daily `activeUsers` to get a weekly total?
The same person visiting Monday and Wednesday counts once per daily row (`1 + 1 = 2`) when summed manually, whereas querying the 7-day range returns the true deduplicated `1` active user.

### Which user-scoped dimensions pair with `totalUsers`?
Pair `totalUsers` and `newUsers` with `firstUserDefaultChannelGroup` or `firstUserSourceMedium`; check pairings in [Compatible Combinations](/skills/compatible-combinations/).

## Related Guides

- Query both fields from your AI client: [Google Analytics MCP server](/)
- Spot non-human `totalUsers` surges: [Bot Traffic Detection Skill](/skills/bot-traffic-detection/)
- Compare channels cleanly: [Channel Acquisition Skill](/skills/channel-acquisition/)
- Next field fix: [`pageviews` vs `screenPageViews`](/ga4-pageviews-vs-screenpageviews/)
