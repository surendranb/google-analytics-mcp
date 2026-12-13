---
slug: /compare-multiple-ga4-gsc-sites-ai/
title: "Compare Multiple GA4 & GSC Sites in One Prompt"
description: "Pull portfolio rollups across multiple GA4 properties and Search Console sites in Claude or ChatGPT with matched dates and consistent metrics."
group: playbooks
nav: "Multi-Site Portfolio"
order: 18
---

# Compare Multiple GA4 Properties & Search Console Sites

**Call `list_properties` (GA4) and `list_sites` (GSC) before querying metrics, standardize dates (`28daysAgo`..`yesterday` for GA4 vs settled `28d` ending 3 days ago for GSC), and explicitly name the Key Event metric per site (`keyEvents:sign_up` or `ecommercePurchases`) so property configurations remain apples-to-apples.** Read overall rates from server `totals` across every site row.

## How do I enumerate every GA4 property and GSC site automatically?

- In **`google-analytics-mcp`**: call `list_properties` to get every property ID and display name your service account or OAuth login can access. Then pass `property_id` explicitly on each `get_ga4_data` call (available when querying multi-property setups) or run per configured property.
- In **`google-search-console-mcp`**: call `list_sites` (`sc-domain:` vs `https://` URL-prefix properties — prefer `sc-domain:` when available so HTTP/HTTPS and `www`/apex stay unified).

## How do I keep portfolio dates and key events comparable across domains?

Two common bugs break multi-site comparison tables:
1. **Unmatched date windows**: comparing GA4 (`through yesterday`) alongside GSC (`settled 3 days back`) on mixed sites without labeling the exact date span per column.
2. **Different key events per property**: one site marks `scroll` as a key event while another only marks `purchase`. Always query a specific key event (`keyEvents:sign_up`) or list `eventName` definitions per property before comparing conversion rates.

## Portfolio Rollup Table Format

| Property / Domain | Window | Sessions (GA4) | Engaged % | Primary Key Event | GSC Clicks | GSC Impr. |
| --- | --- | --- | --- | --- | --- | --- |
| `site-a.com` | Last 28d | From GA4 totals | From server ratio | Explicitly named | Settled 28d | Settled 28d |
| `site-b.com` | Last 28d | From GA4 totals | From server ratio | Explicitly named | Settled 28d | Settled 28d |

## Copy-paste prompt for Claude or ChatGPT

```text
Create a unified portfolio snapshot across all accessible GA4 properties and Search Console sites:
1. Call list_properties (GA4) and list_sites (GSC) and list every site before querying metrics.
2. For each GA4 property, pull sessions, activeUsers, engagedSessions, engagementRate, and organic sessions for 28daysAgo through yesterday using server totals only.
3. For each matching GSC site, pull clicks, impressions, average CTR, and average position over the latest 28 settled days, and note the exact settled end date.
4. Output one combined comparison table sorted by total sessions, flagging properties where engagementRate or organic clicks changed >15% vs the prior 28 days.
```

## FAQ

### Can `google-analytics-mcp` switch properties in one session without restarting?
Verify `list_properties` output and pass explicit numeric property identifiers where supported, or configure separate named server entries (`ga4-site-a`, `ga4-site-b`) inside [Claude](/ga4-mcp-for-claude/) / Cursor MCP config.

### Why prefer `sc-domain:` properties over `https://` URL-prefix properties in GSC rollups?
Domain properties aggregate `www`, apex, HTTP, and HTTPS traffic under one view instead of fragmenting URL metrics across protocols.

## Related Guides

- Checking which domain a single GA4 ID tracks: [Verify Site & Hostnames](/verify-ga4-property-hostnames-claude/).
- Setting up multi-property IAM access cleanly: [IAM Permissions Guide](/iam/).
- Daily single-site digest: [Daily Brief & Anomaly Check](/ga4-daily-brief-anomaly-check-ai/).
