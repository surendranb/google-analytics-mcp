---
slug: /ga4-ai-assistant-channel/
title: "GA4 AI Assistant Channel: How ChatGPT Traffic Is Classified"
description: "GA4 has a default AI Assistant channel with the medium ai-assistant. See the rule, what it excludes, Google's regex for a custom channel group, and the query."
group: knowledge
nav: "AI Assistant channel"
order: 1
---

# GA4 AI Assistant Channel: How ChatGPT, Gemini and Perplexity Traffic Is Classified

**GA4 has a default channel named "AI Assistant". When a visit's referrer matches Google's list of AI assistants, GA4 sets the medium to `ai-assistant`, sets the campaign to `(ai-assistant)`, and puts the session in that channel.** Google added it on 13 May 2026. Before that date the same visits sat in Referral.

| Field | Value for an assistant visit | API name |
| --- | --- | --- |
| Channel group | `AI Assistant` | `sessionDefaultChannelGroup`, `sessionPrimaryChannelGroup` |
| Medium | `ai-assistant` | `sessionMedium` |
| Source | The assistant's domain, for example `chatgpt.com`, `gemini.google.com`, `perplexity.ai` | `sessionSource` |
| Campaign | `(ai-assistant)` | `sessionCampaignName` |

## What does the channel include and exclude?

Google describes it as the channel for users who arrive "from sources like ChatGPT, Gemini, Deepseek, Copilot, or Grok". It **excludes Google's AI Overviews and AI Mode**. Clicks from those features are Google Search clicks and stay in Organic Search. Search Console reports them in its generative AI performance report.

Google does not publish the full referrer list. Check which sources your own property received:

```json
{
  "dimensions": ["sessionSource"],
  "metrics": ["sessions", "engagedSessions", "keyEvents"],
  "date_range_start": "90daysAgo",
  "date_range_end": "yesterday",
  "dimension_filter": {
    "filter": {
      "fieldName": "sessionMedium",
      "stringFilter": { "matchType": "EXACT", "value": "ai-assistant" }
    }
  }
}
```

## How do I see assistant traffic before 13 May 2026?

Filter by source, because the medium was `referral` then. This is also the way to catch an assistant that Google's list does not cover yet.

```text
Show sessions and engagedSessions by month and sessionSourceMedium for the last 12 months, for sources that contain chatgpt, openai, perplexity, claude, gemini, copilot, deepseek or grok. Mark the rows before and after 13 May 2026 so I can see the medium change from referral to ai-assistant.
```

When you build a trend across that date, add the two periods together. Do not read the change of medium as growth.

## Do I still need a custom channel group?

Use one when you want a definition you control, or one that reaches back in time. Custom channel groups apply to reports retroactively. Google's help page gives this example for a channel named "AI assistants":

```text
^.*ai|.*\.openai.*|.*chatgpt.*|.*gemini.*|.*gpt.*|.*copilot.*|.*perplexity.*|.*google.*bard.*|.*bard.*google.*|.*bard.*|.*.*gemini.*google.*$
```

Steps in GA4: Admin > Data display > Channel groups > create a group > add a channel > set a condition that matches this regex > move the channel above Referral. Google notes that you should update the regex when assistants or their URLs change.

Two cautions. The pattern has no `claude` token; it matches `claude.ai` only through the leading `^.*ai`. That same leading pattern can match unrelated sources that end in "ai". Test it against your own source list before you trust the total.

## Why is some assistant traffic still in Direct?

GA4 needs a referrer to classify a visit. When a click arrives without one, GA4 has nothing to match and files the session under Direct. Links opened from a desktop or mobile app, and links copied from an answer and pasted into a browser, often arrive that way. A rise in Direct sessions that land on deep pages, in step with a rise in AI Assistant sessions, is a sign of this.

## FAQ

### What regex matches ChatGPT, Perplexity, Gemini, Claude and Copilot sources in GA4?
For the default channel you do not need one: filter `sessionMedium` exactly equal to `ai-assistant`. For a custom channel group, start from Google's published pattern above and add `.*claude.*` explicitly.

### Does the AI Assistant channel include AI Overviews?
No. Google states that the channel excludes AI Overviews and AI Mode. Those clicks are counted as Organic Search.

### How do I check Perplexity referral traffic only?
Filter `sessionSource` to values that contain `perplexity`. Use the source, not the channel, when you want one assistant.

### Is the channel retroactive?
The default channel applies from its release. Data before 13 May 2026 keeps its old classification. A custom channel group is retroactive.

## Related Guides

- Run the full analysis: [AI referral analysis skill](/skills/ai-referral-analysis/)
- Compare assistants with search: [ChatGPT vs Google Search in GA4](/compare-chatgpt-vs-google-search-ga4/)
- Crawlers GA4 cannot see: [Why GPTBot is not in GA4](/ai-crawlers-not-in-ga4/)

Sources: Google Analytics Help, "Default channel group", "What's new" (13 May 2026) and "Custom channel groups", checked 19 Dec 2026.
