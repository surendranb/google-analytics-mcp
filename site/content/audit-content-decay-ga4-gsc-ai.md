---
slug: /audit-content-decay-ga4-gsc-ai/
title: "Audit Content Decay in GA4 & GSC Using Claude or ChatGPT"
description: "Spot pages losing search clicks and engagement over time by comparing 90-day Search Console and GA4 windows inside Claude or ChatGPT."
group: playbooks
nav: "Content Decay Audit"
order: 3
---

# Audit Content Decay in GA4 & GSC Using Claude or ChatGPT

Content decay is a gradual slide in search clicks and organic sessions on pages that used to perform—caused by newer competitors, outdated screenshots or API versions, or shifting SERP layouts. Short 7-day comparisons miss it because the drop happens slowly across months.

Use Claude or ChatGPT connected to Search Console MCP and GA4 MCP to compare **trailing 90 days vs. prior 90 days** across every landing page.

## Step 1 — Pull 90-day vs. prior-90-day Search Console deltas

Ask your agent to compare two equal 90-day windows by `page` (ending on the latest settled GSC date):

```text
Current window:  last 90 settled days
Prior window:    the 90 days immediately preceding it
Dimensions:      ["page"]
Metrics:         clicks, impressions, ctr, position
```

Filter to pages with at least `50` prior impressions and sort by **click loss** (`current_clicks - prior_clicks`) ascending.

## Step 2 — Diagnose why each decaying page slipped

For the top 10–15 decaying pages, pull **query × page** in Search Console to separate two different problems:

| Symptom in GSC | Meaning | Action |
|---|---|---|
| Position stayed flat (e.g., #4 → #4), CTR fell | SERP competition, AI Overviews, or stale year/version in `<title>` | Refresh title/description, add current examples, and re-verify claims |
| Position slipped (e.g., #4 → #11), impressions steady | Competitors published fresher or deeper guides | Expand with missing sub-questions, schema/tables, and internal links |
| Impressions collapsed across all queries | Demand shifted or a newer page cannibalized it | Check [keyword cannibalization](/find-keyword-cannibalization-gsc-claude/) and seasonality |

## Step 3 — Verify post-click quality in GA4

Pull GA4 `engagementRate`, `userEngagementDuration`, and `keyEvents` by `landingPage` for Organic Search across the same two 90-day windows (see [content performance](/skills/content-performance/)). Prioritize refreshing pages that **still convert well per session** when visitors land.

## Copy-paste prompt for Claude or ChatGPT

```text
Audit my site for content decay across Search Console and GA4 comparing the last 90 settled days to the prior 90 days:
1. In Search Console, find all pages with at least 100 prior-period impressions where clicks dropped by 25% or more.
2. For each decaying page, pull its top 5 queries in both periods to show whether rank fell or CTR fell at the same rank.
3. In GA4, pull Organic Search sessions, engagementRate, and keyEvents for those exact landingPage paths in both windows.
4. Rank the pages by expected recovery impact (prior conversions x click loss) and tell me the exact fix per page.
```
