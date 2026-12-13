---
slug: /find-keyword-cannibalization-gsc-claude/
title: "Find GSC Keyword Cannibalization with Claude & ChatGPT"
description: "Use Claude or ChatGPT with Search Console MCP to find queries split across multiple URLs, identify position dilution, and pick one canonical winner."
group: playbooks
nav: "Keyword Cannibalization"
order: 2
---

# Find GSC Keyword Cannibalization with Claude & ChatGPT

**Pull a two-dimension `["query", "page"]` export from Google Search Console over `28–90` settled days (filtering `impressions >= 20`) and isolate queries appearing on `2+` distinct URLs where a secondary URL steals `>15%` of impressions.** Cross-checking competing URLs against GA4 `engagementRate` and `keyEvents` identifies which page to keep canonical and which to consolidate via `301`.

| Overlap Pattern | Signal in Search Console | Resolution |
| --- | --- | --- |
| Thin sibling covering identical topic | Two posts oscillate between positions `#9` and `#24` | Merge sections into stronger URL and `301` redirect sibling |
| Trailing slash / protocol split | `example.com/a` and `example.com/a/` both split clicks | Normalize canonical link tags and internal anchors |
| Homepage stealing subpage queries | `/` takes impressions intended for dedicated subpage | Sharpen `<title>` and H1/anchor phrasing on dedicated URL |

## Why single-dimension exports miss it

Looking at **Queries** alone hides which URL ranked. Looking at **Pages** alone hides which keywords overlapped. You need the **query × page** matrix over at least 28–90 settled days.

## How do I pull the query × page overlap matrix?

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

## How do I pick the winning URL using GA4 conversions?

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

## FAQ

### Should I merge two pages ranking #2 and #4 for different modifiers?
Keep both URLs separate when each satisfies distinct search intent (for example setup instructions vs troubleshooting); consolidate only when pages duplicate the same core question.

### How many days of Search Console data reveal real keyword cannibalization?
Use `28` to `90` settled days (`impressions >= 15`) so daily ranking fluctuations do not look like permanent splits.
