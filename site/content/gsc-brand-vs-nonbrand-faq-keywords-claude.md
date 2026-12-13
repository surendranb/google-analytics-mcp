---
slug: /gsc-brand-vs-nonbrand-faq-keywords-claude/
title: "Audit GSC Brand vs Non-Brand & FAQ Queries in AI"
description: "Split branded vs generic SEO clicks, extract FAQ topic queries per URL, and handle Search Console 3-day data lag in Claude or ChatGPT."
group: playbooks
nav: "Brand vs Non-Brand GSC"
order: 17
---

# Audit Brand vs Non-Brand Queries, FAQ Topics & GSC Lag

**Anchor every Search Console prompt to the latest settled date (`2–3` days behind GA4 `yesterday`), split branded vs generic search traffic via regex exclusion on your brand terms, and mine position `6–20` question queries (`how`, `what`, `why`, `vs`) per page for FAQ and H2 gaps.** Discovering settled dates first prevents agents from looping on unpublished yesterday dates.

| GSC Workflow | Query / Filter Rule | Target Window | Actionable Output |
| --- | --- | --- | --- |
| Freshness check | `dimensions: ["date"]` over last 10 days | Newest non-zero settled day | Avoids incomplete-day skew & polling errors |
| Brand vs Non-Brand | Regex `(brand\|brand name)` vs negated regex | `28` settled days WoW / MoM | Separates brand demand from organic discovery |
| Secondary & FAQ mining | `page` + `query` filter (`position` `6–20`) | `28`–`90` settled days | Feeds missing H2s & `FAQPage` sections |

## How do I prevent agents from polling unpublished Search Console days?

Never hardcode `yesterday` in GSC prompts or compare partial recent days against settled earlier weeks:

```text
Prompt instruction:
"First query Search Console daily totals (date dimension) for the last 10 days to find the newest date with full impressions/clicks (usually 2 to 3 days ago). Use that latest settled date as the end date for all period comparisons."
```

## How do I split Brand vs Non-Brand Search Console queries?

In Search Console MCP, use query regex or string exclusion filters matching your brand name and common misspellings:

- **Branded bucket:** queries matching `(yourbrand|your brand|yourdomain)`.
- **Non-branded bucket:** exclude the brand regex (`notContains` / `excludingRegex`), revealing true net-new discovery demand.

## How do I extract secondary keywords and FAQ candidates per URL?

Ask Claude or ChatGPT to inspect individual URLs with rising impressions (`position 6–20`) and pull question-style queries (`how`, `what`, `why`, `vs`, `error`, `can you`, `fix`):

```text
Using my Search Console MCP server up to the latest settled date:
1. Separate the last 28 settled days into Brand vs Non-Brand query buckets using regex on our brand name. Compare clicks, impressions, CTR, and position vs the prior 28 days.
2. For my top 10 non-brand landing pages, pull the top 25 queries per URL that do not appear verbatim in the current page H1/title, and group question/comparison queries into FAQ and H2 suggestions.
```

## FAQ

### How many days does Google Search Console lag behind GA4?
Search Console clicks and impressions typically settle `48` to `72` hours behind real time, whereas GA4 settles complete prior days by `yesterday`.

### Why isolate Brand vs Non-Brand clicks?
Brand traffic moves with offline/PR/social awareness, while Non-Brand clicks measure true SEO competitiveness on category and how-to intent queries.

## Related Guides

- Combining GSC non-brand pages with GA4 conversions: [GA4 + Search Console Workflow](/ga4-and-search-console-with-claude/).
- Fixing multiple URLs competing for one non-brand keyword: [Keyword Cannibalization Audit](/find-keyword-cannibalization-gsc-claude/).
- Why GSC metrics 400 inside GA4 Data API: [Fix `organicGoogleSearch` 400 Error](/ga4-search-console-fields-error/).
