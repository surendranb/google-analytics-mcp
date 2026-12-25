---
slug: /ai-crawlers-not-in-ga4/
title: "Why GPTBot and AI Crawlers Do Not Show Up in GA4"
description: "GA4 counts browsers that run your tag. GPTBot, ClaudeBot and PerplexityBot fetch HTML and do not. See where AI crawler activity is recorded instead."
group: knowledge
nav: "AI crawlers vs GA4"
order: 3
---

# Why GPTBot and AI Crawlers Do Not Show Up in GA4

**GA4 records an event only when a browser loads your page and runs the Google tag. AI crawlers such as GPTBot, ClaudeBot and PerplexityBot request the HTML and do not run JavaScript, so they never create a GA4 event.** AI activity reaches your site in two separate ways, and only one of them is visible in GA4.

| What happens | Example user agents | Runs your GA4 tag? | Where you can see it |
| --- | --- | --- | --- |
| A crawler builds a search or training index | `GPTBot`, `OAI-SearchBot`, `ClaudeBot`, `PerplexityBot`, `Google-Extended` | No | Server or CDN logs |
| An assistant fetches a page to answer one user's question | `ChatGPT-User`, `Claude-User`, `Perplexity-User` | No | Server or CDN logs |
| A person clicks a link inside an AI answer | A normal browser | Yes | GA4, in the [AI Assistant channel](/ga4-ai-assistant-channel/) |

## So what does GA4 show for AI?

Only the third row: human visits that arrive from an assistant. GA4 classifies them under the **AI Assistant** default channel when the referrer matches Google's list of assistants. The crawl and the live fetch are invisible to GA4 by design.

This matters when you read the numbers. A page can be fetched by an assistant hundreds of times and receive only a few GA4 sessions, because most people read the answer and do not click.

## Where do I measure crawler and fetch activity?

Use the layer that sees every HTTP request:

1. **CDN or server logs.** Group requests by user agent and by path. This is the complete record.
2. **Your CDN's bot report.** Cloudflare, for example, lists requests per AI crawler for each zone.
3. **Search Console.** It reports Googlebot crawling and Google's generative AI features. It does not report other companies' crawlers.

Check the network owner as well as the name. A request that calls itself `Claude-SearchBot` and asks for `/.env` from a cloud hosting address is a scanner that copied the name.

## Can I force crawlers into GA4?

You can send server-side events with the Measurement Protocol, but think before you do. Crawler hits inside GA4 inflate users and sessions, break engagement rates, and mix two different things: reach among machines and visits by people. Keep crawler counts in logs, and keep GA4 for people.

## How do I connect the two numbers?

Put them side by side for the same pages and dates:

```text
For the last 28 days, list sessions by landingPagePlusQueryString where sessionDefaultChannelGroup is "AI Assistant". I will paste the AI crawler fetch counts per path from our CDN logs. Join the two lists by path and show fetches, sessions, and sessions per 100 fetches.
```

A page with many fetches and few sessions is being used as a source. A page with sessions and no fetches is being found another way.

## FAQ

### Why is GPTBot traffic not in my GA4 reports?
GPTBot does not execute JavaScript, so the Google tag never fires. GA4 also excludes known bots automatically. Look in your server or CDN logs.

### Does blocking GPTBot change my GA4 numbers?
Not directly. Crawlers were never counted. Blocking can reduce how often assistants cite you, which can reduce the human visits that GA4 does count.

### Is ChatGPT-User a bot or a person?
It is a fetch made by ChatGPT on behalf of one person's request. It is not a browser, so it does not appear in GA4. If that person then clicks your link, the click appears as a normal session.

## Related Guides

- Query your own traffic from an AI client: [Google Analytics MCP server](/)
- The channel GA4 uses for assistant clicks: [GA4 AI Assistant channel](/ga4-ai-assistant-channel/)
- Measure the visits you can see: [AI referral analysis skill](/skills/ai-referral-analysis/)
- Remove bots that do run your tag: [Filter bot traffic in GA4](/filter-bot-traffic-ga4/)
