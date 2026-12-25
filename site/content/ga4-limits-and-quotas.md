---
slug: /ga4-limits-and-quotas/
title: "GA4 Limits: Event Names, Custom Dimensions and Data API Quotas"
description: "GA4 event names stop at 40 characters. See every collection limit, configuration limit and Data API quota for standard and 360 properties in one table."
group: knowledge
nav: "Limits and quotas"
order: 6
---

# GA4 Limits: Event Names, Custom Dimensions and Data API Quotas

**A GA4 event name can be at most 40 characters. A parameter name can be 40 characters and a parameter value 100. A standard property can register 50 event-scoped and 25 user-scoped custom dimensions.** The tables below list the limits people ask about most, for standard and 360 properties.

## Collection limits

| Item | Standard | 360 |
| --- | --- | --- |
| Event name length | 40 characters | 40 characters |
| Event parameter name length | 40 characters | 40 characters |
| Event parameter value length | 100 characters | 500 characters |
| `page_title` value | 300 characters | 300 characters |
| `page_referrer` value | 420 characters | 420 characters |
| `page_location` value | 1,000 characters | 1,000 characters |
| Parameters per event | 25 | 100 |
| Distinct event names, web | No limit | No limit |
| Distinct event names, app | 500 per app user | 2,000 per app user |
| User properties | 25 | 100 |
| User property name / value | 24 / 36 characters | 24 / 36 characters |

If you mark an event with a name longer than 40 characters as a key event, GA4 does not report it as a key event.

## Configuration limits

| Item | Standard | 360 |
| --- | --- | --- |
| Event-scoped custom dimensions | 50 | 125 |
| User-scoped custom dimensions | 25 | 100 |
| Item-scoped custom dimensions | 10 | 25 |
| Custom metrics | 50 | 125 |
| Key events | 30 | 50 |
| Audiences | 100 | 400 |
| Calculated metrics | 5 | 50 |

## Data API limits per request

| Item | Limit |
| --- | --- |
| Dimensions | 9 |
| Metrics | 10 |
| Rows returned | 250,000 at most. 10,000 if you set no `limit` |

`google-analytics-mcp` asks for 1,000 rows by default and warns before a large pull, so an agent does not fill its context with rows.

## Data API quotas

| Quota | Standard | 360 |
| --- | --- | --- |
| Tokens per property per day | 200,000 | 2,000,000 |
| Tokens per property per hour | 40,000 | 400,000 |
| Tokens per project per property per hour | 14,000 | 140,000 |
| Concurrent requests per property | 10 | 50 |
| Server errors per project per property per hour | 10 | 50 |
| Potentially thresholded requests per hour | 120 | 120 |

Most requests cost 10 tokens or fewer. Long date ranges, many rows and complex filters cost more. A `429` with "Exhausted property quota" means one of the token rows above ran out; the hourly ones refill within the hour.

## Session and engagement settings

| Setting | Default | Limit |
| --- | --- | --- |
| Session timeout | 30 minutes of inactivity | Adjustable up to 7 hours 55 minutes |
| Engaged-session timer | 10 seconds | Adjustable in the tag settings |

## How do I find events that are too long?

```text
List every eventName with its eventCount for the last 28 days. Add a column with the character length of each name. Flag names of 38 characters or more, and names that differ only by case or by a trailing number.
```

## FAQ

### What is the GA4 event name character limit?
40 characters. The name must start with a letter and use only letters, numbers and underscores.

### How many custom dimensions can a GA4 property have?
On a standard property: 50 event-scoped, 25 user-scoped and 10 item-scoped. On GA4 360: 125, 100 and 25.

### How many dimensions can one GA4 API request have?
Nine dimensions and ten metrics.

### What is the GA4 Data API rate limit?
A standard property gets 200,000 tokens per day and 40,000 per hour, with 10 concurrent requests. One project can use 14,000 of that property's tokens per hour.

## Related Guides

- The server these limits apply to: [Google Analytics MCP server](/)
- What the API cannot answer: [GA4 API limits skill](/skills/ga4-limitations/)
- Query custom fields: [Custom dimensions skill](/skills/custom-dimensions/)
- Fix a 429: [Troubleshooting](/troubleshooting/)

Sources: Google Analytics Help, "Event collection limits" and "Configuration limits"; Google Analytics Data API, "Quotas" and "runReport", checked 19 Dec 2026.
