---
name: unassigned-traffic
titleTag: "Fix GA4 Unassigned Traffic and (not set) with Claude or ChatGPT"
description: "Find why GA4 traffic is Unassigned or (not set): missing session_start, non-standard utm_medium, or server-side hits. Three queries, a decision table and prompts."
---

# Fix GA4 Unassigned Traffic and (not set) Source

**Unassigned is the channel GA4 uses when no default channel rule matches a session's source and medium.** It has two roots. Either the session has no source at all, because the `session_start` event is missing and source and medium are `(not set)`. Or the session has a source and a medium, and the medium is a value GA4's rules do not know. This skill separates the two and names the fix for each. It works with `google-analytics-mcp` and Google's official `analytics-mcp`.

## When to use
- Unassigned is in the top five channels
- `(not set)` appears as a source, a medium, or a landing page
- A campaign you ran is missing from Email, Paid Social, or Paid Search
- Direct or Unassigned grew after a tag, consent, or checkout change

## Decision Table

| What the rows look like | Root cause | Fix |
|---|---|---|
| `(not set)` source and medium, almost no engagement | Session has no `session_start`. The Google tag did not fire first, or consent mode defaults are wrong | Fire the configuration tag on the Initialization trigger. Review consent mode |
| Real source, unusual medium (`Email-Blast`, `banner`, `push`) | `utm_medium` matches no channel rule | Use standard mediums: `email`, `cpc`, `social`, `paid_social`, `affiliate`, `referral`, `display` |
| Real source, medium `(not set)` | Link has `utm_source` and no `utm_medium` | Add `utm_medium` to every tagged link |
| `(not set)` landing page with events | Session started without a `page_view`: server-side or app events | Send a `page_view` first, or report these sessions separately |
| Unassigned began on one date | A release changed the tag, the consent banner, or a redirect that strips parameters | Compare the day before and after by `hostName` and `landingPage` |

---

## Step 1 — Size it

```text
dimensions: ["sessionDefaultChannelGroup"]
metrics: ["sessions", "engagedSessions", "keyEvents"]
date_range: last 28 days
```

Compute Unassigned as a share of total sessions from the response totals. A small share is normal. If it is one of your larger channels, continue.

## Step 2 — Split it by source and medium

```text
dimensions: ["sessionSourceMedium"]
metrics: ["sessions", "engagedSessions", "userEngagementDuration"]
dimension_filter: sessionDefaultChannelGroup EXACT "Unassigned"
date_range: last 28 days
order_by: sessions DESC
```

Sort each row into the decision table. `(not set)` rows are a tagging problem. Rows with a real source are a naming problem.

## Step 3 — Read the raw UTM values

```text
dimensions: ["sessionManualSource", "sessionManualMedium", "sessionManualCampaignName"]
metrics: ["sessions"]
dimension_filter: sessionDefaultChannelGroup EXACT "Unassigned"
date_range: last 28 days
```

These fields hold exactly what was typed into the links. List each distinct `sessionManualMedium` and the standard value it should become.

## Step 4 — Find when it started

```text
dimensions: ["date"]
metrics: ["sessions"]
dimension_filter: sessionDefaultChannelGroup EXACT "Unassigned"
date_range: last 90 days
```

A step change on one date points to a release. A constant level points to link naming.

---

## What to Report
- Unassigned share of sessions, and the share that is `(not set)` against the share with a real source
- A table of each non-standard medium, its sessions, and the value to use
- The date the problem started, if there is one
- The channel each group belongs to, so the reader can restate the channel totals

## Three Prompts to Ask Your AI Agent

```text
1. "What share of sessions was Unassigned in the last 28 days? List the sessionSourceMedium values inside it and say for each whether it is a missing session_start or a non-standard utm_medium."

2. "List every sessionManualMedium value from the last 90 days with its sessions. Mark the ones that match no GA4 default channel rule and suggest the standard value."

3. "Plot Unassigned sessions by date for the last 90 days. Tell me the date it changed, and compare hostName and landingPage for the week before and the week after."
```

## How to Check Manually in the GA4 Console
1. Open **Reports → Acquisition → Traffic acquisition**.
2. Click the **Unassigned** row filter, or search the table for `Unassigned`.
3. Add the secondary dimension **Session source / medium**.
4. Read the rows against the decision table above.

## FAQ

### Why is my GA4 traffic Unassigned?
No default channel rule matched. Either source and medium are `(not set)` because the session has no `session_start` event, or the link uses a `utm_medium` value that GA4 does not recognise.

### How do I fix Unassigned traffic in GA4?
Make the Google tag fire before other events so each session has a `session_start`, and use standard `utm_medium` values on every tagged link. The fix applies to new data; past sessions keep their label.

### Is Unassigned the same as Direct?
No. Direct has no referrer and no campaign. Unassigned has values that fit no rule, or no values because the session start is missing.

Background: [(not set), Unassigned and (other) in GA4](/ga4-not-set-unassigned-other/).
