---
slug: /find-404-pages-301-redirects-ga4-gsc/
title: "Find GA4 404 Pages & Pick 301 Redirects with AI"
description: "Discover broken 404 URLs in GA4 and match retired pages to the best 301 redirect targets using historical Google Search Console queries in Claude."
group: playbooks
nav: "404s & 301 Redirects"
order: 14
---

# Find Broken 404 URLs & Pick 301 Redirect Targets

**Filter GA4 `pageTitle` containing `"404"` or `"Not Found"` with dimensions `["pagePathPlusQueryString", "pageTitle", "pageReferrer"]` to find broken hits, then export 6–12 months of Google Search Console queries for retired URLs to match each dead slug to its highest-intent canonical `301` target.** GA4 never logs raw HTTP status codes natively, so pairing `pageTitle` detection with GSC query history covers both discovery and mapping.

| Workflow Step | Data Source | Exact Fields Used | Decision Output |
| --- | --- | --- | --- |
| Live 404 hit discovery | GA4 Data API | `pagePathPlusQueryString`, `pageTitle`, `pageReferrer` + `screenPageViews` | Prioritize highest-traffic broken URLs & referrer links |
| Historical SEO demand | Search Console | `page` filter + top `query` clicks/impressions (`6–12m`) | Map retired URLs to matching live canonical topic |
| Post-redirect check | GA4 + GSC | Same `pagePath` 404 filter over 14d post-deploy | Confirm `screenPageViews` on 404 title drop near zero |

## How do I surface 404 landing pages inside GA4?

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

## How do I choose 301 redirect targets using Search Console history?

When migrating URLs or consolidating old categories, pass the retired URL path into Google Search Console across the previous **6–12 months**:

```text
In Google Search Console for the last 6 months, filter page matching our retired URL list:
1. Pull total clicks, impressions, and top 10 queries per retired URL.
2. Pull top 50 currently active pages and their top 5 ranking queries.
3. Map each retired URL to the closest live canonical page sharing its top query intent, and flag empty/low-demand URLs safe for 410 or homepage fallback.
```

## FAQ

### Why does GA4 lack an HTTP `statusCode` dimension?
GA4 measures client-side JS page loads rather than raw server HTTP responses; your 404 template's `<title>` tag (`"Page not found"` or `"404"`) serves as the reliable GA4 dimension signal.

### Should every 404 URL get a 301 redirect to the homepage?
Redirecting unrelated retired URLs to `/` acts like a soft-404 in Google; match retired pages to the closest topical sibling via historical GSC queries or serve `410` when no equivalent exists.

## Related Guides

- Grouping URLs cleanly without UTM splits: [`pageviews` vs `screenPageViews`](/ga4-pageviews-vs-screenpageviews/).
- Checking keyword overlap between live sibling pages: [Keyword Cannibalization Audit](/find-keyword-cannibalization-gsc-claude/).
- Evaluating traffic impact after adding 301s: [Measure Release & Title Changes](/measure-release-title-change-ga4-gsc-ai/).
