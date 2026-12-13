---
slug: /ga4-dimension-filter-json-examples/
title: "GA4 dimension_filter JSON Examples for Claude"
description: "Copy-paste GA4 Data API dimension_filter JSON patterns for contains, regex, andGroup, orGroup, and notExpression in Claude or ChatGPT."
group: fields
nav: "dimension_filter JSON"
order: 6
---

# GA4 `dimension_filter` JSON Examples

Writing `dimension_filter` JSON is the #1 source of schema validation errors when LLMs call GA4 MCP servers. Models frequently invent non-existent top-level keys like `and_filter`, `or_filter`, `operator: "EQUALS"`, or omit the nested `filter` wrapper.

The GA4 Data API uses `FilterExpression` with exact camelCase keys:
- Single condition: `{"filter": {"fieldName": "...", ...}}`
- Combine ALL conditions: `{"andGroup": {"expressions": [...]}}`
- Match ANY condition: `{"orGroup": {"expressions": [...]}}`
- Negate a condition: `{"notExpression": {"filter": {...}}}`

## 1. Exact Match (`EXACT`)

```json
{
  "filter": {
    "fieldName": "country",
    "stringFilter": {
      "matchType": "EXACT",
      "value": "India",
      "caseSensitive": false
    }
  }
}
```

## 2. Prefix or Substring Match (`BEGINS_WITH` / `CONTAINS`)

Valid `matchType` values: `EXACT`, `BEGINS_WITH`, `ENDS_WITH`, `CONTAINS`, `FULL_REGEXP`, `PARTIAL_REGEXP`.

```json
{
  "filter": {
    "fieldName": "pagePath",
    "stringFilter": {
      "matchType": "BEGINS_WITH",
      "value": "/docs/",
      "caseSensitive": false
    }
  }
}
```

## 3. Exclude Internal Paths or `(not set)` (`notExpression`)

```json
{
  "notExpression": {
    "filter": {
      "fieldName": "sessionDefaultChannelGroup",
      "stringFilter": {
        "matchType": "EXACT",
        "value": "(not set)"
      }
    }
  }
}
```

## 4. Multiple Values (`inListFilter`)

Cleanest way to filter multiple exact values without verbose `orGroup` boilerplate:

```json
{
  "filter": {
    "fieldName": "sessionSource",
    "inListFilter": {
      "values": ["chatgpt.com", "perplexity.ai", "claude.ai"],
      "caseSensitive": false
    }
  }
}
```

## 5. Combine `andGroup` + `notExpression` (Real-World Example)

Filter to `/blog/` URLs in the United States, excluding `(not set)` titles:

```json
{
  "andGroup": {
    "expressions": [
      {
        "filter": {
          "fieldName": "pagePath",
          "stringFilter": {"matchType": "BEGINS_WITH", "value": "/blog/"}
        }
      },
      {
        "filter": {
          "fieldName": "country",
          "stringFilter": {"matchType": "EXACT", "value": "United States"}
        }
      },
      {
        "notExpression": {
          "filter": {
            "fieldName": "pageTitle",
            "stringFilter": {"matchType": "EXACT", "value": "(not set)"}
          }
        }
      }
    ]
  }
}
```

## Related Guides

- Filtering AI referral domains like ChatGPT and Perplexity? Read [Compare ChatGPT vs Google Search in GA4](/compare-chatgpt-vs-google-search-ga4/).
- Need metric filters (`metric_filter`) as well? Check [GA4 Filter Structures Skill](/skills/filter-structures/).
