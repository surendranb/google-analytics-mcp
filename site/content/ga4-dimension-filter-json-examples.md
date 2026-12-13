---
slug: /ga4-dimension-filter-json-examples/
title: "GA4 dimension_filter JSON Examples for Claude"
description: "Copy-paste GA4 Data API dimension_filter JSON patterns for contains, regex, andGroup, orGroup, and notExpression in Claude or ChatGPT."
group: fields
nav: "dimension_filter JSON"
order: 6
---

# GA4 `dimension_filter` JSON Examples

**GA4 Data API `dimension_filter` requires camelCase `FilterExpression` JSON objects (`filter`, `andGroup`, `orGroup`, `notExpression`, and `fieldName`).** Passing invented keys like `and_filter`, `or_filter`, `field`, or SQL expressions causes a 400 validation failure on MCP servers. Always wrap leaf matchers inside `"filter": {"fieldName": "..."}` and group multiple conditions inside `"expressions": [...]`.

| Invalid Model Guess | Valid GA4 FilterExpression Key | Purpose |
| --- | --- | --- |
| `field` / `dimension` | `fieldName` | Names the exact dimension being filtered |
| `and_filter` / `and` | `andGroup: {"expressions": [...]}` | Matches rows satisfying all nested rules |
| `or_filter` / `or` | `orGroup: {"expressions": [...]}` | Matches rows satisfying any nested rule |
| `not_filter` | `notExpression: {"filter": {...}}` | Excludes matching values such as `(not set)` |
| `operator: "EQUALS"` | `stringFilter: {"matchType": "EXACT", "value": "..."}` | Exact or pattern string match |

## How do I structure each `FilterExpression` pattern?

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

## FAQ

### What `matchType` options does GA4 `stringFilter` accept?
`EXACT`, `BEGINS_WITH`, `ENDS_WITH`, `CONTAINS`, `FULL_REGEXP`, and `PARTIAL_REGEXP` (optional `"caseSensitive": false`).

### Can `dimension_filter` filter a dimension that is absent from `dimensions`?
Yes — `dimension_filter` filters on any compatible GA4 dimension without returning that dimension column in the output table.

### How do I match several referral domains cleanly without `orGroup`?
Use `inListFilter` with a `"values": [...]` array inside `"filter"`, keeping requests shorter and faster to parse.

## Related Guides

- Filtering AI referral domains like ChatGPT and Perplexity? Read [Compare ChatGPT vs Google Search in GA4](/compare-chatgpt-vs-google-search-ga4/).
- Need metric filters (`metric_filter`) as well? Check [GA4 Filter Structures Skill](/skills/filter-structures/).
