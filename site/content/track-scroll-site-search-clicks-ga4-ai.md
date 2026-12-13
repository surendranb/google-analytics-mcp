---
slug: /track-scroll-site-search-clicks-ga4-ai/
title: "Query Scroll Depth & Site Search in GA4 with AI"
description: "Audit GA4 scroll depth, internal site search terms, outbound clicks, and file downloads in Claude or ChatGPT without hitting zero-row parameter traps."
group: playbooks
nav: "Scroll & Site Search"
order: 15
---

# Query Scroll Depth, Internal Site Search & Click Events in GA4

**Enhanced Measurement fires `scroll` (at 90% depth), `view_search_results` (`searchTerm`), `click` (outbound links), and `file_download` automatically, whereas sub-threshold parameters like `percent_scrolled` or custom button clicks return `0 rows` unless registered as `customEvent:` custom dimensions.** Verify active `eventName` names first before filtering custom click events in [Claude](/ga4-mcp-for-claude/) or ChatGPT.

## Why do Enhanced Measurement & click queries return 0 rows?

| Event Name | What GA4 Fires by Default | Why Parameter Queries Fail (`0 Rows`) |
| --- | --- | --- |
| `scroll` | Fires once per page when user scrolls 90% vertically | Parameter `percent_scrolled` is **not** queryable unless registered as a custom dimension, or queried via custom events |
| `view_search_results` | Fires when `?q=` / `?s=` / `?search=` loads | `searchTerm` requires Enhanced Measurement Site Search to be enabled and populated in Admin |
| `click` | Fires on outbound link clicks leaving your domain | Requires `linkUrl` / `linkDomain` or custom parameter `customEvent:...` to break down destination links |
| `file_download` | Fires on `.pdf`, `.csv`, `.xlsx`, `.zip` clicks | Uses `fileName` and `fileExtension` dimensions |

Before filtering on a custom event name (such as `affiliate_click` or `scroll_50`) or parameter (`customEvent:link_text`), run `get_property_schema` or pull all `eventName` counts first so you do not query a nonexistent spelling.

## How do I pull scroll completion rate and site search queries?

### Scroll depth rate by page (`scroll` vs `page_view`)

```json
{
  "dimensions": ["pagePath", "eventName"],
  "metrics": ["eventCount", "totalUsers"],
  "dimension_filter": {
    "filter": {
      "fieldName": "eventName",
      "inListFilter": {"values": ["page_view", "scroll"]}
    }
  },
  "date_ranges": [{"start_date": "28daysAgo", "end_date": "yesterday"}],
  "limit": 100
}
```

Divide `scroll` `totalUsers` by `page_view` `totalUsers` per `pagePath` to get the 90% scroll reach rate per article.

### Internal site search demand (`view_search_results`)

```json
{
  "dimensions": ["searchTerm"],
  "metrics": ["eventCount", "totalUsers"],
  "dimension_filter": {
    "filter": {
      "fieldName": "eventName",
      "stringFilter": {"matchType": "EXACT", "value": "view_search_results"}
    }
  },
  "date_ranges": [{"start_date": "30daysAgo", "end_date": "yesterday"}],
  "order_bys": [{"metric": {"metricName": "eventCount"}, "desc": true}],
  "limit": 50
}
```

## Copy-paste prompt for Claude or ChatGPT

```text
Audit Enhanced Measurement behavior in my GA4 property over the last 30 days:
1. Check property metadata first to verify exact event names and any registered customEvent: parameters.
2. Compare page_view vs scroll event users across my top 20 pagePath URLs to compute 90% scroll completion rate.
3. Pull top 30 searchTerm values for view_search_results and top outbound fileName downloads for file_download. If any event returns zero rows, check eventName inventory before retrying.
```

## FAQ

### Can I query 50% scroll depth out of the box in GA4?
Built-in Enhanced Measurement only fires `scroll` once at `90%`; tracking `25%`, `50%`, or `75%` requires custom GTM scroll triggers plus registered custom definitions.

### Why is `searchTerm` empty on `view_search_results`?
Confirm under **GA4 Admin > Data Streams > Enhanced measurement > Site search** that your site's query parameter (such as `q`, `s`, or `query`) is listed cleanly.

## Related Guides

- Registering custom parameters correctly: [Custom Dimensions Skill](/skills/custom-dimensions/).
- Auditing all custom conversion events: [Events & Lead Funnels](/audit-ga4-events-and-funnels-claude/).
- Fixing JSON filter errors: [`dimension_filter` Examples](/ga4-dimension-filter-json-examples/).
