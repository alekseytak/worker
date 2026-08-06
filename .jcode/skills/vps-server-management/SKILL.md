---
name: vps-server-management
description: Centralized management of many virtual servers running agents. Lets a single orchestrator agent SSH in, update models, upgrade, or restart fallen agents on all servers at once.
allowed-tools: bash, read, write, todo, ls
---

# VPS Server Management

Centrally manage many virtual servers that run agents. One orchestrator agent
connects over SSH to update models, upgrade packages, or restart fallen agents
across all servers at once.

## Core principle

- Maintain a single source of truth: a list of servers (hostname, user, ssh alias).
- Run the same safe command against all servers and collect the results.
- Restart only the agents that are down; never blindly restart healthy ones.

## How to use

1. Keep an inventory of servers (e.g. in a file or env) with ssh aliases.
2. Run read-only health check across all servers first.
3. Apply updates or restarts only to servers that need it.
4. Collect and report per-server results.

## How to behave

- Prefer `ssh alias 'command'` with explicit, non-destructive commands.
- Batch operations with a bounded loop, never unbounded.
- Always check connectivity and health before mutating anything.
- Treat credentials as sensitive: never print or log private keys or tokens.

## Guardrails

- Never run destructive commands across all servers blindly.
- Do not expose, print, or commit SSH secrets.
- Prefer reversible operations and per-server verification.