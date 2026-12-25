---
name: pastack-babysit-pr
description: Watch a pull request through CI and review bots (CodeRabbit, Greptile, Macroscope, Copilot, etc.). Fixes real CI failures and verified bot findings and pushes them itself, but asks before posting any GitHub reply or resolving a thread. Never merges unless told to. Use when the user asks to monitor, watch, or babysit a PR.
---

# Babysit PR

What runs on its own: diagnosing failures, verifying findings, committing and pushing fixes.
What needs the user first: posting any comment or reply, resolving or dismissing threads, force-pushing, closing the PR, merging.

When the user says "no reply" or "resolve, no reply" for a PR, that's standing approval for that PR: resolve bot threads whose finding you fixed or verified as not worth fixing, without posting a reply. It never covers human reviewers' threads.

## Waiting

Never write your own polling or `sleep` loop. Use one watcher per PR: `watch_pull_request` in T3 Code, `pr-wait` everywhere else. Never run both on the same PR; every watcher on a GitHub account shares one rate limit.

### In T3 Code: `watch_pull_request`

Handle the existing checks and comments first, then call `watch_pull_request` and end your turn. T3 Code wakes you when a check fails, required checks pass, someone comments or reviews, or the branch conflicts.

- Only the thread that owns the PR watches it. A delegated child (a reviewer, a council member, any `delegate_task` child) never calls `watch_pull_request`.
- A wake is news, not a merge decision. Check the state yourself.
- Call `unwatch_pull_request` before you stop: when the PR is ready, when blocked, and before asking the user anything (including reply approvals below). A merge or close ends the watch on its own.
- "Stopped watching, could not read it" usually means the GraphQL rate limit is used up. Check `gh api rate_limit --jq .resources.graphql`; if `remaining` is near 0, wait for `reset` with one background command, then watch again. Never re-watch in a tight loop.
- It reports conflicts but not BEHIND, so check that yourself before calling the PR ready.

### Everywhere else: `pr-wait`

Read `references/pr-wait.md` before starting it: modes, exit codes, and restarts.

### Events that need nothing

When an event needs no action, end your turn without a message. Never post or say "still waiting".

Status-only comments need no action: test-status posts, quality-gate results, coverage reports, "review rate limit reached" and "draft PRs are not reviewed" notices, and bot summaries with no findings. `pr-wait` skips most of them; `watch_pull_request` doesn't, so a wake that brings only these ends the turn silently.

Quiet-period stop in T3 Code: when the user asked for one, note the time of the last real event. On each wake after that, if required checks are green and nothing actionable arrived within the period, unwatch and finish.

## Handling events

Only act on checks and comments newer than the latest push.

CI failures:
- Read the actual failing log (`gh run view <id> --log-failed`), not just the check name.
- Separate real failures from infra flakes (timeouts, runner errors, registry outages, unrelated flaky tests). For a flake, rerun the job once (`gh run rerun <id> --failed`). If it fails the same way twice, treat it as real.
- Fix real failures at the root cause, not by skipping or loosening the test.

Bot and reviewer findings:
- Verify every finding against the source before changing anything. Bots are often wrong.
- Real bug in the intended behavior: fix it.
- Not worth fixing (false positive, unneeded test, guard for an edge case that can't happen, extra compat layer, tiny perf cost): don't change code. Draft a short reply with the reason.
- Findings from humans: never act on them without telling the user, since they may need discussion.

Keep the PR the size the goal needs. Review loops grow PRs one cheap fix at a time. Prefer the fix that deletes or narrows code, and list anything declined as a follow-up. If review fixes make the PR noticeably bigger, stop before pushing more and ask the user: what grew, why, and what you could drop.

## Committing and pushing fixes

- One small commit per logical fix, following the repo's commit message style. No AI attribution or co-author trailers.
- Run the relevant local checks (lint, typecheck, the affected tests) before pushing when the repo makes that cheap.
- Plain `git push` only. If a rebase is needed (pr-wait reports BEHIND/DIRTY, or base commits touch this PR's files), ask the user before rebasing and force-pushing with `--force-with-lease`.
- After each push, tell the user in one or two lines what you fixed and why, then restart the watcher.

## Replies and threads (ask first)

Batch pending replies. Show the user each one: the thread link, the finding, your verdict (fixed in <sha> / declined because ...), and the exact reply text. Ask for approval with the structured question tool if available (one option per reply, tick to post), otherwise in text. Post only the approved ones, and resolve a thread only after its reply posted and the user approved resolving.

Reply style: short, human, no AI attribution, no mention of being an agent or of this process. Lead with the conclusion and cite the code, check, or commit. Run it through the `pastack-unslop` word rules.

## Rate limits

`gh pr create/view/checks` use GraphQL. When GraphQL is used up, REST has a separate limit: `gh api repos/<owner>/<repo>/pulls/<n>` and `gh api repos/<owner>/<repo>/commits/<sha>/check-runs`. Check with `gh api rate_limit --jq .resources.graphql`.

## Finishing

Stop when pr-wait exits 0, and report the PR as ready: checks green, threads handled, anything declined listed as follow-ups. If the PR is a draft, say so and offer `gh pr ready`.

Merge only if the user explicitly asked. Right before merging, `git fetch` and recheck. Never merge when the PR is BEHIND or DIRTY, or when base commits that landed after the last green run touch this PR's files.

If an overlapping PR makes this one obsolete, stop watching and tell the user. Never close it without approval.
