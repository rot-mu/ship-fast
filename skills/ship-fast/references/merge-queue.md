# Merge queue: one reviewed branch, one candidate, one gate

A batch release (merge ten branches, gate once) means one bad branch blocks nine good ones and every fix waits for the slowest lane. A merge queue makes each reviewed branch its own candidate with its own gate, and lands it on main by fast-forward as soon as that gate passes.

This file describes the design as portable recipes. Build it in whatever language your repo uses. Nothing in the queue deploys; only one command can move main.

## The queue file

A committed or head-local JSON file listing reviewed branches in landing order, each **pinned** to the commit the review passed. Example: `templates/ship-queue.example.json`.

```json
{ "branches": ["feat/search@<40-hex reviewed sha>", "fix/invoice-total@<40-hex reviewed sha>"] }
```

*Why pins:* a push made after the review is not reviewed. The planner reports it as "tip moved", and the branch needs a re-review and a new pin.

## Plan: build deterministic candidates

```
head = origin/main
for each entry (branch, pin) in queue order:
    if pin is already in head:            status = MERGED;   continue
    if guard(main, merge(head, pin)) fails: status = GUARD-FAILED (findings); continue
    tree = git merge-tree --write-tree head pin
    if conflict:                           status = CONFLICT (files); continue
    cand = git commit-tree tree -p head -p pin -m "<fixed message>"
           with fixed author, committer and date
    impacted = impacted_tests(head, cand)  # see below
    shards   = smallest N whose longest estimated shard fits the target time
    status = CANDIDATE(cand, impacted, shards)
    head = cand                            # candidates stack
write plan.json
```

Key properties:

- **Same inputs, same SHA.** Fixed identity, message and date make the candidate reproducible, so the landing step can rebuild it and prove it is landing exactly what was gated.
- **One bad branch does not block the rest.** Conflicts and guard failures are skipped with their findings; later candidates are built without them.
- **Candidates stack** (candidate k = candidate k-1 + branch k) and land in order, so each candidate's gate only needs to cover its own step.
- Later candidates can be gated in parallel (speculatively). A failure invalidates every later candidate: re-plan.

## Guard: run main's copy, fail closed

Before any shard launches, run a guard on each candidate:

- a **no-removal check**: exported functions, routes, navigation entries, settings tabs, permissions, rules blocks, indexes and grants that exist on main must still exist, unless a commit message carries `Allow-Removal: <kind:name> - <reason>`;
- the typecheck against a stored baseline.

Rules for the guard itself:

- Read the guard script and its data **from main** (`git show main:path`, `git archive main`), never from the candidate. *Why: otherwise a branch can edit the guard to pass itself.*
- A change to the guard or gate tooling needs an explicit `Allow-Removal: guard-tooling - <reason>` line and a `--tooling-reviewed <pin>` flag at landing.
- If main has no guard yet, refuse to plan at all.
- Print every allowance the guard let through; the head reads each one, because `Allow-Removal` is self-service.

## Impacted set: when unsure, more tests

A test file is impacted when any of these hold:

- the test file itself changed;
- you do not know what it exercises (no entry in your test-to-unit map, or the entry is older than the test or its imports);
- it exercises a server unit the deploy planner selects for this diff (same planner the deploy uses);
- its static import closure reaches a changed file, or an import cannot be resolved;
- it reads files at run time and names a changed file.

Run the **full** suite instead when the step touches anything shared: hot files, shared money modules, dependencies or compiler config, test infrastructure (helpers, fixtures, setup, test config), the gate tooling, a trigger or route registration, a unit every test starts, or a deploy plan of everything. Cheap stages (typecheck, unit tests, rules tests) run on every candidate regardless.

Keep the test-to-unit map fresh with the nightly full gate. *Why: a stale map makes every impacted gate close to full, which is safe but slow.*

## Launch

For one candidate: give it a run id (`q-<short sha>-<hhmm>`), push the candidate commit to a `ship-cand/<runId>` branch so shards can fetch it, push a launch record (`runs/<runId>.json`: candidate, parent, pin, selection, selection hash, shard count) to a state branch, and start one gate session per shard. The launcher refuses an entry whose guard did not pass for that exact candidate and base. It never pushes main.

## Advance: re-derive everything, then fast-forward

Dry run by default; `--apply` acts. Run it from a clean, up-to-date main checkout, and refuse `--apply` when the local queue or gate tooling differs from origin's.

```
record = read runs/<runId>.json                 # NOT trusted: anyone who can push can write it
require head's queue file lists record.branch pinned to record.pin
require rebuild(record.parent, record.pin) == record.candidate
require recomputed impacted set ⊆ gated selection   # and a recomputed FULL needs a full run
verdict = merge_results(runId) at the candidate  # shard integrity, coverage, exact known-failures
if tooling changed: require --tooling-reviewed <pin>; discovery may not drop a test the parent lists;
                    print every known-failures entry the candidate adds
if results came from pushes: require every result commit was pushed by a trusted account
PASS:
    require origin/main == record.parent          # candidates land in order
    git push origin <candidate>:refs/heads/main   # fast-forward; never --force
    write deploy marker deploy-queue/<sha>.json   # which units, rules, indexes changed
FAIL:
    record it; drop the branch from the queue; main untouched
SHARDS MISSING:
    change nothing
```

## Head procedure (per branch, as soon as review says SHIP)

1. Add `"<branch>@<reviewed sha>"` to the queue file.
2. Plan. Read the table: CANDIDATE, GUARD-FAILED (FIX-FIRST to the same builder, or an `Allow-Removal` line when the removal is intended), CONFLICT (back to the same builder), MERGED, MISSING, "tip moved" (re-review first).
3. Launch the candidate's shards (respect your platform's launch rate limit).
4. Watch shard health every watchdog tick; relaunch dead shards at once.
5. When every shard has reported: advance (dry run, then `--apply`).
   - PASS: main moves. Deploy from the marker. Post "LIVE <runId> <sha>" on the PR if it was a partner's.
   - FAIL: FIX-FIRST to the same builder; re-plan without it.
   - "Parent not on main yet": land the earlier candidate first. A PASS stays valid.
   - "Main moved past the parent" (someone pushed main by hand): re-plan and re-gate.
6. Several landed candidates can deploy together: deploy the newest landed SHA.
7. When live, delete the candidate, results and heartbeat branches.

## Nightly full gate

The impacted gate relies on the test map and the import graph. Every night, run the full sharded gate on current main and refresh the test map and shard weights from it. A nightly failure is fixed or reverted before the next day's queue lands anything that touches that area.

## What does not change

Reviews are never skipped: SHIP before queueing, a re-review after any new push, an independent top-tier reviewer for risky paths. The handoff lists every queued branch with its state: reviewing / fix-first / queued <runId> / landed <sha> / live.
