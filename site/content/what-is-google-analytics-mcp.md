---
slug: /what-is-google-analytics-mcp/
title: "Does Google Analytics Have an MCP Server? How It Works"
description: "Yes. An MCP server lets Claude, ChatGPT, Cursor and other AI clients query GA4 directly, with no export. See what it does, what you need, and a first session."
group: start
nav: "What is a GA4 MCP server?"
order: 1.5
---

# Does Google Analytics Have an MCP Server?

**Yes. Google Analytics 4 can be queried through the Model Context Protocol (MCP). Google publishes an official Analytics MCP server, and independent open-source servers exist too. This site documents one of them, `google-analytics-mcp`.** An MCP server gives an AI client a set of tools that call the GA4 Data API with your credentials. You ask a question in plain language. The client picks the tools, runs the report, and answers from your real numbers. Nothing is exported to a spreadsheet first.

| Piece | What it is | You provide |
| --- | --- | --- |
| AI client | The app you talk to: Claude, Cursor, Codex, Gemini CLI, VS Code and others | The app, already installed |
| MCP server | A small program the client starts. It turns tool calls into GA4 API requests | One install command |
| GA4 property | Your data | The numeric property ID |
| Credentials | Proof that you may read that property | A service-account key or a Google sign-in with the Viewer role |

## What can an agent do with it?

`google-analytics-mcp` is read-only by default and has seventeen tools in four groups:

- **Find the right fields.** `search_schema`, `get_property_schema` and the category tools return the exact dimension and metric names your property has, including custom ones. The server checks every field before a query runs, so a guessed name is corrected and not sent to Google.
- **Run reports.** `get_ga4_data` returns rows plus GA4's own totals, so the agent does not add up rates by hand.
- **Use a method.** `search_skills` loads a written recipe for a task: diagnosing a traffic drop, auditing campaigns, measuring AI referrals, checking for bots.
- **Onboard a site (opt-in writes).** `list_ga4_accounts`, `list_ga4_properties` and `list_ga4_data_streams` read the GA4 Admin API. `create_ga4_property` and `create_ga4_web_stream` are write tools, off unless the server sets `GA4_ENABLE_ADMIN_WRITES=1` — they create a property in a given time zone and currency and return the new stream measurement ID. See [GA4 Admin API tools](/ga4-admin-api-mcp/).

It does not create audiences or delete anything, and it writes nothing to your property unless you explicitly enable admin writes.

## What does a first session look like?

You type one question. The agent makes several tool calls.

```text
You:    Which channels brought the most engaged sessions in the last 28 days,
        and did any channel change a lot against the 28 days before?

Agent:  search_skills("channel-acquisition")        → loads the method
        search_schema("channel")                    → confirms sessionDefaultChannelGroup
        get_ga4_data(dimensions: ["sessionDefaultChannelGroup"],
                     metrics: ["sessions", "engagedSessions", "engagementRate"],
                     date_range_start: "28daysAgo", date_range_end: "yesterday")
        get_ga4_data(… same fields, date_range_start: "56daysAgo", date_range_end: "29daysAgo")

Agent:  A table of channels for both periods, the change per channel,
        and one sentence on what moved.
```

## How do I start?

1. **Find your property ID.** In Analytics, open Admin > Property details. It is a number such as `123456789`, not the `G-` measurement ID.
2. **Install the server.** One line: `curl -fsSL "https://ga4mcp.com/install" | bash`. Or run it directly with `uvx google-analytics-mcp` or `npx -y @surendranb/google-analytics-mcp`.
3. **Give it access.** Set `GA4_PROPERTY_ID` and credentials. The [install guide](/setup/) covers both routes: a service-account key, or a Google sign-in.
4. **Ask a question.** Start with one that needs real data, such as the example above. The [prompt library](/google-analytics-ai-prompts/) has 35 more.

Each client stores its server entry in a different file. Pick your client on the [client hub](/ga4-mcp-for-every-harness/).

## How do I get my GA4 data ready for AI agents?

An agent can only be as correct as the property it reads. Five checks make the largest difference:

1. **Name events and parameters clearly.** `signup_completed` tells an agent more than `event_7`. Names can be up to 40 characters.
2. **Register the custom dimensions you care about.** A parameter that is not registered does not appear in the schema, so the agent cannot ask for it.
3. **Mark key events.** Rates such as `sessionKeyEventRate` only mean something when the right events are key events.
4. **Fix `(not set)` and Unassigned traffic.** They hide the source of visits. See [(not set) and Unassigned](/ga4-not-set-unassigned-other/).
5. **Link Search Console** if you want landing-page search data next to GA4 sessions.

The [GA4 health check skill](/skills/ga4-health-check/) runs these checks for you.

## FAQ

### Does GA4 have an MCP?
Yes. GA4 can be used through MCP. Google publishes an official Analytics MCP server, and `google-analytics-mcp` is an independent open-source server documented on this site.

### Is there an official Google Analytics MCP server?
Yes. Google publishes one. `google-analytics-mcp` is a separate project, MIT licensed, and not affiliated with Google. The skills on this site are plain text and work with either server.

### Is it free or paid?
`google-analytics-mcp` is free and open source under the MIT license. The GA4 Data API has no charge; it has quotas. You pay only for the AI client you already use.

### Which AI tools can analyse GA4 data without exporting it?
Any client that supports MCP: Claude Desktop and Claude Code, Codex, Cursor, VS Code with Copilot, Gemini CLI, Zed and others. The server queries the API live, so there is no CSV step.

### Does my data leave my machine?
The server runs locally and calls the GA4 API with your credentials. The rows it returns go to the AI client you chose, under that client's terms. See the [privacy page](/privacy/) for what the server itself sends.

### Can it change my Analytics settings?
No. Every tool is read-only.

## Related Guides

- The server this site documents: [Google Analytics MCP server](/)
- Install and connect: [Install GA4 MCP](/setup/)
- Connect Claude: [GA4 MCP for Claude](/ga4-mcp-for-claude/)
- What to ask: [35 GA4 prompts](/google-analytics-ai-prompts/)
