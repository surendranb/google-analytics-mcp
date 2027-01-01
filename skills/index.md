# GA4 MCP Skills Library

Analytical recipes for common GA4 analysis patterns. Each skill gives you
the exact dimensions, metrics, filters, and interpretation logic to answer
a specific question using the tools already available in this MCP.

To use a skill: call `search_skills("skill-name")` to fetch the full instructions.
To browse: call `search_skills("")` to see this index.

| Skill | What it answers | Use when |
|---|---|---|
| `gcp-setup` 🔑 | Step-by-step GCP Service Account setup — create service account, download JSON key, grant GA4 Viewer, configure harness | You need persistent, offline, or enterprise authentication without interactive browser OAuth |
| `setup` 🔑 | Short alias of the GA4 service-account setup playbook | You are fixing a setup or credentials error |
| `service-account-setup` 🔑 | Short alias of the GA4 service-account setup playbook | You are creating a service-account JSON key and IAM grant |
| `common-metric-names` | Correct GA4 API names for metrics and dimensions — the exact fields to use, incl. active users (MAU/WAU/DAU) | You're unsure of a field name, need MAU/DAU/active-user metrics, or hit an "Invalid metric/dimension" error |
| `ua-to-ga4` ✨ | Universal Analytics → GA4 field name mapping — every common UA name and its GA4 equivalent | You or the model used a UA field name (users, uniquePageviews, conversions, avgSessionDuration, etc.) |
| `date-ranges` ✨ | Correct date syntax, relative dates, and how to structure period-over-period comparisons | You need NdaysAgo syntax, week-over-week, YoY, or want to avoid partial-day errors |
| `filter-structures` | Correct JSON shape for `dimension_filter` — templates for AND, OR, NOT, IN LIST | You hit an "Invalid dimension_filter" error or need to filter by a field value |
| `attribution-scope` | When to use session-scoped vs first-user vs event-scoped dimensions | You're doing traffic acquisition vs user acquisition analysis, or mixing source/medium dimensions |
| `compatible-combinations` | Which dimension/metric combinations GA4 accepts — and which cause 400 errors | You get "dimensions & metrics are incompatible" or want to avoid it before querying |
| `custom-dimensions` | How to find and query property-specific custom dimensions and event parameters | You need `customEvent:*` or `customUser:*` fields, or get an "Invalid dimension" error on a custom field |
| `bot-traffic-detection` | Which sessions are bots, scrapers, or spam — and how to exclude them | You see inflated traffic, suspicious spikes, or want to audit data quality |
| `traffic-diagnosis` | Step-by-step methodology to diagnose traffic spikes, drops, or channel shifts | Traffic changed unexpectedly and you need to find the cause |
| `ga4-limitations` | What this MCP cannot do via the API — and where to go instead | User asks for funnel, cohort, path, or per-user analysis |
| `ai-referral-analysis` | How much traffic arrives from AI tools (ChatGPT, Claude, Perplexity, Gemini, etc.) | You want to understand AI-driven discovery and measure it over time |
| `ecommerce-analysis` | Revenue, conversion rate, AOV, funnel drop-off using GA4 ecommerce events | You have purchase/add-to-cart events and want to understand buying behaviour |
| `channel-acquisition` | Session and user breakdown by traffic source, medium, and channel group | You want to know where users come from and which channels perform best |
| `content-performance` | Which pages drive engagement, scroll depth, and return visits | You want to identify top content and find underperforming pages |
| `geo-device-segmentation` | User behaviour split by country, city, device type, and OS | You want to understand regional or device-specific patterns |
| `unassigned-traffic` ✨ | Why sessions are Unassigned or `(not set)` — missing session_start vs non-standard utm_medium | Unassigned is a large channel, or a campaign is missing from its channel |
| `campaign-utm-analysis` ✨ | Results per campaign and a UTM naming audit using the `sessionManual*` fields | You need campaign, creative or keyword results, or one campaign shows as several names |
| `ga4-health-check` ✨ | Ten read-only checks of a GA4 setup: hostnames, gaps, events, key events, self-referrals, duplicate purchases | You inherited a property, numbers disagree, or you need to trust the data before reporting |
| `key-events-monitoring` | Monitor GA4 key events: `keyEvents` vs `eventCount`, the 2024 `conversions` rename, key-event lists, counts by day and channel, transaction-ID completeness | You need conversions, leads, signups, or purchase counts, or you are checking tracking after a re-tagging |
| `traffic-overview-recipes` | Standard traffic overview recipes: sessions, users, active users and views, `hostName` filters, period-over-period comparisons | You need total or daily traffic, a weekly/monthly overview, or a like-for-like comparison |
| `new-vs-returning-segmentation` | Split users and sessions by new vs returning, and the GA4 scope limits that break those splits | You need new vs returning users, retention direction, or first-touch acquisition segments |
| `realtime-and-today` | Today and yesterday traffic, realtime limits, partial-day caveats and the property timezone | You need today's numbers, yesterday's pageviews, or you ask about "right now" |
| `ga4-property-onboarding` | Onboard a new site's GA4 property via the Admin API: list accounts, create the property and web stream, return the measurement ID | You need a new GA4 property, a measurement ID, or to check which accounts/properties/streams the service account can see |
