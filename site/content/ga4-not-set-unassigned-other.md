---
slug: /ga4-not-set-unassigned-other/
title: "(not set), Unassigned and (other) in GA4: What Each One Means"
description: "(not set) means GA4 received no value. Unassigned means no channel rule matched. (other) means too many rows. See the causes and the query that finds them."
group: knowledge
nav: "(not set) and Unassigned"
order: 7
---

# (not set), Unassigned and (other) in GA4

**These three labels mean three different things. `(not set)` means GA4 received no value for that dimension. `Unassigned` means no default channel rule matched the source and medium. `(other)` means the table had more rows than GA4 keeps, so the small ones were grouped.** None of them is a traffic source.

| Label | Meaning | Most common cause | Fix |
| --- | --- | --- | --- |
| `(not set)` on source / medium | The session has no `session_start` event | The Google tag does not fire on the Initialization trigger, or consent mode defaults are set wrongly | Fire the configuration tag first. Check consent mode |
| `(not set)` on landing page | The session has no `page_view` event | Events sent without a page view: server-side hits, or a session that began with another event | Make sure a `page_view` starts each web session |
| `(not set)` on a custom dimension | No value was sent, or it was registered less than 24 hours ago | Parameter missing on some events | Send the parameter with every relevant event |
| `(not set)` on `source` / `medium` (no prefix) | The event is not a key event | Working as designed | Use `sessionSource` and `sessionMedium` |
| `Unassigned` channel | No channel rule matched | A `utm_medium` value GA4 does not recognise, or source and medium are `(not set)` | Use standard medium values |
| `(other)` row | Row limit of the table exceeded | A dimension with very many values, such as a URL with parameters | Use a narrower dimension or a filter |

## How are (not set) and Unassigned connected?

When the session source and medium are `(not set)`, no channel rule can match, so the session is reported as `Unassigned`. A large Unassigned share therefore has two different roots: missing session data, or UTM values that GA4 cannot classify. The query below separates them.

```json
{
  "dimensions": ["sessionSourceMedium"],
  "metrics": ["sessions", "engagedSessions", "userEngagementDuration"],
  "date_range_start": "28daysAgo",
  "date_range_end": "yesterday",
  "dimension_filter": {
    "filter": {
      "fieldName": "sessionDefaultChannelGroup",
      "stringFilter": { "matchType": "EXACT", "value": "Unassigned" }
    }
  }
}
```

Read the result this way:

- Rows with `(not set)` and near-zero engagement: sessions with no `session_start`. This is a tagging or consent problem.
- Rows with a real source and an odd medium, such as `newsletter / Email-Campaign` or `partner / banner_300`: a UTM naming problem. GA4's rules expect medium values like `email`, `cpc`, `social`, `affiliate`, `referral`, `display`.

## What does (other) hide?

Nothing is lost from the totals. GA4 keeps the most common values and sums the rest into one row. Google's guidance is to treat any dimension with more than 500 values as high-cardinality. To see inside the row, ask a narrower question: filter to one section of the site, or use `pagePath` in place of a URL with its query string.

## Is "data not available" the same thing?

No. A report with no data usually has one of three causes: the date range is before the tag was installed, a data threshold is hiding small groups, or the property ID is wrong. Data thresholds are set by GA4 to stop a reader from identifying individuals. You cannot adjust them. They appear mostly when a report includes demographics or search query information.

```text
Show sessions by sessionDefaultChannelGroup for the last 28 days with each channel's share of the total. Then list the sessionSourceMedium values inside Unassigned, and for each one tell me whether it looks like a missing session_start or a non-standard utm_medium.
```

## FAQ

### What does (not set) mean in GA4?
It is a placeholder GA4 uses when it received no information for a dimension.

### Why is so much of my traffic Unassigned?
Either the sessions lack a `session_start` event, so source and medium are `(not set)`, or your links use medium values that match none of GA4's channel rules.

### Is Unassigned the same as Direct?
No. Direct means GA4 knows the visit had no referrer and no campaign. Unassigned means GA4 has source and medium values, or none at all, that fit no channel rule.

### Can I remove the (other) row?
Not with a setting. Reduce the number of distinct values in the request and the row disappears.

## Related Guides

- Diagnose it on your own property: [Google Analytics MCP server](/)
- Step-by-step diagnosis: [Unassigned traffic skill](/skills/unassigned-traffic/)
- Audit UTM values: [Campaign and UTM analysis skill](/skills/campaign-utm-analysis/)
- Check the tag setup: [GA4 health check skill](/skills/ga4-health-check/)

Sources: Google Analytics Help, "(not set)", "Default channel group", "(other) row" and "Data thresholds", checked 19 Dec 2026.
