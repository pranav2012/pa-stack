---
name: pastack-principles
description: Load before writing or changing code in any repo - a feature, fix, refactor, test, or "make sure nothing breaks" request. Engineering rules - smallest change, no over-engineering, performance and scale, root-cause fixes, existing behavior kept, proving work against the real thing, behavior-focused tests, boundary validation, domain modeling, low reader load, idempotent operations.
---

# Engineering principles

Short rules. Apply the ones that fit the task. These never override the user's instructions or the repo's own conventions (CLAUDE.md, AGENTS.md, lint config, sibling files).

## Smallest change

- Make the smallest change that solves the problem. Fewer lines beat elegant boilerplate.
- Remove dead code, redundant checks, and stale references before adding new code.
- Put each decision in one place and pass the result down; don't repeat the same choice in several files.
- Design for observed usage, not speculative edge cases. No guards, parsers, or validators beyond what the requirement needs.
- Three similar lines beat a premature abstraction. DRY the data model, not every line.

## Fast and scalable at real size

- Before writing a loop, query, or fetch, know how big its input really gets. Batch calls that would run once per item, and paginate or bound lists that grow.
- On paths users hit, keep work off the critical path: no blocking calls that could run in parallel or later, no avoidable re-renders, no heavy dependency for a small job.
- Scalable means the next person can copy the pattern ten times and it still holds. It doesn't mean adding layers, options, or config for needs nobody has yet.
- When speed is the reason for extra complexity, measure before and after.

## Fix root causes

- Reproduce first. Read the actual error and the actual state; instrument when stuck, don't guess.
- Ask "why" until the answer is a wrong decision in the code, not a consequence of an earlier one.
- Ask whether the state that triggered the bug is legitimate. If yes, the code that broke on it is the bug. If no, a check where it broke only hides the bug; find what produced the state. Guards, retries, swallowed errors, and clamped values are the usual ways to hide one.
- Something failing only after a restart: suspect persisted state first (config, caches, lock files).
- Fix every place with the same fault, not just the one reported.
- When two fixes that share one assumption have both failed, stop. Write the assumption down and test it directly before writing another fix.

## Prove it works

- Verify against the real thing: run the feature, read the actual value, inspect the actual output. Not "it compiles", not a cached value, not a subagent's report.
- When verification fails, suspect the way you observed before suspecting the system.
- Prefer a check you can rerun (a script or test) over a one-time look, and show its output.
- Say plainly what you verified and what you didn't.

## Keep existing behavior

- Everything that worked on the base branch still works the same way unless the goal says otherwise. Treat an unrequested behavior change as a bug.
- Check callers and consumers outside the diff: other routes, pages, services, API clients, and apps reading the same data. For anything risky, run `pastack-blast-radius`.
- For UI or runtime changes, compare against the base branch: run both and diff the behavior, or capture before/after screenshots of every changed screen.

## Test behavior, not implementation

- Assert what users of the code can observe: return values, errors, readable state, requests sent, rows written, events emitted.
- Don't assert on private helpers, internal call order, or exact wording no caller reads.
- A good test fails if the behavior breaks and keeps passing if only the internals change. Derive expected values from the requirement, not from running the code.
- A mock returns only what the real dependency would. Take its behavior from the docs, types, or a recorded response.

## Boundaries and types

- Validate and parse at system boundaries (HTTP handlers, CLI args, config, env vars, external APIs, DB rows, queue messages). Inside, trust the types and don't re-validate.
- Keep business logic in plain functions without framework dependencies; keep handlers and components thin.
- Make invalid states unrepresentable where the language allows: discriminated unions, enums, exhaustive switches. Give IDs that mean different things different types when the repo does this.
- Derive types from the source of truth (OpenAPI, GraphQL, DB schema, protobuf) instead of hand-writing parallel ones.

## Model the domain

- Reach for a state machine instead of several booleans that must stay in sync, and a lookup table or union instead of if/else chains spread across files.
- Warning sign: a new feature adds one more branch to an existing chain, or a second flag that must match the first.
- Don't force it. Keep boring code when the current shape is clear, local, and unlikely to grow.

## Low reader load

- Count the hops between a question ("where does X come from?") and its answer. Inline one-caller wrappers and pass-through layers.
- Shrink state scope: return values over mutation, locals over fields, fields over module state over globals. Derive values instead of syncing copies.
- Before adding a layer or a piece of state, check that it saves the reader more than it costs.

## Safe to rerun

- Commands, migrations, jobs, and retries should reach the same end state no matter how often they run or where the last run stopped. Read the current state, compare to the goal, apply the difference.
- Anything a run leaves behind (locks, temp files, half-written records) must be recognizable as stale by the next run. Write to a temp path and rename into place.

## Before you call it done

Reread the whole diff once as a reviewer, without being asked:

- **Needed**: delete every line, file, option, guard, comment, and test the goal doesn't need.
- **Scales and fast**: name the largest real input each new loop, query, or request sees. Fix the ones that don't hold.
- **Readable and standard**: each new piece matches a sibling file or the framework's documented way.

Fix what you find, then tell the user in one line what you cut or changed, or that nothing needed it.
