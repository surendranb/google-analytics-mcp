---
slug: /gsc-brand-vs-nonbrand-faq-keywords-claude/
title: "Audit GSC Brand vs Non-Brand & FAQ Queries in AI"
description: "Split branded vs generic SEO clicks, extract FAQ topic queries per URL, and handle Search Console 3-day data lag in Claude or ChatGPT."
group: playbooks
nav: "Brand vs Non-Brand GSC"
order: 17
---

# Audit Brand vs Non-Brand Queries, FAQ Topics & GSC Lag

Look inside real Search Console MCP logs and three patterns dominate SEO teams' daily usage:
1. **Freshness checks** (*"check whether Nov 1 data is published"*, *"latest available day"*) — Search Console data settles 2 to 3 days behind GA4.
2. **Secondary keywords & FAQ mining** (*"top queries per page for secondary keywords and FAQ topics"*).
3. **Brand vs non-brand split** (*"Search Console organic clicks to homepage (brand proxy)"* vs non-brand product/article growth).

## Handle Search Console's 2–3 Day Data Lag Automatically

Never hardcode `yesterday` in GSC prompts or compare partial recent days against settled earlier weeks:

```text
Prompt instruction:
"First query Search Console daily totals (date dimension) for the last 10 days to find the newest date with full impressions/clicks (usually 2 to 3 days ago). Use that latest settled date as the end date for all period comparisons."
```

## Split Brand vs Non-Brand Queries cleanly

In Search Console MCP, use query regex or string exclusion filters matching your brand name and common misspellings:

- **Branded bucket:** queries matching `(yourbrand|your brand|yourdomain)`.
- **Non-branded bucket:** exclude the brand regex (`notContains` / `excludingRegex`), revealing true net-new discovery demand.

## Extract Secondary Keywords & FAQ Candidates per Page

Ask Claude or ChatGPT to inspect individual URLs with rising impressions (`position 6–20`) and pull question-style queries (`how`, `what`, `why`, `vs`, `error`, `can you`, `fix`):

```text
Using my Search Console MCP server up to the latest settled date:
1. Separate the last 28 settled days into Brand vs Non-Brand query buckets using regex on our brand name. Compare clicks, impressions, CTR, and position vs the prior 28 days.
2. For my top 10 non-brand landing pages, pull the top 25 queries per URL that do not appear verbatim in the current page H1/title, and group question/comparison queries into FAQ and H2 suggestions.
```

## Related Guides

- Combining GSC non-brand pages with GA4 conversions: [GA4 + Search Console Workflow](/ga4-and-search-console-with-claude/).
- Fixing multiple URLs competing for one non-brand keyword: [Keyword Cannibalization Audit](/find-keyword-cannibalization-gsc-claude/).
- Why GSC metrics 400 inside GA4 Data API: [Fix `organicGoogleSearch` 400 Error](/ga4-search-console-fields-error/).
