---
slug: /ga4-session-manual-campaign-fields/
title: "GA4 sessionManualCampaignName and the Manual UTM Fields"
description: "Session manual campaign name, source, medium, term and ad content map one-to-one to UTM parameters. See each API name and how it differs from sessionCampaignName."
group: fields
nav: "Manual campaign (UTM) fields"
order: 8
---

# GA4 `sessionManualCampaignName` and the Manual UTM Fields

**"Session manual campaign name" is the value of `utm_campaign` on the link that started the session. Each `sessionManual…` field holds exactly one UTM parameter, untouched by Google Ads data.** Use these fields when you want to audit what your own links say.

| UI name | API name | Filled from |
| --- | --- | --- |
| Session manual campaign name | `sessionManualCampaignName` | `utm_campaign` |
| Session manual source | `sessionManualSource` | `utm_source` |
| Session manual medium | `sessionManualMedium` | `utm_medium` |
| Session manual source / medium | `sessionManualSourceMedium` | `utm_source` and `utm_medium` |
| Session manual term | `sessionManualTerm` | `utm_term` |
| Session manual ad content | `sessionManualAdContent` | `utm_content` |
| Session manual campaign ID | `sessionManualCampaignId` | `utm_id` |
| Session manual source platform | `sessionManualSourcePlatform` | `utm_source_platform` |

Each one has a user-scoped twin with the `firstUserManual…` prefix, for example `firstUserManualCampaignName`. That twin holds the UTM values of the visit that first acquired the person.

## How is `sessionManualCampaignName` different from `sessionCampaignName`?

| Field | Contains |
| --- | --- |
| `sessionCampaignName` | The campaign for the session from any system: Google Ads campaigns, manual UTM campaigns and others. This is the "Session campaign" you see in standard reports |
| `sessionManualCampaignName` | Only the `utm_campaign` value |

For a Google Ads click with auto-tagging and no UTM parameters, `sessionCampaignName` shows the Ads campaign and `sessionManualCampaignName` is `(not set)`. For a newsletter link with UTM parameters, both show the same text.

## Which fields do I use for which job?

- **Audit UTM hygiene:** `sessionManualSource`, `sessionManualMedium`, `sessionManualCampaignName`. You see exactly what was typed, including case differences such as `Email` and `email`.
- **Report channel performance:** `sessionDefaultChannelGroup` and `sessionCampaignName`. They include paid platforms.
- **Compare creatives or keywords you tagged yourself:** `sessionManualAdContent` and `sessionManualTerm`.
- **Report acquisition of new people:** the `firstUser…` versions with `newUsers`.

```json
{
  "dimensions": ["sessionManualSource", "sessionManualMedium", "sessionManualCampaignName"],
  "metrics": ["sessions", "engagedSessions", "keyEvents"],
  "date_range_start": "28daysAgo",
  "date_range_end": "yesterday",
  "limit": 200
}
```

```text
List sessions, engagedSessions and keyEvents by sessionManualSource, sessionManualMedium and sessionManualCampaignName for the last 28 days. Group values that differ only by case or spacing, and list the medium values that are not one of: email, cpc, social, paid_social, affiliate, referral, display, organic.
```

## FAQ

### What is session manual campaign name in GA4?
It is the `utm_campaign` value of the link that started the session. The API name is `sessionManualCampaignName`.

### What is session manual term?
The `utm_term` value. The API name is `sessionManualTerm`. People use it for a paid keyword or an audience label.

### What is session manual ad content?
The `utm_content` value. The API name is `sessionManualAdContent`. People use it to tell two links in the same campaign apart.

### Why is my manual campaign field (not set)?
The session started from a link with no UTM parameters. That includes organic search, direct visits and auto-tagged Google Ads clicks.

## Related Guides

- Check your own UTM values: [Google Analytics MCP server](/)
- Run the audit: [Campaign and UTM analysis skill](/skills/campaign-utm-analysis/)
- User, session or event source: [Attribution scope skill](/skills/attribution-scope/)
- Paid campaign return: [Paid campaign ROI playbook](/ga4-paid-campaign-roi-with-claude/)

Source: Google Analytics Data API, "API dimensions and metrics", checked 19 Dec 2026.
