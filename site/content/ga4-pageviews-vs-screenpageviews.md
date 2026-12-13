---
slug: /ga4-pageviews-vs-screenpageviews/
title: "GA4 pageviews vs screenPageViews in Data API"
description: "Replace deprecated pageviews with screenPageViews in GA4 Data API reports, and group URLs accurately using Claude or ChatGPT."
group: fields
nav: "pageviews vs screenPageViews"
order: 3
---

# GA4 `pageviews` vs `screenPageViews`

**Replace `pageviews`, `pageViews`, and `uniquePageviews` with `screenPageViews` in the GA4 Data API v1beta.** Universal Analytics split web `ga:pageviews` from app screens, whereas GA4 unifies both into `screenPageViews` and drops `uniquePageviews` completely (use `sessions` or `activeUsers` alongside `pagePath` instead).

| Legacy / Guessed Name | Valid GA4 Data API Field | Type | Notes |
| --- | --- | --- | --- |
| `pageviews` / `pageViews` | `screenPageViews` | Metric | Combines web page views and app screen views |
| `uniquePageviews` | `sessions` or `activeUsers` per `pagePath` | Metric | No `uniquePageviews` metric exists in GA4 |
| `pageviewsPerSession` | `screenPageViewsPerSession` | Metric | Computed ratio per session |
| `pageUrl` | `pagePath` or `pagePathPlusQueryString` | Dimension | Choose `pagePath` to strip UTM/query splits |

## Should I group URLs by `pagePath`, `pagePathPlusQueryString`, or `landingPage`?

Pick **`pagePath`** for content audits because it strips `?utm_*` parameters and collapses duplicate URL rows into one canonical slug. Use **`pagePathPlusQueryString`** when debugging paginated or internal search URLs, and **`landingPagePlusQueryString`** when pairing session-scoped entry metrics like `sessions` and `engagementRate`.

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

```text
Pull screenPageViews, activeUsers, and engagementRate grouped by pagePath (stripped of query strings) for the last 30 days vs the previous 30 days, and list the top 25 URLs plus any article down more than 20%.
```

## FAQ

### Why does GA4 return a 400 error for `uniquePageviews`?
GA4 removed the Universal Analytics `uniquePageviews` metric completely; query `activeUsers` or `sessions` grouped by `pagePath` to measure distinct reach per page.

### How do I filter `screenPageViews` to a single section like `/docs/`?
Apply a `dimension_filter` on `pagePath` using `stringFilter` (`"matchType": "BEGINS_WITH"`, `"value": "/docs/"`). See [`dimension_filter` JSON Examples](/ga4-dimension-filter-json-examples/).

### What if the same slug appears on multiple subdomains?
Include `hostName` alongside `pagePath` so `/` on `docs.example.com` and `/` on `example.com` stay separate.

## Related Guides

- Pair page drops with SEO clicks: [Content Decay Audit](/audit-content-decay-ga4-gsc-ai/)
- Full legacy field translator: [UA to GA4 Migration Map](/skills/ua-to-ga4/)
- All URL filters: [`dimension_filter` JSON Examples](/ga4-dimension-filter-json-examples/)
