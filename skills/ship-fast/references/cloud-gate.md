# Cloud gate: the full test suite, sharded across sessions

When your full suite (typechecks, unit tests, rules tests, emulator or integration suites) takes an hour serially, run it as N parallel cloud sessions instead. On the project this came from (example figures), 32 shards brought a 40–100 minute serial gate to about 25 minutes end to end, with no load on the coordinator's machine.

## Pieces to build

1. **Setup script.** Makes a fresh sandbox able to run the gate: installs runtimes and tools at pinned versions and runs the clean installs. It must not leave committed files changed (verify against git at the end).
2. **Deterministic planner.** Given a commit and N, assign test units to shards. Balance by **time and memory**: a two-dimensional longest-processing-time-first over measured per-file weights (time and peak workers or memory). The same commit always gives the same plan. *Why: any shard can be rerun alone and get the same work.*
3. **Shard runner** `run-shard <i> <n>` (run id required): runs only shard i's units and writes `results/<runId>/shard-<i>.json` (per-stage outcome, failing tests, a log tail). Each shard pushes only its own result file to a `gate-results/<runId>` branch, retrying on a rejected push.
4. **Heartbeats.** Each shard pushes a small heartbeat (current stage, file, progress, free memory) to `gate-heartbeat/<runId>` every few minutes.
5. **Launcher.** Prints the run id, the commit, the merge command and N ready-to-paste shard prompts, staggered to the platform's launch rate limit (for example 10 per minute).
6. **Health script** for the watchdog: reads results and heartbeats and prints **only problems**, one line each, then one summary line:
   ```
   shard 7: MISSING: no result and no heartbeat 14 min after start
   shard 3: STALE: last heartbeat 12 min ago (stage, file, 5/14 files, 2100 MB free)
   shard 4: CRASHED: exited 137 before writing its result
   shard 5: FAIL <test file> (stage)
   run <id>: 29/32 done, 2 running, 3 problems
   ```
   With a map of shard to launch id, it also prints the relaunch command per dead shard.
7. **Merge script** `merge-results <runId> <n>`, run by the head at the same commit: checks the shard set is complete and consistent, then applies the same verdict logic as the local gate (coverage, suite crashes, exact known-failures match). Exit 0 = PASS. Optional flags refresh shard weights, timings and the test map from a complete run.

## Rules that keep it honest

- **Classify every stage outcome:** `pass`, `test-fail`, `oom`, `hung`, `crash`, `not-started`, each with a one-line diagnosis.
- **Infrastructure failures (oom, hung, crash) are retried once in a fresh stack, and only when the first attempt shows no test failure.** Real test failures are never retried. *Why: retrying test failures hides flakes; never retrying infrastructure deaths makes the gate unusable.*
- **An out-of-memory typecheck is a failure.** Exit 137 with no error lines is not "0 errors".
- **Never cache emulator or database state between runs.** *Why: stale state can hide a rules bug.*
- **Shard sessions never edit files** (a dirty tree is refused at merge), use fake payment modes only, and have no route to the internet from test code.
- **Shard sessions must not end their turn early.** Start the runner in the background, then poll in the foreground (long timeout) until the exit marker appears. *Why: on some platforms a session that ends its turn is torn down and the shard dies silently.*
- **Cap memory inside a shard.** Peak memory is set by the heaviest test file, not by N. More shards did not fix out-of-memory kills; a live memory cap (end the coldest idle worker processes when free memory drops below a threshold) did.

## Known failures: an allow-list with proof

A failure blocks unless it **exactly** matches an entry in a committed known-failures file:

```json
{ "file": "test/payments/refund.test.ts",
  "test": "refund > partial refund rounds down",
  "provenOn": "<main sha where it fails without the candidate>",
  "date": "YYYY-MM-DD",
  "owner": "<lane or person fixing it>",
  "expires": "YYYY-MM-DD" }
```

- Exact match on file **and** test name; no wildcards. *Why: a broad pattern silently allows new failures.*
- Proof: the main SHA it fails on without the candidate.
- An entry comes off as soon as the test is fixed. Expired entries fail the gate.
- A candidate that adds entries has them printed at landing for the head to read.

## Head procedure

1. Push the branch, note the SHA, pick a run id (`<label>-<short sha>-<hhmm>`).
2. Launch N sessions with the printed prompts, in rate-limited batches. Always paste the printed prompt, never a hand-written one.
3. Every watchdog tick: run the health script. Relaunch any MISSING, STALE or CRASHED shard right away.
4. When N result files exist on the results branch (count only top-level `shard-<n>.json`, never heartbeats): check out the exact SHA and run the merge script.
5. PASS: continue to deploy. FAIL: the summary names the stage and file; each shard's JSON holds the log tail.
6. Delete the results and heartbeat branches when the release is live.

## Choosing N

Measure: run the planner's estimate for several N and one real run. Pick the smallest N whose longest shard fits your target (for example 15 minutes); launch time grows with N because of rate limits.
