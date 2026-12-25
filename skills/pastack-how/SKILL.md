---
name: pastack-how
description: Explain how code works from the real source - a short answer first, a full walkthrough only when asked. Use for "how does X work", "check how X works" (a repo, package, service, or feature), including mid-thread when it needs code you haven't read yet, and placement questions like "where should this live" or "which module owns this". Not for explaining a change you just made.
---

# How

Build a working mental model of the code, not annotated source. If the scope is ambiguous, state your interpretation in one line and proceed; the user can redirect.

## 1. Size it

- **Short answer** (the default): read the code that settles the question yourself, then go to step 3.
- **Walkthrough**: only when the user asks for one ("walk me through", "in detail", "full architecture") or another skill calls this one. Do step 2, then step 4.

If the question is about another repo, read its latest default branch (`git fetch`, then `git show origin/<branch>:<path>`), without switching the user's checkout.

## 2. Explore in parallel (walkthrough only)

For one module, explore it yourself in one pass. For a subsystem across several files or services, split it up.

Split the question into 2 to 4 angles, each a distinct slice (for example: entry points and request flow; data model and storage; background jobs and side effects; config, flags, and external services). Spawn one read-only explorer subagent per angle in a single message if the harness supports it, otherwise work through the angles yourself.

Explorer brief:

> Explore <angle> of <subsystem> to answer: <question>. Read the code, don't guess from names. Return: the key files and symbols with `file:line`, the runtime flow for your slice step by step, the data shapes involved, where your slice hands off to other parts, and anything surprising (implicit coupling, global state, magic strings, dead paths). Facts only, cite everything.

Then check the most important claims yourself before writing.

## 3. Short answer

Hard limit: 120 words, no headings or tables. Everything you found beyond that waits for the walkthrough. In order:

1. What it does and the main flow, in two to four plain sentences.
2. The one surprise that matters most, if there is one.
3. Up to three `file:line` links.
4. One line offering the walkthrough and naming what it would add, including anything you didn't check.

Count the words before sending, and cut until it fits.

## 4. Walkthrough

Use these sections and drop any that don't apply:

- **Overview**: two to four sentences. What it is, what it's for, where it sits.
- **Key concepts**: the handful of types, terms, or abstractions you need first.
- **How it works**: the main flow, step by step, with `file:line` anchors. A small Mermaid diagram if the flow branches or crosses services.
- **Where things live**: a short map of directories and files and what each owns.
- **Gotchas**: non-obvious behavior, coupling, and traps for someone about to change it.

## Placement questions

For "where should this live", answer it directly first, citing the existing code that sets the pattern, then give only the explanation needed to support it.

## Wording

Write in plain words per `pastack-unslop`. Explain at the level of the mental model; quote code only when the exact line matters.
