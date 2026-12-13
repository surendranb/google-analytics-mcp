---
slug: /audit-ga4-events-and-funnels-claude/
title: "Audit GA4 Events, Key Events & Funnels in AI"
description: "List every tracked event, verify keyEvents, and measure custom micro-conversion funnels in GA4 using Claude, ChatGPT, and MCP."
group: playbooks
nav: "Events & Lead Funnels"
order: 10
---

# Audit GA4 Events, Key Events & Custom Lead Funnels

**Inventory all tracked events with `dimensions: ["eventName"]` and `metrics: ["eventCount", "totalUsers"]`, check `get_property_schema` for enabled `keyEvents:<name>` fields, and split channel acquisition into a separate session-scoped query (`sessionDefaultChannelGroup` + `keyEvents`).** Keeping `eventName` separate from `sessions` prevents 400 scope errors in [Claude](/ga4-mcp-for-claude/) or ChatGPT.

## How do I list every tracked event and Key Event in GA4?

Run one query to see every event name, its volume, and active user reach, and call `get_property_schema` (or search `keyEvents:`) to list only the events explicitly marked as Key Events in Admin:

```json
{
  "dimensions": ["eventName"],
  "metrics": ["eventCount", "totalUsers"],
  "date_ranges": [{"start_date": "30daysAgo", "end_date": "yesterday"}],
  "order_bys": [{"metric": {"metricName": "eventCount"}, "desc": true}],
  "limit": 50
}
```

## How do I compute custom lead funnel conversion rates accurately?

For micro-conversions (such as `form_start -> form_submit`, `sign_up`, or `book_demo`), compare **`totalUsers`** or **`eventCount` per step** using an `inListFilter` rather than mixing in `sessionDefaultChannelGroup` inside an event-only funnel pull:

```json
{
  "dimensions": ["eventName"],
  "metrics": ["eventCount", "totalUsers"],
  "dimension_filter": {
    "filter": {
      "fieldName": "eventName",
      "inListFilter": {
        "values": ["page_view", "form_start", "form_submit", "sign_up"]
      }
    }
  },
  "date_ranges": [{"start_date": "28daysAgo", "end_date": "yesterday"}]
}
```

When breaking completions down by acquisition channel (`sessionDefaultChannelGroup`), query **one key event metric at a time** (`sessions`, `keyEvents:sign_up`) so scopes match:

```json
{
  "dimensions": ["sessionDefaultChannelGroup"],
  "metrics": ["sessions", "keyEvents:sign_up"],
  "date_ranges": [{"start_date": "28daysAgo", "end_date": "yesterday"}]
}
```

| Goal | Safe Metric + Dimension Pair | Scope Rule |
| --- | --- | --- |
| Full event catalog | `eventName` + `eventCount`, `totalUsers` | Event scope (`get_property_schema` confirms Key Events) |
| Funnel step drop-off | `eventName` (`inListFilter`) + `totalUsers` | Compare distinct users across steps |
| Channel acquisition ROI | `sessionDefaultChannelGroup` + `sessions`, `keyEvents:<name>` | Session scope (pairs cleanly with [Channel Acquisition](/skills/channel-acquisition/)) |

## Copy-paste prompt for Claude or ChatGPT

```text
Audit my GA4 events and conversion funnel for the last 28 days:
1. Check property metadata for all keyEvents:<name> metrics currently enabled.
2. Pull the top 40 eventName values by eventCount and totalUsers so I can see every tracked event, including non-key events.
3. Calculate step-to-step user completion rates from my main landing/engagement events to my primary lead event, and break down keyEvents by sessionDefaultChannelGroup in a separate session-scoped query.
```

## FAQ

### How do I know which events count as conversions (Key Events)?
Search `get_property_schema` for `keyEvents:`; GA4 exposes one named metric (`keyEvents:<event_name>`) for every event marked as a Key Event in Admin.

### Why does mixing `eventName` with `sessions` fail or give misleading numbers?
Events occur inside sessions (`1` session can hold multiple `form_start` events); querying `totalUsers` by `eventName` prevents inflation while keeping scopes compatible.

## Related Guides

- Naming differences: [`conversions` vs `keyEvents`](/ga4-conversions-vs-keyevents/).
- Fixing scope conflicts: [Incompatible Dimensions & Metrics](/ga4-incompatible-dimensions-metrics/).
- Auditing custom event parameters? Check [Custom Dimensions Guide](/skills/custom-dimensions/).
