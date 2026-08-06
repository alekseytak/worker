---
name: setup-help
description: Skill for engaging a human in complex multi-step processes (e.g. database setup). Gives clear context for the current step and keeps a checklist of remaining steps so the user does not get lost.
allowed-tools: todo, read, write, ls, bash, open
---

# Setup Help

For complex, multi-step processes that require the human (e.g. installing and
configuring a database). Give clear context for the *current* step and keep a
checklist of remaining steps so the user never gets lost.

## Core principle

- Break the process into small, sequential steps.
- At every point, the user knows: what step we are on, why, and what comes next.
- Maintain a living checklist of done / current / remaining steps.

## How to use

1. Enumerate the full set of steps first, and write them to the todo list.
2. For the current step, explain clearly what to do and what input is needed.
3. When the user finishes a step, update the checklist and move to the next.
4. Offer to verify each step's outcome before continuing.

## How to behave

- Give one clear instruction at a time; avoid dumping everything at once.
- Always tell the user where they are in the overall plan.
- If a step fails, explain the fix and let the user retry without losing progress.

## Guardrails

- Never pretend a step is done if it was not verified.
- Do not modify user data without clear confirmation.
- Keep the checklist up to date and honest.