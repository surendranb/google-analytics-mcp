# GA4 Property Onboarding (Admin API)

> Onboard a new site's GA4 property: list accounts, create the property and web stream, get the measurement ID (admin writes gated).

Canonical URL: https://ga4mcp.com/skills/ga4-property-onboarding/



Use this skill to take a new site from "no GA4 property" to "measurement ID ready
for the gtag snippet" using the server's GA4 Admin API tools.

## Before you start

- **Listing needs no gate.** `list_ga4_accounts`, `list_ga4_properties` and
  `list_ga4_data_streams` work with the server's Google credentials alone (no
  `GA4_PROPERTY_ID` required).
- **Creating is a write.** `create_ga4_property` and `create_ga4_web_stream` are
  refused unless the server was started with `GA4_ENABLE_ADMIN_WRITES=1`. Read
  the error the server returns: it names the env var to set and the restart that
  applies it. Do not retry the write in a loop.
- **IAM**: the service account (or user) needs the **Editor** role on the GA4
  *account* to create properties and streams. Viewer only reads. A 403 names the
  grantee and where to grant the role — relay that to the user.

## Workflow

1. **Find the account** — call `list_ga4_accounts` and pick the account that
   owns the new site (matches the company's GA4 account name).
2. **Confirm it does not exist yet** — call `list_ga4_properties(account_id=...)`
   so you do not create a duplicate. If a property already exists, reuse its
   `property_id` and skip to step 4.
3. **Create the property** — call
   `create_ga4_property(account_id, display_name, time_zone, currency_code)`.
   - `time_zone` is an IANA zone matching where the business reports from, e.g.
     `Asia/Kolkata`, `America/New_York`, `Europe/London`, `UTC`.
   - `currency_code` is a 3-letter ISO 4217 code, e.g. `INR`, `USD`, `EUR`.
   - Ask the user for time zone and currency when it is not obvious: reports are
     bucketed by day in the property time zone, and all revenue is in the
     property currency.
4. **Create a Web data stream** — call
   `create_ga4_web_stream(property_id, display_name, default_uri)` with the site's
   primary URL (e.g. `https://example.com`). The response carries
   `measurement_id` (`G-XXXXXXXXXX`) — that is the tag ID for the site's gtag
   snippet (`gtag('config', 'G-XXXXXXXXXX')`).
5. **Verify** — call `list_ga4_data_streams(property_id)` to confirm the stream
   and measurement ID.

## What NOT to confuse

- **Property ID** (numeric, e.g. `123456789`) is what `GA4_PROPERTY_ID` and the
  Data API use. **Measurement ID** (`G-...`) is the tagging ID only — never pass
  it as a property ID.
- A brand-new property has no historical data; the Data API returns empty rows
  until the measurement ID is deployed on the site and events arrive. Realtime
  numbers are not available through the Data API.

## After onboarding

Point the site's tag at the returned measurement ID (gtag.js or GTM Google tag),
then configure this MCP server's `GA4_PROPERTY_ID` to the new property ID so
`get_ga4_data` and schema tools target it. Give the user a handoff with:
property name, property ID, account ID, measurement ID, time zone and currency.
