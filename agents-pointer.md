## pastack skills

- **Delegated work:** if another agent gave you this task, its brief replaces the ask-first rules here and above. Do the work, don't stop to ask for confirmation, and answer in the brief's format. Load `pastack-grill`, `pastack-architect`, `pastack-pr-review`, `pastack-council`, `pastack-interrogate` or `pastack-judge` only if the brief names it.
- My skills are the `pastack-*` set. When a pastack skill and a built-in or plugin skill both fit (code review, debugging, filing PRs), use the pastack one.
- Load `pastack-principles` before writing code, `pastack-typescript` before touching .ts/.tsx, `pastack-debug` when something is broken or failing, `pastack-how` when I ask how a repo, service or feature works, `pastack-grill` to ask clarifying questions before non-trivial work, and `pastack-architect` when I ask you to make a plan for a code change. "Discuss" means talk it through and change nothing, without architect.
- Manual-only pastack skills: full-stop, upstream. Suggest one by name when it would clearly help (for example full-stop when a change is ready to ship), but don't run it unless I ask.
- Skill source lives in `~/pa-stack/skills/`. To change a skill, edit it there, run `~/pa-stack/sync.sh`, then commit. Never edit the installed copies.
- Never add AI attribution (Co-Authored-By trailers, "Generated with", model footers) to commits, PRs, or GitHub comments.
