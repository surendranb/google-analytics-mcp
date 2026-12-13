---
slug: /ga4-conversions-vs-keyevents/
title: "GA4 conversions vs keyEvents in API & Claude"
description: "Why GA4 Data API queries fail on conversions and how to use keyEvents and sessionKeyEventRate in Claude or ChatGPT."
group: fields
nav: "conversions vs keyEvents"
order: 1
---

# GA4 `conversions` vs `keyEvents` in Data API & AI Prompts

Google Analytics 4 renamed **Conversions** to **Key Events**, and the GA4 Data API v1beta followed suit. If you ask Claude or ChatGPT to pull "conversions by channel" without guidance, the model often submits `conversions` or `sessionConversionRate` and hits a `400 Field is not a valid metric` error.

| Old / Guessed Name | Valid GA4 Data API Metric | Scope / Notes |
| --- | --- | --- |
| `conversions` | `keyEvents` | Total key event count across all marked events |
| `conversions:<event>` | `keyEvents:<event_name>` | Count for one specific key event (for example `keyEvents:sign_up`) |
| `sessionConversionRate` | `sessionKeyEventRate` | Sessions with any key event divided by total sessions |
| `userConversionRate` | `userKeyEventRate` | Active users who triggered any key event |
| `goalCompletionsAll` | `keyEvents` | Universal Analytics equivalent |

## Check Event-Specific Key Events Safely

Event-scoped syntax requires an exact event name that is already marked as a key event in **Admin > Key events** for that property. Passing `keyEvents:purchase` on a property where `purchase` is not marked as a key event returns a 400 error.

When building reports with Claude or ChatGPT via [google-analytics-mcp](/setup/) or Google's official `analytics-mcp`:

1. Call `get_metadata` (or filter for `keyEvents` metrics) first to confirm which `keyEvents:<event_name>` metrics exist on the property.
2. If you want to filter arbitrary events that are **not** marked as key events, query `eventCount` with a [`dimension_filter`](/ga4-dimension-filter-json-examples/) on `eventName` instead.

```json
{
  "metrics": ["sessions", "keyEvents", "sessionKeyEventRate"],
  "dimensions": ["sessionDefaultChannelGroup"],
  "date_ranges": [{"start_date": "28daysAgo", "end_date": "yesterday"}]
}
```

## Working Claude & ChatGPT Prompt

```text
Inspect my GA4 property metadata first to list valid keyEvents metrics.
Then pull sessions, keyEvents, and sessionKeyEventRate by sessionDefaultChannelGroup
for the last 28 days compared to the prior 28 days. Also pull eventCount filtered
to eventName == "sign_up" so we do not miss untracked funnel completions.
```

## Related Guides

- Need session conversion rate by landing page? Filter `landingPagePlusQueryString` carefully and read [Incompatible Dimensions & Metrics](/ga4-incompatible-dimensions-metrics/).
- Pairing key events with Google Search Console clicks? Read [GA4 + Search Console Workflows](/ga4-and-search-console-with-claude/).
- Auditing common metric aliases? Check [Common GA4 Metric Names](/skills/common-metric-names/).
