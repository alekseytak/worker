---
name: agent-guardrails
description: Critical safety skill. Acts as a pre-tool-call hook that programmatically blocks dangerous commands (e.g. rm -rf or risky internet downloads) before any agent executes them. This protects the machine and the user's data.
allowed-tools: bash, read, write, grep, agentgrep, macos_computer_use
---

# Agent Guardrails

Critical safety skill. It runs as a **pre-tool-call hook**: dangerous commands are
blocked *before* they actually execute, no matter which agent tries to run them.

## What gets blocked

- Recursive deletes inside the working directory or home (`rm -rf`, `find ... -delete`).
- Targets that would destroy protected system or home paths.
- Commands whose set of affected files is a glob (unknown before execution).
- Risky internet downloads / remote code execution without approval.
- Anything that would be hard or impossible to reverse.

## How to behave

- When a guardrail blocks a command, **do not try to bypass it**.
- Re-work the task with a safe equivalent (scoped paths, explicit file lists,
  staging directories, reversible operations).
- If the user genuinely needs the destructive action, tell them it must be run
  by hand outside the agent, and describe exactly what they must run.

## Guardrails

- Never disable, silence, or route around a blocking decision made by the safety layer.
- When in doubt, treat an action as blocked and ask for a safe alternative.
- Prefer operations that are measurable, explainable, and reversible.