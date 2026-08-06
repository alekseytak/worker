---
name: decisions
description: Post-factum review skill. After medium or large code changes, the agent must explicitly list and explain the architectural or logical decisions it is not 100% sure about, so a human can review only the key tradeoffs instead of thousands of lines.
allowed-tools: todo, read, write, agentgrep, bash
---

# Decisions

A post-change review discipline. After making medium or large code changes, the
agent must explicitly surface and explain the architectural or logical decisions
it is less than 100% sure about.

## Core principle

- A human should review the **key tradeoffs**, not thousands of lines.
- Every significant departure from the obvious choice is a candidate for review.
- Invite scrutiny on the parts most likely to be wrong.

## How to use

1. After the change, enumerate the decisions where you had meaningful uncertainty
   (architecture, logic, defaults, tradeoffs, assumptions).
2. For each one, explain: what you chose, why, and what you weighed against it.
3. Present them as a concise, reviewable list (not buried in prose).

## How to behave

- Be honest about uncertainty; do not present guesses as certainty.
- Keep the list short and high-value.
- Where a better option exists, say so rather than defending your choice.

## Guardrails

- Do not overwhelm the reviewer with trivia.
- Do not hide a genuinely questionable choice.
- Prefer "here is the tradeoff" over "I did it this way".