---
slug: /gsc-ai-search-ctr-audit-claude/
title: "Diagnose Search Console CTR Drops with Claude & ChatGPT"
description: "Tell the difference between real ranking losses and impression-dilution CTR drops in Google Search Console using Claude or ChatGPT."
group: playbooks
nav: "GSC CTR & Rank Diagnosis"
order: 8
---

# Diagnose Search Console CTR Drops with Claude & ChatGPT

One of the most common misreads in Google Search Console happens when **impressions surge**, **average CTR drops**, and the **average position line slides down** at the exact same time.

Without splitting existing pages from newly indexed pages, it looks like rankings collapsed—when in reality, newly indexed deep URLs entering on pages 3–5 simply diluted the averages.

Use Claude or ChatGPT with [`google-search-console-mcp`](https://gsc.builditwithai.xyz) to decompose any Search Console move cleanly.

## Step 1 — Separate existing pages from newly indexed pages

Compare two equal settled 28-day windows by `page` (remember GSC data lags 2–3 days, so exclude unsettled trailing days):

1. **New pages (`prior_impressions == 0`):** Sum their clicks, impressions, and weighted position. On growing sites, newly indexed pages on pages 3–6 often create 40%–95% of new impressions at `<1.5%` CTR.
2. **Existing pages (`prior_impressions > 0`):** Check whether your established URLs actually gained or lost clicks and position.

## Step 2 — Check rank buckets (`1–3`, `4–10`, `11–20`, `21+`)

Ask the agent to bucket all queries in both periods by average position:
- **Position `1–3`:** Real money band. If CTR drops here, suspect SERP layout shifts (AI Overviews, ads, official docs) or a weak `<title>`/`<meta description>`.
- **Position `4–10`:** Page-1 striking distance. Small title/entity improvements or internal links often unlock 2–4× clicks.
- **Position `11–20`:** Page-2 candidates already showing intent match.
- **Position `21+`:** Discovery noise—impressions here drop site-wide CTR without hurting real traffic.

## Step 3 — Isolate branded vs. non-branded queries

Never evaluate overall CTR across branded and non-branded queries mixed together. Filter your brand terms out first so you can see whether non-branded discovery is genuinely improving.

## Copy-paste prompt for Claude or ChatGPT

```text
Decompose my Search Console performance comparing the last 28 settled days vs the prior 28 days:
1. Split Pages into (a) pages that already had impressions in the prior period vs (b) newly appearing pages (prior impressions = 0). Show clicks, impressions, CTR, and weighted position for each group.
2. Bucket Queries into positions 1-3, 4-10, 11-20, and 21+ for both periods.
3. Highlight the top 10 queries that lost clicks despite holding roughly the same rank, and the top 10 page-2 queries (pos 8-20) with the highest impressions.
```
