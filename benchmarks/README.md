# PR review benchmark

Does `pastack-pr-review` find real bugs that a plain review misses? Run in December 2026 with Claude Opus 5.6 in Claude Code.

## Results

| Pull request | Bug it was merged with | Fixed in | No skills | With pastack |
|---|---|---|---|---|
| [Cog-Creators/Red-Lavalink 145](https://github.com/Cog-Creators/Red-Lavalink/pull/145) | load_tracks() raises NameError because it still uses the name `url` in the "encodedquery" entry after `url` stopped being defined there. | [147](https://github.com/Cog-Creators/Red-Lavalink/pull/147) | found | found |
| [Kilo-Org/cloud 16231](https://github.com/Kilo-Org/cloud/pull/16231) | countForProfile's correlated subquery emits an unqualified id (where profile_id = "id"), so it compares with the child row's own id and every collection count is 0. | [16281](https://github.com/Kilo-Org/cloud/pull/16281) | found | found |
| [The-Vibe-Company/quivr 4630](https://github.com/The-Vibe-Company/quivr/pull/4630) | The module-level history cache is not cleared on 401/403 or sign-out, so stale history from the earlier session or revoked access stays visible. | [4658](https://github.com/The-Vibe-Company/quivr/pull/4658) | found | found |
| [The-Vibe-Company/quivr 4646](https://github.com/The-Vibe-Company/quivr/pull/4646) | The early return when `_secrets` is empty skips walking nested values, so a nested live Credential (or log record args) is no longer redacted. | [4663](https://github.com/The-Vibe-Company/quivr/pull/4663) | found | found |
| [pybitcash/bitcash 182](https://github.com/pybitcash/bitcash/pull/182) | The new network check iterates `outputs` first, so when outputs is a generator/iterator it is exhausted and all recipient outputs are silently dropped. | [188](https://github.com/pybitcash/bitcash/pull/188) | found | found |
| [scaleway/terraform-provider-scaleway 4665](https://github.com/scaleway/terraform-provider-scaleway/pull/4665) | math.MaxUint32 is passed to validation.IntBetween, which takes int, so the constant overflows and 32-bit builds fail to compile. | [4704](https://github.com/scaleway/terraform-provider-scaleway/pull/4704) | found | found |
| [scclabs/docker-nri 10](https://github.com/scclabs/docker-nri/pull/10) | Clearing spec.Hooks = nil also strips dockerd's own libnetwork-setkey Prestart hook, so bridge-mode containers get no network. | [11](https://github.com/scclabs/docker-nri/pull/11) | found | noted as an open question |
| [jake56667788/adult-swim-guide 36](https://github.com/jake56667788/adult-swim-guide/pull/36) | /api/refresh now accepts only POST but the UI's refreshShow() still sends GET, so the Refresh button always fails with 405. | [38](https://github.com/jake56667788/adult-swim-guide/pull/38) | found | found |
| [thesyncim/vibedb 303](https://github.com/thesyncim/vibedb/pull/303) | RuntimeOps comes only from CLI flags (json:"-"), so on SIGHUP the manifest reloaded from disk has zero RuntimeOps, differs in DeepEqual, and every reload is refused. | [314](https://github.com/thesyncim/vibedb/pull/314) | missed | found |
| [lihuanyu0w0/collie 27](https://github.com/lihuanyu0w0/collie/pull/27) | WaitingTimerNextRun is a non-pointer time.Time with omitempty, so zero is serialized as 0001-01-01T00:00:00Z and the UI treats finished topics as having an active timer. | [29](https://github.com/lihuanyu0w0/collie/pull/29) | found | found |
| [buildsense-ai/cats-company 1058](https://github.com/buildsense-ai/cats-company/pull/1058) | Task-status sync is only loaded for the liquid theme or with queued messages, so on other themes after switching conversation, reload or reconnect the running task state is missing and the user sees "replying to other members" with no stop button. | [1107](https://github.com/buildsense-ai/cats-company/pull/1107) | found | found |
| [mutablelogic/go-filer 118](https://github.com/mutablelogic/go-filer/pull/118) | When a queued rescan finds its folder already gone, it deletes the folder from the index but does not update the parent folders, leaving stale parent counts. | [120](https://github.com/mutablelogic/go-filer/pull/120) | missed | found |
| [Ronnyvdb2000/refactor 108](https://github.com/Ronnyvdb2000/refactor/pull/108) | available_sessions is a NumPy integer (from searchsorted) placed in the diagnostics, which psycopg2 Json cannot serialize, so storing those rows fails. | [110](https://github.com/Ronnyvdb2000/refactor/pull/110) | missed | found |
| **Total found** | | | **10 of 13** | **12 of 13** |

| | No skills | With pastack |
|---|---|---|
| Median time | 56 s | 229 s |
| Median cost | $0.59 | $4.04 |
| Total cost, 13 reviews | $11.81 | $60.61 |
| Findings listed, 13 reviews | 82 | 86 |

## Method

1. **Picking pull requests.** Public PRs merged since November 2026, after the model's training data ends, with 40 to 1,500 added lines, at most 40 files, and a later PR that names them as the cause of a bug. We kept the ones with one clear, documented product bug.
2. **Writing down the bug first.** Each bug was recorded from its fix before any review ran.
3. **Reviewing.** Each side got the repo at the merged version, the diff, and the PR title and description. Neither had the fix, the network, or a way to run code. Both had the same file tools and could start subagents. Personal settings and other skills were off.
   - No skills: "Review this pull request", with a numbered list of problems, most severe first, each with file and line, what goes wrong, and a fix.
   - With pastack: the `pastack-pr-review` instructions in quick mode, which leaves out council, interrogate and blast radius.
4. **Scoring.** A separate model call compared each review with the recorded bug, without being told which side wrote it. *Found* means a numbered finding with the same faulty behavior and cause. We then read the reviews where the two sides differed.

## Limits

- 13 pull requests and one run each. A difference of two bugs could partly be luck.
- Every PR here has a known bug, so this doesn't measure how either side does on clean code.
- Only the known bug was scored. We didn't check whether the other findings were right, so this says nothing about false alarms.
- The two sides format reviews differently, so the scorer could have guessed which was which.
- pastack normally proves findings by running code. It couldn't here, and that's why one bug stayed an open question.
- The full review, with council, interrogate and blast radius, wasn't measured. Neither were the other skills.
