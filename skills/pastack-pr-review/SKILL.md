---
name: pastack-pr-review
description: Deep PR review in any repo, with council, interrogate and blast-radius unless the user says "quick". Shows proven findings as tick-to-approve checkboxes, then posts the approved ones as inline GitHub comments plus a verdict. Use for "review this PR", "review PR #N", "another round" / "review again" after the author pushed fixes, or reviewing a branch or diff before opening a PR.
---

# PR review

Review the change against the project's own standards and the council's checks, show the user the findings, and post what they approve from their `gh` account. Never post anything before that approval.

## 0. Resolve the target

Record the head SHA you review. Step 7 posts against it.

- **PR number or URL**: `gh pr view <target> --json ...` and `gh pr diff <target>`. Take `owner/repo` from the URL, or from `gh repo view --json nameWithOwner`.
- **Nothing given**: the current branch's open PR.
- **No open PR, or the user says "local" or "before I push"**: local mode. Review `git diff $(git merge-base HEAD origin/HEAD)...HEAD`, stop after step 5, and say how to open a PR when ready.
- **Closed, or this `gh` account already reviewed the current head**: say so and stop. Review drafts like any other PR.
- **This account reviewed an older head**: follow "Later rounds" instead of a fresh review.

## Later rounds (author pushed fixes)

1. **Load the last round.** Your login: `gh api user --jq .login`. Your reviews: `gh api repos/<o>/<r>/pulls/<n>/reviews --paginate`; the latest one's `commit_id` is the last reviewed SHA. Your inline comments and every reply to them: `gh api repos/<o>/<r>/pulls/<n>/comments --paginate` (replies carry `in_reply_to_id`). Also load each thread's resolved state.
2. **Settle each earlier finding.** Check the current code: **fixed**, **still open**, or **pushed back** (the author replied disagreeing). For pushback, verify their point against the code: if they're right, drop the finding; if not, it stays still open with a one-line reason.
3. **Review what changed since.** Run steps 1–4b on `git diff <last-reviewed-sha>..<head>` (steps 3b and 4b only if that delta changes behavior code), plus blast radius on anything that delta changes. If the old SHA is gone (force-push), diff the full PR and skip findings you already raised. Raise something new on code unchanged since the last round only if it breaks users or is a security hole.
4. **Present.** Show the round table in chat, then the approval list (step 5 format and tick-to-approve): still-open follow-ups first, then new findings.

   | Round | Head | Raised | Fixed | Still open | New | Score |
   |---|---|---|---|---|---|---|
   | 1 | abc1234 | 6 | – | – | – | 5/10 |
   | 2 | def5678 | – | 4 | 2 | 1 | 7/10 |

   Score: your 0–10 merge readiness for the current head. Any open must fix caps it at 5. Chat only, never posted.
5. **Post approved items.** A still-open follow-up is a one-line reply in its existing thread (`gh api repos/<o>/<r>/pulls/<n>/comments/<comment-id>/replies -f body='<text>'`), e.g. "still there, empty arr still hits line 42". New findings go through step 7 as inline comments. Fixed findings get no comment, and their threads stay for the author to resolve. Then decide the verdict as in step 6: `APPROVE` when nothing is open.

## 1. Learn this project's standards

Most conventions are never written down, so read them from the code: the siblings of each changed file and files of the same kind elsewhere. Also read `CLAUDE.md`, `AGENTS.md`, `.cursor/rules/*`, `.cursorrules` (at the root and in every directory the diff touches), `CONTRIBUTING.md`, style guides, and the lint and type-check config. For each of these, note how the repo does it and one real file that shows it:

- **Naming**: files, functions, variables, components, types, DB columns, routes.
- **Styling**: the design tokens, theme, or component library it reaches for.
- **Types**: `type` or `interface`, where they live, how they're named.
- **Constants and copy**: where strings, magic numbers, and translations go.
- **Logic**: where non-trivial logic lives relative to components and handlers.
- **Structure**: by feature or by layer, where tests and new files go.

Old code isn't automatically the standard. When the repo does something two ways, find out which way it's moving, and hold new code to the first of these that answers:

1. A written rule: the docs above, lint config, or an architecture or migration note.
2. The newer pattern: what recent merged PRs and `git log` move towards, even if most files still use the old one. Never cite code that is deprecated, marked legacy, or being migrated away from.
3. The dominant pattern, when nothing shows a move and it's sound.
4. The official docs for that framework or library at the version the repo pins, then widely accepted practice for that language. Use this when the repo has no pattern, or only a poor one. Read the page and name it; don't cite it from memory.

Don't ask a PR to clean up legacy code it only touches. Done when you can name the standard, and where it comes from, for every kind of file in the diff.

## 2. Understand the change

- Read the PR title and description (commit messages in local mode), the diff, and `git log` / `git blame` for the touched lines.
- Read earlier review comments on this PR and on recent PRs touching the same files. Don't raise anything already discussed and settled.

## 3. Review against every check

List every changed file first. Then make three separate passes over the whole diff, because one pass finds the biggest bug and skims the rest:

- **Behavior**: checks 1, 2, 7, 9 and the walks State, Failure, Old against new, Both sides.
- **Security**: check 8 and the walk Every entry point.
- **Quality**: checks 3, 4, 5, 6 and the walks Added code, Everyone pays.

Start three subagents in parallel, one per pass, even when the diff is small. Only if you have no way to start one, do the passes yourself one after another. Give each subagent the diff, the PR description, the standards from step 1, the full text of its checks and walks, and where the related repos are. Tell it to read every changed file, change and post nothing, and return every real problem with proof, small ones too; step 4 decides what gets raised. For a diff too big for one reader, split each pass by folder. Done when every pass has covered every file.

Checks 1–7 are the council's: read their definitions in step 3 of `../pastack-council/SKILL.md` first. This is what to add for a PR:

1. **Correct**: also race conditions, wrong error handling, partial failure, and empty, null, zero, or boundary inputs.
2. **Breaks nothing**: for everything whose signature, behavior, return shape, or name changed or went away (function, type, route, schema, event, exported constant), find its users *outside* the diff and check each still holds. Search for the raw string too: route, event, and queue names, config keys, reflection. When a change looks risky, find the one fact it's safe because of and check it against real code, not just callers: library source at the pinned version, wire formats, flags.
3. **Needed**: also abstractions with one caller, config nobody sets, and dead code.
4. **Scales**: does it hold if this pattern gets copied ten more times?
5. **Fast**: N+1 queries, needless re-renders, O(n²) where O(n) is easy, repeated network or disk calls.
6. **Readable and standard**: compare each new piece with the standards from step 1. When something is in the wrong place, name where it should live.
7. **Tests**: also changed behavior with no test, when sibling code has one.
8. **Security**: read the change as an attacker. For every input someone outside can control (params, body, headers, cookies, deep links, uploads, webhooks, stored content, `postMessage`), follow it to where it's used and try to abuse it:
   - Act as someone else: missing sign-in or ownership check, changing an ID to read another user's data, a check done only on the client, forged or replayed requests.
   - Run or reach something: SQL, command, or HTML injection, SSRF, path traversal, open redirect, unsafe deserialization.
   - Learn something: secrets or personal data in code, bundles, logs, URLs, or responses; answers that differ by status, message, or delay.
   - Use it up: no rate limit, a limit keyed on something the caller can fake, unbounded input, a price or discount trusted from the client.
   - Risky new dependencies, and tokens that live too long or reach too far.

   A finding names the attacker, the request they send, and what they get. An exploitable hole is always a must fix.
9. **Rollout**: migrations that can't roll back or that lock or rewrite large tables; new env vars or config with no default or missing from the env template; flags removed while still used, or added without the repo's usual kill switch; API, schema, or stored-data changes that break while old and new code run side by side, or that can't read old data.

### Walks

The checks find what is wrong on a line. These find what is missing. Do each one that applies, by name:

- **State**: list everything the diff stores or starts: flag, store, cache, file, cookie, timer, listener, handler, subscription. For each, who clears or updates it after success, failure, cancel, unmount, a second instance, a changed key or URL, and the next launch? Whatever nobody resets is a bug.
- **Failure**: for each call that can fail, hang, or return nothing, what does the user see? Look for failures shown as "empty" or as the wrong message, failures cached or never retried, no timeout on something that blocks a page, a forced unwrap or cast that crashes, and an error callback that loses the error.
- **Old against new**: when code is replaced, moved, ported, or copied into a V2, put both versions side by side. Account for every branch, field, prop, event, translation, header, and error the old one handled.
- **Every entry point**: for each new or changed route, handler, server action, or query, compare a secure sibling's sign-in check, permission check, input encoding, rate limit, and key.
- **Both sides**: for each value crossing a boundary (API, native bridge, event, URL, env), read what the other side really sends or expects, in its own repo when it lives there (step 4 says how): format, encoding, required fields, null. Check each platform's copy separately.
- **Added code**: write a table of every new function, component, style, type, constant, option, file, and dependency. For each: who uses it, what in the repo or installed packages already does it (search by what it does, not just its name), and whether it can be deleted, inlined, or replaced by something built in. Look for the usual AI leftovers: wrappers around one call, guards for cases that can't happen, styling or parsing a library's private output, options with one value, copied blocks, casts that hide a type problem, comments that repeat the code, tests that only repeat the implementation.
- **Everyone pays**: what does the diff add to a root layout, a shared bundle, app start, or every request or render, and who needs it there?

For each finding, record the file, line range, check, what's wrong, why it matters, and a suggested fix.

## 3b. Bring in the other reviewers

Run these on every first-round review, in parallel with your own pass. Skip them only when the user says "quick" or the diff has no code or config that runs (docs, copy). They work on the PR head, not the user's checkout: `git fetch origin pull/<n>/head`, then a worktree at the head SHA. In local mode, use the branch diff.

- **Council**: `pastack-council` in review-only mode, one round. Add step 3's walks to its brief.
- **Interrogate**: `pastack-interrogate`, with its worktrees at the PR head.
- **Blast radius**: `pastack-blast-radius`, run to a proven or "unproven" safety fact. This replaces check 2.

Invoke each skill by name rather than improvising its reviewers. Their findings are candidates: merge duplicates with yours and put every one through step 4.

Done when each has returned or failed. Step 5 opens with one line saying what ran, so a skipped or failed reviewer is visible: `Ran: council (Opus 7/10, Sol 6/10), interrogate (3 adversaries, 1 proven), blast-radius (fact proven by a run)`. Add the judges' scores or `judges: not run`.

## 4. Verify before you raise anything

Try to disprove every candidate before the user sees it:

- Re-read the exact lines and enough around them to confirm the behavior really happens. Trace it; don't infer it from a name or a pattern.
- A standards finding names its source from step 1: the written rule, a current sibling file, or the official docs page. No source, no finding.
- Drop it if it's already handled: validation upstream, a wrapping try/catch, a type guard, a test, a lint-disable with a reason, or the PR description says it's intended. A stated choice covers only what the description admits to: if it also crashes, loses data, or strands users, that's still a finding.
- Depends on code in another repo (a backend, a frontend, a package you own, a linked PR)? Go and read it before you raise anything; see below.
- Still not sure after checking? Drop it. A finding is stated as fact, never as "might be" or "consider whether".

### When it depends on another repo

Never write "the backend may…" or "this could break the app". Look it up; it's usually one search:

1. **Find the code.** A clone on this machine first (often beside this repo), otherwise `gh search code --owner <org>` and `gh api repos/<o>/<r>/contents/<path>`.
2. **Read the version that counts.** A package: the version the lockfile pins. A service: its default branch, or the linked PR's head when this PR depends on one. In a clone, run `git fetch`, then `git show` or `git grep` on that ref. Never switch branches, pull, or edit there.
3. **Check only the fact you need**: the field, format, status code, or default it really sends, or whether anyone calls this code.

Then raise it with that repo's `file:line` as proof, or drop it. If you can't reach the code, it's not a finding: list it under `Not checked` with the exact question to ask.

### The bar: must fix, or it isn't a comment

Every finding, including council, interrogate, and blast-radius ones, is a
**must fix** only when all three hold:

1. **It does real harm.** One of:
   - Behavior users or callers rely on changes or breaks: a crash, a dead end, wrong or lost data.
   - A security hole.
   - Merging it as is breaks a deploy or a release.
   - It makes a path users hit badly slow: name the number, such as queries that grow with the data or seconds of blocking. A few repeated cheap calls don't count.
   - It's badly written: it breaks a standard from step 1 in a way that costs the next person (name the source), or it's unneeded, duplicate, or over-built code you can name for deletion.
2. **It's proven.** You ran it, or traced the whole path in code you read, and can show the proof. Facts outside the diff come from their source: the lockfile for versions, the backend handler for API behavior, the registry for published versions, the build output for generated files. Can't check it, drop it.
3. **You would hold the merge for it.**

**Every proven bug goes on the list.** If it breaks behavior or causes a
problem for anyone, internal users included, raise it, however small or rare.
When it doesn't deserve holding the merge, it's a **suggestion**, which never
blocks. Suggestions need the same proof as a must fix: name the input or step
that triggers the bug. "Nothing protects against X", with no way to show X
happening, isn't a finding.

Beyond bugs, suggest at most five improvements, each worth the author's time,
and put small cleanups together in one. Drop everything else: nits, cases that
can't happen, wording that differs between translations.

Check these before calling anything a must fix. They are why authors decline comments:

- **Is it deliberate?** Look for the same choice in the PR description, replies,
  and sibling code. For a port, compare with the original: matching it isn't a
  bug. Unneeded code isn't excused by being written on purpose.
- **Who hits it?** Name the users and how often. When it only breaks on one
  platform or for one consumer, confirm in its repo that it uses this code. A bug that only debug or
  internal builds reach is a suggestion. Drop a cost, not a bug, that is capped
  and only reaches a small group.

Never a finding:

- Stale or badly worded docs, READMEs, JSDoc, code comments, test names, PR
  descriptions, and small copy typos.
- Rollout notes ("deploy X first", "no kill switch", version numbers). Put them
  under a `Merge notes:` line in chat.
- Questions ("intended?", "is this idempotent?"). Find the answer, then raise
  the bug or drop it.
- Taking back an earlier comment. Say it in chat.
- What a linter, type-checker, or CI already catches, and problems that were
  there before this diff and that it doesn't make worse. A new route, caller, or
  copy that exposes an old weakness does make it worse, so raise it.

One problem is one finding. When it repeats across files or repos, list the
places inside it. Leftover debug code is one finding too.

## 4b. Ask about the judge round

If step 3b ran, go to step 1 of `pastack-judge` before showing the approval list. It asks the user whether to run judges, and on a yes they rule on the verified list. Give the judges the findings you dropped too, with the reason. Zero findings still gets the question, since judges also look for what was missed. Whatever comes back is the list for step 5.

## 5. Show the findings and get approval

Start with the `Ran:` line from step 3b (or `Ran: quick review only`). Then a 0–10 merge-readiness score for the head (any open must fix caps it at 5; chat only, never posted), then a numbered list, must fixes first, most severe on top:

```
1. [must fix · correct] path/to/file.ts:42-46 — <what goes wrong, for whom, in plain words>
   Proof: <the run and its output, or the path traced with file:line>
   Suggested fix: <...>

2. [suggestion · needed] path/to/other.py:10 — <description>
   ...

Left out: <n>
- path/to/file.ts:12 — <what is true about it, and why it isn't on the list>

Not checked: <files or checks nobody covered, or "nothing">
```

`Left out` is for true things that aren't bugs, such as a sixth improvement, or that were there before this diff. A bug this diff causes never goes there. Neither does anything you disproved.

**No findings** is a normal result: say so and never pad the list. For a PR with nothing unchecked, ask one yes/no question ("Post an APPROVE review?"); on yes, post `APPROVE` with no body through step 7. In local mode, stop.

**Tick to approve**: with a structured question tool, use multi-select checkboxes. Only ticked findings get posted.

- Label: `N. [must fix · check] file:line`. Description: the issue and fix in one line.
- Put suggestions in their own question, titled as optional.
- The tool takes 4 options per question and 4 questions per call. Batch across questions ("Findings 1-4") and calls.
- "Other" can edit a finding or add one. Apply it, then re-confirm only that finding.

Without such a tool, let the user approve, edit, drop, or add findings in text until they confirm the final list. In local mode, stop here.

## 6. Decide the verdict

Ask as one single-select question, recommended option first and marked "(Recommended)":

- `APPROVE`: recommend when no must fix was found and `Not checked` is "nothing", even with suggestions posted. If the user dropped a must fix, name it here before they choose.
- `COMMENT`: the user wants to post a must fix without holding the merge.
- `REQUEST_CHANGES`: recommend when at least one must fix was approved.

## 7. Post to GitHub

The inline comments are the whole review; there is no summary body. Write the
approved findings to a temp JSON file, one object per inline comment:
`{"path": "...", "line": <int>, "body": "...", "start_line": <int, optional for multi-line>}`.

Then post with the shared script (don't hand-roll the GitHub API call), leaving `--body` unset:

```
python3 <this skill's directory>/scripts/post_review.py \
  --repo <owner/repo> --pr <number> \
  --commit <head SHA you reviewed> \
  --event <APPROVE|COMMENT|REQUEST_CHANGES> \
  --comments-file <path-to-json>
```

The script sits next to this SKILL.md.

Use `--dry-run` first if you want to sanity-check the payload before actually posting. Report the resulting review URL back to the user.

If posting fails, act on the error the script prints:

- **Head moved** (exit 2): the author pushed after your review. Review the delta, drop or re-anchor findings it touched, and rerun with the new SHA. Ask again only if the approved list changed.
- **One pending review per pull request**: the user has an unsubmitted draft review. Show them what's in it and ask; never delete it yourself.
- **Line not in the diff**: re-anchor that comment to the changed line that causes it.
- **Body required**: pass a single space via `--body`, never a summary.

## Writing style

Every posted comment reads like a teammate typed it quickly while reading the diff. Polish is what gives away an AI comment.

- One short line, under about 15 words, one point, with the fix folded in.
- Lowercase start, no closing period, fragments are fine. No markdown, emoji, or signature.
- Start a suggestion with `nit:` so the author knows it doesn't block.
- Write only about the code. Never mention the review process, a rubric, a score, a severity, or why you're raising it, and never announce that something is already fixed.
- Run it past the `pastack-unslop` word rules. This terse style wins over its whole-sentence and casing rules.

BAD

> There is no null check here, which will cause this to break on an empty array.

GOOD

> no null check, breaks on empty arr

BAD

> This follows the same pattern as line 40, so it should probably reuse that function instead of duplicating the logic.

GOOD

> same as line 40, reuse that fn

Don't run builds, tests, or typechecks yourself; CI covers those. Interrogate and blast-radius repros are the exception.
