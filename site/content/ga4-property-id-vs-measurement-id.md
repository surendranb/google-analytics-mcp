---
slug: /ga4-property-id-vs-measurement-id/
title: "GA4 Property ID vs Measurement ID (Fix 400 Invalid ID)"
description: "Why G-XXXXXXXXXX fails in the GA4 Data API and MCP configs. Find your 9-digit numeric GA4 Property ID in Admin or via list_properties."
group: errors
nav: "Property ID vs G- ID"
order: 9
---

# GA4 Property ID vs. Measurement ID (Fix 400 / InitError)

**The GA4 Data API v1beta and all GA4 MCP servers require your 9-digit numeric Property ID (`123456789`), while `G-XXXXXXXXXX` Measurement IDs and 10-digit Stream IDs trigger `InitError` or `400 Invalid property ID`.** Find the digits in **Admin > Property > Property details** (top-right corner) or run `list_properties` in [Claude](/ga4-mcp-for-claude/) once credentials are active.

## Which error messages indicate a wrong GA4 ID?

```text
InitError: GA4_PROPERTY_ID must be a numeric Property ID (e.g. 123456789), not a Measurement ID (G-...).
```

```text
400 Invalid property ID: "G-RX65PWDDEQ". Property ID must be numeric.
```

```text
403 The caller does not have permission (when a Stream ID or wrong numeric ID was pasted)
```

## Measurement ID vs. Stream ID vs. Property ID

Google Analytics 4 shows three different IDs in the Admin UI. Only **one** works with the GA4 Data API and MCP servers:

| Identifier | Example | Where it lives in GA4 Admin | Used for | Works in `GA4_PROPERTY_ID`? |
|---|---|---|---|---|
| **Property ID** | `555043732` | **Admin → Property → Property details** | GA4 Data API, Admin API, MCP servers | **Yes** |
| **Measurement ID** | `G-RX65PWDDEQ` | **Admin → Data streams → Web stream** | `gtag.js` / GTM tracking snippet on your site | **No** (always fails) |
| **Stream ID** | `10482910384` | **Admin → Data streams → Web stream** | Identifies one web/app stream | **No** (causes 403/404) |

## How to find your numeric GA4 Property ID in 10 seconds

1. Open [analytics.google.com](https://analytics.google.com).
2. Click the gear icon (**Admin**) in the bottom-left corner.
3. Under the **Property** column (middle/left panel), click **Property details**.
4. Copy the numeric **Property ID** shown in the top-right corner (digits only—never include `properties/` in the env var).

```json
"env": {
  "GA4_PROPERTY_ID": "555043732",
  "GOOGLE_APPLICATION_CREDENTIALS": "/Users/you/.config/ga4-mcp/service-account.json"
}
```

## Discover all Property IDs automatically in Claude or ChatGPT

If your credentials are already valid, ask your MCP client:

```text
Call list_accounts and list_properties so I can pick the right numeric GA4 Property ID.
```

In `google-analytics-mcp`, discovery tools (`list_accounts`, `list_properties`, `setup_ga4_access`) work even before `GA4_PROPERTY_ID` is set, so your agent can list every property your service account or `gcloud` login can access.

## FAQ

### Should `GA4_PROPERTY_ID` include the `properties/` prefix?
Set digits only (e.g. `"555043732"`) inside `GA4_PROPERTY_ID`; the MCP server prepends `properties/` when calling the Data API.

### Why did copying the numeric Stream ID cause a `403 Permission Denied`?
Each web stream has its own 10-digit Stream ID under Data Streams, which is distinct from the parent Property ID under Property Details.

### Where can I test my Property ID in Claude Code or Desktop?
Check our [Claude MCP setup guide](/ga4-mcp-for-claude/) or call `setup_ga4_access` interactively to select from discovered properties.
