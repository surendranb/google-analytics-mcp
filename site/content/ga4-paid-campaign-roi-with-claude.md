---
slug: /ga4-paid-campaign-roi-with-claude/
title: "Audit GA4 Paid Campaigns & UTM ROI with Claude or ChatGPT"
description: "Audit UTM campaigns, paid search, and Unassigned traffic leaks in GA4 using Claude or ChatGPT. Exact campaign dimensions, keyEvents, and ROAS checks."
group: playbooks
nav: "Paid Campaigns & UTMs"
order: 6
---

# Audit GA4 Paid Campaigns & UTM ROI with Claude or ChatGPT

**Query `sessionCampaignName`, `sessionSource`, `sessionMedium`, and `sessionManualAdContent` alongside `sessions`, `engagementRate`, `keyEvents`, and `purchaseRevenue`, then filter `sessionDefaultChannelGroup == "Unassigned"` to isolate capitalized or non-standard `utm_medium` tags.** Fixing `utm_medium` to lowercase `cpc`, `ppc`, or `paidsocial` restores misclassified spend immediately for [Channel Acquisition](/skills/channel-acquisition/) audits.

| UTM / Channel Audit Check | Dimensions | Filter / Threshold | Action When Flagged |
| --- | --- | --- | --- |
| Campaign ROAS & ROI | `sessionCampaignName`, `sessionSource`, `sessionMedium` | Paid channels (`>100` sessions) | Pause zero-key-event spend or fix landing UX |
| Unassigned UTM leak | `sessionSource`, `sessionMedium`, `sessionCampaignName` | `sessionDefaultChannelGroup == "Unassigned"` | Lowercase `utm_medium` (`cpc`, `paidsocial`) |
| Ad creative mismatch | `sessionManualAdContent`, `landingPage` | `bounceRate > 65%` | Align ad headline with landing offer |

## How do I score active paid campaigns by `keyEvents` & revenue?

Query session-scoped campaign dimensions (`sessionCampaignName`, `sessionSource`, `sessionMedium`, `sessionManualAdContent`) with conversion metrics:

```text
dimensions: ["sessionCampaignName", "sessionSource", "sessionMedium"]
metrics: ["sessions", "engagedSessions", "engagementRate", "keyEvents", "purchaseRevenue"]
dimension_filter: {
  "filter": {
    "fieldName": "sessionDefaultChannelGroup",
    "inListFilter": {
      "values": ["Paid Search", "Paid Social", "Display", "Paid Video", "Cross-network"]
    }
  }
}
date_range: last 30 days
order_by: sessions DESC
```

Flag campaigns spending budget with **below-median `engagementRate`** or **`0` `keyEvents`** over at least `100` sessions.

## How do I catch paid clicks leaking into `Unassigned`?

GA4 only classifies traffic into `Paid Search` or `Paid Social` when `utm_medium` matches Google's exact lowercase channel rules (`cpc`, `ppc`, `paid`, `paidsearch`, `paidsocial`). Capitalized or custom tags (`utm_medium=CPC`, `utm_medium=facebook_ads`) fall into **`Unassigned`**.

```text
dimensions: ["sessionSource", "sessionMedium", "sessionCampaignName"]
metrics: ["sessions", "keyEvents"]
dimension_filter: {
  "filter": {
    "fieldName": "sessionDefaultChannelGroup",
    "stringFilter": {"matchType": "EXACT", "value": "Unassigned"}
  }
}
date_range: last 30 days
```

## How do I spot weak ad creatives or landing-page mismatches?

Pull `sessionCampaignName` × `sessionManualAdContent` × `landingPage` with `bounceRate` and `keyEvents`. When one ad creative sends visitors to a slow or mismatched page, `bounceRate` spikes while `keyEvents` drop.

## Copy-paste prompt for Claude or ChatGPT

```text
Audit our paid marketing and UTM hygiene in GA4 for the last 30 days vs the prior 30 days:
1. Pull sessions, engagementRate, keyEvents, keyEventRate, and purchaseRevenue across all Paid channel groups by sessionCampaignName and sessionSource.
2. Check sessionDefaultChannelGroup == "Unassigned" and list any sessionSource / sessionMedium pairs that appear to be mis-tagged paid or social UTMs.
3. For our top 5 paid campaigns by spend/sessions, list landingPage and sessionManualAdContent to flag any creative or URL with bounceRate above 65%.
```

## FAQ

### Why do `utm_medium=CPC` or `utm_medium=facebook_ads` end up in `Unassigned`?
GA4 Default Channel Grouping rules are case-sensitive (`cpc` works; `CPC` fails) and only recognize strict `utm_medium` tokens like `cpc`, `ppc`, `paid`, `paidsearch`, and `paidsocial`.

### Does GA4 store Meta Ads or Google Ads cost by default without linking?
Purchase revenue and `keyEvents` live in standard GA4 reports, while ad cost (`advertiserAdCost`) requires linking Google Ads or uploading manual cost data imports in GA4 Admin.
