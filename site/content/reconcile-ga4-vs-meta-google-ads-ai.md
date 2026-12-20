---
slug: /reconcile-ga4-vs-meta-google-ads-ai/
title: "Reconcile GA4 vs Meta & Google Ads Using AI"
description: "Explain and audit conversion gaps between GA4, Meta Ads, Google Ads, and backend orders using Claude or ChatGPT (Safari ITP, scope, attribution)."
group: playbooks
nav: "GA4 vs Meta & Google Ads"
order: 12
---

# Reconcile GA4 Conversions vs Meta Ads, Google Ads & DB Orders

**To explain gaps between GA4 conversions, Meta/Google Ads claims, and backend orders, audit three splits: `sessionSourceMedium` across `browser` and `operatingSystem` (Safari ITP/consent loss), `firstUserDefaultChannelGroup` vs `sessionDefaultChannelGroup` (`Direct`/`Unassigned` leakage), and `ecommercePurchases` by `transactionId`.** Ad managers count view-through conversions (`1-day view`), whereas GA4 uses data-driven last-touch rules.

## Why do Meta Ads, Google Ads, and GA4 report different counts?

| Symptom in Comparison | Likely Cause | GA4 Diagnostic Dimensions |
| --- | --- | --- |
| Meta Ads far higher than GA4 `Paid Social` | View-through attribution (`1-day view`) + in-app browser stripping `fbclid` / UTMs | Compare `sessionDefaultChannelGroup` (`Paid Social`, `Direct`, `Unassigned`) + `deviceCategory` / `operatingSystem` |
| GA4 under-reports `google/cpc` vs Google Ads on iOS | Safari ITP cookie expiry, missing `gclid`, or Consent Mode v2 denied `ad_storage` | Break down `google/cpc` purchases by `browser` and `operatingSystem` |
| `totalUsers` / `firstUserSource` matches better than `sessionSource` | Return purchaser later came back via `Direct` or bookmark | Compare `firstUserSourceMedium` + `keyEvents` vs `sessionSourceMedium` + `keyEvents` |
| GA4 transaction count lower than database orders | Ad blockers, thank-you page closed before gtag fired, or server-side orders missing MP events | Compare daily `ecommercePurchases` & `transactionId` counts by `browser` and landing page |

## How do I audit Safari/iOS tracking loss and browser gaps?

Pull purchases (`ecommercePurchases` or `keyEvents:purchase`) for paid traffic split by `browser` and `operatingSystem`. If Safari/iOS share collapses compared to your session mix, client-side tracking or Consent Mode is dropping post-click attribution:

```json
{
  "dimensions": ["sessionSourceMedium", "browser", "operatingSystem"],
  "metrics": ["sessions", "ecommercePurchases", "purchaseRevenue"],
  "dimension_filter": {
    "filter": {
      "fieldName": "sessionSourceMedium",
      "stringFilter": {
        "matchType": "CONTAINS",
        "value": "cpc"
      }
    }
  },
  "date_range_start": "30daysAgo",
  "date_range_end": "yesterday"
}
```

## How do I separate first-touch paid discovery from Direct conversions?

Compare `firstUserDefaultChannelGroup` against `sessionDefaultChannelGroup` for key events (`totalUsers`, `keyEvents`). If `Paid Social` looks weak on last-session reports (`Channel Acquisition Skill` covers full UTM triage in [Channel Acquisition](/skills/channel-acquisition/)) yet converts strongly via `firstUserDefaultChannelGroup`, paid campaigns are driving assisted discovery that returns later via `Direct`.

## Copy-paste prompt for Claude or ChatGPT

```text
Audit why GA4 conversions differ from Meta Ads and Google Ads over the last 30 days:
1. Pull sessions, keyEvents, ecommercePurchases, and totalRevenue by sessionDefaultChannelGroup and check how much fell into Direct or Unassigned.
2. In a separate user-scoped query, pull totalUsers and keyEvents by firstUserDefaultChannelGroup to surface first-touch paid impact.
3. Break down google/cpc and Paid Social conversions by browser and operatingSystem to spot Safari/iOS tracking loss.
```

## FAQ

### Why does GA4 show high `Direct` sales when Meta Ads scales?
In-app mobile browsers often strip `fbclid` / UTM parameters or block cross-site cookies; visitors returning later on a desktop browser get attributed to `Direct` or Brand Search.

### Can GA4 measure view-through conversions inside standard Data API reports?
Standard GA4 `get_ga4_data` reports reflect engaged sessions and click attribution; view-through conversions from Meta stay inside Meta Ads Manager unless synced via CM360/Display & Video 360 integrations.

## Related Guides

- Auditing UTM tagging & `(not set)` / `Unassigned` leaks? Read [Paid Campaigns & UTMs](/ga4-paid-campaign-roi-with-claude/).
- Fixing user vs session scope mistakes: [GA4 Attribution Scope](/skills/attribution-scope/).
- Analyzing checkout drop-off steps: [Ecommerce Analysis Skill](/skills/ecommerce-analysis/).
