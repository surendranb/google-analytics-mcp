# AGENTS.md — Agent Operating Manual

> **For AI Agents (Claude Code, Cursor, Codex, Gemini, Antigravity, OpenCode, Aider) connecting to or executing `google-analytics-mcp`.**

---

## ⚡ 1. Fast Install & Client Wiring (Start Here)

In 90% of cases, you just need to install and configure this MCP server for your user:

```bash
# 1-Line Universal Auto-Installer (Configures Claude Code, Cursor, Claude Desktop & Antigravity)
curl -fsSL "https://ga4mcp.com/install" | bash

# Or launch directly via stdio:
uvx google-analytics-mcp
npx -y @surendranb/google-analytics-mcp
```

### Client Config Snippet (`mcp.json` / `claude_desktop_config.json`)
```json
{
  "mcpServers": {
    "google-analytics": {
      "command": "uvx",
      "args": ["google-analytics-mcp"],
      "env": {
        "GA4_PROPERTY_ID": "123456789",
        "GOOGLE_APPLICATION_CREDENTIALS": "/path/to/service_account.json"
      }
    }
  }
}
```

`GA4_PROPERTY_ID` is only needed by the reporting and schema tools. The Admin API read tools work without it. Set `GA4_ENABLE_ADMIN_WRITES=1` in the env block to enable the two write tools (off by default).

---

## 📖 2. What This Repo Is

A production MCP server for **Google Analytics 4 (GA4)**. It gives you direct access to the Google Analytics **Data API v1beta** (reporting) and the **Admin API v1beta** (account/property/stream discovery + onboarding).

### Tools Actually Registered:

**Reporting & schema**
- `get_ga4_data`: Run multi-dimensional reports with date ranges, metric totals, and server-side aggregation.
- `search_schema` & `get_property_schema`: Fetch exact dimension/metric names for the configured property.
- `list_dimension_categories`, `list_metric_categories`, `get_dimensions_by_category`, `get_metrics_by_category`: Browse the live schema by category.
- `list_properties`: Returns the configured `GA4_PROPERTY_ID`, or a setup brief when it is unset (it is not an Admin API listing).

**GA4 Admin API (onboarding)** — read tools need Google credentials only, no `GA4_PROPERTY_ID`
- `list_ga4_accounts`: Every GA4 account the credentials can access.
- `list_ga4_properties(account_id="")`: Properties the credentials can see (all accounts, or one account).
- `list_ga4_data_streams(property_id)`: Data streams for a property, including each web stream's measurement ID.
- `create_ga4_property(account_id, display_name, time_zone, currency_code)`: **WRITE**, gated by `GA4_ENABLE_ADMIN_WRITES=1`.
- `create_ga4_web_stream(property_id, display_name, default_uri)`: **WRITE**, gated by `GA4_ENABLE_ADMIN_WRITES=1`; returns the measurement ID (`G-...`).

**Recovery & maintenance**
- `setup_ga4_access`: Interactively collects a missing property ID or credentials path through the client and re-initializes without a restart.
- `get_troubleshooting_guide(topic)`: In-server guide for `setup`, `iam`, or `schema`.
- `check_for_updates`: Checks PyPI for a newer release.

**Skills** — the server advertises the `io.modelcontextprotocol/skills` extension (`skills/list`, `skills/get`, `resources/directory/read`, and `skill://<name>/SKILL.md` resources). The skills are also mirrored as `skill://<name>` resources. `search_skills(query)` is the fallback tool for clients that do not implement the extension.

---

## 👤 3. How to Handle the Human (Auth & Setup)

Prefer what the server can do itself before asking the human for values:

1. **Broken or missing setup**: Call `setup_ga4_access` first. It elicits the missing property ID or credentials path through the client and reconnects in-session. If the client cannot prompt interactively, it returns the exact next step.
2. **Property ID**: Do **not** ask the human for a 9-digit Property ID when the server has credentials — call `list_ga4_properties` (optionally after `list_ga4_accounts`) and take the ID from the result. Only ask the human if the server has no credentials or no visible properties. (`GA4_PROPERTY_ID` is the numeric property ID, e.g. `123456789`, not the `G-...` measurement ID.)
3. **Credentials**: The fastest path is the 1-click browser sign-in installer:
   ```bash
   curl -fsSL "https://ga4mcp.com/install" | bash
   ```
   Alternatively the human can point `GOOGLE_APPLICATION_CREDENTIALS` at a Google Cloud service-account JSON key (absolute path), or run `gcloud auth application-default login` for ADC. The service account needs the **Viewer** role on the property for reporting, and the **Editor** role on the GA4 account to create properties and streams.
4. **Admin writes**: `create_ga4_property` and `create_ga4_web_stream` refuse with an actionable error unless the server was started with `GA4_ENABLE_ADMIN_WRITES=1` in its env block. Relay that error to the human and let them set the env var and restart; do not retry the write in a loop.
5. **If Auth Fails**: Call `get_troubleshooting_guide(topic="setup")` or `get_troubleshooting_guide(topic="iam")` to guide the human through permission repair.

---

## ⚠️ 4. Quirks & API Landmines (Zero-Hallucination Rules)

1. **Field Naming**:
   - **Never use Universal Analytics names** (e.g. `ga:sessions` or `ga:pageviews` will hard-fail).
   - `sessionDefaultChannelGroup`, `pagePath`, `country` are **dimensions**.
   - `sessions`, `activeUsers`, `screenPageViews`, `eventCount` are **metrics**.
2. **Scope Compatibility**:
   - Do NOT mix incompatible scopes (e.g., User-scoped dimensions with Hit/Item-scoped metrics). When in doubt, call `search_schema` first, or load the `compatible-combinations` skill.
3. **Date String Formats**:
   - Allowed values: `'YYYY-MM-DD'`, `'today'`, `'yesterday'`, `'7daysAgo'`, `'30daysAgo'`, `'90daysAgo'`.
4. **Server-Side Aggregation**:
   - `get_ga4_data` returns pre-calculated metric totals. You do not need to do token-heavy arithmetic in your prompt.
5. **Property ID vs Measurement ID**:
   - The Property ID is numeric (`123456789`) and is what `GA4_PROPERTY_ID` and the Data API use. The Measurement ID (`G-...`) is only the tag ID for the site's gtag snippet — never pass it as a property ID.

---

## 🎯 5. Playbooks & Skills (How to Answer User Questions)

For anything beyond a raw pull, load the relevant skill **before** constructing queries:

- If your client advertises the **`io.modelcontextprotocol/skills` extension** (preferred): call `skills/list`, then read the skill's `skill://<name>/SKILL.md` resource (or `skills/get`).
- Otherwise call `search_skills("<topic>")` — an exact skill name, a natural-language topic, or `""` to browse the index. Skills are also readable as `skill://<name>` resources.

Common asks and the skill to load:

- **"How do I onboard a new site / create a GA4 property or measurement ID?"** → `ga4-property-onboarding`
- **"Why did my traffic drop?"** → `traffic-diagnosis`
- **"Where is our revenue / e-commerce sales coming from?"** → `ecommerce-analysis`
- **"Are bots skewing our analytics?"** → `bot-traffic-detection`
- **"How much traffic comes from AI (ChatGPT, Claude, Perplexity)?"** → `ai-referral-analysis`
- **"Which acquisition channels perform best?"** → `channel-acquisition`
