---
name: pastack-judge
description: Final judge round by the latest Fable and Astra, after council, interrogate and blast-radius have all finished. Judges whether anything major was missed, whether each finding was valid, and whether the change is over-built, out of scope, or solving a case that never happens. Use when the user says "judge" or "judge round", or when council, pr-review or full-stop reaches its judge question.
---

# Judge

Council, interrogate and blast radius look for problems. Judges rule on the result: is anything major missing, was each finding right, and is every line of this change needed? Two judges, always asked for first, never run on your own decision.

## 1. Ask

The question comes once all three reviews have finished and their findings are settled. Skip it when the user already said yes or no to judges, or named the judge round themselves. In a delegated thread, don't ask and don't run it; say in your answer that no judge round ran.

Ask through the harness's question tool. Put the outcome in the question itself:

> Reviews are done: council <approved, or who hasn't and why>, interrogate <n proven, n fixed>, blast radius <proven or unproven>. Run a judge round with Fable and Astra, or proceed without it?

Options: **Run judges** / **Proceed without**. Recommend judges when the change touches auth, permissions, security, payments, possible data loss, or code many callers share, when it's large, or when a review ended without approval. Otherwise recommend proceeding.

Run judges only on a yes. No answer is not a yes: stop there and end your message with the question.

## 2. Judges

- Claude: latest Fable
- GPT: latest Astra

Both at high reasoning effort, set explicitly because the default can be low. Reach them, and handle one you can't reach, as step 2 of `../pastack-council/SKILL.md` says. Use fresh threads, never one that reviewed this change as a council member.

## 3. Brief (every round)

```
You are a final judge. Review only. Do not edit files, commit, push, comment on PRs, or start subagents.
This brief is complete: don't ask questions or wait for confirmation, and don't load pastack-grill, pastack-pr-review, pastack-council, pastack-interrogate or pastack-judge.
Repo: <absolute path>  Base: <sha>  Head: <sha, or working tree>
Intent: <intent>  Out of scope: <scope>  Checks: <results>
See: git diff <base> [-- <paths>]; git status --short (read untracked files).
First read the diff and the code around it and form your own view. Only then read the ledger.
Ledger: <every council, interrogate and blast-radius finding: id, claim, proof, and fixed / declined / raised, with the reason>
Rule on all four:
1. Missed: anything major nobody raised in correctness, security, performance, scalability, or quality against the repo's own standards.
2. Valid: for each ledger item, was the call right? Name real findings that were declined, and false or trivial ones that were accepted.
3. Needed: every file, layer, option, guard, and test serves the intent. Name what is over-built or out of scope and can be deleted, including code added to satisfy a reviewer. A missing test counts only if you name the realistic bug it would catch and why the existing checks miss it.
4. Realistic: for each problem, and each piece of code that handles an edge case, say who hits it and how. If it is impossible, or so rare that nobody would notice, it isn't a finding, and code written for it should go. A rare case still counts when it means a security hole, lost data, or wrong money.
Raise only what you would hold the merge for, with proof: a run, or the path traced by file:line. No nits. Nothing to raise is a good result.
Reply exactly:
SCORE: <0-10>
VERDICT: SATISFIED or CHANGES
RULINGS: <1-4, each ok or its ids>
J1 [missed|invalid|cut] <file:line or ledger id> <claim>. Proof: <proof>. Hit by: <who, how often>. Do: <action>
```

From round 2 on, send the same judges what you did with each ruling (`done:` / `disagree:` with evidence), the other judge's open rulings, and the change since the last round. Ask them to mark each earlier id `resolved` or `still open: <reason>`.

## 4. Act on the rulings

Check every ruling yourself before acting; a judge can be wrong too. Wait for both judges first. As each replies, tell the user in one line, e.g. `Astra, judge round 1: 8/10, 1 cut`.

- **Your own change**: make the smallest fix for a `missed` ruling, undo the fix behind an `invalid` one, and delete what a `cut` names. Re-run the checks. Prefer the version with less code when the judges split.
- **Someone else's PR**: change the findings list, never the code. Drop or downgrade `invalid` findings, and add a `missed` or `cut` one only after it passes step 4 of `../pastack-pr-review/SKILL.md`.
- **Disagree**: send your evidence back next round.

## 5. Loop

Start a new round after any change to the code or the findings list, or when a ruling is disputed. Done when both judges return SATISFIED on the current version.

After 3 rounds without that, stop and ask the user: list each open ruling with both sides in a line or two, and offer **Run more rounds** / **Proceed as is**. In an unattended run, such as full stop, put the open rulings in the handoff instead.

## 6. Report

Chat only; nothing about judges goes on GitHub. Give a score per judge per round, what was missed, which findings were overturned, what was cut with the diff size before and after, and anything still open. If the user declined the round, one line: `Judges: not run`.
