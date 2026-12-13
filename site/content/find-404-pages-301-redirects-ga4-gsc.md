---
slug: /find-404-pages-301-redirects-ga4-gsc/
title: "Find GA4 404 Pages & Pick 301 Redirects with AI"
description: "Discover broken 404 URLs in GA4 and match retired pages to the best 301 redirect targets using historical Google Search Console queries in Claude."
group: playbooks
nav: "404s & 301 Redirects"
order: 14
---

# Find Broken 404 URLs & Pick 301 Redirect Targets

Two real maintenance workflows appear repeatedly in GA4 and Search Console logs:
- *"Find which 404 landing pages received visits yesterday or after our URL slug migration."*
- *"Pull historical Search Console queries for retired URLs so we pick the closest 301 destination."*

Pairing GA4 traffic data with historical Search Console query intent solves both without manually crawling thousands of legacy links.

## Step 1 — Surface 404 URLs in GA4

GA4 does not track HTTP status codes automatically, so your `pageTitle` (e.g., `"Page not found"`, `"404"`, `"Not Found"`) identifies dead URLs while `pagePathPlusQueryString` and `pageReferrer` show where visitors came from:

```json
{
  "dimensions": ["pagePathPlusQueryString", "pageTitle", "pageReferrer"],
  "metrics": ["screenPageViews", "sessions", "activeUsers"],
  "dimension_filter": {
    "filter": {
      "fieldName": "pageTitle",
      "stringFilter": {"matchType": "CONTAINS", "value": "404", "caseSensitive": false}
    }
  },
  "date_ranges": [{"start_date": "30daysAgo", "end_date": "yesterday"}],
  "order_bys": [{"metric": {"metricName": "screenPageViews"}, "desc": true}],
  "limit": 50
}
```

Check `pageTitle` values on a known dead URL first (`not found`, `error`, or your localized equivalent) so your `CONTAINS` filter catches every hit.

## Step 2 — Recover Retired URLs via Search Console History

When migrating URLs or consolidating old categories, pass the retired URL path into Google Search Console across the previous **6–12 months**:

```text
In Google Search Console for the last 6 months, filter page matching our retired URL list:
1. Pull total clicks, impressions, and top 10 queries per retired URL.
2. Pull top 50 currently active pages and their top 5 ranking queries.
3. Map each retired URL to the closest live canonical page sharing its top query intent, and flag empty/low-demand URLs safe for 410 or homepage fallback.
```

## Related Guides

- Grouping URLs cleanly without UTM splits: [`pageviews` vs `screenPageViews`](/ga4-pageviews-vs-screenpageviews/).
- Checking keyword overlap between live sibling pages: [Keyword Cannibalization Audit](/find-keyword-cannibalization-gsc-claude/).
- Evaluating traffic impact after adding 301s: [Measure Release & Title Changes](/measure-release-title-change-ga4-gsc-ai/).
