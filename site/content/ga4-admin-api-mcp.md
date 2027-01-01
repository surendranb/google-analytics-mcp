---
slug: /ga4-admin-api-mcp/
title: "GA4 Admin API MCP Tools: Create Property & Measurement ID"
description: "List GA4 accounts, properties and data streams, and onboard a new site: create a property in the right time zone/currency and a web stream, returning the G- measurement ID. Admin writes are opt-in."
group: start
nav: "Admin API onboarding"
order: 8
---

# GA4 Admin API Tools: Onboard a New Site from an Agent

The server exposes the GA4 Admin API (v1beta) as MCP tools. An agent can list what the service account can see, then create a property and a Web data stream and return the `G-` measurement ID — no manual clicks in the GA4 Admin UI.

## The tools

| Tool | Type | What it does |
|---|---|---|
| `list_ga4_accounts` | read | Every GA4 account the credentials can access (`accounts.list`). |
| `list_ga4_properties` | read | Properties for one account or across all visible accounts (`properties.list`). |
| `list_ga4_data_streams` | read | A property's data streams, including each web stream's measurement ID (`dataStreams.list`). |
| `create_ga4_property` | **write** | Creates a property under an account in an IANA time zone and ISO 4217 currency (`properties.create`). |
| `create_ga4_web_stream` | **write** | Creates a Web data stream and returns the `G-...` measurement ID (`dataStreams.create`). |

Read tools need Google credentials only — not `GA4_PROPERTY_ID`. Write tools refuse until the server env sets `GA4_ENABLE_ADMIN_WRITES=1`, so read-only installs stay read-only.

## Onboarding workflow

1. `list_ga4_accounts` → pick the account that owns the site (e.g. `186357973`).
2. `list_ga4_properties(account_id="186357973")` → confirm the property does not exist yet.
3. `create_ga4_property(account_id="186357973", display_name="example.com - Web", time_zone="Asia/Kolkata", currency_code="INR")` → returns the numeric `property_id`.
4. `create_ga4_web_stream(property_id="...", display_name="example.com - Web", default_uri="https://example.com")` → returns `measurement_id` (`G-XXXXXXXXXX`).
5. `list_ga4_data_streams(property_id="...")` → verify the stream.
6. Put the `G-` measurement ID in the site's gtag snippet, and set `GA4_PROPERTY_ID` to the numeric property ID for reporting.

## Permissions

Listing accounts and properties requires access to them (Viewer is enough to read). **Creating** a property or stream requires the **Editor** role on the GA4 account. A 403 from the tool names the service-account email and where to grant the role:

> analytics.google.com → Admin → Account Access Management → add the service account as Editor.

The same agent — before enabling writes — can inventory accounts, properties and measurement IDs read-only. The full playbook is in the `ga4-property-onboarding` skill (`search_skills("ga4-property-onboarding")`).

## Property ID vs measurement ID

`create_ga4_property` returns a numeric **property ID** (`123456789`) — that is what `GA4_PROPERTY_ID` and the Data API use. `create_ga4_web_stream` returns a **measurement ID** (`G-XXXXXXXXXX`) — that is the tag ID for the site's gtag snippet, never a property ID.
