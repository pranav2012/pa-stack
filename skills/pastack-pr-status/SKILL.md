---
name: pastack-pr-status
description: Read-only status of one or more pull requests - CI, open comments, approvals, conflicts, merge order, and a verdict per PR. Use for "gtg?", "ready to merge?", "ready for human review?", "safe to merge?", "what's pending?", "any update on the PRs", or "share all the PRs".
---

# PR status

Answer "are we good to go?" from GitHub's live state, not from what this thread remembers. Read only: change nothing, post nothing.

## 1. Collect the PRs

Use the PRs the user names. Otherwise use every PR linked to this thread (`list_thread_pull_requests` in T3 Code) or opened or reviewed in it, and failing that the current branch's PR. Done when every PR in the conversation is on the list or named as left out.

## 2. Read each one

- `gh pr view <n> -R <repo> --json number,title,url,state,isDraft,mergeable,mergeStateStatus,reviewDecision,headRefOid,headRefName,baseRefName`
- `gh pr checks <n> -R <repo> --json name,bucket,link`
- Unresolved threads: `gh api graphql` on `pullRequest.reviewThreads { nodes { isResolved comments(first: 1) { nodes { author { login __typename } url } } } }`. Count bots (`__typename` is `Bot`) and humans separately.

For each failed check, open the log far enough to say what failed.

## 3. Work out the order

A PR waits on another when its base is that PR's branch, when it uses a package version or API the other one ships, or when its description says so. For PRs in different repos, say whether one can go live alone, and what breaks in between if not.

"Safe to merge?" also asks about breakage. Reuse a `pastack-blast-radius` result only if it covers the current head; otherwise run it before answering yes.

## 4. Answer

First line: the answer for the whole set, such as "2 of 3 ready, web #12 has a failing test". Then:

| PR | CI | Open threads | Approval | Verdict |
|---|---|---|---|---|
| [web #12](url) | 1 failing: lint | 2 bot | approved | fix lint |

Verdict is one of: **ready to merge**, **ready for human review**, **waiting on** (a named person, PR, or check), or **needs work** (what). A draft, a conflict, a branch behind its base, or unfinished checks is never "ready to merge".

Below the table, add the merge order if it matters and the one next step for each PR that isn't ready. Skip PRs already merged unless the user asked for all of them.
