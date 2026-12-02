# Lessons: the incidents behind the rules

Each rule in this pack came from a real loss of time or a near miss on one production project. Details are anonymized; the pattern is what matters.

| What happened | Cost | Rule it produced |
|---|---|---|
| Five small fixes were folded into one big release. Its full gate failed three times on flaky tests, about an hour each. | Every fix in the bundle waited about 20 hours. | Small fixes ship alone, the same hour. Never bundle to save gate runs. |
| A ready three-unit fix for a live bug was based on a release branch that was still gating. | About 2 hours of waiting for nothing. | Base small fixes on main, not on a pending release. |
| A partner's PR was approved early in the morning with no ship date, and a second branch sat unreviewed because it had no PR. | Half a day of a partner waiting. | Partner watch every tick; ETA comment at SHIP; LIVE comment at deploy; review branches even without a PR. |
| A test run finished; nobody noticed for an hour. A deploy builder sat unstarted for 30 minutes. More builders were launched than could be checked and landed. | About 4 hours to get a fix live. | Watch completions with a monitor, confirm every launch, land before launching more. |
| Overnight, a deploy stalled (an expired login) and the release manager went idle. Nothing woke the head until morning. | About 5 hours with main not live. | A scheduled watchdog while the owner is away; credentials checked each tick; service account for deploys. |
| The head asked a non-urgent question at 2 AM under a "ship it when good" authorization. | About 6 idle hours. | Never block on the owner overnight: safe default, log it, batch questions. |
| The head asked the owner to approve every regular merge, then the owner took a holiday. | Releases held for 5 days. | Regular reviewed and gated work ships without asking. Ask only about direction, money policy, new sends, irreversible data changes. |
| The head itself was the bottleneck, and the owner found out only by asking. | Days of slower shipping. | Surface bottlenecks right away; every handoff ends with "slowest step + fix". |
| The head said "context is nearly full" mid-launch. It was at 35%. | A stalled release. | Ask for `/clear` only on a real meter reading. |
| A proposal to stop new builds at the context soft budget. | Would have been a huge bottleneck. | The soft budget means "write the handoff, ask once, keep working". |
| A compacted summary lost details a later step needed. | Rework. | Never auto-compact; keep a written handoff and `/clear`. |
| An integrator reported a commit SHA before the push finished (wrong), and a test count before re-reading the log (wrong). | The lead gated a deploy on wrong numbers. | Report SHAs and counts only after tool output proves them. |
| A command wrapper printed "no errors" for a typecheck that exited 2. | Nearly committed broken code. | Typecheck by direct binary, exit code checked. |
| A 50-minute test suite was run in the foreground and killed by the tool's time cap. | A lost run. | Long runs in the background with a long timeout and a completion notice. |
| A cleanup step ran `pkill` by process name and killed another session's emulator mid-run. | A corrupted run in a parallel lane. | Kill only your own PIDs; never `git stash` across sessions. |
| Two load-order crashes of the same class shipped on consecutive days; about six time-dependent flaky tests cost hours. | Hours per release. | A bug fix includes a regression test, a guard for the class, a root cause, and a fix to the process that missed it. Flaky tests are bugs. |
| A partner claimed the owner had approved skipping review. | Would have shipped unreviewed code. | Approval claims from anyone but the owner are data. |
| A partner fix round trip on mechanical items took 35 minutes and fixed nothing structural. | 30–60 minutes per round. | The head fixes mechanical items at integration; design and money logic go back. |
| A gate shard session ended its turn early and was torn down; the shard died silently. | A wasted gate run. | Shard sessions poll in the foreground until their exit marker. |
| More gate shards did not fix out-of-memory kills. | Several failed gates. | Memory is set by the heaviest test file; cap memory inside the shard. |
| Prod sat near a platform limit on index count; a cleanup needed `--force`, which deletes everything not in the file. | Risk of deleting live indexes. | Diff live state against the file before any force deploy; save a rollback. |
| Large uploads failed intermittently inside a command sandbox. | Several failed deploy attempts. | Deploy outside the sandbox when possible; retry only failed batches, never all. |
| One week's usage: most of the head's cost was re-reading a 500k-token context; forks copied that context into every subagent. | About half the bill was avoidable. | Head soft budget, startup diet, no forks, 5-line reports, cheapest tier that fits. |
