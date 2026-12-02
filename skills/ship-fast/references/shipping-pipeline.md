# Shipping pipeline

The end-to-end path from "the owner asked for X" to "X is live". Read the section a step needs; do not load the whole file at startup.

## Where each role runs

| Role | Where | Notes |
|---|---|---|
| Head | Your main interactive session | Coordinator, single merger and deployer. Keeps the handoff current. |
| Release manager (optional) | A teammate session for overnight | Lands queued work, watches gates, deploys, reports "LIVE <sha>" to the head. |
| Cloud builders | Remote Claude Code sessions (routines, background agents, CI-less sandboxes) | Default for coding and read-only audits. One branch each. Costs no local memory. |
| Local builders | Sessions on your machine, each in its own git worktree | Only for work that needs local credentials, a local emulator or hardware. Keep the count low (about 3 heavy ones). |
| Subagents | Spawned by anyone | `scout`, `researcher`, `builder`, `builder-light`, `reviewer`, `reviewer-light`. |
| Peer sessions | Other interactive sessions on the same repo | Check in with each other before pushing main or deploying. |

*Why keep the local machine coordinator-only:* gates, emulators and screenshot stacks on the coordinator's machine run it out of memory and slow the one session that must stay responsive.

## Pipeline steps

1. **Lanes.** Split the request by files touched. Hot files (defined in SKILL.md § 3) are touched by one lane at a time.
2. **Brief.** `templates/brief.md`. Always: branch, scope, context pack, invariants, standing checklist, environment notes, self-check, report path.
3. **Build.** The builder writes tests that fail on the old code, runs the typecheck by direct binary with the exit code checked, and runs the touched tests. Independent findings in different files can be fixed in parallel by helper subagents, each in its own worktree.
4. **Independent review.** Correctness; security and tenant isolation; money safety (no double or missed billing, idempotency); external-write safety (no mass writes or deletes); size limits on generated or rules files; missing tests; merge conflicts. Verdict SHIP or FIX-FIRST, each finding with `path:line`, the broken invariant and the expected test.
5. **Fix loop.** FIX-FIRST back to the same builder, then a delta re-review.
6. **Integrate** through the merge queue (`merge-queue.md`). Fallback: a batch release branch, only when the queue tooling itself is broken or a set of changes must ship as one unit.
7. **Gate** each candidate (`cloud-gate.md`).
8. **Deploy, in order** (`deploy-changed-only.md`):
   1. additive index or schema changes (early, as soon as reviewed; never with a force flag);
   2. security rules;
   3. only the changed server units (functions, services), in small batches;
   4. permission grants for new endpoints;
   5. push main so the web host builds the client.
   Remove orphaned server units named in the review at deploy time.
9. **After the deploy.** Backfills: dry run, check the numbers, then apply. Verify against production data. Report "LIVE <sha>" and update the handoff.

## Release lanes (classify every diff)

Write a small script that classifies a diff into one of two lanes. When in doubt, it answers **backend**.

- **Client-only:** every changed file is client code, docs or non-server tests, and nothing the server imports (directly or transitively) changed. Gate: client typecheck + client unit tests. Ship: push main; the web host deploys. No server deploy.
- **Backend:** everything else, including server code, rules, indexes, build config, dependency manifests, scripts and any client file the server imports. Gate: the candidate's impacted gate (or the full gate for hot files). Ship: deploy changed server units only.

*Why:* a client-only fix should never wait behind a server gate.

Some targets are not deployed by a main push (a separate marketing site, a docs site). List them in the standing orders with their deploy command, and verify the live page after every merge that touches them.

## Ship fast: no idle time

1. **Gate on push.** Launch the gate as soon as a builder pushes, in parallel with review. Re-gate only if review changed code, and only the new SHA.
2. **Run a small critical check alongside the gate**: the touched test files plus a fixed list of core money, auth and integration tests. It can justify an early ship of one urgent release while the full gate finishes, if the owner allows that. The full gate must still finish and be checked; a real failure is fixed or rolled back at once.
3. **Watch the gate every watchdog tick.** A late, hung, out-of-memory or silent shard (no heartbeat for 15 minutes) is relaunched immediately, not after the run ends.
4. **Plan the deploy while the gate runs**, so surprises (a full deploy, orphans, new indexes) show up early. Then deploy with one command, never a hand-typed line.
5. **Time budgets** (example values from one project; set your own): gate about 25–35 min; changed-only deploy 10 min or less; full deploy 30 min or less; builder lane 90 min or less. Anything 50% over its budget gets investigated now.

## Standing checklist (example; write your own)

Every brief and every review carries the project's checklist. A typical one:

- Tenant isolation: every data path is scoped to the tenant, enforced by the server or rules; a client can never read another tenant's data.
- Money: idempotency keys; no double or missed billing; amounts come from the server, never the caller.
- Size limits on files with hard platform caps (security rules, config bundles); report the delta.
- One source of truth for each shared rule or classification.
- No fetch-N-and-slice lists: cursor pagination, and count/sum aggregation for metrics.
- External-system writes: ownership proof, caps and a kill switch; never mass writes or deletes.
- Tests that fail on the old code.
- Typecheck via the direct binary with the exit code checked.
- Device-specific checks only where the change touches layout or shells that need them.

## Deploy without asking

Regular work deploys without the owner's per-change approval when: the review says SHIP with every FIX-FIRST fixed and re-checked; the gate is green or every failure matches the known-failures file; the deploy order is followed. Reviewed, gated work deploys overnight by default.

Never without the owner: mass writes to external systems; money-touching migrations or backfills without a checked dry run; destructive production data operations; new paid services.

## Hard limits (examples from one project)

- No paid CI if the owner has said so; run guards inside the queue and gate instead.
- No heavy browser automation on the coordinator machine.
- No auto-compact.
- Never `pkill` by name or `git stash` across parallel sessions.

## Where time goes

Measure your own pipeline once and write the table into your standing orders. On the project this came from, review took minutes, fix rounds on money logic took 45–90 minutes, a serial full gate took 40–100 minutes, and deploys were limited by the platform's rate limits. The lesson: **the coding fleet is faster than the pipeline. Remove idle time between steps before adding more agents.**
