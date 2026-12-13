---
slug: /compare-chatgpt-vs-google-search-ga4/
title: "Compare ChatGPT vs Google Search Traffic in GA4 with AI"
description: "Compare conversion rates, bounce rate, and engagement of ChatGPT, Perplexity, and Claude visitors against Google Organic in GA4 using Claude or ChatGPT."
group: playbooks
nav: "ChatGPT vs Google in GA4"
order: 4
---

# Compare ChatGPT vs Google Search Traffic in GA4 with AI

AI assistants now send measurable referral traffic—especially on documentation, developer tools, and live directories. The real question is not raw session count, but whether visitors arriving from **ChatGPT, Perplexity, and Claude** engage longer and trigger more `keyEvents` than visitors from **Google Organic**.

## Step 1 — Pull AI sources vs. Google Organic side by side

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

## Step 2 — Compare which landing pages each channel enters

Visitors from Google Search often enter deep how-to posts, while ChatGPT and Perplexity citations frequently land on pricing, comparisons, or structured product pages. Pull `sessionSource` × `landingPage` to see which URLs ChatGPT sends converting visitors to versus Google.

## Step 3 — Check whether "Direct" is hiding untagged AI visits

Some mobile apps and desktop AI clients strip the HTTP `Referer` header, placing AI-driven clicks into `(direct) / (none)`. If a specific deep URL suddenly spikes in Direct traffic with high engagement right after a model update, check your edge logs for `ChatGPT-User` or `Claude-User` fetches on that exact path.

## Copy-paste prompt for Claude or ChatGPT

```text
Compare visitors arriving from AI assistants (chatgpt.com, chat.openai.com, perplexity.ai, claude.ai, gemini.google.com) against google / organic over the last 60 days:
1. Show sessions, engagedSessions, engagementRate, average engagement seconds per session, and keyEvents per session for each source.
2. List the top 10 landingPage paths for AI assistant traffic vs the top 10 for google / organic.
3. Highlight which pages convert better from AI citations than from Google Search.
```

See also the [Track ChatGPT & Perplexity in GA4 skill](/skills/ai-referral-analysis/) for the full source regex table.
