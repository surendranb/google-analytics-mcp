---
slug: /filter-bot-traffic-ga4/
title: "How to Filter Bot Traffic in GA4: What GA4 Removes and Leaves"
description: "GA4 removes known bots automatically and offers no switch. Here is what the built-in filter covers, and five ways to exclude the bot traffic it leaves."
group: knowledge
nav: "Filter bot traffic"
order: 2
---

# How to Filter Bot Traffic in GA4

**GA4 excludes known bots and spiders automatically. You cannot turn that filter off, and you cannot see how much it removed.** It works from Google's own research and the IAB International Spiders and Bots List. Anything not on that list, such as a headless-browser scraper or a script that fires your measurement ID, stays in your reports until you remove it yourself.

| Method | Removes | Permanent? | Where |
| --- | --- | --- | --- |
| Known-bot exclusion | Bots on the IAB list and Google's own list | Yes, before processing | Automatic. No setting |
| Web hostname data filter | Hits sent from domains that are not yours | Yes | Admin > Data collection and modification > Data filters |
| Internal traffic data filter | Your office, VPN, or test IP ranges | Yes | Same screen, plus an internal traffic rule on the data stream |
| Developer traffic data filter | Debug-mode devices | Yes | Same screen |
| Report or API filter | Any pattern you can describe with a dimension | No. The data stays; the report hides it | Report filter, Exploration segment, or `dimension_filter` in the Data API |
| Block at the edge | Requests that never should load the page | Yes, the tag never fires | CDN or firewall rule |

## What does the built-in filter miss?

Three patterns are common:

1. **Scrapers that run a real browser.** They load your tag like a person does. They show as sessions with almost no engagement time, often from one cloud datacenter city.
2. **Ghost hits.** A script sends events to your measurement ID without visiting your site. The `hostName` value is wrong or `(not set)`.
3. **Referral spam.** A source you never heard of sends sessions with zero engaged sessions.

## How do data filters behave?

Read this before you activate one, because the effect cannot be undone.

- A data filter works from the moment you create it. It does not change historical data.
- Once a filter is **Active**, excluded data is never processed. It is not in GA4 and not in BigQuery.
- A filter has three states. **Testing**: GA4 tags matching data with the "Test data filter name" dimension and still keeps it. **Active**: GA4 drops matching data. **Inactive**: GA4 ignores the filter.
- A filter can take 24 to 36 hours to apply.

Start every filter in Testing. Check the tagged rows for a few days. Then activate it.

## How do I exclude bots at query time instead?

A query-time filter is safe because it removes nothing. Use it when you want a clean number today.

```json
{
  "dimensions": ["sessionSourceMedium"],
  "metrics": ["sessions", "engagedSessions", "userEngagementDuration"],
  "date_range_start": "28daysAgo",
  "date_range_end": "yesterday",
  "dimension_filter": {
    "filter": {
      "fieldName": "hostName",
      "stringFilter": { "matchType": "EXACT", "value": "www.example.com" }
    }
  }
}
```

Then drop the rows where `engagedSessions` is `0` and `sessions` is high. Report both numbers: the total and the total without those rows. A reader should see what you removed.

```text
Pull sessions, engagedSessions and userEngagementDuration by sessionSourceMedium and city for the last 28 days, limited to our own hostName. List every row with more than 50 sessions and zero engaged sessions. Give me total sessions with and without those rows.
```

## FAQ

### Can I turn off GA4's bot filtering?
No. Known bot traffic exclusion is automatic in every GA4 property. Google states that you cannot disable it or see how much traffic it excluded.

### Does GA4 have a "bot filtering" checkbox like Universal Analytics?
No. Universal Analytics had a view setting named "Exclude all hits from known bots and spiders". GA4 applies the same kind of exclusion to every property with no setting.

### Will a data filter clean up last month's numbers?
No. Data filters apply from creation forward. For past data, filter at query time with a hostname, source, or engagement condition.

### Is it safe to delete every session with zero engagement?
No. People bounce too. Look for a cluster: one source, one city, or one hostname with many sessions and no engagement. Remove the cluster, not every short visit.

## Related Guides

- Run these checks on your own property: [Google Analytics MCP server](/)
- Find the bots first: [Bot traffic detection skill](/skills/bot-traffic-detection/)
- Check which hostnames send data: [Verify GA4 hostnames](/verify-ga4-property-hostnames-claude/)
- Crawlers that never reach GA4: [Why GPTBot is not in GA4](/ai-crawlers-not-in-ga4/)

Sources: Google Analytics Help, "Known bot-traffic exclusion" and "Data filters", checked 19 Dec 2026.
