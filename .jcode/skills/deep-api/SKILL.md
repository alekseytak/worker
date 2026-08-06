---
name: deep-api
description: Gives the agent access to several powerful external tools at once: advanced web scraping, deep research / search, and sending email. A single unified interface for hard-to-reach data and actions.
allowed-tools: websearch, webfetch, gmail, browser, bash, read, write, todo
---

# Deep API

A unified interface to several powerful external capabilities: advanced web
scraping, deep research / search, and sending email.

## Capabilities

- **Deep research**: use web search and fetch to gather thorough, cited information.
- **Advanced scraping**: retrieve and extract content from web pages.
- **Email**: compose and send messages through an integrated provider.

## Core principle

- Route each task to the matching capability.
- Get the raw facts (research / scraping) before acting (email).
- Verify sources and facts before relying on or forwarding them.

## How to use

1. Choose the right capability for the request:
   - research / fact-finding → web search + fetch
   - extracting page content → fetch / browser
   - correspondence → email
2. Gather and cross-check the needed information.
3. For email, confirm recipients and content before sending.

## How to behave

- Prefer primary sources and clearly attributable information.
- Do not send mail without a clear recipient and purpose.
- Do not invent facts that the tools did not return.

## Guardrails

- Never send email to unintended recipients.
- Do not publish private data obtained during research.
- Prefer reversible, verified actions.