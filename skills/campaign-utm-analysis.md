# Campaign & UTM Analysis

Report results per campaign and audit UTM naming, using GA4's manual campaign fields.

## When to use
- Results per campaign, creative (`utm_content`) or keyword (`utm_term`)
- One campaign appears under several names; tagged traffic lands in Unassigned
- Comparing sessions a campaign started vs users it first acquired

## Correct field names
| Meaning | API name | Filled from |
|---|---|---|
| Campaign, any system (Ads + manual) | `sessionCampaignName` | Google Ads, UTM, others |
| Manual campaign | `sessionManualCampaignName` | `utm_campaign` |
| Manual source / medium | `sessionManualSource`, `sessionManualMedium`, `sessionManualSourceMedium` | `utm_source`, `utm_medium` |
| Manual term | `sessionManualTerm` | `utm_term` |
| Manual ad content | `sessionManualAdContent` | `utm_content` |
| Manual campaign ID | `sessionManualCampaignId` | `utm_id` |
| First-touch versions | `firstUserManualCampaignName`, `firstUserCampaignName` | first visit |

Scope rule: `session…` fields go with `sessions`, `engagedSessions`, `keyEvents`.
`firstUser…` fields go with `newUsers`, `totalUsers`. Never mix the two in one request.
There is no `keyEventRate`; use `sessionKeyEventRate`.

## Step 1 — Results per campaign
```
dimensions: ["sessionCampaignName", "sessionSourceMedium"]
metrics: ["sessions", "engagedSessions", "engagementRate", "keyEvents", "sessionKeyEventRate", "purchaseRevenue"]
date_range: last 28 days
```
Read overall rates from `totals`, never by averaging rows.

## Step 2 — Naming audit
```
dimensions: ["sessionManualSource", "sessionManualMedium", "sessionManualCampaignName"]
metrics: ["sessions"]
date_range: last 90 days
limit: 500
```
Check: case/spacing variants; mediums outside GA4's rules (standard: `email`, `cpc`,
`social`, `paid_social`, `affiliate`, `referral`, `display`); source and medium swapped;
UTM tags on internal links (they overwrite the real source).

## Step 3 — Creative / keyword detail
```
dimensions: ["sessionManualCampaignName", "sessionManualAdContent", "sessionManualTerm"]
metrics: ["sessions", "engagedSessions", "keyEvents"]
dimension_filter: sessionManualCampaignName EXACT "<campaign>"
```

## Step 4 — Acquisition view (separate request)
```
dimensions: ["firstUserManualCampaignName"]
metrics: ["newUsers", "totalUsers"]
```

## What to report
- Per-campaign sessions, engaged sessions, key events, revenue; totals from `totals`
- Name variants to merge and the one name to keep
- Mediums outside the channel rules, with the standard value
- New users per campaign, labelled separately from sessions
