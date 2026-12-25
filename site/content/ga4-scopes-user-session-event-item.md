---
slug: /ga4-scopes-user-session-event-item/
title: "The Four GA4 Scopes: User, Session, Event and Item"
description: "GA4 uses four scopes: user, session, event and item. See what each one counts, which fields belong to it, and which combinations the Data API rejects."
group: knowledge
nav: "The four scopes"
order: 4
---

# The Four GA4 Scopes: User, Session, Event and Item

**A scope is the level at which GA4 stores a value. GA4 uses four: user, session, event and item.** The scope of a dimension decides which metrics it can be read with. Most "the numbers do not match" questions, and most `400 incompatible` errors from the Data API, come from mixing two scopes in one report.

| Scope | One value per | Typical dimensions | Typical metrics |
| --- | --- | --- | --- |
| User | Person | `firstUserSource`, `firstUserMedium`, `firstUserDefaultChannelGroup`, `newVsReturning` | `totalUsers`, `newUsers`, `activeUsers` |
| Session | Visit | `sessionSource`, `sessionMedium`, `sessionDefaultChannelGroup`, `landingPage` | `sessions`, `engagedSessions`, `engagementRate`, `bounceRate` |
| Event | Single interaction | `eventName`, `pagePath`, `source`, `medium` | `eventCount`, `keyEvents`, `screenPageViews` |
| Item | Product inside an ecommerce event | `itemName`, `itemId`, `itemCategory` | `itemsViewed`, `itemsAddedToCart`, `itemsPurchased`, `itemRevenue` |

Google documents these in three places rather than one list: traffic-source dimensions come in user, session and event groups; ecommerce data comes in event and item scopes; custom dimensions can be user-scoped, event-scoped or item-scoped. Put together, that is four.

## How do I read a field's scope from its name?

The prefix tells you for traffic-source fields:

- `firstUser…` is user scope. It answers "what first brought this person?" and never changes for that person.
- `session…` is session scope. It answers "what started this visit?"
- No prefix (`source`, `medium`, `defaultChannelGroup`) is event scope. GA4 fills these for key events. For other events the value is `(not set)`.

So `firstUserSource`, `sessionSource` and `source` are three different questions about the same visit. A person first found through Organic Search who returns from a newsletter has `firstUserSource` = `google` and `sessionSource` = `newsletter`.

## Which combinations work?

| You want | Use | Do not use |
| --- | --- | --- |
| Visits per channel | `sessionDefaultChannelGroup` + `sessions` | `firstUserDefaultChannelGroup` + `sessions` |
| New people per channel | `firstUserDefaultChannelGroup` + `newUsers` | `sessionDefaultChannelGroup` + `newUsers` |
| Count of one event | `eventName` + `eventCount` | `eventName` + `sessions` |
| Product sales | `itemName` + `itemsPurchased`, `itemRevenue` | `itemName` + `sessions` |
| Sales per channel | `sessionDefaultChannelGroup` + `purchaseRevenue` | `itemName` + `sessionDefaultChannelGroup` in one request |

When a question spans two scopes, run two requests and join the answers in the write-up. For example: products sold (item scope) and channels that drove purchases (session scope).

## What about custom dimensions?

You choose the scope when you register one, and you cannot register a session-scoped custom dimension. The choices are event, user and item. Custom metrics are always event-scoped. Standard property limits: 50 event-scoped and 25 user-scoped custom dimensions, 10 item-scoped, and 50 custom metrics.

```text
List sessions, engagedSessions and keyEvents by sessionDefaultChannelGroup for the last 28 days. In a second request, list newUsers by firstUserDefaultChannelGroup for the same dates. Show the two tables side by side and explain in one sentence why the channel totals differ.
```

## FAQ

### What are the four scope types in Google Analytics?
User, session, event and item. User scope describes a person, session scope a visit, event scope a single interaction, and item scope a product inside an ecommerce event.

### Why do user counts and session counts never match for the same channel?
They answer different questions. `firstUser…` dimensions credit the channel that first acquired a person. `session…` dimensions credit the channel that started each visit. One person can have many sessions from many channels.

### Why does GA4 return "dimensions and metrics are incompatible"?
The request mixed scopes that GA4 cannot join, for example an item dimension with a session metric. Split the request by scope.

### Is there a hit scope in GA4?
No. "Hit" is a Universal Analytics term. GA4's closest equivalent is event scope.

## Related Guides

- Query each scope from your AI client: [Google Analytics MCP server](/)
- Choose the right source field: [Attribution scope skill](/skills/attribution-scope/)
- Fix the 400 error: [Incompatible dimensions and metrics](/ga4-incompatible-dimensions-metrics/)
- Valid pairs at a glance: [Compatible combinations skill](/skills/compatible-combinations/)

Sources: Google Analytics Help, "Traffic-source dimensions", "Ecommerce dimensions and metrics" and "Custom dimensions and metrics", checked 19 Dec 2026.
