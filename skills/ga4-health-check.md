# GA4 Health Check

Ten read-only checks that find common GA4 setup faults. Report pass / warning / fault
for each, faults first, with the share of sessions or revenue affected.

## When to use
- Inherited property; numbers disagree with another tool; before a report or migration
- After a release that touched templates, checkout, consent or tags

## Check 1 — Hostnames
```
dimensions: ["hostName"]
metrics: ["sessions", "screenPageViews"]
date_range: last 28 days
```
Fault: a host the user does not own, a staging host, or `(not set)`.

## Check 2 — Collection gaps
```
dimensions: ["date"]
metrics: ["sessions", "eventCount"]
date_range: last 90 days
```
Fault: a day below ~20% of the median day.

## Checks 3–5 — Events and key events
```
dimensions: ["eventName", "isKeyEvent"]
metrics: ["eventCount", "totalUsers"]
date_range: last 28 days
limit: 500
```
- Core web events expected: `page_view`, `session_start`, `first_visit`, `user_engagement`
- Naming: pairs differing only by case or trailing number; names of 38+ chars (limit is 40;
  a longer name cannot be reported as a key event)
- Key events: rows where `isKeyEvent` = "true". None → every key-event rate is zero

## Check 6 — Unassigned / (not set)
```
dimensions: ["sessionDefaultChannelGroup"]
metrics: ["sessions", "engagedSessions"]
```
If Unassigned is a large channel → `search_skills("unassigned-traffic")`.

## Check 7 — Self-referrals
```
dimensions: ["sessionSource"]
metrics: ["sessions", "keyEvents"]
dimension_filter: {"filter": {"fieldName": "sessionMedium",
                   "stringFilter": {"matchType": "EXACT", "value": "referral"}}}
```
Fault: the site's own domain, or a payment / login provider, as a referral source.

## Check 8 — Bots
Sessions and `engagedSessions` by `sessionSourceMedium`; flag rows with many sessions
and zero engaged sessions → `search_skills("bot-traffic-detection")`.

## Check 9 — Duplicate purchases
```
dimensions: ["transactionId"]
metrics: ["transactions", "purchaseRevenue"]
limit: 50
```
Fault: a `transactionId` with more than one transaction (confirmation page reloaded),
or many rows with an empty / `(not set)` ID. Item-scoped fields cannot be added here.

## Check 10 — Custom fields
Call `search_schema("custom")` or `get_property_schema`; compare `customEvent:` and
`customUser:` fields with the parameters the site should send. Unregistered = not queryable.

## Not covered (Data API cannot see these)
Tag firing order, consent mode configuration, data retention, attribution settings.
Tell the user to check GA4 Admin and the tag manager.

## What to report
One table, ten rows: check, result, one line of evidence, fix. Faults first.
