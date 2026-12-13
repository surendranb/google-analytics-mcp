---
slug: /ga4-search-console-fields-error/
title: "Fix GA4 organicGoogleSearch 400 Fields Error"
description: "Why GA4 Data API throws 400 errors on organicGoogleSearchClicks and how to detect unlinked Search Console properties in Claude or ChatGPT."
group: fields
nav: "organicGoogleSearch 400"
order: 7
---

# Fix GA4 `organicGoogleSearch*` 400 Errors

One subtle GA4 Data API quirk trips up both humans and AI assistants: `get_metadata` advertises these four Search Console metrics on **every** GA4 property, even when Google Search Console is not linked:

- `organicGoogleSearchClicks`
- `organicGoogleSearchImpressions`
- `organicGoogleSearchClickThroughRate`
- `organicGoogleSearchAveragePosition`

When Claude or ChatGPT calls `get_ga4_data` with any of those fields on an unlinked property — or pairs them with an incompatible dimension — the Data API returns `400 Bad Request`.

## Why It Happens

1. **Search Console is not linked in GA4 Admin**: Check **Admin > Product links > Search Console links**. Without a link, querying any `organicGoogleSearch*` metric fails with 400 even though `get_metadata` lists it.
2. **Incompatible dimensions paired with `organicGoogleSearch*`**: Even on linked properties, GA4 only allows Search Console metrics with `landingPagePlusQueryString`, `country`, `deviceCategory`, and `date`. Pairing them with `pagePath`, `sessionSource`, or `sessionDefaultChannelGroup` fails immediately.
3. **Querying keywords inside GA4**: The GA4 Data API never exposes Google Search query strings (`query`). Keyword-level clicks, impressions, and positions live strictly in the **Google Search Console Search Analytics API**.

## Working Fix Depending on Your Setup

| Goal | What to Query Instead |
| --- | --- |
| Measure organic Google landing performance using GA4 only | Query `sessions`, `engagedSessions`, `keyEvents` grouped by `landingPagePlusQueryString` filtered to `sessionSource == "google"` and `sessionMedium == "organic"` |
| Measure Search Console clicks, impressions, CTR, and position inside GA4 | Link Search Console in GA4 Admin, then pair `organicGoogleSearchClicks` only with `landingPagePlusQueryString`, `country`, `deviceCategory`, or `date` |
| Analyze exact search queries alongside GA4 outcomes | Connect a dedicated Google Search Console MCP server alongside your GA4 MCP server in Claude or ChatGPT and join on landing URL |

```json
{
  "metrics": ["sessions", "engagedSessions", "keyEvents"],
  "dimensions": ["landingPagePlusQueryString"],
  "dimension_filter": {
    "andGroup": {
      "expressions": [
        {"filter": {"fieldName": "sessionSource", "stringFilter": {"matchType": "EXACT", "value": "google"}}},
        {"filter": {"fieldName": "sessionMedium", "stringFilter": {"matchType": "EXACT", "value": "organic"}}}
      ]
    }
  }
}
```

## Related Guides

- Full workflow for combining GA4 and Search Console side by side: [GA4 & Search Console with Claude](/ga4-and-search-console-with-claude/).
- Auditing Search Console CTR drops with AI: [GSC AI Search CTR Audit](/gsc-ai-search-ctr-audit-claude/).
- Fixing scope mismatches: [Incompatible Dimensions & Metrics](/ga4-incompatible-dimensions-metrics/).
