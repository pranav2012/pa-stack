---
name: pastack-debug
description: Load when something is broken - "why is X not working", "X didn't work", "why is CI/build/test failing", a link to a failed run, "something went wrong" screens, errors, crashes, infinite loading, wrong data, flaky tests, slow pages, or "debug this". Quick path when the cause is visible in one read; otherwise a diagnosis loop - a fast command that goes red on this exact bug, shrink, ranked falsifiable hypotheses, one-variable probes, fix with a regression test.
---

# Debug

## Quick path

Read the actual failure first: the error, stack trace, failing CI log (`gh run view <id> --log-failed`), network response, or console. If that one read shows the cause, fix it at the root, rerun the failing thing to watch it pass, and stop.

Switch to the full loop below when the cause isn't clear from the evidence, the first fix didn't work, the bug is intermittent, or it's a performance problem.

## Full loop

A discipline for hard bugs. Skip a phase only with a stated reason. Read the repo's docs and any `GLOSSARY.md` or ADRs for the area first.

Redact every secret in commands, output, and artifacts you show (`<REDACTED>`). Build loops against env vars so credentials stay in the environment. If redacted output isn't enough, say so and ask.

### Phase 1: Build a feedback loop

This is the skill. With a tight pass/fail signal that goes red on this exact bug, the rest is mechanical. Without one, reading code won't save you. Spend most of your effort here.

Ways to build one, roughly in this order:

1. A failing test at whatever level reaches the bug: unit, integration, e2e.
2. A curl or HTTP script against a running dev server.
3. A CLI run with a fixture input, diffing output against a known-good snapshot.
4. A headless browser script (Playwright) asserting on DOM, console, or network.
5. Replaying a captured request, payload, or event log through the code path.
6. A throwaway harness that runs the minimal slice of the system with one function call.
7. A property or fuzz loop for "sometimes wrong" bugs.
8. A bisection harness (`git bisect run`) when the bug appeared between two known states.
9. A differential loop: same input through old and new version, or two configs, then diff.
10. Last resort, a human-in-the-loop script: copy `scripts/hitl-loop.template.sh`, edit the steps, and run it so the user's observations come back structured.

Tighten it: faster (skip unrelated setup, narrow scope), sharper (assert the specific symptom, not "didn't crash"), deterministic (pin time, seed randomness, isolate files and network). For flaky bugs, aim for a higher reproduction rate: loop the trigger, add load, narrow timing windows.

If you truly can't build a loop, stop and say so. List what you tried and ask for access to an environment that reproduces it, a redacted artifact (HAR, logs, recording with timestamps), or permission for temporary instrumentation. Don't start hypothesizing without a loop.

**Done when** you can name one command you've already run (show it and its redacted output) that drives the real bug path, asserts the user's exact symptom, gives the same verdict every run, takes seconds, and needs no human (except through the HITL script).

### Phase 2: Reproduce and shrink

Run the loop and watch it go red. Confirm it's the failure the user described, not a nearby one, and capture the exact symptom.

Shrink the repro: cut inputs, callers, config, data, and steps one at a time, rerunning after each cut. **Done when** removing any remaining element makes the loop go green.

### Phase 3: Hypothesize

Write 3 to 5 ranked hypotheses before testing any. Each must be falsifiable: "If X is the cause, changing Y makes the bug disappear and changing Z makes it worse." A hypothesis without a prediction gets sharpened or dropped.

Show the ranked list to the user before testing. They often know something that re-ranks it instantly ("we deployed a change to #3 yesterday"). If they're away, proceed with your ranking.

### Phase 4: Instrument

Each probe tests one prediction. Change one variable at a time.

- Prefer a debugger or REPL; one breakpoint beats ten logs.
- Otherwise add targeted logs at the boundaries that separate hypotheses. Never log everything and grep.
- Tag every debug log with a unique prefix like `[DEBUG-a4f2]` so cleanup is one grep.
- For performance: measure a baseline first (timing harness, profiler, query plan), then bisect. Logs are usually the wrong tool.

When two fixes built on the same assumption have failed, stop and test the assumption itself before trying a third.

### Phase 5: Fix and regression test

Fix the root cause: the first place the system did something wrong, not where the symptom showed. If the state that triggered the bug is legitimate, fix the code that broke on it; if it should never exist, find what produced it instead of guarding against it.

Write the regression test before the fix, but only at a seam that reproduces the real bug pattern as it happens at the call site. If the only available seam is too shallow to catch it, don't write a false-confidence test: note that the architecture is preventing the bug from being locked down.

With a good seam: turn the shrunk repro into a failing test, watch it fail, fix, watch it pass, then rerun the Phase 1 loop on the original, unshrunk scenario. Check for the same fault elsewhere and fix every instance.

### Phase 6: Clean up

Before calling it done:

- The original repro no longer reproduces (rerun the Phase 1 loop).
- The regression test passes, or the missing seam is documented.
- All `[DEBUG-...]` logs are removed (grep the prefix).
- Throwaway harnesses are deleted or clearly marked.
- The confirmed hypothesis is stated in the commit or PR message so the next person learns from it.
