---
slug: /audit-ga4-events-and-funnels-claude/
title: "Audit GA4 Events, Key Events & Funnels in AI"
description: "List every tracked event, verify keyEvents, and measure custom micro-conversion funnels in GA4 using Claude, ChatGPT, and MCP."
group: playbooks
nav: "Events & Lead Funnels"
order: 10
---

# Audit GA4 Events, Key Events & Custom Lead Funnels

The most frequent GA4 intent logged by AI assistants is event discovery: listing what events a property tracks, finding which exact events are marked as key events (formerly conversions), and computing step-to-step funnel rates such as signup start -> completion or configurator -> lead form submit.

General prompts fail here because `eventName` is **event-scoped**, whereas `sessions`, `bounceRate`, and `sessionKeyEventRate` are **session-scoped**. Mixing them without separating the steps triggers 400 scope errors or misleading denominators.

## Step 1 — Inventory all tracked events and key events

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

## Step 2 — Compare funnel stages cleanly (`eventCount` vs `totalUsers`)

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

## Copy-paste prompt for Claude or ChatGPT

```text
Audit my GA4 events and conversion funnel for the last 28 days:
1. Check property metadata for all keyEvents:<name> metrics currently enabled.
2. Pull the top 40 eventName values by eventCount and totalUsers so I can see every tracked event, including non-key events.
3. Calculate step-to-step user completion rates from my main landing/engagement events to my primary lead event, and break down keyEvents by sessionDefaultChannelGroup in a separate session-scoped query.
```

## Related Guides

- Naming differences: [`conversions` vs `keyEvents`](/ga4-conversions-vs-keyevents/).
- Fixing scope conflicts: [Incompatible Dimensions & Metrics](/ga4-incompatible-dimensions-metrics/).
- Auditing custom event parameters? Check [Custom Dimensions Guide](/skills/custom-dimensions/).
