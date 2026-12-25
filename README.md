# pastack

Skills that make coding agents plan, review, prove and ship changes the way a careful engineer would. One source, installed into Claude Code, Codex, Cursor, opencode and Gemini.

- **Reviews that prove their findings.** Three reviewers read every changed file for behavior, security and quality. A finding needs proof, and nothing is posted until you tick it.
- **A second opinion from another model.** Claude and GPT review the same change, and disagreements are settled with evidence.
- **You stay in control.** It asks before posting, never merges on its own, and says what it didn't check.

## Does it help?

We took 13 public pull requests that were merged with a bug someone had to fix later, and asked for a review of each one twice: once from Claude Code with no skills, once with pastack's quick review. Same model, same code, same read-only tools.

| | No skills | With pastack |
|---|---|---|
| Known bugs found | 10 of 13 | **12 of 13** |
| Typical time per review | 0.9 min | 3.8 min |
| Typical cost per review | $0.59 | $4.04 |

It found three bugs that the plain review missed, and left one as an open question that the plain review reported. It's also about four times slower and seven times more expensive, so it suits changes where a missed bug costs more than a few dollars. This is a small test with one run each, and it covers only the PR review skill. [Method, every result and the limits](benchmarks/README.md).

## Install

```
git clone https://github.com/pranav2012/pa-stack ~/pa-stack
~/pa-stack/sync.sh
```

`sync.sh` does two things, only for tools you already have:

- copies the `pastack-*` skills into each tool's skills folder
- adds a short marked block to your global `CLAUDE.md`, `AGENTS.md` or `GEMINI.md`, so the right skill loads on its own. To skip it, run `git -C ~/pa-stack config pastack.pointer false` first. [Read the block](agents-pointer.md); it includes rules such as no AI attribution in commits.

To update, run `git -C ~/pa-stack pull && ~/pa-stack/sync.sh`. To remove everything, run `~/pa-stack/uninstall.sh`.

You need `git`, `python3`, `rsync`, and `gh` signed in for the PR skills. Council and judge work best with both Claude and GPT available; a model that can't be reached is reported, never swapped.

## Try these first

| Say | What happens |
|---|---|
| "review PR #123" | Finds real problems, shows proof, posts only what you tick |
| "council" | Two models review your own change, fix what they agree on, then it's run locally |
| "make a plan" | Two designs merged into one, and you approve before any code |
| "this is broken" | Reproduces the bug first, then fixes the cause |
| "gtg?" | One table: what's ready to merge and what's blocking the rest |

## Day to day

Plain sentences trigger the automatic skills. Manual ones need their name (`/pastack-full-stop`, or "use pastack-full-stop").

**Picking up a ticket**
- "how does the checkout flow work?", "check how the billing service works" → `pastack-how`, short answer first, full walkthrough if you ask
- Fuzzy requirements: "grill me on this" → `pastack-grill` (also asks clarifying questions before any non-trivial task)
- "make a plan" → `pastack-architect` (Claude + GPT designs, you approve before code). "discuss" stays a normal conversation

**Writing code**: nothing to type. `pastack-principles`, `pastack-typescript`, and `pastack-unslop` apply on their own.
- "this is broken / flaky / slow" → `pastack-debug`

**Before pushing**
- "what could this break?" → `pastack-blast-radius`
- "council" (Claude + GPT) → review loop, 3 rounds (up to 5 to check late bug fixes, or for auth, payments, or data loss), on your change, with progress lines as members reply. Also runs interrogate and blast-radius ("council only" skips them), then asks if you want a judge round. Last, runs the site or app locally to reproduce the bugs and confirm the fixes (backend changes are traced in code only)
- "judge round" → latest Fable + Astra give the final ruling: anything major missed, findings that weren't valid, code that's over-built, out of scope, or for cases that never happen. Loops until both are satisfied, 3 rounds, then asks you. Never runs without your yes
- "interrogate" → adversarial review, only proven findings survive

**Shipping**
- "file a PR" → text shown first, then one question: open and babysit, or open as a draft
- "gtg?" / "what's pending?" → `pastack-pr-status`, one table for every PR in the thread
- "babysit PR #123" → fixes CI and bot findings itself, asks before replying ("no reply" to just resolve bot threads; "watch 20 mins then stop" works)
- "**full stop**" → proves, pauses once for you to check, then reviews (council + interrogate), files, and babysits unattended, stops before merge. The checkpoint also asks if you want judges.

**Reviewing others' work**
- "review PR #456" → `pastack-pr-review` with council, interrogate, and blast-radius ("quick review PR #456" skips those three), asks if you want judges to check the findings, posts only the findings you tick; "another round" after fixes follows up on open threads and reviews only what changed

## Skills

| Skill | Use it for | Based on |
|---|---|---|
| `pastack-pr-review` | "review this PR" / "review PR #N". Deep review plus council, interrogate, and blast-radius; three reviewers (behavior, security, quality), facts in other repos checked there first; proven bugs plus up to five optional improvements, tick to approve, posts inline comments as you. | - |
| `pastack-file-pr` | "file a PR". Problem-first title and description, shown for approval, opened ready (and babysat) or as a draft. | tstack `file-pr` |
| `pastack-babysit-pr` | "babysit PR #N". Watches CI and review bots (T3 `watch_pull_request`, else `pr-wait`), pushes fixes itself, asks before any reply or thread resolve. | tstack `babysit-pr` |
| `pastack-pr-status` | "gtg?", "ready to merge?", "what's pending?". Read-only table of CI, threads, approvals, and merge order. | - |
| `pastack-blast-radius` | "what could this break". Finds breakage outside the diff and proves the safety fact by running code. | pstack `blast-radius` |
| `pastack-interrogate` | "interrogate this". Parallel adversaries; only findings a run proves survive. Runs only when named. | pstack `interrogate` + `arena` |
| `pastack-council` | "council". Claude + GPT review in parallel (T3 `delegate_task`, or CLIs elsewhere); fix, loop within a round budget. Review-only on other people's PRs. Every round checks correctness, callers, unneeded code, scale, speed, readability, and behavior tests, plus security on your own changes, which it also runs locally at the end. Scores stay in chat. | tstack `council` |
| `pastack-judge` | "judge round". Latest Fable + Astra rule on a finished review: missed, invalid, not needed, not realistic. Always asked first. | - |
| `pastack-unslop` | Removes AI-sounding patterns from PR text, docs, and messages; one-line casual style for Slack and replies. Used by the other skills. | pstack `unslop` |
| `pastack-how` | "how does X work", "where should this live". | pstack `how` |
| `pastack-full-stop` | "full stop". Proves the change (incl. blast-radius), one checkpoint for you, council + interrogate review, ready-for-review PR, babysits (resolves bot threads without replies), stops before merge. Manual only. | tstack `full-stop` + `full-send` |
| `pastack-architect` | "make a plan", "architect this". Claude + GPT each sketch a design, merged, you approve before code. | pstack `architect` |
| `pastack-debug` | Hard bugs: build a red feedback loop first, shrink, ranked hypotheses, tagged probes, regression test. | mattpocock `diagnosing-bugs` |
| `pastack-typescript` | Strict TS rules for .ts/.tsx. | pstack `typescript-best-practices` |
| `pastack-grill` | "grill me", and clarifying questions before non-trivial work. Rounds of numbered questions with recommended answers until every decision is settled. | mattpocock `grilling` |
| `pastack-writing-for-agents` | How to write skills and CLAUDE.md / AGENTS.md. Used when editing pastack itself. | mattpocock `writing-for-agents` |
| `pastack-upstream` | Checks pstack, tstack, and mattpocock/skills for changes since the last port, recommends what's worth porting, ports what you approve. Manual only. | - |
| `pastack-principles` | Engineering rules applied while coding: smallest change, speed and scale, root causes, prove it works, behavior tests, boundaries. | pstack principle skills |
| `pastack-ensure-vpn` | Read-only check that private dev/test hosts answer through a shared tailnet subnet router, run before work that needs them. Exit 0 / 2 (needs a human) / 3 (host not routed). | - |

"Manual only" skills run only when you call them by name: `disable-model-invocation: true` in SKILL.md for Claude Code, and `policy.allow_implicit_invocation: false` in `agents/openai.yaml` for Codex. `sync.sh` refuses to run if the two disagree. Cursor, opencode, and Gemini have no equivalent, so there they can still trigger on their own. A manual skill can't be invoked by another skill, so skills that build on one read its `SKILL.md` directly.

## Layout

```
skills/<name>/SKILL.md     one folder per skill, plus scripts/ or references/ when needed
sync.sh, uninstall.sh      install into, or remove from, every tool
agents-pointer.md          the block sync.sh adds to each tool's global instruction file
check.sh                   validates every skill; also runs on every pull request
upstream.json              upstream commit each source was last ported from
benchmarks/                how the numbers above were measured
.githooks/                 optional: check before a commit, sync after a commit or pull
```

## Contributing

Ideas and fixes are welcome, see [CONTRIBUTING.md](CONTRIBUTING.md). If you edit skills often, turn the hooks on with `git config core.hooksPath .githooks`; they check and install every commit. Set `git config pastack.autopush true` to push each commit too.

## Credits

14 of the 19 skills are adapted from [cursor/plugins pstack](https://github.com/cursor/plugins/tree/main/pstack), [t3dotgg/tstack](https://github.com/t3dotgg/tstack) and [mattpocock/skills](https://github.com/mattpocock/skills). The table shows which. Their licenses are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). pastack is [MIT licensed](LICENSE).
