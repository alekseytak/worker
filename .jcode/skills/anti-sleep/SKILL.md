---
name: anti-sleep
description: Practical system utility that keeps the computer from going to sleep, guaranteeing that long-running autonomous agent tasks (e.g. overnight) run to completion.
allowed-tools: bash, macos_computer_use, read, write, ls, todo
---

# Anti-Sleep

A practical system utility that keeps the computer awake so long-running
autonomous agent tasks (for example, overtight jobs) finish instead of being
interrupted by the machine sleeping.

## Core principle

- Prevent the OS from sleeping/disabling while the task is running.
- Re-enable normal power management when the task finishes.
- Never leave the machine forced-awake indefinitely.

## How to use

1. Before a long task, prevent sleep (OS-specific mechanism, e.g. a keep-awake
   utility or a power-management setting).
2. Run the task to completion.
3. When done, restore the original sleep settings.

## How to behave

- Keep the window of forced wakefulness exactly as long as the task.
- Prefer the least invasive mechanism available on the OS.
- Verify the task actually completed rather than assuming it did.

## Guardrails

- Do not leave the machine forced-awake after the task ends.
- Do not modify unrelated power or system settings.
- Prefer reversible changes and restore defaults afterward.