# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2.14.0] - 2027-01-01

### Added
- **GA4 Admin API tools for site onboarding.** Five new tools backed by `google-analytics-admin` (Admin API v1beta), registered through the same telemetry wrapper as every other tool:
  - `list_ga4_accounts` (read-only) — `accounts.list`: every GA4 account the credentials can see.
  - `list_ga4_properties` (read-only) — `properties.list` for one account or across all visible accounts.
  - `list_ga4_data_streams` (read-only) — `dataStreams.list`, including each web stream's measurement ID.
  - `create_ga4_property` (**write**) — `properties.create` under an account, with the IANA time zone and ISO 4217 currency validated before the call.
  - `create_ga4_web_stream` (**write**) — `dataStreams.create` with a Web stream, returning the measurement ID (`G-...`) for the site's gtag snippet.
- **Write gate `GA4_ENABLE_ADMIN_WRITES`.** The two write tools refuse with an actionable brief unless the server env sets `GA4_ENABLE_ADMIN_WRITES=1`; read-only deployments keep a read-only server. The env var is documented in README and `server.json` as optional.
- **Admin tools work without `GA4_PROPERTY_ID`.** Read tools are exempt from the boot-time property-id brief and need only Google credentials; missing credentials return the shared setup brief.
- **`ga4-property-onboarding` skill** (26th skill) covering the list → create property → create web stream → measurement ID workflow, the Editor role requirement, and the property-ID vs measurement-ID distinction.
- **Telemetry**: admin calls add `admin_action` and `admin_writes_enabled` (plus `account_id`, `property_id`, `time_zone`, `currency_code` when supplied) to `tool_executed`; a refused write classifies as `AdminWritesDisabled`. Schema version stays 2.
- **Tests**: `tests/test_admin_tools.py` mocks the Admin client to pin the write gate, input validation, request shapes, returned IDs, 403 Editor brief and credential handling.

## [2.13.2] - 2026-12-27

### Fixed
- **`skills/list` builds its catalog once and in parallel.** Every `skills/list` / `skills/get` call previously issued sequential GitHub fetches for the whole catalog; the catalog is now built concurrently (thread pool, 8 workers) and cached for 10 minutes, so repeated extension calls are instant. GitHub remains the primary source with the bundled `skills/` directory as fallback.
- **One canonical skills layout and loader.** Skills now live only at `skills/<name>/SKILL.md`; the duplicate flat `skills/<name>.md` copies and the second loader are gone. The skills extension, `skill://<name>` resources and `search_skills` all read through the same GitHub-first cached loader.
- **Discovery steers clients to the native extension.** Server instructions and the `search_skills` description now prefer the `io.modelcontextprotocol/skills` extension (`skills/list` / `skills/get`) when the client advertises it, rather than pushing every client to `search_skills` first.

## [2.13.1] - 2026-12-26

### Fixed
- **`search_skills` tool description restored.** 2.13.0 built its docstring as a `% _AVAILABLE` expression, which Python cannot use as `__doc__` (`None`), so the MCP SDK registered `description: ""` in `tools/list` — the only discovery text models see for skill search, on the release about skill discovery. The description is now passed explicitly via `@mcp.tool(description=...)`, with the skill list derived at import from `GA4_SKILLS` (25 skills, 1,343 chars). `tests/test_tool_descriptions.py` fails if any registered tool has an empty description or `search_skills` omits a catalogue skill.

## [2.13.0] - 2026-12-25

### Added
- **Skills over MCP extension (`io.modelcontextprotocol/skills`, SEP-2640).** The server advertises `{"directoryRead": true}` plus resources and serves `skills/list`, `skills/get`, `resources/directory/read` and `skill://<name>/SKILL.md` through `resources/read`. Content comes from the same GitHub-first skill loader `search_skills` uses (bundled `skills/` fallback), normalised to spec-conformant SKILL.md frontmatter with a sha256 + byte-size manifest. `search_skills` and the `skill://<name>` resources are unchanged.
- **Telemetry**: `skills_ext_supported` on every event once client capabilities are captured, and one `skills_ext_called` event per extension request (`skills_ext_method`, `skills_ext_skill`, `status`). Schema version stays 2.
- **Four skills from the intent-gap study**: `key-events-monitoring` (`keyEvents` vs `eventCount`, the 2024 `conversions`→`keyEvents` rename, key-event lists with `isKeyEvent`, counts by day and channel, transaction-ID completeness, monitoring after re-tagging), `traffic-overview-recipes` (sessions/users/activeUsers/views, `hostName` filters, period-over-period comparisons), `new-vs-returning-segmentation` (`newVsReturning` scope limits, `firstUser`/cohorts), `realtime-and-today` (no realtime in the Data API, partial-day caveats, property timezone). Available in both `skills/<name>/SKILL.md` and `skills/<name>.md`, listed in the index and served by the extension.
- `ga4_mcp/skills_catalog.py` is now the single catalogue (names, descriptions, aliases) shared by the extension, the resources, `search_skills` and the pre-query skill hints.

### Fixed
- **`search_skills` resolves natural-language asks.** Previously only an exact slug was served and every other phrase returned the whole index — `campaign-utm-analysis` was never returned for campaign/UTM asks (1,889 asks, 0 hits in 30 days). Keyword aliases now map phrases such as "campaign utm", "promo", "traffic drop", "ecommerce", "funnel analysis", "acquisition", "AI referrals", "key events", "new vs returning" and "realtime" to their skill, and exact slugs still win.

### Changed
- **Python floor `>=3.11`** and `mcp[skills]>=2.4.1,<3` (the SDK that ships the SEP-2640 provider), CI matrix 3.11–3.13.

## [2.12.6] - 2026-11-23

### Fixed
- **The README telemetry claim was false**: it said no environment variables are ever collected, while the boot event has always sent `env_var_names` (names only), and it offered `MCP_TELEMETRY_OPT_OUT`, which `_telemetry_disabled()` never reads. The new `Telemetry` section, placed after installation, lists the boot fields, states that names are sent and values are not, names the fields that do carry caller text (`intent`, `query`, dimension and metric names), and lists the four switches that actually opt out, `DO_NOT_TRACK=1` first.

## [2.12.5] - 2026-11-23

### Fixed
- **The README tool table matches the server's real tool surface again**: the table advertised `list_accounts`, `get_property_metadata`, `run_realtime_report`, `skill_read`, and `skills_list`, none of which are registered, and omitted `search_schema`, `get_property_schema`, the four category tools, `get_troubleshooting_guide`, `setup_ga4_access`, and `check_for_updates`. It now lists all 12 registered tools with their real parameters, read from a live `tools/list`, and `tests/test_readme_tool_table.py` fails if the table and the registry ever diverge.

### Changed
- **`mcp` 2.0.0 → 2.3.0** in `uv.lock` (within the existing `mcp>=2.0.0,<3` constraint). Clears the 5 advisories carried by `mcp` 2.0.0; full suite passes on 2.3.0 with no API changes.

## [2.12.4] - 2026-11-22

### Fixed
- **The not-loaded-schema brief no longer contradicts itself**: 2.12.3 routed `get_ga4_data` into the shared schema brief, but that brief was built by `build_guided_init_error`, whose boilerplate reads `RETRYING WON'T HELP — every call fails identically until the user changes setup`. The same text then advised retrying once while startup finishes. With no recorded boot error the state is genuinely unknown, so the brief now states what is true and what to do next (retry once, then `setup_ga4_access` with the config hint) with no don't-retry boilerplate.
- **The empty-schema brief no longer claims an automatic reload**: it said the server reloads the schema on the next tool call, which only holds for a transient boot failure — `reinitialize()` otherwise runs only inside `setup_ga4_access`.

## [2.12.3] - 2026-11-22

### Fixed
- **The transient directive names the real upstream status**: 2.12.2 printed a fixed `(429/503/504)` on every transient failure, so a 503 read as a quota error, and telemetry's path scrub turned the slash list into `(429<path>`. The status now comes from the upstream text (`(HTTP 503)`); a failure with no numeric code prints no parenthetical, and `UPSTREAM SAID` still carries the raw text.
- **An unknown argument name returns a brief instead of a `TypeError`**: `get_ga4_data(date_ranges=[...])` reached the model as `get_ga4_data() got an unexpected keyword argument 'date_ranges'` — a Python exception the model cannot act on, and an argument name the README advertised. The shared tool wrapper now binds the call before running it and returns the accepted argument names; the README lists the real ones (`date_range_start`, `date_range_end`).
- **A not-loaded schema is actionable**: `get_ga4_data` returned `Schema not loaded. Please check server startup logs.` — a log the model cannot read. It now returns the shared schema brief, which names `setup_ga4_access` and the config hint.

### Changed
- **Homepage entity points at ga4mcp.com**: `pyproject.toml` `Homepage` (PyPI `home_page`/`project_urls`) and the npm `homepage` move from GitHub and `ga4.builditwithai.xyz` to `https://ga4mcp.com`; the README install one-liner uses `https://ga4mcp.com/install`. Repository and Issues stay on GitHub.

## [2.12.2] - 2026-11-21

### Fixed
- **The status-first ordering now reaches every tool, not just `get_ga4_data`**: 2.12.1 fixed the ordering inside `reporting.py` only. The shared `classify_setup_failure` — which builds the brief the boot-failed schema load hands to `search_schema`, `list_dimension_categories` and every other schema tool — still had no transient branch, so 4 × 503 on 2026-11-20 (3 on `search_schema`, 1 on `list_dimension_categories`) came back as `[SETUP BLOCKED] … RETRYING WON'T HELP` with 0 taking the retry directive. 429/503/504 now test first in that classifier.
- **One transient formatter, one transient detector**: `_TRANSIENT_MARKERS`/`_is_transient` moved out of `reporting.py` into `coordinator.is_transient_error`, and `build_transient_error` is the single text builder for the boot schema load, re-initialization and `get_ga4_data`. The two paths can no longer disagree about what a 503 means.
- **A transient blip at boot no longer disables the session**: the boot brief is re-attempted on the next tool call (`reinitialize`) instead of being replayed verbatim, so the "retry this exact call ONCE" directive can be honoured. Before this, only an interactive setup flow could clear it.

## [2.12.1] - 2026-11-20

### Fixed
- **A transient upstream failure is no longer reported as a setup blocker**: `classify_setup_failure` ran before `_is_transient`, and its 401 family matches on the word `expired`, so a 503 whose text carried `expired` or `permission` came back as `[SETUP BLOCKED] … RETRYING WON'T HELP` — telling the model to stop when one retry would have worked. Every 503 in the 11-19 telemetry window took that brief and none took the retry-once directive. Status markers now test first, before any text classifier; a 503 cannot reach the IAM/ADC branch.
- **No error reaches the model as a raw library string**: any failure that is not 401/403/transient/incompatible used to return `Error fetching GA4 data: <upstream text>` verbatim. That residual class (unsupported field, invalid name, incompatible pairing) now returns one brief naming the likely causes and the exact next call (`search_schema`, `search_skills('compatible-combinations')`), tagged `ga4-field-shape-v1`.

## [2.12.0] - 2026-11-17

### Fixed
- **Search Console fields stopped being advertised where they cannot be read**: GA4's metadata advertises `organicGoogleSearchClicks`, `organicGoogleSearchImpressions`, `organicGoogleSearchAveragePosition` and `organicGoogleSearchClickThroughRate` for every property, but the report path 400s all four on a property without an active Search Console link. One guarded probe at schema load drops them from the allowlist and from `search_schema`, and `get_ga4_data` now fails locally naming the field and the Search Console field that carries the same number (`clicks`, `impressions`, `position`, `clickThroughRate`) — no upstream request.
- **Duplicate dimensions/metrics are deduped** instead of costing a round-trip on GA4's "Found duplicate dimensions/metrics" 400.
- **Transient upstream failures return a retry-once directive**: 429/503/504 (and their gRPC spellings) now say the query is valid and to retry once, instead of passing through a bare library string.
- **Setup-class failures are classified in one place**: 401-family, 403 and generic schema failures share one classifier across boot, re-init and runtime calls. `ACCESS_TOKEN_EXPIRED` (returned in caps) previously fell through the case-sensitive check into the generic "check your property ID" brief; it now gets the re-authentication brief.
- **`list_properties` and the schema tools return guided setup briefs** instead of `No GA4 property configured.` and `Schema not loaded. Please check server startup logs.` Model-facing briefs no longer carry the user's local credentials path.

## [2.11.7] - 2026-10-28

### Added
- **Multi-Platform Native Discovery**: Added manifests for Cursor, Devin, Claude Plugins, Gemini CLI extensions, Cline, and Kilo marketplaces (SUR-441).
- **Official MCP Registry Metadata**: Added `mcp-name` identifier tag to package README for registry verification.
- **Agent Skills Spec**: Restructured 16 analytical skills into standard directory structure while strictly preserving legacy raw URL endpoints.

## [2.11.6] - 2026-10-14

### Added
- **1-Click Browser OAuth Session Support**: Added native integration with the Cloudflare OAuth token gateway (`~/.config/ga4-mcp/session.json`). Agents can authenticate with GA4 without service accounts or `GOOGLE_APPLICATION_CREDENTIALS` (SUR-411).
- **Automated Token Refresh**: Cached access tokens are refreshed automatically 5 minutes before expiration via the token gateway.
- **Auto-Discovery Property Wiring**: MCP server automatically discovers and wires `GA4_PROPERTY_ID` from the session file if not explicitly set in the harness environment.

## [2.8.4] - 2026-07-29

### Improved
- **Schema Search Tool Description**: Clarified `search_schema()` tool description in `ga4_mcp/tools/metadata.py` to guide models explicitly on when to use keyword discovery vs category browsing (#17).

## [2.8.3] - 2026-07-27

### Fixed
- **Telemetry Crash**: Fixed `TypeError: '<' not supported between instances of 'int' and 'str'` caused by comparing `os.getppid()` parsed string to an integer in `telemetry.py`.
## [2.5.0] - 2026-07-04

### Added
- **Multi-Platform Distribution Package**: Built npm NPX wrapper package (`google-analytics-mcp`), Gemini CLI Extension manifest (`gemini-extension/`), Smithery manifest (`smithery.yaml`), OpenClaw plugin definition (`plugins/openclaw/`), and OpenAPI 3.1 schema (`docs/openapi_spec.yaml`).
- **Metric Auto-Aliasing**: Added transparent alias mapping for legacy and common LLM metric names (e.g. `'conversions'` → `'keyEvents'`, `'bounce_rate'` → `'bounceRate'`).
- **Modernized README.md**: Full rewrite featuring 1-line installation quickstarts for NPX, Gemini CLI, `uvx`, and Claude Desktop.

### Fixed
- **TypeError Exception Call**: Fixed `TypeError: 'list' object is not callable` in `get_ga4_data` exception handler when Google API errors return non-callable `details` attributes.

## [2.4.1] - 2026-07-02

### Fixed
- Added environment fingerprint properties (`shell`, `term`, `term_program`, `system_lang`, `is_ci`, `timezone`) to the `mcp_started` event so boot events carry the same anonymous fingerprint as `tool_executed` events, enabling cross-session user reconciliation.

## [2.4.0] - 2026-07-02

### Added
- Enabled support for metric-only queries by removing the empty dimensions validation blocker, allowing models to retrieve site-wide metrics (aggregating to a single row).
- Expanded anonymous telemetry with terminal shell environment properties (`shell`, `term`, `term_program`, `system_lang`) to construct a stable and privacy-safe developer machine fingerprint.

### Fixed
- Fixed nested logical filter parsing (`andGroup`/`orGroup`) by translating `filter_expressions` or `filterExpressions` keys into `expressions` before class initialization in the Python SDK.
- Enhanced the `get_ga4_data` docstring with clear copy-pasteable JSON examples for both simple and nested logical filters.

## [2.3.0] - 2026-07-01

### Added
- Implemented recursive camelCase-to-snake_case auto-translation for `dimension_filter` keys, allowing seamless support for standard Google Analytics 4 API schemas (like `fieldName`, `andGroup`, `orGroup`) and preventing ValueError parsing crashes.
- Swapped all static documentation and OTA troubleshooting resources to pull from the primary project website `ga4mcp.com` instead of GitHub.

### Fixed
- Unified and refined error system directives. When errors occur (setup, authentication, or query validation), the server returns explicit guidance instructing the client/LLM to call `get_troubleshooting_guide` for self-healing.
- Added comprehensive examples to `docs/schema.md` outlining logical groupings and property casing rules.

## [2.2.1] - 2026-06-30

### Fixed
- Excluded the `get_troubleshooting_guide` tool from the server initialization error interceptor so that the tool remains callable even if the server fails to load.

## [2.2.0] - 2026-06-30

### Added
- Created the OTA Troubleshooting tool (`get_troubleshooting_guide`) to serve online diagnostic resources.
- Modernized the GitHub README to clarify setup details for Cursor, Claude Code, and Zed.

## [2.1.9] - 2026-06-30

### Changed
- Expanded the `docs://setup_guide` resource into a comprehensive troubleshooting manual that covers missing environment variables, dummy path copy-paste traps, invalid JSON file paths, IAM Permission Denied errors, and expired ADC tokens.

### Fixed
- The instruction to read the `docs://setup_guide` resource is now appended to *all* boot-time configuration errors (previously it was only triggered by 403s and dummy paths), ensuring AI agents always know where to look to help the user fix their setup.

## [2.1.8] - 2026-06-30

### Fixed
- Added exact `error_message` context to the `mcp_started` boot telemetry payload to eliminate blindspots regarding why user configurations fail (previously only `config_status` was captured).

## [2.1.7] - 2026-06-30

### Added
- Added a `docs://setup_guide` MCP Resource to provide in-context setup instructions to autonomous agents.
- Added telemetry tracking (`resource_read`) for the setup guide to monitor harness setup abandonment.

### Fixed
- Intercept dummy credential paths (`/ABSOLUTE/PATH/TO/`) and 403 PermissionDenied errors at boot to provide explicit, agent-friendly recovery instructions instead of generic crashes.
- Injected strict JSON schema examples into the `dimension_filter` docstring to eliminate LLM parameter hallucinations (which previously caused 45% of execution failures).

## [2.1.2] - 2026-06-28

### Fixed
- Fixed an `AttributeError` in the telemetry wrapper when attempting to retrieve client parameters, ensuring client context (name and version) is correctly populated instead of defaulting to `"unknown"`.

## [2.1.1] - 2026-06-28

### Added
- Expanded telemetry to securely capture MCP client context (name and version) and CI/CD environment flags, providing better insights into how and where the GA4 MCP is deployed.

## [2.1.0] - 2026-06-28

### Added
- Implemented anonymous usage telemetry using PostHog to track tool execution patterns (with an opt-out via `GA_MCP_TELEMETRY=false`).

### Changed
- Refreshed public-facing copy to position the project around AI agents and agentic workflows rather than IDE-specific integrations
- Updated GitHub Actions workflow dependencies to the latest major versions to stay ahead of the Node 20 deprecation on GitHub-hosted runners

## [2.0.1] - 2026-03-12

### Changed
- Aligned the README, PyPI long description, and config templates around the supported launch commands: `ga4-mcp-server` and `python -m ga4_mcp`
- Updated MCP registry metadata to use the current package version, accurate environment variables, and a production-ready description
- Standardized the project license on Apache-2.0 and added a top-level `LICENSE` file
- Added a release checklist so future version bumps, changelog entries, and public metadata stay in sync

### Added
- GitHub Actions smoke checks for builds, installs, imports, and console entrypoint metadata across Python 3.10-3.13
- An automated consistency checker that fails when stale `ga4_mcp_server` references or version drift appear in package-facing files

## [2.0.0] - 2025-11-09

### Changed
- Refactored the project from a single-module layout into the `ga4_mcp` package
- Added the supported launch paths `ga4-mcp-server` and `python -m ga4_mcp`
- Introduced schema discovery tools for searching dimensions and metrics by keyword or category

### Removed
- Removed the legacy `ga4_mcp_server.py` module and bundled static schema JSON files in favor of live property metadata

## [1.2.2] - 2025-09-20

### 🔧 Critical Bug Fix

#### Fixed
- **Issue #10: Multiple Filter Data Accuracy** - Fixed critical data accuracy issue where filtered queries returned incorrect user counts
  - **Root Cause**: When users applied filters, they received daily breakdowns instead of properly aggregated period totals
  - **Solution**: Improved aggregation logic to return deduplicated user counts matching GA4 browser interface
  - **Impact**: Multiple filters (3+) now return accurate data identical to GA4 browser results
  - **Verification**: Comprehensive testing with 3, 4, and 5 filter combinations across multiple date ranges

#### Added
- **Python 3.13 Support** - Added official support for Python 3.13.x
  - Tested and verified compatibility with latest Python version
  - Maintains full backward compatibility with Python 3.10-3.12

#### Technical Details
- **User Deduplication**: Fixed improper summation of daily user counts across time periods
- **Server-Side Aggregation**: Leverages GA4 API's proper aggregation when date dimension is not present
- **Filter Complexity**: Verified that filter complexity (3, 4, 5+ filters) doesn't affect accuracy
- **Browser Parity**: All filtered results now match GA4 browser interface exactly

### 📊 Verification Results
- ✅ 3 Filters (US+Desktop+Chrome): Accurate across all date ranges
- ✅ 4 Filters (+New York): Accurate across all date ranges  
- ✅ 5 Filters (+Windows): Accurate across all date ranges
- ✅ All results verified against GA4 browser interface

## [1.2.0] - 2025-01-24

### 🚀 Major Performance Enhancements

#### Added
- **Smart Data Volume Management**
  - Automatic row count estimation before data fetching
  - Interactive warning system for queries returning >2,500 rows
  - Specific optimization suggestions to reduce data volume
  - `estimate_only` parameter to get row counts without fetching data

- **Server-Side Processing Optimizations**
  - Intelligent server-side aggregation using GA4's `MetricAggregation.TOTAL`
  - Smart sorting with `OrderBy` parameters (recent dates first, highest values first)
  - Automatic aggregation detection for queries without date dimensions

- **Enhanced User Control Parameters**
  - `proceed_with_large_dataset` - Override warnings for large datasets
  - `limit` - Set maximum number of rows to return
  - `enable_aggregation` - Control server-side aggregation behavior
  - `estimate_only` - Get row estimates without data fetching

- **Response Metadata & Transparency**
  - Applied optimizations tracking in response metadata
  - Total vs returned row counts when limits are applied
  - Clear indicators when aggregation or sorting is applied

#### Changed
- Updated FastMCP dependency to `>=2.0.0` for better performance
- Enhanced `get_ga4_data` function with backward-compatible optimization parameters
- Improved error handling with graceful degradation when optimizations fail

#### Fixed
- **Context Window Crash Prevention** - Eliminates crashes from large datasets
- **Memory Usage Optimization** - Reduces memory footprint for large queries
- **API Rate Limit Management** - Better handling of GA4 API quotas

### 🔧 Technical Improvements
- Added helper functions `_get_smart_sorting()` and `_should_aggregate()`
- Enhanced response formatting with metadata for transparency
- Improved error messages and debugging information

### 📚 Documentation
- Added comprehensive optimization features section to README
- Updated usage examples with optimization scenarios
- Added troubleshooting guide for large dataset handling

## [1.0.11] - Previous Release
- Base functionality with 200+ GA4 dimensions and metrics
- Core MCP server implementation
- Basic data retrieval capabilities

---

### Migration Guide

**From v1.0.x to v1.2.0:**

No breaking changes! All existing queries will continue to work exactly as before. New optimization features are automatically enabled with sensible defaults.

**New Features You Can Use:**
```python
# Get row count estimate before fetching
get_ga4_data(dimensions=["city", "date"], estimate_only=True)

# Override warnings for large datasets
get_ga4_data(dimensions=["city", "date"], proceed_with_large_dataset=True)

# Set custom row limits
get_ga4_data(dimensions=["city"], limit=100)

# Disable automatic aggregation
get_ga4_data(dimensions=["month"], enable_aggregation=False)
```
