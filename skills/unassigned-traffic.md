# Unassigned Traffic

Find why sessions are in the `Unassigned` channel or show `(not set)` as source/medium,
and name the fix.

## When to use
- Unassigned is a large channel, or `(not set)` appears as source, medium or landing page
- A campaign is missing from its expected channel (Email, Paid Social, Paid Search)
- Unassigned or Direct grew after a tag, consent or redirect change

## Background (Google's definitions)
- `Unassigned`: no default channel rule matched the session's source and medium.
- `(not set)` on session source/medium: the session has no `session_start` event
  (Google tag not firing on the Initialization trigger, or consent mode defaults wrong).
  Such sessions are then reported as Unassigned.
- `(not set)` on landing page: the session has no `page_view` event.
- `source` / `medium` without a prefix are `(not set)` for non-key events. Use `sessionSource`.

## Step 1 — Size it
```
dimensions: ["sessionDefaultChannelGroup"]
metrics: ["sessions", "engagedSessions", "keyEvents"]
date_range: last 28 days
```
Unassigned share = Unassigned sessions / `totals.sessions`. A small share is normal.

## Step 2 — Split by source / medium
```
dimensions: ["sessionSourceMedium"]
metrics: ["sessions", "engagedSessions", "userEngagementDuration"]
dimension_filter: {"filter": {"fieldName": "sessionDefaultChannelGroup",
                   "stringFilter": {"matchType": "EXACT", "value": "Unassigned"}}}
date_range: last 28 days
```
- `(not set)` rows with near-zero engagement → missing `session_start` (tag / consent)
- real source + odd medium (`Email-Blast`, `banner`, `push`) → non-standard `utm_medium`
- real source + `(not set)` medium → link has `utm_source` without `utm_medium`

## Step 3 — Raw UTM values
```
dimensions: ["sessionManualSource", "sessionManualMedium", "sessionManualCampaignName"]
metrics: ["sessions"]
dimension_filter: same Unassigned filter
```
These hold exactly what was typed in the links. Map each odd medium to a standard one:
`email`, `cpc`, `social`, `paid_social`, `affiliate`, `referral`, `display`.

## Step 4 — When did it start
```
dimensions: ["date"]
metrics: ["sessions"]
dimension_filter: same Unassigned filter
date_range: last 90 days
```
A step on one date → a release (tag, consent banner, redirect stripping parameters).
A constant level → link naming.

## What to report
- Unassigned share of sessions; split into `(not set)` vs real-source rows
- Table: each non-standard medium, sessions, standard value to use
- Start date if there is a step change
- Which channel each group belongs to, so channel totals can be restated
- Fixes apply to new data only; past sessions keep their label
