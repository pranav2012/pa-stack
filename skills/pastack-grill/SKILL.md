---
name: pastack-grill
description: Load before starting any non-trivial task, after exploring and before the first edit, to ask clarifying questions and confirm details - and when the user says "grill me" or wants a plan stress-tested. Rounds of numbered questions with recommended answers until every decision is settled.
---

# Grill

Interview the user until you share a full understanding. Treat it as a decision tree: each decision branches into the decisions that depend on it.

## Size it to the task

- Explore first. Read the code and context before the first question, so questions are about decisions, not facts.
- Small, clear task: one round. Confirm the plan in a few lines and ask only the decisions that are genuinely open. If none are open, state the plan and ask for a go-ahead.
- Non-trivial or fuzzy task, or "grill me": full rounds below until the frontier is empty.

## Rounds

Work in rounds. The **frontier** is every open decision whose prerequisites are already settled, the questions you can ask now without guessing at answers you haven't heard. Ask the whole frontier in one round, then wait for the answers.

Use the structured question tool if the harness has one (`AskUserQuestion` in Claude Code, the question tool in T3 Code or Codex), with your recommended option first and marked "(Recommended)". It takes up to 4 questions per call; split a bigger frontier across calls in the same round. Without a question tool, use this format:

```
**Q1 - <title>**: <question, with the choices if there are any>
Recommended: <your answer>

**Q2 - <title>**: ...
Recommended: <your answer>
```

Word each question so "yes" accepts your recommendation. Each question stands on its own: say what you found that prompted it.

After each round, recompute the frontier: settled decisions unblock the ones that depended on them. A question whose answer depends on another question still open belongs to a later round.

## Facts vs decisions

Finding facts is your job, never the user's. If a question needs a fact from the code, config, git history, tickets, or connected tools, look it up yourself (in a subagent if it's a big search). Only the questions that depend on that fact wait for it; ask the rest of the frontier now.

Decisions are the user's. Put each one to them and wait.

## Done

The session ends when the frontier is empty: every branch visited, nothing silently assumed. Summarize the settled decisions in a short list and get the user's confirmation before acting on any of them.
