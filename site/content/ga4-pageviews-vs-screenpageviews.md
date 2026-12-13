---
slug: /ga4-pageviews-vs-screenpageviews/
title: "GA4 pageviews vs screenPageViews in Data API"
description: "Replace deprecated pageviews with screenPageViews in GA4 Data API reports, and group URLs accurately using Claude or ChatGPT."
group: fields
nav: "pageviews vs screenPageViews"
order: 3
---

# GA4 `pageviews` vs `screenPageViews`

In Universal Analytics, the metric was `ga:pageviews` and the dimension was `ga:pagePath`. In Google Analytics 4, both web pageviews and mobile screen views live inside one unified metric: `screenPageViews`. Querying `pageviews`, `pageViews`, or `uniquePageviews` against the GA4 Data API returns a 400 validation error.

| Deprecated / Guessed Field | GA4 Data API Replacement | Notes |
| --- | --- | --- |
| `pageviews` / `pageViews` | `screenPageViews` | Total web pageviews and app screen views |
| `uniquePageviews` | `sessions` or `activeUsers` per `pagePath` | No built-in `uniquePageviews` metric exists in GA4 |
| `pageviewsPerSession` | `screenPageViewsPerSession` | Ratio of `screenPageViews` to `sessions` |
| `pageUrl` | `pagePath` or `pagePathPlusQueryString` | Strip or keep UTM/query parameters deliberately |

## Choosing Between `pagePath`, `pagePathPlusQueryString`, and `landingPage`

Asking Claude or ChatGPT for "top pages" can produce misleading splits if you pick the wrong URL dimension:

1. **`pagePath`**: strips `?query=params`, grouping clean canonical paths across `screenPageViews` and `activeUsers`. Best for content performance audits.
2. **`pagePathPlusQueryString`**: preserves `?utm_source=...` or `?page=2`, useful for debugging search parameters or pagination, but fragments counts for the same article.
3. **`landingPagePlusQueryString`**: session-scoped entry URL. Never mix `landingPagePlusQueryString` with event-only page metrics that conflict with session scope.

```json
{
  "metrics": ["screenPageViews", "activeUsers", "engagementRate", "averageSessionDuration"],
  "dimensions": ["pagePath", "pageTitle"],
  "dimension_filter": {
    "filter": {
      "fieldName": "pagePath",
      "stringFilter": {"matchType": "BEGINS_WITH", "value": "/blog/"}
    }
  },
  "order_bys": [{"metric": {"metricName": "screenPageViews"}, "desc": true}],
  "limit": 25
}
```

## Working Claude & ChatGPT Prompt

```text
Using screenPageViews, activeUsers, and engagementRate grouped by pagePath
(excluding query parameters), list the top 25 URLs over the last 30 days
compared to the previous 30 days. Highlight pages where screenPageViews
dropped by more than 20%.
```

## Related Guides

- Learn all valid path filters in [`dimension_filter` JSON Examples](/ga4-dimension-filter-json-examples/).
- Pair pageviews with Search Console impressions: [Content Decay Audit](/audit-content-decay-ga4-gsc-ai/).
- Full Universal Analytics mapping: [UA to GA4 Migration Guide](/skills/ua-to-ga4/).
