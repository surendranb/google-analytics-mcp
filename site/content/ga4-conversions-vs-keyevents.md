---
slug: /ga4-conversions-vs-keyevents/
title: "GA4 conversions vs keyEvents in API & Claude"
description: "Why GA4 Data API queries fail on conversions and how to use keyEvents and sessionKeyEventRate in Claude or ChatGPT."
group: fields
nav: "conversions vs keyEvents"
order: 1
---

# GA4 `conversions` vs `keyEvents` in Data API & AI Prompts

**GA4 renamed `conversions` to `keyEvents` in the Data API v1beta (`keyEvents`, `keyEvents:<event_name>`, `sessionKeyEventRate`, and `userKeyEventRate`).** Submitting `conversions` or `sessionConversionRate` returns a `400 Field is not a valid metric` error. Inspect property metadata first to verify which exact event names are marked as Key Events before running channel breakdowns in [Claude](/ga4-mcp-for-claude/) or ChatGPT.

| Guessed / UA Name | Valid GA4 Data API Metric | Scope / Usage Rule |
| --- | --- | --- |
| `conversions` | `keyEvents` | Total key event count across all marked events |
| `conversions:<event>` | `keyEvents:<event_name>` | Single marked event count (for example `keyEvents:sign_up`) |
| `sessionConversionRate` | `sessionKeyEventRate` | Sessions with any key event divided by total sessions (`0`–`1` decimal) |
| `userConversionRate` | `userKeyEventRate` | Active users triggering any key event (`0`–`1` decimal) |
| `goalCompletionsAll` | `keyEvents` | Universal Analytics goal equivalent |

## How do I query event-specific `keyEvents` without a 400 error?

Check `get_property_schema` (or search for `keyEvents:`) first, because `keyEvents:<event_name>` only exists for events explicitly toggled on under **Admin > Key events**. Passing `keyEvents:purchase` when `purchase` is unmarked fails with a 400 validation error; for unmarked events, query `eventCount` with an `eventName` filter inside [`dimension_filter`](/ga4-dimension-filter-json-examples/).

```json
{
  "metrics": ["sessions", "keyEvents", "sessionKeyEventRate"],
  "dimensions": ["sessionDefaultChannelGroup"],
  "date_ranges": [{"start_date": "28daysAgo", "end_date": "yesterday"}]
}
```

```text
Inspect my GA4 property metadata first to list every enabled keyEvents metric. Then pull sessions, keyEvents, and sessionKeyEventRate by sessionDefaultChannelGroup for the last 28 days compared to the prior 28 days, and query eventCount filtered to eventName == "sign_up" separately.
```

## FAQ

### Why does the GA4 API reject `conversions` when it still shows in older blog posts?
Google deprecated the `conversions` metric name in GA4 Data API v1beta after rebranding Conversions to Key Events in 2024; `keyEvents` and `sessionKeyEventRate` are the required replacements.

### Can I mix `keyEvents` with `eventName` in one query?
Check with `check_compatibility` or split them: pair `keyEvents` and `sessionKeyEventRate` with session dimensions (`sessionDefaultChannelGroup`), and pair `eventName` with `eventCount`.

### How do I format `sessionKeyEventRate` from the Data API?
Multiply the returned `0`–`1` float by `100` (for example `0.042` = `4.2%`) and read overall rates from server totals rather than averaging rows.

## Related Guides

- Scope rules: [Incompatible Dimensions & Metrics](/ga4-incompatible-dimensions-metrics/)
- Channel breakdowns: [Channel Acquisition Skill](/skills/channel-acquisition/)
- Combined SEO conversion audits: [GA4 & Search Console Workflows](/ga4-and-search-console-with-claude/)
