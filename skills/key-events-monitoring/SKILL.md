---
name: key-events-monitoring
titleTag: "Monitor GA4 Key Events & Conversions with Claude or ChatGPT"
description: "Monitor GA4 key events: keyEvents vs eventCount, the 2024 conversions rename, counts by day and channel, and transaction-ID completeness."
---

# Monitor GA4 Key Events and Conversions

**`keyEvents` counts events marked as key events; `eventCount` counts every event. Use the first when the human says "conversions", and the second when they want raw event volume.** GA4 renamed "conversions" to "key events" in 2024 — the UI label and the API metric name both moved, so older names in your training data (`conversions`, `sessionConversionRate`, `userConversionRate`) fail. This skill works with `google-analytics-mcp` and Google's official `analytics-mcp`.

## When to use
- "How many conversions / key events / leads / signups did we get?"
- "Is `purchase` still a key event after the re-tagging?"
- "Which events are key events in this property?"
- "Are purchases missing a transaction ID or firing twice?"

## Field reference

| What you want | API field | Notes |
|---|---|---|
| Key event count | `keyEvents` | Event-scoped metric. Only events marked as key events. |
| All event volume | `eventCount` | Event-scoped metric. Every event. |
| Is this event a key event? | `isKeyEvent` | Dimension, `true` / `false`. Pair with `eventName`. |
| Key-event rate per session | `sessionKeyEventRate` | Session-scoped metric. Was `sessionConversionRate`. |
| Key-event rate per user | `userKeyEventRate` | User-scoped metric. Was `userConversionRate`. |
| Sessions that had a key event | `sessions`, `engagedSessions` | Session-scoped, safe with channel dimensions. |
| Purchases | `ecommercePurchases`, `transactions`, `purchaseRevenue` | Ecommerce, for revenue reporting (see `ecommerce-analysis`). |

### The 2024 rename
| Old name (invalid) | Current name |
|---|---|
| `conversions` | `keyEvents` |
| `sessionConversionRate` | `sessionKeyEventRate` |
| `userConversionRate` | `userKeyEventRate` |
| `conversionRate` | `keyEventRate` (or `sessionKeyEventRate` for per-session) |

Confirm the exact names in THIS property with `search_schema("key")` before the first query.

## Scope rule that breaks most key-event queries

`keyEvents` is event-scoped. Pair it with event-scoped or universal dimensions (`date`, `eventName`, `hostName`, `deviceCategory`, `country`, `pagePath`). Pairing it with a session-scoped dimension such as `sessionDefaultChannelGroup` or `sessionSource` returns a 400:

```text
Please remove keyEvents to make the request compatible
```

To break key events down by channel, use the session-scoped rate instead and estimate:

```json
{
  "dimensions": ["sessionDefaultChannelGroup"],
  "metrics": ["sessions", "sessionKeyEventRate"],
  "date_range_start": "28daysAgo",
  "date_range_end": "yesterday"
}
```

`sessions × sessionKeyEventRate` approximates key events per channel. For exact counts, stay at event scope (by `date`, `eventName`, or `country`).

## Recipe 1 — Which events are key events right now?

```json
{
  "dimensions": ["eventName", "isKeyEvent"],
  "metrics": ["eventCount"],
  "date_range_start": "28daysAgo",
  "date_range_end": "yesterday",
  "limit": 500
}
```

Rows with `isKeyEvent = true` are the key events observed in this window. An event must be sent at least once to appear — a key event that never fires will not show here even if it is configured in Admin. Confirm the configuration in GA4 Admin → Key events.

## Recipe 2 — Key-event count by day

```json
{
  "dimensions": ["date"],
  "metrics": ["keyEvents", "eventCount"],
  "date_range_start": "28daysAgo",
  "date_range_end": "yesterday"
}
```

Read the period figure from `totals` in the response — do not sum the daily rows yourself. `keyEvents` should never exceed `eventCount` for the same date. A day with `keyEvents = 0` while `eventCount > 0` means no key event fired (a tag break), not "zero conversions".

## Recipe 3 — Key events by event name and country / device

```json
{
  "dimensions": ["eventName", "country"],
  "metrics": ["keyEvents"],
  "date_range_start": "28daysAgo",
  "date_range_end": "yesterday",
  "dimension_filter": {"filter": {"fieldName": "eventName", "stringFilter": {"matchType": "EXACT", "value": "generate_lead"}}}
}
```

Use the same shape with `deviceCategory` or `hostName` — all universally compatible. This is the safe way to segment key events: event-scoped or universal dimensions only.

## Recipe 4 — Did a new key event fire after re-tagging?

Run Recipe 1 before and after the release. After the release, check daily arrival of the new event name:

```json
{
  "dimensions": ["date", "eventName"],
  "metrics": ["eventCount", "keyEvents"],
  "date_range_start": "7daysAgo",
  "date_range_end": "yesterday",
  "dimension_filter": {"filter": {"fieldName": "eventName", "stringFilter": {"matchType": "EXACT", "value": "signup_complete"}}}
}
```

A release day followed by a step up in `eventCount` for the new name and a step down in the old name is the expected migration shape. If the new name appears in `eventName` but its `isKeyEvent` is false, the event is firing but not marked as a key event in Admin.

## Recipe 5 — Transaction-ID completeness and duplicates

```json
{
  "dimensions": ["date", "transactionId"],
  "metrics": ["transactions", "purchaseRevenue"],
  "date_range_start": "28daysAgo",
  "date_range_end": "yesterday",
  "limit": 1000
}
```

- A `transactionId` counted more than once is a purchase firing twice (usually a reloaded confirmation page) — revenue is overstated.
- A `(not set)` row holding a large share of transactions means the purchase event is sent without a transaction ID; deduplication and revenue reconciliation are impossible until fixed.
- Compare `transactions` here with `keyEvents` for `eventName = purchase` in Recipe 2; a gap means purchases counted as events but not recorded as transactions.

## What not to do
- Do not use `conversions` — it does not exist in the current API.
- Do not add `keyEvents` to a query with `sessionSource`, `sessionMedium`, `sessionDefaultChannelGroup` or other session dimensions; use `sessionKeyEventRate` with `sessions`.
- Do not sum daily rows when the payload has `totals`.
- Do not call a day with a missing key event "zero conversions" before checking `eventCount` for the same day — the tag may simply not have fired.

## Three prompts to ask your AI agent

```text
1. "List every eventName in this property with eventCount and whether it is a key event, for the last 28 days."

2. "Show daily keyEvents and eventCount for the last 28 days and flag any day where eventCount is normal but keyEvents is zero."

3. "Check purchase transaction IDs for the last 28 days: how many are missing (not set), and which transactionId values appear more than once with the revenue they overstate?"
```
