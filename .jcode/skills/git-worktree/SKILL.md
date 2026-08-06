---
name: git-worktree
description: Run multiple AI agents in parallel on one machine. Each agent gets an isolated copy of the repository on its own git branch/worktree, which fully avoids file conflicts and speeds up development.
allowed-tools: bash, agentgrep, read, write, ls, open, todo
---

# Git Worktree

Enables several agents to work in parallel on one repository without stepping
on each other: each agent works in its own isolated working tree on its own branch.

## Core principle

- `git worktree add` gives each agent a separate checkout of the repo.
- Each agent commits to its **own branch**; the main branch stays clean.
- No two agents touch the same files, so no merge conflicts at the file level.

## How to use

1. Create a worktree per agent:
   `git worktree add ../agent-N -b agent-N`
2. Each agent works only inside its own worktree path.
3. Commit as you go in the agent branch.
4. When done, merge the agent branch back into the main branch.

## How to behave

- Always run git commands with the **working directory** set to the agent's own worktree.
- Never run git operations that implicitly target the wrong worktree.
- Verify the branch name before committing or merging.
- Clean up obsolete worktrees with `git worktree prune`.

## Guardrails

- Do not operate on another agent's worktree.
- Do not force-push or rewrite shared history.
- Commit small, focused changes and merge early.