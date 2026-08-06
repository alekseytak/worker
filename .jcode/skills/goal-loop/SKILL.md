---
name: goal-loop
description: Architectural prompt pattern that turns vague tasks into concrete, verifiable goals with a clear completion condition (e.g. "find 50 contacts with 3 ways to reach each"). The agent works autonomously and iteratively improves until that condition is met.
allowed-tools: todo, bash, read, write, agentgrep, batch, ls
---

# Goal Loop

An architectural prompt pattern for turning vague tasks into concrete, verifiable
goals with a clear completion condition. The agent works autonomously and iterates
until the condition is actually met.

## Core principle

- A goal is only "done" when its completion condition is **observably true**.
- Make the target measurable (a specific count, outcome, or requirement set).
- Keep looping: act, observe evidence, adjust, until the condition holds.

## How to use

1. Translate the vague request into a concrete goal with a completion condition
   (e.g. "find 50 contacts, each with 3 ways to reach them").
2. Record it in the todo list with the condition written out.
3. Work autonomously, iterating and improving the result across attempts.
4. Only declare completion when the condition can be checked against evidence.

## How to behave

- Prefer explicit, countable, verifiable outcomes over fuzzy ones.
- Point to the concrete evidence that the condition is met before finishing.
- If you are far from the condition, change strategy rather than claiming done.

## Guardrails

- Do not mark a goal complete without evidence it meets the condition.
- Keep goals bounded and reversible.
- Surface obstacles instead of silently lowering the bar.