---
slug: /ga4-paid-campaign-roi-with-claude/
title: "Audit GA4 Paid Campaigns & UTM ROI with Claude or ChatGPT"
description: "Audit UTM campaigns, paid search, and Unassigned traffic leaks in GA4 using Claude or ChatGPT. Exact campaign dimensions, keyEvents, and ROAS checks."
group: playbooks
nav: "Paid Campaigns & UTMs"
order: 6
---

# Audit GA4 Paid Campaigns & UTM ROI with Claude or ChatGPT

Paid campaign data in Google Analytics 4 breaks in two common ways: malformed `utm_medium` values dump paid clicks into `Unassigned`, and teams compare campaigns on clicks rather than `keyEvents` and `purchaseRevenue`.

Use Claude or ChatGPT with `google-analytics-mcp` (or Google's official `analytics-mcp`) to audit every campaign, landing page, and broken UTM tag in minutes.

## Step 1 — Score active paid campaigns by key events & revenue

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

## Step 2 — Catch paid clicks leaking into `Unassigned`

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

## Step 3 — Audit creative & landing-page mismatches (`utm_content`)

Pull `sessionCampaignName` × `sessionManualAdContent` × `landingPage` with `bounceRate` and `keyEvents`. When one ad creative sends visitors to a slow or mismatched page, `bounceRate` spikes while `keyEvents` drop.

## Copy-paste prompt for Claude or ChatGPT

```text
Audit our paid marketing and UTM hygiene in GA4 for the last 30 days vs the prior 30 days:
1. Pull sessions, engagementRate, keyEvents, keyEventRate, and purchaseRevenue across all Paid channel groups by sessionCampaignName and sessionSource.
2. Check sessionDefaultChannelGroup == "Unassigned" and list any sessionSource / sessionMedium pairs that appear to be mis-tagged paid or social UTMs.
3. For our top 5 paid campaigns by spend/sessions, list landingPage and sessionManualAdContent to flag any creative or URL with bounceRate above 65%.
```
