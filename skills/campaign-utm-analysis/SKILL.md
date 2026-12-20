---
name: campaign-utm-analysis
titleTag: "Audit GA4 Campaigns and UTM Tags with Claude or ChatGPT"
description: "Audit campaign performance and UTM hygiene in GA4: session manual campaign name, source, medium, term and ad content. Queries, naming checks and prompts."
---

# Audit GA4 Campaigns and UTM Tags

**GA4 stores each UTM parameter in its own field: `sessionManualCampaignName` for `utm_campaign`, `sessionManualSource` for `utm_source`, `sessionManualMedium` for `utm_medium`, `sessionManualTerm` for `utm_term`, and `sessionManualAdContent` for `utm_content`.** Use these fields to see exactly what your links say, then use `sessionCampaignName` and the channel group to report results. This skill does both. It works with `google-analytics-mcp` and Google's official `analytics-mcp`.

## When to use
- You need results per campaign, per creative, or per keyword you tagged
- One campaign appears under several names
- Tagged traffic lands in Unassigned or Referral
- You want to compare sessions that a campaign started with users it first acquired

## Field Reference

| Question | Field | Note |
|---|---|---|
| Which campaign started the visit, any system | `sessionCampaignName` | Includes Google Ads and manual campaigns |
| What does `utm_campaign` say | `sessionManualCampaignName` | Exact text, case kept |
| What does `utm_source` / `utm_medium` say | `sessionManualSource`, `sessionManualMedium` | Audit these for naming |
| Which creative or link | `sessionManualAdContent` | From `utm_content` |
| Which keyword or audience | `sessionManualTerm` | From `utm_term` |
| Which campaign first acquired the person | `firstUserManualCampaignName`, `firstUserCampaignName` | Pair with `newUsers`, not `sessions` |

> **Scope rule:** read `session…` fields with `sessions`, `engagedSessions` and `keyEvents`. Read `firstUser…` fields with `newUsers` and `totalUsers`. Do not mix them in one request.

---

## Step 1 — Results per campaign

```text
dimensions: ["sessionCampaignName", "sessionSourceMedium"]
metrics: ["sessions", "engagedSessions", "engagementRate", "keyEvents", "sessionKeyEventRate", "purchaseRevenue"]
date_range: last 28 days
order_by: sessions DESC
```

Read period totals from the response `totals`. Rates are not additive across rows.

## Step 2 — Naming audit

```text
dimensions: ["sessionManualSource", "sessionManualMedium", "sessionManualCampaignName"]
metrics: ["sessions"]
date_range: last 90 days
limit: 500
```

Check four things:
1. **Case and spacing.** `Newsletter`, `newsletter` and `news letter` are three rows.
2. **Non-standard medium.** A medium outside GA4's rules sends the visit to Unassigned.
3. **Source and medium swapped.** `utm_source=email&utm_medium=mailchimp` is the wrong way round.
4. **Internal links with UTM tags.** A tagged link inside your own site starts a new session and overwrites the real source.

## Step 3 — Creative and keyword detail

```text
dimensions: ["sessionManualCampaignName", "sessionManualAdContent", "sessionManualTerm"]
metrics: ["sessions", "engagedSessions", "keyEvents"]
dimension_filter: sessionManualCampaignName EXACT "<campaign>"
date_range: campaign dates
```

## Step 4 — Acquisition view

```text
dimensions: ["firstUserManualCampaignName"]
metrics: ["newUsers", "totalUsers"]
date_range: campaign dates
```

A campaign can start few sessions and still be the first touch for many new users. Report both views and label them.

---

## What to Report
- Sessions, engaged sessions, key events and revenue per campaign, with period totals
- A list of name variants to merge, and the single name to keep
- Mediums that fall outside GA4's channel rules, with the standard value
- New users per campaign, stated separately from sessions

## Three Prompts to Ask Your AI Agent

```text
1. "Show sessions, engagedSessions, keyEvents and purchaseRevenue by sessionCampaignName and sessionSourceMedium for the last 28 days. Use the response totals for the overall rates."

2. "List every sessionManualSource, sessionManualMedium and sessionManualCampaignName from the last 90 days. Group values that differ only by case or spacing, and list mediums that match no GA4 channel rule."

3. "For the campaign named <campaign>, compare sessionManualAdContent values by sessions and keyEvents, then show newUsers by firstUserManualCampaignName for the same dates."
```

## How to Check Manually in the GA4 Console
1. Open **Reports → Acquisition → Traffic acquisition**.
2. Switch the primary dimension to **Session campaign**.
3. Add the secondary dimension **Session manual source / medium** to see the raw UTM values.
4. For acquisition, open **User acquisition** and switch to **First user campaign**.

## FAQ

### What is session manual campaign name in GA4?
The `utm_campaign` value of the link that started the session. API name: `sessionManualCampaignName`.

### What is the difference between session campaign and session manual campaign name?
Session campaign (`sessionCampaignName`) includes campaigns from Google Ads and other systems as well as UTM tags. Session manual campaign name holds only the `utm_campaign` value.

### Why does one campaign show as several rows?
UTM values are case-sensitive and kept exactly as typed. Fix the links; then group the old variants when you report.

Field details: [GA4 manual UTM fields](/ga4-session-manual-campaign-fields/).
