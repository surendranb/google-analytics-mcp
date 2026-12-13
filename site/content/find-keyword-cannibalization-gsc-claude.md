---
slug: /find-keyword-cannibalization-gsc-claude/
title: "Find GSC Keyword Cannibalization with Claude & ChatGPT"
description: "Use Claude or ChatGPT with Search Console MCP to find queries split across multiple URLs, identify position dilution, and pick one canonical winner."
group: playbooks
nav: "Keyword Cannibalization"
order: 2
---

# Find GSC Keyword Cannibalization with Claude & ChatGPT

Keyword cannibalization happens when two or more URLs on your domain compete for the same search query, splitting impressions and clicks so neither page breaks into the top three.

You do not need a paid SEO crawler to find it. With [`google-search-console-mcp`](https://gsc.builditwithai.xyz) (or a Search Console CSV export) in Claude or ChatGPT, one two-dimension query surfaces every split keyword on your property.

## Why single-dimension exports miss it

Looking at **Queries** alone hides which URL ranked. Looking at **Pages** alone hides which keywords overlapped. You need the **query × page** matrix over at least 28–90 settled days.

## Step 1 — Pull the query × page matrix

Ask your agent to pull Search Analytics grouped by `["query", "page"]`:

```text
dimensions: ["query", "page"]
date_range: last 28 to 90 settled days
row_limit: 1000
filter: impressions >= 20
```

Look for queries appearing on **2+ distinct URLs** where:
- Both URLs hold impressions > 10% of the query's total
- Positions bounce between two pages (e.g., `/setup/` at position 68 while `/` sits at position 11 for `"ga4 mcp"`)
- A blog post outranks your intended product or landing page

## Step 2 — Check whether the split actually hurts conversions in GA4

Before merging or redirecting a competing URL, cross-check GA4 ([combined GA4 + GSC workflow](/ga4-and-search-console-with-claude/)):

```text
dimensions: ["landingPage"]
metrics: ["sessions", "engagementRate", "keyEvents"]
dimension_filter: Organic Search + landingPage IN [competing URLs]
```

Sometimes two URLs serve **genuinely different intents** (for example, a setup guide vs. a pricing/comparison page). Only consolidate when both pages answer the same question and neither holds top-3 rank.

## Copy-paste prompt for Claude or ChatGPT

```text
Using Search Console data for the last 60 settled days:
1. Pull query x page rows (minimum 15 impressions).
2. Group by query and keep only queries appearing on 2 or more distinct URLs where the secondary URL takes at least 15% of impressions.
3. Exclude trailing-slash or http/https duplicates (flag those separately as canonical hygiene).
4. For each cannibalized query, show each URL's clicks, impressions, CTR, and average position, and recommend which URL should be the canonical target and what to merge or 301-redirect.
```

## Resolution rules

1. **Same intent, thin sibling:** Merge the useful sections into the stronger URL and `301` redirect the weaker sibling.
2. **Different intents colliding on one head term:** Sharpen `<title>`, `<h1>`, and internal anchor text on the secondary page so it targets its specific modifier (`"for Claude"`, `"403 error"`, `"filter JSON"`) instead of the bare head term.
3. **Homepage vs. subpage collision:** Check internal links first—if your homepage repeats the subpage's exact phrase five times, Google often ranks the homepage instead.
