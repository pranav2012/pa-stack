---
name: pastack-upstream
description: Check pstack, tstack, and mattpocock/skills for changes since pastack last ported from them, recommend what's worth porting, and port what the user approves.
disable-model-invocation: true
---

# Upstream

pastack adapts skills from three upstream repos. `~/pa-stack/upstream.json` records which upstream commit each source was last ported from, and which upstream skill folders each pastack skill is based on.

## 1. Report

Run `python3 <this skill's directory>/scripts/upstream_check.py`. It lists, per source: changed files grouped by the pastack skill they affect, and upstream skills pastack doesn't track (flagging brand-new ones).

If everything is up to date, say so and stop.

## 2. Read and recommend

For each affected pastack skill, read the upstream diff (`--diff`, or the compare link) and the current pastack version. Classify each change:

- **Port**: a real improvement (better steps, a fixed bug, a sharper rule) that fits pastack.
- **Skip**: wording churn, harness-specific changes (Cursor model config, pstack-models rules, T3-only internals pastack already handles), or anything that conflicts with pastack's rules.
- **Conflict**: changes that reintroduce things pastack removed on purpose. Name them so they never get ported by accident: AI attribution (model footers, "🤖 responding on behalf of", council score tables in PRs), acting without asking where pastack asks first, `leaving-pr-comments`, never-block-on-the-human, merging without explicit permission.

For new upstream skills, say in one line each what it does and whether it's worth adding.

Present the list, most valuable first, and ask which to port (structured question tool if available).

## 3. Port what's approved

- Adapt, don't copy: keep pastack names, paths (`~/pa-stack`), the ask-first behavior, no attribution, and the voice of the existing skill. Follow `pastack-writing-for-agents`.
- If a port adds a new upstream folder to a pastack skill, add it to that skill's list in `upstream.json`. For a newly added skill, add its entry too, and add the upstream license to `THIRD_PARTY_NOTICES.md` if the source is new.
- Mark each fully reviewed source as ported: `upstream_check.py --mark <source> <latest sha>`. Mark a source even if every change was skipped, so the same changes don't come back next time. Don't mark a source that still has undecided changes.
- Commit in `~/pa-stack` with a plain message listing what was ported. The git hooks validate and sync to every tool.

## Report

Per source: ported, skipped (with reasons), conflicts declined, new skills added, and the sha now recorded.
