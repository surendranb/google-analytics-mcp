---
slug: /verify-ga4-property-hostnames-claude/
title: "Verify GA4 Site, Hostnames & Property in Claude"
description: "Check which domain, hostnames, and data streams a GA4 property tracks using Claude or ChatGPT. Avoid querying the wrong site via MCP."
group: playbooks
nav: "Verify Site & Hostnames"
order: 9
---

# Verify Which Domain & Hostnames a GA4 Property Tracks

**Run `list_properties` to confirm the numeric `GA4_PROPERTY_ID` and display name, then query `sessions`, `activeUsers`, and `screenPageViews` grouped by `hostName` and `streamName` over the last 28 days.** This catches staging domains (`localhost`, `staging.*`, `.pages.dev`) polluting production reports or wrong properties wired to [Claude](/ga4-mcp-for-claude/) and ChatGPT.

## How do I list all GA4 properties my MCP credentials can access?

When using [`google-analytics-mcp`](/setup/), ask the assistant to call `list_properties` before pulling metrics so you confirm both the numeric property ID and the display name:

```text
Call list_properties to list every GA4 property ID and display name these credentials can read, then tell me which numeric property ID is active.
```

## How do I spot staging domains or multiple websites via `hostName`?

Even when a property has a clear display name, staging domains (`localhost`, `staging.*`, Vercel preview URLs) or secondary microsites often leak data into the same Measurement ID (`G-XXXXXXXXXX`). Run this check across the last 28 days:

```json
{
  "dimensions": ["hostName", "streamName"],
  "metrics": ["sessions", "activeUsers", "screenPageViews"],
  "date_ranges": [{"start_date": "28daysAgo", "end_date": "yesterday"}],
  "order_bys": [{"metric": {"metricName": "sessions"}, "desc": true}],
  "limit": 25
}
```

| What you see | What it means | Action |
| --- | --- | --- |
| Only your live domain (`example.com`, `www.example.com`) | Clean single-site property | Proceed with normal reporting |
| Preview or local hosts (`localhost`, `*.pages.dev`, `staging.*`) | Dev/staging traffic pollutes production metrics | Filter to production `hostName` in prompts (`dimension_filter`) or configure internal traffic filters in GA4 |
| Multiple unrelated domains | Cross-domain rollup property | Group all landing page reports by `hostName` + `pagePath` so slugs like `/` do not collide |
| Zero rows returned | Property is empty, new, or filtered too tightly | Verify `GA4_PROPERTY_ID` vs Measurement ID (`G-` IDs fail — see [Property ID Guide](/ga4-property-id-vs-measurement-id/)) |

## Copy-paste verification prompt for Claude or ChatGPT

```text
Verify which website and hosts my current GA4 property tracks:
1. Run list_properties to confirm the active property name and numeric ID.
2. Query sessions, activeUsers, and screenPageViews grouped by hostName and streamName for the last 28 days.
3. Highlight any staging, localhost, or unexpected third-party hostnames appearing in the data.
```

## FAQ

### Why do GA4 reports show traffic to `/` when I track two domains?
If a cross-domain or rollup GA4 property shares one Measurement ID, `pagePath` collapses `/` across all hosts unless you include `hostName` in `dimensions`.

### Can I exclude staging preview hosts permanently inside prompts?
Yes — pass a `notExpression` `dimension_filter` on `hostName` (`CONTAINS: "localhost"` or `".pages.dev"`), or configure internal traffic exclusions in GA4 Admin.

## Related Guides

- Wrong ID format? Read [GA4 Property ID vs Measurement ID](/ga4-property-id-vs-measurement-id/).
- Auditing multiple client properties at once? See [Compare Multiple GA4 & GSC Sites](/compare-multiple-ga4-gsc-sites-ai/).
- Filter out unwanted domains with [`dimension_filter` JSON Examples](/ga4-dimension-filter-json-examples/).
