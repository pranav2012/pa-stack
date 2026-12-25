---
name: pastack-full-stop
description: Take a change all the way to a PR that's ready to merge - prove it, pause once for the user to check it by hand, review it with council and interrogate, file it, babysit it - then stop without merging. Use only when the user explicitly says "full stop".
disable-model-invocation: true
---

# Full stop

Own the work from its current state to an open PR that passes the merge gate, then hand it back unmerged. The user checks the proof once at the checkpoint; after they approve, they're not watching. Your updates go unread until long after you stop, so don't end your turn while anything is pending.

## What "full stop" authorizes

Saying "full stop" is the permission for everything below, including where a skill or project file would normally ask first:

- Create a branch, commit, push, rebase, resolve conflicts, and `git push --force-with-lease` on this task's own branch.
- Open the PR as **ready for review** (not a draft) without showing the text first, so review bots run.
- Push fixes for CI failures and verified review findings.
- Resolve review-bot threads without posting a reply, once the finding is fixed or verified as not worth fixing.
- Use whatever test method proof needs: running the app or dev server, browser automation, simulators, screenshots.

It never authorizes:

- Merging, enabling auto-merge, entering a merge queue, pushing to the default branch, or bypassing branch protection. Disable auto-merge and remove the PR from any merge queue if they're set, and report it.
- Replying to human reviewers or resolving their threads. Draft those replies and include them in the handoff.
- Touching production, deleting data, changing things outside the repo, closing a PR, or force-pushing any other branch.

Rules about *how* to test still apply (the right command, fixture, or check). Commits and PR text carry no AI attribution.

## Steps

1. **Finish the change.** Smallest change that meets the goal. If you're on the default branch, branch first.
2. **Prove it.** See "Proof" below.
3. **Checkpoint.** Ask the user once through the question tool (see "Asking the user"): what changed in two or three lines, the proof (screenshots, command output, blast-radius result), and how to run it locally (command and URL). Options: **Looks good, continue (Recommended)** / **Changes needed**. In the same call, ask the `pastack-judge` question for later: run a judge round with Fable and Astra after the reviews, or proceed without it. Apply any changes, re-prove, and ask again. After approval, run unattended to the handoff.
4. **Review it.** Run `pastack-council` and, in parallel, `pastack-interrogate`. Use the council members the user named, otherwise council's defaults. Add interrogate's verified findings to the council ledger like any member's. Loop council within its round budget; anything still open when it runs out goes in the handoff, and an open verified blocker blocks the merge gate. Re-run interrogate once on the final diff only if review fixes changed behavior code, and prove the blast-radius fact again if they touched what it depends on. Then, if the user said yes to judges at the checkpoint, run `pastack-judge` from step 2; an open ruling you verified as a must fix blocks the merge gate. Last of all, run step 7 of `pastack-council` on the final code, even if you ran the app for the checkpoint.
5. **File it.** Follow `pastack-file-pr` for the title and description, but skip its approval step and open a ready-for-review PR (`gh pr create` without `--draft`). Rebase onto the latest base first. Add one line to the description saying how the change was proven.
6. **Babysit it.** Follow `pastack-babysit-pr` with the overrides above and in "Bot comments". Get proof for each fix before pushing it.
7. **Stop at the gate.** See "Merge gate" and "Handoff".

Keep a watcher running from step 6 until the handoff (`watch_pull_request` in T3 Code, `pr-wait` elsewhere) so something wakes you when the PR changes. In T3 Code, call `unwatch_pull_request` before the handoff or before asking a question.

## Proof

Proof is evidence you observed in this session: command output, a reproduction, a screenshot. Use the most direct proof the change allows:

- Reproduce the original failure, apply the fix, then watch the same reproduction pass.
- Run what CI runs for the touched area (typecheck, lint, tests).
- Add one focused test that fails without the fix when the behavior has none and the repo has a test setup.
- For UI and runtime behavior, run the app and look. Green mocked tests don't prove the user experience works. If the repo has a `verify-<app>` skill, use it. Capture before/after screenshots against the base branch for every changed screen. Attach them to the PR when they help and you can upload them.
- Run `pastack-blast-radius` on the diff. Its safety fact must reach "ran it" or better; any confirmed risk gets fixed before the checkpoint.

If you can't find a way to prove a change, you don't have full confidence. Ask.

## Bot comments

- Status-only comments need no action; handle them as `pastack-babysit-pr` says.
- For a bot finding: verify it against the source. Fix it if real; if not, note the reason for the handoff. Then resolve the thread without a reply.

## Merge gate

All true on the latest commit:

- Your proof covers every change in the diff.
- Required checks are green.
- Review bots have finished, and each finding is fixed or declined with a reason listed in the handoff.
- No human review is requesting changes.
- The branch is up to date with the base and GitHub reports it mergeable.

## Asking the user

A plain message goes unseen and the thread looks finished. Ask through the harness's question tool so the thread shows it's waiting (`AskUserQuestion` in Claude Code, `request_user_input` in Codex, the question tool in T3). Put everything in the question: PR link if any, what you need, the options with your recommendation first.

Beyond the checkpoint, ask only when you can't continue alone: you can't prove the change, the gate can't pass and you can't fix it, the next step is outside the authorization above, the goal is ambiguous in a way that changes the result, or another PR makes this one obsolete. Decide everything else with sensible defaults and list those decisions in the handoff.

If no question tool is available or it returns nothing, take the safe path: stop and start your final message with the question.

## Handoff

Fetch the base and check the live PR: head, base, checks, reviews, mergeability. Confirm it's open, not a draft, and not set to merge on its own. If someone else merged it, report that.

- **Ready to merge**: the gate passes. Leave it open and unmerged.
- **Waiting for required approval**: only human approval remains. Confirm that's the real blocker.
- **Blocked**: what prevents readiness, what you tried, what's needed.

Report: PR link, final head SHA, verdict, proof, council score table, interrogate outcome, judge result or `not run`, bot findings fixed and declined with reasons, drafted replies to human reviewers, decisions you made, remaining risks. State plainly that the PR is open and unmerged.
