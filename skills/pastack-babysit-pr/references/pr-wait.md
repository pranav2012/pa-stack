# pr-wait

The watcher for harnesses without `watch_pull_request`.

Use `../scripts/pr-wait` (call it by absolute path).

```bash
pr-wait <pr> [--repo owner/name] [--until ready|green|any-change]
```

It prints one line per real event. Exit 0: the `--until` condition is met or the PR merged. Exit 1: it needs you (required check failed, conflicts, unresolved threads, PR closed). Exit 2: bad input.

- `ready`: required checks green, Greptile or Macroscope reviewed the head, no unresolved threads. Use only when the repo has Greptile or Macroscope; otherwise it waits forever for them.
- `green`: required checks only. Default for repos without those bots.
- `any-change`: exit on the first event.
- `quiet`: required checks green and nothing new for `--quiet-minutes` (default 20). Use when the user says "watch for N minutes, then stop if green and no new comments".

Pick the mode by checking which bots have commented on recent PRs in this repo.

In Claude Code, run it with the Monitor tool (`timeout_ms: 3600000`) so each line wakes you. Elsewhere, run it as one long command; it ends on its own.

Start it again after you push, after handling an exit 1, and after a resume. It remembers what it already reported. If it says another pid already watches the PR, don't start a second one.
