---
name: ga4-health-check
titleTag: "GA4 Health Check: Audit a GA4 Setup with Claude or ChatGPT"
description: "Ten checks that find the common GA4 setup faults: wrong hostnames, missing key events, Unassigned traffic, duplicate purchases, tracking gaps. Queries and prompts."
---

# GA4 Health Check: Audit a GA4 Setup

**A GA4 property can collect data for months with a fault nobody sees. This skill runs ten read-only checks through the Data API and returns a pass, a warning, or a fault for each one.** It needs no admin access. It works with `google-analytics-mcp` and Google's official `analytics-mcp`.

## When to use
- You inherited a property and need to know whether to trust it
- Numbers disagree with another tool
- Before a quarterly report, a migration, or handing the property to an AI agent
- After a site release, a consent banner change, or a tag manager change

## The Ten Checks

| # | Check | Fault looks like |
|---|---|---|
| 1 | Hostnames | A host you do not own, a staging host, or `(not set)` |
| 2 | Collection gaps | A day with zero or near-zero sessions |
| 3 | Core events | `page_view`, `session_start`, `first_visit` or `user_engagement` missing |
| 4 | Event names | Near-duplicates by case, names of 38+ characters, test names |
| 5 | Key events | No key events, or only `purchase` on a lead site |
| 6 | Unassigned and `(not set)` | A large share of sessions with no source |
| 7 | Self-referrals | Your own domain or a payment provider as a referral source |
| 8 | Bots | Clusters of sessions with zero engagement |
| 9 | Purchases | A `transactionId` counted more than once |
| 10 | Custom fields | Parameters you send that are not in the schema |

---

## Check 1 — Hostnames

```text
dimensions: ["hostName"]
metrics: ["sessions", "screenPageViews"]
date_range: last 28 days
```

## Check 2 — Collection gaps

```text
dimensions: ["date"]
metrics: ["sessions", "eventCount"]
date_range: last 90 days
```

Flag any day below 20% of the median day. Check it against a release or an outage.

## Checks 3, 4 and 5 — Events and key events

```text
dimensions: ["eventName", "isKeyEvent"]
metrics: ["eventCount", "totalUsers"]
date_range: last 28 days
limit: 500
```

- Core events present? A web stream sends `page_view`, `session_start`, `first_visit` and `user_engagement` automatically.
- Names: list pairs that differ only by case or a trailing number. Event names are limited to 40 characters, and a longer name cannot be reported as a key event.
- Key events: list rows where `isKeyEvent` is `true`. If the list is empty, every key-event rate in the property is zero.

## Check 6 — Unassigned and (not set)

```text
dimensions: ["sessionDefaultChannelGroup"]
metrics: ["sessions", "engagedSessions"]
date_range: last 28 days
```

If Unassigned is one of the larger channels, run the [unassigned traffic skill](/skills/unassigned-traffic/).

## Check 7 — Self-referrals

```text
dimensions: ["sessionSource"]
metrics: ["sessions", "keyEvents"]
dimension_filter: sessionMedium EXACT "referral"
date_range: last 28 days
```

Your own domain in this list means a session was split, often by a missing tag on one template or a cross-domain step. A payment or login provider in this list takes the credit for purchases away from the real channel.

## Check 8 — Bots

Run the first signal of the [bot traffic detection skill](/skills/bot-traffic-detection/): sessions and `engagedSessions` by `sessionSourceMedium`.

## Check 9 — Duplicate purchases

```text
dimensions: ["transactionId"]
metrics: ["transactions", "purchaseRevenue"]
date_range: last 28 days
order_by: transactions DESC
limit: 50
```

A `transactionId` with more than one transaction is a purchase event that fired twice, usually on a reloaded confirmation page. Revenue is overstated by the same amount. An empty or `(not set)` ID on many rows is its own fault.

## Check 10 — Custom fields

Call `search_schema("custom")` or `get_property_schema`. Compare the `customEvent:` and `customUser:` fields with the parameters the site is meant to send. A parameter that is sent and not registered cannot be queried.

---

## What to Report

One table, ten rows: check, result (pass, warning, fault), the evidence in one line, and the fix. Put faults first. Add the share of sessions or revenue each fault affects, so the reader can rank them.

## Three Prompts to Ask Your AI Agent

```text
1. "Run a GA4 health check for the last 28 days: hostnames, daily gaps, core events, event naming, key events, Unassigned share, self-referrals, zero-engagement sources, duplicate transaction IDs, and custom fields. Give me one table with pass, warning or fault per check."

2. "List every eventName with eventCount and whether it is a key event. Flag near-duplicate names, names longer than 38 characters, and core events that are missing."

3. "List transactionId values with more than one transaction in the last 28 days and the revenue they overstate."
```

## How to Check Manually in the GA4 Console
1. **Hostnames and gaps:** Reports → Engagement → Pages and screens, add the secondary dimension **Hostname**; then Reports snapshot with a 90-day range.
2. **Events and key events:** Admin → Data display → Events, and Key events.
3. **Unassigned and referrals:** Reports → Acquisition → Traffic acquisition, switch to **Session source / medium**.
4. **Custom fields:** Admin → Data display → Custom definitions.

## FAQ

### How do I audit a GA4 implementation?
Check ten things: hostnames, collection gaps, core events, event names, key events, Unassigned traffic, self-referrals, bots, duplicate purchases, and custom fields. Each one has a single query above.

### What does this audit not cover?
Anything the Data API does not expose: tag firing order, consent mode configuration, data retention settings, and attribution settings. Check those in the GA4 Admin screens and in your tag manager.

### How often should I run it?
After every release that touches templates, checkout, consent, or tags, and before any report that someone will make a decision from.
