---
slug: /audit-content-decay-ga4-gsc-ai/
title: "Audit Content Decay in GA4 & GSC Using Claude or ChatGPT"
description: "Spot pages losing search clicks and engagement over time by comparing 90-day Search Console and GA4 windows inside Claude or ChatGPT."
group: playbooks
nav: "Content Decay Audit"
order: 3
---

# Audit Content Decay in GA4 & GSC Using Claude or ChatGPT

**Compare trailing `90` settled days against the prior `90` days in Search Console (`["page"]` and `["query", "page"]`) alongside GA4 Organic Search `engagementRate` and `keyEvents`.** Sorting decaying pages (`>= 100` prior impressions, `>= 25%` click drop) by historical conversions prioritizes refreshes that recover revenue rather than vanity clicks.

## How do I spot decaying URLs across 90-day windows?

Ask your agent to compare two equal 90-day windows by `page` (ending on the latest settled GSC date):

```text
Current window:  last 90 settled days
Prior window:    the 90 days immediately preceding it
Dimensions:      ["page"]
Metrics:         clicks, impressions, ctr, position
```

Filter to pages with at least `50` prior impressions and sort by **click loss** (`current_clicks - prior_clicks`) ascending.

## How do I separate CTR decay from rank loss?

For the top 10–15 decaying pages, pull **query × page** in Search Console to separate two different problems:

| Symptom in GSC | Meaning | Action |
|---|---|---|
| Position stayed flat (e.g., #4 → #4), CTR fell | SERP competition, AI Overviews, or stale year/version in `<title>` | Refresh title/description, add current examples, and re-verify claims |
| Position slipped (e.g., #4 → #11), impressions steady | Competitors published fresher or deeper guides | Expand with missing sub-questions, schema/tables, and internal links |
| Impressions collapsed across all queries | Demand shifted or a newer page cannibalized it | Check [keyword cannibalization](/find-keyword-cannibalization-gsc-claude/) and seasonality |

## How do I rank decaying pages by GA4 conversion value?

Pull GA4 `engagementRate`, `userEngagementDuration`, and `keyEvents` by `landingPage` for Organic Search across the same two 90-day windows (see [content performance](/skills/content-performance/)). Prioritize refreshing pages that **still convert well per session** when visitors land.

## Copy-paste prompt for Claude or ChatGPT

```text
Audit my site for content decay across Search Console and GA4 comparing the last 90 settled days to the prior 90 days:
1. In Search Console, find all pages with at least 100 prior-period impressions where clicks dropped by 25% or more.
2. For each decaying page, pull its top 5 queries in both periods to show whether rank fell or CTR fell at the same rank.
3. In GA4, pull Organic Search sessions, engagementRate, and keyEvents for those exact landingPage paths in both windows.
4. Rank the pages by expected recovery impact (prior conversions x click loss) and tell me the exact fix per page.
```

## FAQ

### Why use 90-day windows instead of 7-day comparisons for content decay?
7-day checks confuse weekday variance and holiday dips with decay; trailing 90 days vs prior 90 days isolates true multi-month ranking and CTR erosion.

### What should I update first when position stayed flat (#3) but CTR dropped?
Refresh `<title>`, H2 structure, opening Answer Capsule, and tabular benchmarks for the current year before rewriting the entire post.
