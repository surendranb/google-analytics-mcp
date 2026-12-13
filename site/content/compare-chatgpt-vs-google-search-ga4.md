---
slug: /compare-chatgpt-vs-google-search-ga4/
title: "Compare ChatGPT vs Google Search Traffic in GA4 with AI"
description: "Compare conversion rates, bounce rate, and engagement of ChatGPT, Perplexity, and Claude visitors against Google Organic in GA4 using Claude or ChatGPT."
group: playbooks
nav: "ChatGPT vs Google in GA4"
order: 4
---

# Compare ChatGPT vs Google Search Traffic in GA4 with AI

**Query `sessionSource` and `sessionMedium` directly with regex matching `^google$|chatgpt\.com|chat\.openai\.com|perplexity\.ai|claude\.ai|gemini\.google\.com` and compare `engagedSessions / sessions`, seconds per session (`userEngagementDuration / sessions`), and `keyEvents / sessions`.** Filtering `sessionSource` avoids GA4's `AI Assistant` channel classification gaps where assistant links land in `Referral` or strip `Referer` into `Direct`.

| Source Signal | Where GA4 Puts It | Key Quality Metric | Diagnostic Note |
| --- | --- | --- | --- |
| `chatgpt.com` / `chat.openai.com` | `Referral` or `AI Assistant` | `keyEvents / sessions` | High-intent deep-link citations |
| `perplexity.ai` / `claude.ai` | `Referral` or `AI Assistant` | `userEngagementDuration / sessions` | Technical docs & product comparisons |
| `google` / `organic` | `Organic Search` | `engagementRate`, `keyEvents` | Volume baseline across brand/non-brand |

## How do I pull AI referral sources vs. Google Organic side by side?

GA4 assigns some AI referrals to `AI Assistant`, while others land in `Referral` or `Organic Search`. Query `sessionSource` explicitly instead of relying only on `sessionDefaultChannelGroup`:

```text
dimensions: ["sessionSource", "sessionMedium"]
metrics: ["sessions", "engagedSessions", "engagementRate", "userEngagementDuration", "keyEvents"]
dimension_filter: {
  "filter": {
    "fieldName": "sessionSource",
    "stringFilter": {
      "matchType": "PARTIAL_REGEXP",
      "value": "^google$|chatgpt\\.com|chat\\.openai\\.com|perplexity\\.ai|claude\\.ai|gemini\\.google\\.com|copilot\\.microsoft\\.com"
    }
  }
}
date_range: last 30–90 days
```

Calculate three comparison ratios from the totals block:
- **Engaged share:** `engagedSessions / sessions`
- **Engagement per session:** `userEngagementDuration / sessions` (seconds)
- **Key-event conversion rate:** `keyEvents / sessions`

## How do I see which landing pages AI citations favor over Google?

Visitors from Google Search often enter deep how-to posts, while ChatGPT and Perplexity citations frequently land on pricing, comparisons, or structured product pages. Pull `sessionSource` × `landingPage` to see which URLs ChatGPT sends converting visitors to versus Google.

## Does untagged Direct traffic hide AI assistant clicks?

Some mobile apps and desktop AI clients strip the HTTP `Referer` header, placing AI-driven clicks into `(direct) / (none)`. If a specific deep URL suddenly spikes in Direct traffic with high engagement right after a model update, check your edge logs for `ChatGPT-User` or `Claude-User` fetches on that exact path.

## Copy-paste prompt for Claude or ChatGPT

```text
Compare visitors arriving from AI assistants (chatgpt.com, chat.openai.com, perplexity.ai, claude.ai, gemini.google.com) against google / organic over the last 60 days:
1. Show sessions, engagedSessions, engagementRate, average engagement seconds per session, and keyEvents per session for each source.
2. List the top 10 landingPage paths for AI assistant traffic vs the top 10 for google / organic.
3. Highlight which pages convert better from AI citations than from Google Search.
```

See also the [Track ChatGPT & Perplexity in GA4 skill](/skills/ai-referral-analysis/) for the full source regex table.

## FAQ

### Why do ChatGPT referrals show up in `Referral` instead of `AI Assistant` in older GA4 properties?
GA4 channel grouping updates lag or exclude emerging assistant subdomains; regex-filtering `sessionSource` catches all domains consistently.

### How can I check AI traffic when users copy a link from an app that strips `Referer`?
Track deep-page Direct spikes (`(direct) / (none)`) alongside server/edge logs for `ChatGPT-User`, `OAI-SearchBot`, and `Claude-User` retrieval hits.
