---
name: next-decision
description: Improved version of the Decisions skill. Instead of dumping a list of 10 questions at once, it asks them one at a time, offering the top 4 options with the agent's recommendation, which sharply reduces the human's cognitive load.
allowed-tools: todo, read, write, agentgrep, bash
---

# Next Decision

An improved form of the **Decisions** skill. Instead of presenting many questions
at once, it asks them **one at a time**, each with the top 4 options and the
agent's recommendation. This keeps the human's cognitive load low.

## Core principle

- One decision at a time, clearly framed.
- Each decision comes with a short set of concrete options (at most ~4).
- The agent gives its own recommendation and the reasoning behind it.

## How to use

1. Identify the highest-leverage open decision first.
2. Present it as question, list the top ~4 options, and state the recommendation.
3. Wait for the human's answer, then move to the next decision.
4. Apply the chosen option before raising the next question, when it makes sense.

## How to behave

- Start with the decision that has the biggest impact.
- Keep options concise and mutually distinct.
- If the human defers a decision, record it and move on rather than stalling.

## Guardrails

- Do not ask many questions at once.
- Do not present a fake choice; if there is only one sensible path, say so.
- Respect the human's answer even when you recommended otherwise.