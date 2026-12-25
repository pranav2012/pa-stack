---
name: pastack-architect
description: Plan a code change before writing it - Claude and GPT each sketch a design, the best parts are merged into one plan, and the user approves it before implementation. Use when the user asks for a plan to be made ("make a plan", "plan this", "plan how we'd build X"), or says "architect this" or "design this first". Not for "discuss" or "what do you think" (answer directly, change nothing), or a question about a plan that already exists.
---

# Architect

Sketch types, function signatures, and module boundaries with unimplemented bodies and pseudocode. Compare two independent designs, merge them into one, get the user's approval, then implement against it.

## 1. Ground

Build a real mental model of every system the new code touches. Run `pastack-how` on the relevant subsystems, as a walkthrough. If the design changes ownership or layering, also find out why the current shape exists (`git log`, `git blame`, and the PRs behind it) so its reasons become constraints, not guesses. Skip this only for truly greenfield work with nothing to integrate with.

## 2. Sketch two designs in parallel

Run two designers, each producing a complete candidate independently:

- **T3 Code**: `orchestrator_capabilities` to resolve the latest Claude Opus and GPT Sol, then one `delegate_task` per model in parallel.
- **Elsewhere**: your own subagent for your model, and the other model's CLI for the other (`codex exec -m <gpt model>` or `claude -p`), each writing into its own directory.
- If a model can't be reached, say so and run the second candidate on the available model with an explicit instruction to take a structurally different approach.

Each designer works in its own scratch location (`/tmp/pastack-architect/<slug>/<model>/` or its own git worktree) and gets: the task, the grounding from step 1, `references/rationale-template.md`, `references/design-red-flags.md`, and this brief:

> This brief is complete: don't ask questions, start subagents, or load pastack-architect or pastack-grill. Produce one complete candidate design: type sketch, function signatures with unimplemented bodies, module map, and a one-page rationale following rationale-template.md. Write the caller's usage (README snippet and two or three real call sites) first and derive the types from it. Get data structures right first and trace each main access pattern through them. Prefer a small interface that hides real complexity. Keep wire, storage, and framework types off the public interface. Validate at boundaries and keep business logic in plain functions. One owner per piece of state; derive instead of syncing. Ask what happens if an operation runs twice or crashes halfway. Keep call chains short. Screen your design against design-red-flags.md. Follow the repo's existing conventions. Don't hedge toward a safe middle: differences between candidates are useful.

Require two structurally different candidates. If they come back nearly identical, that's strong agreement; note it and move on.

## 3. Compare and merge

Read both candidates fully. Screen each against `references/design-red-flags.md`. Compare on:

- How much complexity the public interface hides relative to its size.
- Whether a change that looks right from one file is right for the whole repo (assume the next contributor is an agent that copies the nearest example).
- Fit with the repo's existing patterns.
- How few layers a reader traces to answer "where does X come from?"

Pick a base. Bring over the one or two strongest ideas from the other candidate by hand, so the result reads as one design. Fill in the rationale's "Synthesis decision" section: which base and why, what was taken from the other, what was rejected.

## 4. Approve (always)

Show the user the merged design: the usage snippet, the type sketch, the module map, the ordered steps to build it (one line each, with the repo when there are several), the tradeoffs, open questions, and what each model proposed differently. Ask for approval with the structured question tool if available. Don't write implementation code before approval. If the user pushes back on the shape, treat it as new grounding and redo step 2 or 3.

Optionally commit the approved sketch on its own before implementation, if the user wants it.

## 5. Implement against the sketch

Fill in the unimplemented bodies. The sketch is the contract. When reality needs something the sketch didn't plan for (a new parameter, a new type), decide whether the sketch was wrong, a requirement was missed, or the code is overreaching, and tell the user if it's the first two.

## 6. Scrap when it's wrong

If implementation keeps hitting friction the sketch can't absorb, stop. Don't bolt fixes onto a wrong design. Tell the user, re-ground, and redesign.

For adversarial pressure on the approved design before implementing, run `pastack-interrogate` on it.
