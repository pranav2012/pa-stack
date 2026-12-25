# Contributing

Ideas, bug reports and pull requests are welcome. Every change reaches `main` through a pull request that the maintainer reviews.

**Something a skill got wrong?** Open an issue with what you asked, which tool and model you used, what it did, and what you expected. Remove private code first.

**Changing a skill**

1. Fork, branch, and edit `skills/<name>/SKILL.md`. Never edit the installed copies.
2. Keep it short and general: no company names, private repos, personal paths, or tokens. `skills/pastack-writing-for-agents` has the style rules.
3. Run `./check.sh`. The same check runs on your PR.
4. In the PR, show the real case that made you want the change, and what the skill did before and after. One skill per PR.

Skills are instructions that agents follow, often with access to a shell, so changes to scripts, posting, pushing, or approval steps get extra care in review.
