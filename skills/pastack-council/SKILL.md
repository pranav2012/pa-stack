---
name: pastack-council
description: Review a change or plan with a council of strong models from different providers (Claude and GPT by default), fix what they agree on, and loop within a round budget, with interrogate and blast-radius alongside. Review-only on someone else's PR. Use when the user says "council" or asks for a cross-model review.
---

# Council

Get independent review from one strong model per provider, act on the useful findings, and repeat until every member approves or the round budget runs out.

**Review-only mode**: when the change is someone else's PR, the user says not to fix, or `pastack-pr-review` calls this skill. Run one round, verify each finding yourself (first two sentences of step 4), and hand the verified list to the caller or the user. Change no code and skip steps 5 to 7.

## 1. Before the first round

- Address known issues first: outstanding PR comments, bugs you already know about, failing checks. Give the council the current implementation, not one you already plan to change. Skip this only if the user wants to throw the implementation away and explore new ideas.
- Scope: what the user names, otherwise the branch diff from its merge base with the base branch, plus uncommitted changes. Run `git status --short`; don't include unrelated changes. If they don't separate cleanly, ask.
- Write the intent and what's out of scope in one or two sentences.
- Run the relevant checks (lint, typecheck, affected tests) and note results.

## 2. Members

Default council: the latest flagship from each of these providers, at high reasoning effort:

- Claude (Opus)
- GPT (Sol)

If the user names members in the request or in CLAUDE.md / AGENTS.md, use those. Never hardcode a model ID; resolve the latest at run time.

"Council only" skips steps 6 and 7.

How to reach them:

- **T3 Code**: call `orchestrator_capabilities` to resolve the models, then start one `delegate_task` per member in parallel (`role: "review"`, `mode: "async"`). Save each `taskId`; use a new `clientRequestId` per round.
- **Elsewhere**: use the harness's own subagent for its own provider. For the other provider, use its CLI in read-only mode if installed: `codex exec -s read-only -m <gpt model> "<brief>"` for GPT, `claude -p --permission-mode plan "<brief>"` for Claude.
- If a member can't be reached, tell the user. Never substitute a different model.

## 3. Brief (every round)

Delegates don't share your history, so the brief must stand alone:

```
Review only. Do not edit files, commit, push, comment on PRs, or start subagents.
This brief is complete: don't ask questions or wait for confirmation, and don't load pastack-grill, pastack-pr-review, pastack-council, pastack-interrogate or pastack-judge.
Repo: <absolute path>  Base: <sha>
Intent: <intent>  Out of scope: <scope>  Checks: <results>
See: git diff <base> [-- <paths>]; git status --short (read untracked files).
Read the surrounding code, then check the diff against every one of these:
1. Correct: bugs and mismatches with the intent.
2. Breaks nothing: callers and consumers outside the diff behave the same unless the intent changes it.
3. Needed: name any code, file, layer, option, guard, dependency, or test that could be deleted with the intent still met.
4. Scales: works at the data size and traffic this code really sees, and still holds up when the next person copies the pattern. Don't ask for abstractions for needs nobody has yet.
5. Fast: no avoidable repeated queries or requests, blocking work, re-renders, or bundle weight on a path users hit.
6. Readable and standard: follows the repo's own patterns (name the sibling file) and the framework's documented way. No filler comments or names that restate the code.
7. Tests assert behavior callers can observe, not implementation details. Ask for a new test only if you name the realistic bug it would catch and why the existing checks miss it. Flag tests that add nothing.
Skip personal style, rare paths, and costs nobody would notice, or mark them nit.
Severity: blocker = intended case is wrong. should = a real bug callers will hit, or a failure of 3-7 you can prove: what to delete, which input makes it slow, or which pattern it breaks. nit = everything else.
Reply exactly:
SCORE: <0-10>
VERDICT: APPROVE or CHANGES
CHECKS: <1-7, each ok or its finding ids>
C1 [blocker|should|nit] <file>:<line> <claim>. Fix: <suggestion>
```

On the user's own change, also paste check 8 (security) and the walks from step 3 of `../pastack-pr-review/SKILL.md` into the brief, and its rule for facts that live in another repo (step 4). Extend its `CHECKS` line to 1-8. An exploitable hole is a blocker.

From round 2 on, also send the ledger (`fixed:` / `disagree:` / `declined:` with evidence) and the change since the last round, and ask each member to mark its earlier ids `resolved` or `still open: <reason>`.

Check each member's findings as its reply arrives, but edit nothing in scope until every member has replied. A timeout, error, or empty reply is not approval.

Progress: as each member replies, tell the user in one line, e.g. `Sol R2: 8/10, 2 open (1 should)`. When a round ends, one line on what you're fixing next or that the council approved.

## 4. Answer findings

Check each finding and its severity yourself. Merge duplicates across members.

- Agree: make the smallest fix. Prefer deleting or narrowing code over adding a lock, cache, helper, or option. Add one focused test only if the intent needs it.
- Disagree: say why with evidence (`file:line`, test, output). It goes back to the member next round.
- Nit or out of scope: decline in one line and list it as a follow-up.

Keep a ledger: id, member, severity, outcome. Re-run checks and `git diff --shortstat <base>` after fixing. If review grew the diff, cut first. If it's still noticeably bigger than before the review, stop and ask the user before going on: what grew, why, and what you could drop. In an unattended run, keep only the blocker fixes and list the rest in the handoff.

Fight scope creep. Members will keep finding more; your job is to keep the change the size the goal needs. Don't agree just to end the loop.

## 5. Loop within the budget

Start a new round after any fix to behavior code. Stop when every member returns APPROVE on the current diff with no blocker or should open, and you have no concern of your own.

Budget: 3 rounds, or 5 when the change touches auth, permissions, security, payments, or possible data loss, or the user sets a number. Stop early when a round returns only nits.

- **Check round 3's fixes.** On the default 3, if round 3 led to a fix for a verified blocker or should, run round 4, and round 5 if round 4 did the same. These rounds check only the fixes since the last round and the code they touch; say so in the brief.
- **After round 5**, or the number the user set, only a verified blocker, open or just fixed, earns another round.
- **Rare cases don't earn a round.** If only an unusual sequence of actions or timing triggers it and the harm is small, put it in the report for the user to decide.
- **New work starts a new count.** When scope is added or behavior code changes for a reason other than a review or judge finding after the council finished, start again at round 1 on that change only.

Everything still open when the loop stops goes to the user in the report. Running out of budget is not approval; say which members had not approved, and name any fix no member reviewed.

If the same item is still disputed after two replies, stop looping on it: show both sides in two or three lines each and let the user decide.

Don't push during the loop. Push afterwards only if the user asked to push, ship, or update the PR. Commit messages carry no AI attribution.

## 6. The other reviews, then the judge question

On the user's own change, council doesn't review alone. Start these with round 1, unless the caller already runs them or the diff has no code or config that runs:

- `pastack-interrogate`: add its verified findings to the ledger like any member's. Re-run it once on the final diff only if fixes changed behavior code.
- `pastack-blast-radius`: fix any confirmed risk. If later fixes touch what its safety fact depends on, prove the fact again. For a plan with no code yet, skip it.

When council, interrogate and blast radius have all finished, go to step 1 of `pastack-judge`, which asks the user whether to run a judge round. Skip this when the caller asks that question itself. Go on to step 7 after the judges finish or the user declines them.

## 7. Run it for real (the user's own change only)

The very last check, once every review is settled and every fix is in. Never on someone else's PR.

- **Website**: start it locally and use it in a browser.
- **App**: run it on whichever simulator or emulator is available, both platforms when the change touches both.
- **Backend, or nothing a user can see**: don't run it. Trace the final code instead and say so. For a mixed change, run only the frontend part.

Use the repo's own run command and the harness's browser or device tools. Point it at a test or local backend, never production, and don't make real payments or bookings or send real messages. If it needs a login or secret, ask for it.

1. **Bugs that were found**: reproduce each one on the code from before its fix, in a separate worktree, then repeat the same steps on the final code. If one never appears, look again at whether its fix is needed. Keep the fix when the bug needs timing, data, or an attacker you can't recreate locally, and say it wasn't reproduced.
2. **The change itself**: do what the user asked for, start to finish, plus the likeliest failure, such as offline, empty, or an error reply.
3. **What's around it**: open the screens that share the changed code and check that nothing else broke. Watch the console and logs for new errors.

If something is wrong, fix the cause, have the council check that fix only, and repeat the steps it affects. After two such fixes, stop and ask the user, or put it in the handoff in an unattended run. Afterwards, stop only what you started and remove the worktrees.

If it can't run here, say why and what stays untested. Never report a bug as reproduced or fixed unless you saw it.

## 8. Report (chat only)

Nothing about the council goes on GitHub: no PR description section, no comment, no model names.

Report to the user:

| Member | Round 1 | Round 2 | ... |
|---|---|---|---|
| <model> | 6/10 | 9/10 | |

Write `no score` when a member gave none; never invent one. Include token usage per member when the harness returns it. Then: rounds run, what interrogate proved, the blast-radius fact and whether it was proven, the judge result, what the real run showed (each bug: reproduced, fixed, or not testable here, with a screenshot where it helps), what changed because of the reviews, diff size before and after, fixed and declined findings with reasons, anything left for the user to decide, and whether anything was pushed.
