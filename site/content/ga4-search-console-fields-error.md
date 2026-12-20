---
slug: /ga4-search-console-fields-error/
title: "Fix GA4 organicGoogleSearch 400 Fields Error"
description: "Why GA4 Data API throws 400 errors on organicGoogleSearchClicks and how to detect unlinked Search Console properties in Claude or ChatGPT."
group: fields
nav: "organicGoogleSearch 400"
order: 7
---

# Fix GA4 `organicGoogleSearch*` 400 Errors

**The GA4 Data API advertises `organicGoogleSearchClicks`, `organicGoogleSearchImpressions`, `organicGoogleSearchClickThroughRate`, and `organicGoogleSearchAveragePosition` on every property in metadata, yet queries fail with `400 Bad Request` unless Search Console is linked in GA4 Admin AND only `landingPagePlusQueryString`, `country`, `deviceCategory`, or `date` dimensions are used.** Keyword queries (`query`) never exist inside the GA4 Data API and must come from Google Search Console directly.

## Why do `organicGoogleSearch*` queries trigger 400 errors?

1. **Search Console is unlinked in GA4 Admin**: Check **Admin > Product links > Search Console links**; unlinked properties reject every `organicGoogleSearch*` metric despite appearing in `get_metadata`.
2. **Incompatible dimensions paired with `organicGoogleSearch*`**: Pairing those 4 metrics with `pagePath`, `sessionSource`, or `sessionDefaultChannelGroup` triggers `400 incompatible` even on linked properties.
3. **Querying search keywords inside GA4**: Search queries only exist in the Google Search Console Search Analytics API (`google-search-console-mcp`).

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

## FAQ

### Why does `get_property_schema` list `organicGoogleSearchClicks` when my property is unlinked?
Google's global GA4 schema definition returns those four fields statically across properties; the Data API enforces the active Search Console link check only at query execution time.

### Which dimensions work alongside `organicGoogleSearch*` on linked properties?
Only `date`, `country`, `deviceCategory`, and `landingPagePlusQueryString` are valid with Search Console metrics inside GA4.

### How can Claude inspect exact Search Console keywords alongside GA4 key events?
Run a Search Console MCP server alongside your GA4 MCP server in the same client so the agent joins URLs across both tools cleanly; see [GA4 & Search Console with Claude](/ga4-and-search-console-with-claude/).

## Related Guides

- Full workflow for combining GA4 and Search Console side by side: [GA4 & Search Console with Claude](/ga4-and-search-console-with-claude/).
- Auditing Search Console CTR drops with AI: [GSC AI Search CTR Audit](/gsc-ai-search-ctr-audit-claude/).
- Fixing scope mismatches: [Incompatible Dimensions & Metrics](/ga4-incompatible-dimensions-metrics/).
