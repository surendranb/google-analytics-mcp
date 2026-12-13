# GA4 MCP Server

> GA4 MCP server that validates every field before the query runs. Twelve tools, sixteen analytical skills. MIT, local, read-only.

Canonical URL: https://ga4mcp.com/
Version: v2.12.6
Repository: https://github.com/surendranb/google-analytics-mcp

Ask GA4 a question. Get the answer an analyst would give. One Model Context Protocol (MCP) server for Claude, Cursor, Codex, Gemini CLI and 14 more clients. Twelve tools, sixteen analytical skills, and a schema check that validates every field name against your property before the query runs.

## 1-Line Universal Install

```bash
curl -fsSL "https://ga4mcp.com/install" | bash
```

Or launch via package runners:
```bash
uvx google-analytics-mcp
npx -y @surendranb/google-analytics-mcp
```

## Required Credentials

- `GA4_PROPERTY_ID`: 9-digit numeric Property ID (from Admin -> Property Settings -> Property Details).
- `GOOGLE_APPLICATION_CREDENTIALS`: Absolute path to a Google Cloud Service Account JSON key with Viewer access on the GA4 property.

## Key Capabilities

- **Schema Check Before Query**: Validates every dimension and metric against your live property schema. Replaces 400 errors with correct field suggestions.
- **Server-Side Computed Totals**: Returns pre-calculated metric totals so LLMs don't improperly sum non-additive rates or active users.
- **16 Embedded Analytical Skills**: Playbooks for traffic drops, e-commerce funnels, bot detection, and AI referral attribution.
- **Zero Third-Party Relays**: Local stdio process running on your machine. All queries go directly from your machine to Google Analytics APIs.

## Supported Clients (17)

- [Antigravity IDE](https://ga4mcp.com/ga4-mcp-for-antigravity-ide/) ([markdown](https://ga4mcp.com/ga4-mcp-for-antigravity-ide/index.md)): The Antigravity IDE uses the same mcp_config.json schema as the App and CLI. Manage it from the agent panel's MCP Servers screen, or edit the file directly.
- [Antigravity](https://ga4mcp.com/ga4-mcp-for-antigravity/) ([markdown](https://ga4mcp.com/ga4-mcp-for-antigravity/index.md)): Add the GA4 MCP server to Antigravity, App, IDE or CLI. All three read the same mcp_config.json schema, and the App registers servers through the settings UI.
- [Claude](https://ga4mcp.com/ga4-mcp-for-claude/) ([markdown](https://ga4mcp.com/ga4-mcp-for-claude/index.md)): Add the GA4 MCP server to Claude Code with one CLI command, or to Claude Desktop with one JSON entry. Includes five production natural language prompts.
- [Codex](https://ga4mcp.com/ga4-mcp-for-codex/) ([markdown](https://ga4mcp.com/ga4-mcp-for-codex/index.md)): Add the GA4 MCP server to OpenAI Codex. Codex uses TOML, not JSON, and splits environment handling into env and env_vars — the two are not interchangeable.
- [Cursor](https://ga4mcp.com/ga4-mcp-for-cursor/) ([markdown](https://ga4mcp.com/ga4-mcp-for-cursor/index.md)): Add the GA4 MCP server to Cursor with a project or global mcp.json entry. Includes the type-field inconsistency Cursor's own docs carry.
- [DeepSeek Harness](https://ga4mcp.com/ga4-mcp-for-deepseek/) ([markdown](https://ga4mcp.com/ga4-mcp-for-deepseek/index.md)): Add the GA4 MCP server to DeepSeek Harness with one entry in your patch layer. Tools then appear as mcp__ga4__get_ga4_data inside the session.
- [Devin Desktop](https://ga4mcp.com/ga4-mcp-for-devin-desktop/) ([markdown](https://ga4mcp.com/ga4-mcp-for-devin-desktop/index.md)): Add the GA4 MCP server to Devin Desktop, the client formerly named Windsurf. Includes the config path conflict between two live vendor pages.
- [Gemini CLI](https://ga4mcp.com/ga4-mcp-for-gemini/) ([markdown](https://ga4mcp.com/ga4-mcp-for-gemini/index.md)): Add the GA4 MCP server to Gemini CLI. The scope flag defaults to project, so the entry lands in .gemini/settings.json and not your home directory.
- [Goose](https://ga4mcp.com/ga4-mcp-for-goose/) ([markdown](https://ga4mcp.com/ga4-mcp-for-goose/index.md)): Add the GA4 MCP server to Goose. Goose uses YAML, calls the command cmd, and calls the environment block envs. All three differ from the usual shape.
- [Hermes](https://ga4mcp.com/ga4-mcp-for-hermes/) ([markdown](https://ga4mcp.com/ga4-mcp-for-hermes/index.md)): Add the GA4 MCP server to Hermes Agent. The root key is mcp_servers in YAML, not mcpServers in JSON, so a Claude snippet silently adds nothing.
- [Kiro](https://ga4mcp.com/ga4-mcp-for-kiro/) ([markdown](https://ga4mcp.com/ga4-mcp-for-kiro/index.md)): Add the GA4 MCP server to Kiro. Kiro hot-reloads mcp.json on save, so no restart is needed, and it carries per-tool approval settings the other clients do not.
- [OpenClaw](https://ga4mcp.com/ga4-mcp-for-openclaw/) ([markdown](https://ga4mcp.com/ga4-mcp-for-openclaw/index.md)): Add the GA4 MCP server to OpenClaw with openclaw mcp add, stored under mcp.servers in ~/.openclaw/openclaw.json. No plugin needed.
- [OpenCode](https://ga4mcp.com/ga4-mcp-for-opencode/) ([markdown](https://ga4mcp.com/ga4-mcp-for-opencode/index.md)): Add the GA4 MCP server to OpenCode. The config is the furthest from the common shape: root key mcp, type local, command as an array, environment not env.
- [Pi](https://ga4mcp.com/ga4-mcp-for-pi/) ([markdown](https://ga4mcp.com/ga4-mcp-for-pi/index.md)): Add the GA4 MCP server to Pi with one mcpServers entry in the agent directory, or with pi mcp add. Tools appear as mcp__ga4__get_ga4_data.
- [VS Code](https://ga4mcp.com/ga4-mcp-for-vscode/) ([markdown](https://ga4mcp.com/ga4-mcp-for-vscode/index.md)): Add GA4 MCP to VS Code Copilot agent mode. Includes the critical root key distinction between .vscode/mcp.json and .mcp.json plus sample queries.
- [ZCode](https://ga4mcp.com/ga4-mcp-for-zcode/) ([markdown](https://ga4mcp.com/ga4-mcp-for-zcode/index.md)): Add the GA4 MCP server to ZCode. Servers live under mcp.servers in ~/.zcode/cli/config.json, and a competing .agents/mcp.json is skipped entirely, not merged.
- [Zed](https://ga4mcp.com/ga4-mcp-for-zed/) ([markdown](https://ga4mcp.com/ga4-mcp-for-zed/index.md)): Add the GA4 MCP server to Zed. Zed calls them context servers, not mcpServers, and the entry lives in Zed's own settings file.

## Analytical Skills (17)

- [Track ChatGPT & Perplexity Traffic in GA4 with Claude or ChatGPT](https://ga4mcp.com/skills/ai-referral-analysis/) ([markdown](https://ga4mcp.com/skills/ai-referral-analysis/index.md)): Audit ChatGPT, Claude, Perplexity, and Gemini referral traffic in GA4 using Claude or ChatGPT. Exact sessionSource filters, engagement checks, and prompts.
- [GA4 Attribution Scope for Claude & ChatGPT: User vs. Session vs. Event](https://ga4mcp.com/skills/attribution-scope/) ([markdown](https://ga4mcp.com/skills/attribution-scope/index.md)): Why session, user, and event counts differ in GA4 when querying with Claude or ChatGPT. Scope rules across session*, firstUser*, and event fields.
- [Detect & Filter Bot Traffic in GA4 Using Claude or ChatGPT](https://ga4mcp.com/skills/bot-traffic-detection/) ([markdown](https://ga4mcp.com/skills/bot-traffic-detection/index.md)): Identify and filter automated bot spikes in GA4 using Claude or ChatGPT. Check datacenter cities, zero-second sessions, and ghost hostnames with any GA4 MCP.
- [Audit GA4 Acquisition Channels & UTMs with Claude or ChatGPT](https://ga4mcp.com/skills/channel-acquisition/) ([markdown](https://ga4mcp.com/skills/channel-acquisition/index.md)): Audit GA4 Default Channel Groups and fix Unassigned UTM traffic using Claude or ChatGPT. Exact dimension names, paid ROI queries, and prompts.
- [GA4 API Metric & Dimension Names for AI Agents](https://ga4mcp.com/skills/common-metric-names/) ([markdown](https://ga4mcp.com/skills/common-metric-names/index.md)): Exact GA4 Data API field names for Claude, ChatGPT, and MCP queries. Avoid 400 errors from UA guesses like pageviews, users, or conversions.
- [GA4 Compatible Metrics & Dimensions for AI Queries](https://ga4mcp.com/skills/compatible-combinations/) ([markdown](https://ga4mcp.com/skills/compatible-combinations/index.md)): Which dimensions and metrics Claude and ChatGPT can pair in GA4 without triggering 400 incompatible scope errors. Safe pairings matrix.
- [Audit GA4 Content Performance with Claude & ChatGPT](https://ga4mcp.com/skills/content-performance/) ([markdown](https://ga4mcp.com/skills/content-performance/index.md)): Evaluate landing pages and blog posts in GA4 using Claude or ChatGPT. Find high-traffic pages with weak engagement and audit conversions with any GA4 MCP.
- [Query GA4 Custom Dimensions with Claude & ChatGPT](https://ga4mcp.com/skills/custom-dimensions/) ([markdown](https://ga4mcp.com/skills/custom-dimensions/index.md)): Find and query custom dimensions and event parameters in GA4 using Claude or ChatGPT. Registered names vs customEvent: and customUser: prefixes.
- [GA4 Date Ranges & Period Comparisons for Claude & ChatGPT](https://ga4mcp.com/skills/date-ranges/) ([markdown](https://ga4mcp.com/skills/date-ranges/index.md)): Allowed GA4 API date formats (YYYY-MM-DD, NdaysAgo, yesterday) and safe period-over-period comparisons for Claude, ChatGPT, and MCP queries.
- [Audit GA4 Ecommerce & Funnel Drop-Offs with Claude & ChatGPT](https://ga4mcp.com/skills/ecommerce-analysis/) ([markdown](https://ga4mcp.com/skills/ecommerce-analysis/index.md)): Analyze GA4 revenue, AOV, and checkout funnel drop-off using Claude or ChatGPT. Ready queries and prompts for any GA4 MCP server.
- [GA4 Filter JSON Syntax for Claude, ChatGPT & MCP](https://ga4mcp.com/skills/filter-structures/) ([markdown](https://ga4mcp.com/skills/filter-structures/index.md)): Copy-paste FilterExpression JSON templates for GA4 MCP queries in Claude or ChatGPT: exact, contains, regex, andGroup, orGroup, and inListFilter.
- [GA4 API Limits & Quotas for Claude & ChatGPT Agents](https://ga4mcp.com/skills/ga4-limitations/) ([markdown](https://ga4mcp.com/skills/ga4-limitations/index.md)): What Claude and ChatGPT can and cannot pull from the GA4 Data API: 10-dimension cap, 100k row limit, hourly quotas, and when to switch to GSC or BigQuery.
- [GCP Service Account Setup for GA4 Data API](https://ga4mcp.com/skills/gcp-setup/) ([markdown](https://ga4mcp.com/skills/gcp-setup/index.md)): Step-by-step GCP service account provisioning for the GA4 Data API. Create JSON keys, assign the Viewer role in GA4 Admin, and avoid common 403 errors.
- [Analyze GA4 Countries & Devices with Claude or ChatGPT](https://ga4mcp.com/skills/geo-device-segmentation/) ([markdown](https://ga4mcp.com/skills/geo-device-segmentation/index.md)): Segment GA4 traffic by country, city, device category, and OS using Claude or ChatGPT. Ready queries and prompts for any GA4 MCP server.
- [GA4 Service Account Setup Guide](https://ga4mcp.com/skills/service-account-setup/) ([markdown](https://ga4mcp.com/skills/service-account-setup/index.md)): Step-by-step GA4 service account setup. Generate Google Cloud JSON keys, enable the Data API, and grant Viewer permissions in Google Analytics Admin.
- [Diagnose GA4 Traffic Drops with Claude or ChatGPT](https://ga4mcp.com/skills/traffic-diagnosis/) ([markdown](https://ga4mcp.com/skills/traffic-diagnosis/index.md)): A repeatable triage workflow to diagnose GA4 traffic drops or spikes in Claude or ChatGPT. Separate tag failures from SEO slides and bot drops.
- [Universal Analytics to GA4 Field Map for AI Prompts](https://ga4mcp.com/skills/ua-to-ga4/) ([markdown](https://ga4mcp.com/skills/ua-to-ga4/index.md)): Translate legacy Universal Analytics field names (pageviews, conversions, users) to valid GA4 Data API names when prompting Claude or ChatGPT.

## Tools (12)

- `check_for_updates`: Check PyPI for newer versions of this MCP server and get upgrade instructions.
- `list_properties`: List all GA4 properties associated with an account.
- `search_schema`: Search for a keyword across all dimensions and metrics for this property.
- `get_property_schema`: Returns the complete schema for the configured GA4 property, including all available dimensions and metrics (standard and custom).
- `list_dimension_categories`: List all dimension categories for this GA4 property, with a count of dimensions in each category.
- `list_metric_categories`: List all metric categories for this GA4 property, with a count of metrics in each category.
- `get_dimensions_by_category`: Return all dimensions in a specific category with their API names and descriptions.
- `get_metrics_by_category`: Return all metrics in a specific category with their API names and descriptions.
- `get_ga4_data`: Retrieve GA4 data with built-in intelligence for better and safer results.
- `get_troubleshooting_guide`: Returns the troubleshooting/setup guide for a topic, served from inside the server (no network needed).
- `search_skills`: Fetch analytical recipes and how-to guides from the GA4 skills library.
- `setup_ga4_access`: Interactively fix a broken GA4 MCP setup (missing property ID, missing or expired credentials, or missing GA4 access) by asking the user for the needed input through...

## Documentation & Guides

- [Audit Content Decay in GA4 & GSC Using Claude or ChatGPT](https://ga4mcp.com/audit-content-decay-ga4-gsc-ai/) ([markdown](https://ga4mcp.com/audit-content-decay-ga4-gsc-ai/index.md)): Spot pages losing search clicks and engagement over time by comparing 90-day Search Console and GA4 windows inside Claude or ChatGPT.
- [GA4 MCP client setup — the config each one expects](https://ga4mcp.com/ga4-mcp-for-every-harness/) ([markdown](https://ga4mcp.com/ga4-mcp-for-every-harness/index.md)): Eleven client guides, each with the config shape that client documents. MCP is not portable: four of these use a different root key, so a snippet from one will silently fail in another.
- [Compare ChatGPT vs Google Search Traffic in GA4 with AI](https://ga4mcp.com/compare-chatgpt-vs-google-search-ga4/) ([markdown](https://ga4mcp.com/compare-chatgpt-vs-google-search-ga4/index.md)): Compare conversion rates, bounce rate, and engagement of ChatGPT, Perplexity, and Claude visitors against Google Organic in GA4 using Claude or ChatGPT.
- [Find GSC Keyword Cannibalization with Claude & ChatGPT](https://ga4mcp.com/find-keyword-cannibalization-gsc-claude/) ([markdown](https://ga4mcp.com/find-keyword-cannibalization-gsc-claude/index.md)): Use Claude or ChatGPT with Search Console MCP to find queries split across multiple URLs, identify position dilution, and pick one canonical winner.
- [Fix GA4 ADC Expired & invalid_grant Reauth Errors](https://ga4mcp.com/fix-ga4-adc-expired-invalid-grant/) ([markdown](https://ga4mcp.com/fix-ga4-adc-expired-invalid-grant/index.md)): Fix Google Analytics 4 MCP errors: ADCExpired, Reauthentication is needed, and invalid_grant when using gcloud application-default credentials.
- [Combine GA4 & Search Console in Claude or ChatGPT](https://ga4mcp.com/ga4-and-search-console-with-claude/) ([markdown](https://ga4mcp.com/ga4-and-search-console-with-claude/index.md)): Query Google Analytics 4 and Google Search Console together in Claude or ChatGPT to separate tracking failures from ranking drops and spot CTR leaks.
- [GA4 bounceRate vs engagementRate in Data API](https://ga4mcp.com/ga4-bounce-rate-vs-engagement-rate/) ([markdown](https://ga4mcp.com/ga4-bounce-rate-vs-engagement-rate/index.md)): Understand why GA4 bounceRate differs from Universal Analytics and how engagementRate and averageSessionDuration work in Claude MCP queries.
- [Analyze Repeat Users & Retention in GA4 with Claude](https://ga4mcp.com/ga4-cohort-retention-with-claude/) ([markdown](https://ga4mcp.com/ga4-cohort-retention-with-claude/index.md)): Measure DAU/WAU/MAU stickiness, new vs returning users, and repeat engagement in GA4 using Claude or ChatGPT without hitting Data API cohort limits.
- [GA4 conversions vs keyEvents in API & Claude](https://ga4mcp.com/ga4-conversions-vs-keyevents/) ([markdown](https://ga4mcp.com/ga4-conversions-vs-keyevents/index.md)): Why GA4 Data API queries fail on conversions and how to use keyEvents and sessionKeyEventRate in Claude or ChatGPT.
- [GA4 dimension_filter JSON Examples for Claude](https://ga4mcp.com/ga4-dimension-filter-json-examples/) ([markdown](https://ga4mcp.com/ga4-dimension-filter-json-examples/index.md)): Copy-paste GA4 Data API dimension_filter JSON patterns for contains, regex, andGroup, orGroup, and notExpression in Claude or ChatGPT.
- [Fix Incompatible Dimensions & Metrics in GA4](https://ga4mcp.com/ga4-incompatible-dimensions-metrics/) ([markdown](https://ga4mcp.com/ga4-incompatible-dimensions-metrics/index.md)): Resolve GA4 Data API incompatibility errors across event, session, and item scopes using Claude, ChatGPT, and check_compatibility.
- [Connect Antigravity IDE to GA4 (Setup & Queries)](https://ga4mcp.com/ga4-mcp-for-antigravity-ide/) ([markdown](https://ga4mcp.com/ga4-mcp-for-antigravity-ide/index.md)): The Antigravity IDE uses the same mcp_config.json schema as the App and CLI. Manage it from the agent panel's MCP Servers screen, or edit the file directly.
- [Connect Google Antigravity to GA4 (App, IDE & CLI)](https://ga4mcp.com/ga4-mcp-for-antigravity/) ([markdown](https://ga4mcp.com/ga4-mcp-for-antigravity/index.md)): Add the GA4 MCP server to Antigravity, App, IDE or CLI. All three read the same mcp_config.json schema, and the App registers servers through the settings UI.
- [Connect Claude to Google Analytics 4 (Code & Desktop)](https://ga4mcp.com/ga4-mcp-for-claude/) ([markdown](https://ga4mcp.com/ga4-mcp-for-claude/index.md)): Add the GA4 MCP server to Claude Code with one CLI command, or to Claude Desktop with one JSON entry. Includes five production natural language prompts.
- [Connect OpenAI Codex to Google Analytics 4 (Data API)](https://ga4mcp.com/ga4-mcp-for-codex/) ([markdown](https://ga4mcp.com/ga4-mcp-for-codex/index.md)): Add the GA4 MCP server to OpenAI Codex. Codex uses TOML, not JSON, and splits environment handling into env and env_vars — the two are not interchangeable.
- [Connect Cursor to Google Analytics 4 (Setup & Queries)](https://ga4mcp.com/ga4-mcp-for-cursor/) ([markdown](https://ga4mcp.com/ga4-mcp-for-cursor/index.md)): Add the GA4 MCP server to Cursor with a project or global mcp.json entry. Includes the type-field inconsistency Cursor's own docs carry.
- [Connect DeepSeek Harness to GA4 (Data API Setup)](https://ga4mcp.com/ga4-mcp-for-deepseek/) ([markdown](https://ga4mcp.com/ga4-mcp-for-deepseek/index.md)): Add the GA4 MCP server to DeepSeek Harness with one entry in your patch layer. Tools then appear as mcp__ga4__get_ga4_data inside the session.
- [Connect Devin Desktop (Windsurf) to GA4 MCP](https://ga4mcp.com/ga4-mcp-for-devin-desktop/) ([markdown](https://ga4mcp.com/ga4-mcp-for-devin-desktop/index.md)): Add the GA4 MCP server to Devin Desktop, the client formerly named Windsurf. Includes the config path conflict between two live vendor pages.
- [Connect Gemini CLI to Google Analytics 4 (Data API)](https://ga4mcp.com/ga4-mcp-for-gemini/) ([markdown](https://ga4mcp.com/ga4-mcp-for-gemini/index.md)): Add the GA4 MCP server to Gemini CLI. The scope flag defaults to project, so the entry lands in .gemini/settings.json and not your home directory.
- [Connect Goose CLI to Google Analytics 4 (MCP Setup)](https://ga4mcp.com/ga4-mcp-for-goose/) ([markdown](https://ga4mcp.com/ga4-mcp-for-goose/index.md)): Add the GA4 MCP server to Goose. Goose uses YAML, calls the command cmd, and calls the environment block envs. All three differ from the usual shape.
- [Connect Hermes Agent to Google Analytics 4 (MCP Setup)](https://ga4mcp.com/ga4-mcp-for-hermes/) ([markdown](https://ga4mcp.com/ga4-mcp-for-hermes/index.md)): Add the GA4 MCP server to Hermes Agent. The root key is mcp_servers in YAML, not mcpServers in JSON, so a Claude snippet silently adds nothing.
- [Connect Kiro IDE to Google Analytics 4 (MCP Setup)](https://ga4mcp.com/ga4-mcp-for-kiro/) ([markdown](https://ga4mcp.com/ga4-mcp-for-kiro/index.md)): Add the GA4 MCP server to Kiro. Kiro hot-reloads mcp.json on save, so no restart is needed, and it carries per-tool approval settings the other clients do not.
- [Connect OpenClaw to Google Analytics 4 (MCP Setup)](https://ga4mcp.com/ga4-mcp-for-openclaw/) ([markdown](https://ga4mcp.com/ga4-mcp-for-openclaw/index.md)): Add the GA4 MCP server to OpenClaw with openclaw mcp add, stored under mcp.servers in ~/.openclaw/openclaw.json. No plugin needed.
- [Connect OpenCode to Google Analytics 4 (Local stdio)](https://ga4mcp.com/ga4-mcp-for-opencode/) ([markdown](https://ga4mcp.com/ga4-mcp-for-opencode/index.md)): Add the GA4 MCP server to OpenCode. The config is the furthest from the common shape: root key mcp, type local, command as an array, environment not env.
- [Connect Pi Agent to Google Analytics 4 (MCP Setup)](https://ga4mcp.com/ga4-mcp-for-pi/) ([markdown](https://ga4mcp.com/ga4-mcp-for-pi/index.md)): Add the GA4 MCP server to Pi with one mcpServers entry in the agent directory, or with pi mcp add. Tools appear as mcp__ga4__get_ga4_data.
- [Connect VS Code & Copilot to Google Analytics 4](https://ga4mcp.com/ga4-mcp-for-vscode/) ([markdown](https://ga4mcp.com/ga4-mcp-for-vscode/index.md)): Add GA4 MCP to VS Code Copilot agent mode. Includes the critical root key distinction between .vscode/mcp.json and .mcp.json plus sample queries.
- [Connect ZCode Harness to Google Analytics 4 (MCP)](https://ga4mcp.com/ga4-mcp-for-zcode/) ([markdown](https://ga4mcp.com/ga4-mcp-for-zcode/index.md)): Add the GA4 MCP server to ZCode. Servers live under mcp.servers in ~/.zcode/cli/config.json, and a competing .agents/mcp.json is skipped entirely, not merged.
- [Connect Zed Editor to Google Analytics 4 (Setup Guide)](https://ga4mcp.com/ga4-mcp-for-zed/) ([markdown](https://ga4mcp.com/ga4-mcp-for-zed/index.md)): Add the GA4 MCP server to Zed. Zed calls them context servers, not mcpServers, and the entry lives in Zed's own settings file.
- [GA4 pageviews vs screenPageViews in Data API](https://ga4mcp.com/ga4-pageviews-vs-screenpageviews/) ([markdown](https://ga4mcp.com/ga4-pageviews-vs-screenpageviews/index.md)): Replace deprecated pageviews with screenPageViews in GA4 Data API reports, and group URLs accurately using Claude or ChatGPT.
- [Audit GA4 Paid Campaigns & UTM ROI with Claude or ChatGPT](https://ga4mcp.com/ga4-paid-campaign-roi-with-claude/) ([markdown](https://ga4mcp.com/ga4-paid-campaign-roi-with-claude/index.md)): Audit UTM campaigns, paid search, and Unassigned traffic leaks in GA4 using Claude or ChatGPT. Exact campaign dimensions, keyEvents, and ROAS checks.
- [GA4 plugin for Claude Code](https://ga4mcp.com/ga4-plugin-for-claude-code/) ([markdown](https://ga4mcp.com/ga4-plugin-for-claude-code/index.md)): The Claude Code plugin bundle declares the GA4 MCP server and its two required settings, so Claude Code can install the server and prompt for the values.
- [GA4 extension for Gemini CLI](https://ga4mcp.com/ga4-plugin-for-gemini/) ([markdown](https://ga4mcp.com/ga4-plugin-for-gemini/index.md)): The Gemini extension declares the GA4 MCP server and the two settings Gemini CLI prompts for, so the server installs without hand-edited JSON.
- [GA4 Property ID vs Measurement ID (Fix 400 Invalid ID)](https://ga4mcp.com/ga4-property-id-vs-measurement-id/) ([markdown](https://ga4mcp.com/ga4-property-id-vs-measurement-id/index.md)): Why G-XXXXXXXXXX fails in the GA4 Data API and MCP configs. Find your 9-digit numeric GA4 Property ID in Admin or via list_properties.
- [Monitor Realtime GA4 Traffic Spikes with Claude & AI](https://ga4mcp.com/ga4-realtime-monitoring-with-ai/) ([markdown](https://ga4mcp.com/ga4-realtime-monitoring-with-ai/index.md)): Check live 30-minute GA4 traffic, verify new tracking deploys, and inspect sudden traffic spikes inside Claude or ChatGPT using run_realtime_report.
- [Fix GA4 organicGoogleSearch 400 Fields Error](https://ga4mcp.com/ga4-search-console-fields-error/) ([markdown](https://ga4mcp.com/ga4-search-console-fields-error/index.md)): Why GA4 Data API throws 400 errors on organicGoogleSearchClicks and how to detect unlinked Search Console properties in Claude or ChatGPT.
- [GA4 users vs activeUsers vs totalUsers in API](https://ga4mcp.com/ga4-users-vs-activeusers-totalusers/) ([markdown](https://ga4mcp.com/ga4-users-vs-activeusers-totalusers/index.md)): Fix unknown metric users in GA4 Data API calls. Compare activeUsers, totalUsers, and newUsers when querying GA4 via Claude or ChatGPT.
- [35 Production GA4 Prompts for Claude, Cursor & AI](https://ga4mcp.com/google-analytics-ai-prompts/) ([markdown](https://ga4mcp.com/google-analytics-ai-prompts/index.md)): Copy-paste prompt cookbook for querying Google Analytics 4 with AI agents. Tested recipes for traffic drops, channel ROI, e-commerce, and AI referrals.
- [Diagnose Search Console CTR Drops with Claude & ChatGPT](https://ga4mcp.com/gsc-ai-search-ctr-audit-claude/) ([markdown](https://ga4mcp.com/gsc-ai-search-ctr-audit-claude/index.md)): Tell the difference between real ranking losses and impression-dilution CTR drops in Google Search Console using Claude or ChatGPT.
- [GA4 403 Permission Denied: Service Account Viewer Fix](https://ga4mcp.com/iam/) ([markdown](https://ga4mcp.com/iam/index.md)): Fix 403 The caller does not have permission and IAMError on GA4. Add the service account as Viewer in Property access management, then check the property ID.
- [Natural Language Google Analytics: Query GA4 with AI](https://ga4mcp.com/natural-language-google-analytics/) ([markdown](https://ga4mcp.com/natural-language-google-analytics/index.md)): How to query Google Analytics 4 in natural language using Claude, Cursor, and AI agents. Local stdio execution, pre-flight schema checks, zero data leakage.
- [GA4 MCP plugins for Claude Code and Gemini CLI](https://ga4mcp.com/ga4-plugins/) ([markdown](https://ga4mcp.com/ga4-plugins/index.md)): Plugin bundles wrap the GA4 MCP server with its configuration, so a client can install the server and its settings in one step.
- [Privacy — what the GA4 MCP server sends](https://ga4mcp.com/privacy/) ([markdown](https://ga4mcp.com/privacy/index.md)): The server runs locally, reads your Analytics data with your credentials, and sends anonymous usage counts you can switch off with one environment variable.
- [GA4 Invalid Dimension or Metric: Fix the 400 Error](https://ga4mcp.com/schema/) ([markdown](https://ga4mcp.com/schema/index.md)): Fix 400 invalid dimension or metric, incompatible dimensions and metrics, and filter parse errors on GA4. Verify every field name with search_schema first.
- [GA4 MCP Setup Error: GA4_PROPERTY_ID or Credentials](https://ga4mcp.com/setup/) ([markdown](https://ga4mcp.com/setup/index.md)): Fix GA4 MCP setup failures: GA4_PROPERTY_ID unset, 401 invalid authentication, and a credentials path that does not resolve. Env block and verification.
- [GA4 & GSC Playbooks and Skills for Claude & ChatGPT](https://ga4mcp.com/skills/) ([markdown](https://ga4mcp.com/skills/index.md)): Analytical playbooks, Claude/ChatGPT workflows, and GA4 Data API field guides. Works with ga4mcp, Google's official analytics-mcp, and Search Console MCP.
- [Terms of use](https://ga4mcp.com/terms/) ([markdown](https://ga4mcp.com/terms/index.md)): MIT licensed, provided as-is, not affiliated with Google. Use it with a Google Analytics property you are entitled to read.
- [Fix Common GA4 Data API & IAM Errors (Quick Guide)](https://ga4mcp.com/troubleshooting/) ([markdown](https://ga4mcp.com/troubleshooting/index.md)): Troubleshooting guide for the top 5 Google Analytics 4 Data API errors: 403 Viewer permission, invalid dimension names, quota exhaustion, and token limits.
