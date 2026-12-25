---
name: pastack-interrogate
description: Adversarial review. Parallel adversaries try to break a change or design, and a finding survives only if a run proves it. Reports findings, doesn't fix them. Use only when the user names it - "interrogate" or "adversarial review" - or another skill calls it.
---

# Interrogate

Adversaries try to break a change or design. A finding survives only when a command shows the failure. Report findings; don't apply fixes.

## 1. Frame

- Scope: what the user names. Otherwise the branch diff from its merge base with the default branch, plus uncommitted changes.
- Intent: restate in two or three sentences what the change is supposed to do, from the user's message, commits, and PR description. If the intent is unclear, ask the user before going further. Every finding is judged against this intent.
- Find how to run things here: test command, a script runner, how to start the service or app if needed.

## 2. Fan out

Run 3 adversaries in parallel if the harness supports subagents (Claude Code Agent tool, Cursor/Codex subagents). Otherwise run them one after another yourself, each with a fresh read of the code.

Give each adversary its own git worktree (`git worktree add /tmp/pastack-interrogate/<n> HEAD`, or the PR's head SHA when reviewing a PR; for local work, then apply the uncommitted changes with `git diff HEAD | git -C <worktree> apply`), so repros never touch the user's working tree. Give each a different angle:

1. Correctness and inputs: edge values, empty and null, malformed data, boundaries, error paths.
2. State and time: concurrency, retries, partial failure, ordering, caching, idempotency, old and new versions running side by side.
3. Integration: callers outside the diff, API and data contracts, config and flags, dependencies at their pinned versions.

Brief for each adversary (fill in scope, intent, angle, worktree path):

> Break this change. Prove each finding with a run against the real code: a failing test, a repro script, or command output showing the wrong behavior. For a design or plan, build a small prototype or probe the current code. Keep everything in your worktree. For each finding report: a title, the exact command, the output it printed, and the output the intent requires. Leave out anything you did not run, including style, naming, and risks that need a future change to matter. No findings is a valid result.

## 3. Verify

Rerun every reported command yourself. Keep a finding only when the output shows the failure and the failure breaks the intent. Merge findings that share a root cause. Drop the rest.

Remove the worktrees afterwards (`git worktree remove --force /tmp/pastack-interrogate/<n>`).

## 4. Report

- **Intent**: the restatement.
- **Findings**: for each verified finding, the command, its output, how it breaks the intent, and which adversary found it. Say "no verified findings" if none survived.
- **Dropped**: per adversary, how many findings were dropped and why.

Write in plain words per `pastack-unslop`.
