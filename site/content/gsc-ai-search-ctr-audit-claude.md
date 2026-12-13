---
slug: /gsc-ai-search-ctr-audit-claude/
title: "Diagnose Search Console CTR Drops with Claude & ChatGPT"
description: "Tell the difference between real ranking losses and impression-dilution CTR drops in Google Search Console using Claude or ChatGPT."
group: playbooks
nav: "GSC CTR & Rank Diagnosis"
order: 8
---

# Diagnose Search Console CTR Drops with Claude & ChatGPT

**Split Google Search Console pages into existing URLs (`prior_impressions > 0`) vs newly indexed URLs (`prior_impressions == 0`) across matched `28`-day settled windows, then bucket queries into positions `1–3`, `4–10`, `11–20`, and `21+`.** Newly indexed deep URLs entering on pages 3–5 flood low-CTR (`<1.5%`) impressions, mimicking a false ranking collapse across blended averages.

| Pattern Across 28d Windows | Underlying Mechanism | Fix |
| --- | --- | --- |
| New URLs created `40%–95%` of new impressions (`<1.5%` CTR) | Healthy indexation expansion (no ranking drop) | Ignore blended CTR drop; promote position `11–20` winners |
| Existing URLs at Pos `1–3` lost `>25%` CTR with flat rank | SERP layout shift (AI Overviews, ads) or weak title | Rewrite `<title>`, add Answer Capsule & FAQ schema |
| Both branded and non-branded positions fell together | Competitor leap or site-wide crawl/canonical issue | Check canonicals, indexing queue & content freshness |

## How do I separate existing pages from newly indexed pages?

Compare two equal settled 28-day windows by `page` (remember GSC data lags 2–3 days, so exclude unsettled trailing days):

1. **New pages (`prior_impressions == 0`):** Sum their clicks, impressions, and weighted position. On growing sites, newly indexed pages on pages 3–6 often create 40%–95% of new impressions at `<1.5%` CTR.
2. **Existing pages (`prior_impressions > 0`):** Check whether your established URLs actually gained or lost clicks and position.

## How should I evaluate rank buckets (`1–3`, `4–10`, `11–20`, `21+`)?

Ask the agent to bucket all queries in both periods by average position:
- **Position `1–3`:** Real money band. If CTR drops here, suspect SERP layout shifts (AI Overviews, ads, official docs) or a weak `<title>`/`<meta description>`.
- **Position `4–10`:** Page-1 striking distance. Small title/entity improvements or internal links often unlock 2–4× clicks.
- **Position `11–20`:** Page-2 candidates already showing intent match.
- **Position `21+`:** Discovery noise—impressions here drop site-wide CTR without hurting real traffic.

## Why must Brand vs Non-Brand CTR be separated?

Never evaluate overall CTR across branded and non-branded queries mixed together. Filter your brand terms out first so you can see whether non-branded discovery is genuinely improving.

## Copy-paste prompt for Claude or ChatGPT

```text
Decompose my Search Console performance comparing the last 28 settled days vs the prior 28 days:
1. Split Pages into (a) pages that already had impressions in the prior period vs (b) newly appearing pages (prior impressions = 0). Show clicks, impressions, CTR, and weighted position for each group.
2. Bucket Queries into positions 1-3, 4-10, 11-20, and 21+ for both periods.
3. Highlight the top 10 queries that lost clicks despite holding roughly the same rank, and the top 10 page-2 queries (pos 8-20) with the highest impressions.
```

## FAQ

### Why did my site-wide GSC average position drop from 14 to 35 when impressions tripled?
Google started testing newly published or deeper URLs on search pages 3–5 (`position 25–50`); weighting those new high-volume impressions drags the property average down even if top-5 pages never moved.

### Does a CTR drop caused by Google AI Overviews mean my page lost rank?
Keep checking `position` alongside `clicks`: if rank stays `1–3` while CTR drops sharply, your snippet needs sharper entity/Answer-Capsule signals or tighter `<title>` differentiation ([Content Decay Audit](/audit-content-decay-ga4-gsc-ai/)).
