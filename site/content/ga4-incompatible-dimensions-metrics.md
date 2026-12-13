---
slug: /ga4-incompatible-dimensions-metrics/
title: "Fix Incompatible Dimensions & Metrics in GA4"
description: "Resolve GA4 Data API incompatibility errors across event, session, and item scopes using Claude, ChatGPT, and check_compatibility."
group: fields
nav: "Incompatible Fields"
order: 5
---

# Fix Incompatible Dimensions & Metrics in GA4 Data API

One of the most frequent errors in GA4 MCP logs is:
`400 Please remove <field> to make the request compatible. The request's dimensions & metrics are incompatible.`

GA4 stores data across distinct scopes — **User**, **Session**, **Event**, and **Ecommerce Item** — plus linked **Search Console** fields that obey strict pairing rules. Combining fields from incompatible scopes triggers a `400` response even when every individual field name is spelled right.

## Common Incompatible Combinations (and Working Splits)

| Broken Query Idea | Why It Fails | Working Two-Step Query |
| --- | --- | --- |
| `itemName` + `sessionDefaultChannelGroup` + `sessions` | Ecommerce item scope cannot mix with session metrics | Pull `itemName` + `itemsViewed`, `itemsPurchased`, `itemRevenue` separately; track `sessionDefaultChannelGroup` + `purchaseRevenue` in a second call |
| `organicGoogleSearchClicks` + `pagePath` | `organicGoogleSearch*` metrics only pair with `landingPagePlusQueryString`, `country`, `deviceCategory`, and `date` | Query `landingPagePlusQueryString` + `organicGoogleSearchClicks` (when Search Console is linked to GA4) |
| `firstUserSource` + `eventName` + `bounceRate` | Some session ratios fail with fine-grained item or certain custom user dimensions | Split user acquisition vs session behavior queries |
| `landingPagePlusQueryString` + `itemName` | Session entry dimension cannot join item-level breakdown | Filter by `eventName == "purchase"` with `sessionDefaultChannelGroup` instead |

## Verify Compatibility Before Running `get_ga4_data`

Every modern GA4 MCP setup exposes a compatibility check endpoint backed by GA4's `checkCompatibility` API:

- In `google-analytics-mcp`, call `check_compatibility` with your exact `dimensions` and `metrics` list before querying unfamiliar combinations.
- In ChatGPT or Claude Desktop without tool access, use Google's GA4 Dimensions & Metrics Explorer rules: keep **Item** fields (`itemName`, `itemCategory`, `itemsAddedToCart`, `itemRevenue`) in dedicated ecommerce queries away from `sessions` and `bounceRate`.

## Working Claude & ChatGPT Prompt

```text
Before calling get_ga4_data, run check_compatibility for dimensions
["sessionDefaultChannelGroup", "landingPagePlusQueryString"] and metrics
["sessions", "engagedSessions", "keyEvents", "totalRevenue"]. If any field is
incompatible, split the request into separate session-scoped and ecommerce-scoped
queries and summarize them together.
```

## Related Guides

- See validated pairs in [Compatible Combinations Reference](/skills/compatible-combinations/).
- Running into `organicGoogleSearch*` errors on unlinked properties? Read [Fix `organicGoogleSearch` 400 Errors](/ga4-search-console-fields-error/).
- Full ecommerce setup: [Ecommerce Analysis Skill](/skills/ecommerce-analysis/).
