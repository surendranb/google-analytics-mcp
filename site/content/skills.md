---
slug: /skills/
title: "GA4 & GSC Playbooks and Skills for Claude & ChatGPT"
description: "Analytical playbooks, Claude/ChatGPT workflows, and GA4 Data API field guides. Works with ga4mcp, Google's official analytics-mcp, and Search Console MCP."
group: skills
nav: "All skills"
order: 1
---

# GA4 & Search Console Playbooks and Skills for Claude & ChatGPT

Ask a general AI model *"why did traffic drop?"* and it guesses field names, invents a methodology, and sums rates across rows. These playbooks fix the exact dimensions, metrics, filters, and triage sequence so Claude or ChatGPT answers like an analyst.

They work whether you run **`google-analytics-mcp`**, Google's official **`analytics-mcp`**, **`google-search-console-mcp`**, or paste the instructions directly into a Claude / ChatGPT project.

## How to use them in Claude, Cursor, or ChatGPT

1. **Inside `google-analytics-mcp`:** The agent calls `search_skills("traffic-diagnosis")` (or `search_skills("")` for the index) and gets the recipe straight into context.
2. **With Google's official `analytics-mcp` or ChatGPT:** Copy the `SKILL.md` markdown twin (append `/index.md` to any URL below) or paste the prompt block from any playbook page directly into your conversation.

## GA4 + Search Console Workflow Playbooks

<!--PLAYBOOKS-->

## Twenty Built-In Agent Skills

<!--SKILLS-->

## GA4 Knowledge: Plain Answers to Common Questions

<!--KNOWLEDGE-->

## GA4 API Field & Syntax References

<!--FIELDS-->

## Setup & Auth Error Guides

<!--ERRORS-->

## Next

If a skill names a field your property does not expose, call `search_schema("keyword")` or check [Query shapes](/schema/).
