---
name: pastack-blast-radius
description: Find what a change could break outside its own diff, and prove the one fact it's safe because of by running real code instead of writing it up. Use for "blast radius of X", "what could this break", "nothing will break right?", "is this safe to ship", or a small diff you don't trust.
---

# Blast radius

Listing callers is not the job; grep does that in a second. The job is the breakage grep won't show. `pastack-how` explains what code does. This skill says what a change breaks somewhere else.

Scope: what the user names, otherwise the current branch diff from its merge base with the default branch, including uncommitted changes.

## Don't trust your own writeup

A blast-radius writeup that sounds right is worthless, because it sounds the same whether or not it's true. Find the one or two facts the change's safety depends on and push each one as far down this list as is cheap. Say where each one stopped.

1. You said so. Worth nothing on its own.
2. You pointed at the line: a real `file:line`, or the library's own source.
3. You showed the bad case can't happen by walking the failure step by step.
4. You ran it: a script or test that calls the real code and fails loudly if you're wrong.
5. You reproduced it in the running app.

Level 4 is usually one small script that imports the same library version the app ships and calls the exact function you're worried about.

## Steps

1. Read the change: the diff, the symbols it adds, changes, and removes, and what it now does differently, including what the diff doesn't spell out. Pull the PR description and commit messages for intent.
2. Find the one fact it's safe because of. Most risky-looking changes are safe because of a single fact, like "this call only drops already-dead cache entries". If it holds, most risks clear at once. Spend your time here, not on a long list of maybes.
3. Look where grep stops:
   - Library source at the pinned version (lockfile), and any local patches.
   - Timing: async ordering, unmount and teardown, retries, background jobs, cache TTLs.
   - Things a symbol search misses: JSON shapes an API returns, DB columns, wire and event formats, another service or language reading the same data, string-based lookups, feature flags, config keys, env vars.
   - Old and new code running side by side during deploy, and data written by the old version.
4. Be honest about each risk: a real chance of happening and a real cost if it does. Keep confirmed risks separate from ones you checked and cleared. Cite a real `file:line`. A search that finds nothing is still an answer; say what you searched. Never invent a caller or an API.
5. Prove the one fact: write a script or test that runs the real code, run it, and paste the output. Keep scratch scripts outside the repo (`/tmp/pastack-blast-radius/`) unless the user wants them committed as a test.
6. For a large or wide change, split it by area across parallel subagents if the harness has them, each answering steps 2 to 5 for its area, then merge and verify their claims yourself.

## Report

Asked as a yes/no ("nothing will break right?"), lead with yes, no, or unproven and the one fact behind it, then only the risks that are real.

- **What it does**: what changed, including the non-obvious part.
- **The fact it's safe because of**: stated, the level it reached, and the proof. Write "unproven" if you couldn't prove it.
- **Risks**: how it breaks, `file:line`, likelihood and cost, how to check. Paste proof for the ones that matter.
- **Cleared**: what you checked and why it's fine.
- **Before you merge**: the cheapest test or repro that would catch the real bug, including any script you wrote.

Write it in plain words per `pastack-unslop`, and strip anything private before it goes anywhere public.
