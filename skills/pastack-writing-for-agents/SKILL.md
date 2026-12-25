---
name: pastack-writing-for-agents
description: How to write documents agents read - skills, CLAUDE.md, AGENTS.md, and docs reached by a pointer. Use when creating or editing a skill (including pastack skills) or any agent instruction file.
---

# Writing for agents

The same rules apply to every document an agent reads: a skill, a CLAUDE.md / AGENTS.md, or a doc reached by a pointer. The goal is a predictable process every run. For skill-specific mechanics (frontmatter, user- vs model-invoked, router skills), read `SKILL-MECHANICS.md`.

For pastack skills: edit in `~/pa-stack/skills/<name>/`, run `~/pa-stack/sync.sh`, and commit. Never edit the installed copies.

## Pointers

A pointer is a line in the agent's context that names material outside it and says when to reach it. A skill's description is one; a CLAUDE.md line naming a doc is another. The pointer's wording decides when, and how reliably, the agent reaches the material. If an important target is reached unreliably, sharpen the pointer first, and inline the material only if that fails.

A pointer says what the material is and lists the distinct cases that should trigger it. Always-loaded pointers cost tokens every turn, so prune them hardest:

- Put the trigger word first.
- One trigger per distinct case. Synonyms for the same case are one case written twice.
- Cut anything the body already says.

## Two costs

- **Context cost**: always-loaded text (CLAUDE.md lines, skill descriptions) uses tokens and attention every turn whether or not it's relevant.
- **Human cost**: the human must remember which documents exist and when to use them. Spend it where human judgment matters.

Material behind a pointer costs only the pointer's line until it's needed.

## Structure

A document holds **steps** (ordered actions) and **reference** (rules and facts consulted on demand). Place each piece by how immediately the agent needs it:

1. Steps in the file: what the agent does, in order.
2. Reference in the file: consulted on demand.
3. Reference in a separate file, behind a pointer, loaded only when needed.

Inline what every path through the document needs; move behind a pointer what only some paths need. Keep a concept's definition, rules, and caveats together under one heading. A document that's simply too long thins attention even if every line is valid; split it or move reference out.

## Completion criteria

Every step ends with a condition that tells the agent it's done.

- **Clear**: the agent can tell done from not done. Vague bounds ("understanding reached") invite finishing early. Sharpen the bound first.
- **Demanding**: "every modified model accounted for" forces thorough work; "produce a change list" doesn't.

The best criteria are checkable and exhaustive.

## When to split

- **By sequence**: if later steps tempt the agent to rush the current one, move them to a separate skill or a subagent, since hiding steps only works across a real context boundary.
- **By invocation**: see `SKILL-MECHANICS.md`.

## Wording

- Use **leading words**: compact concepts the model already knows (a *tight* loop, a loop that goes *red*, *tracer bullet*). Repeat the word rather than re-explaining the idea.
- State what to do, not what to avoid. A prohibition puts the unwanted behavior in context. Keep prohibitions for hard guardrails, paired with the positive target.

## Pruning

- One meaning, one place. Duplicates drift and inflate importance.
- Don't restate what the agent can look up cheaply (package scripts, config, `--help`). Write down what it can't: unwritten conventions, the reason behind a choice, gotchas.
- Check every line still matters. Delete instructions the model already follows by default (no-ops). Delete the whole sentence, not a few words. If an instruction is too weak to change behavior, use a stronger word instead.
