# Deploy only what changed

A full deploy of every server unit can take 45 minutes and hit platform rate limits. Most changes touch a handful of units. Deploy those, in a fixed order, with one command that refuses anything it cannot prove. Example stack used below: a serverless functions platform with security rules and indexes (for instance Firebase); the same shape fits containers, services or lambdas.

## The planner

`deploy --plan [--base <ref>]` prints what would deploy and deploys nothing. `deploy --changed` runs the plan, then goes through exactly the same guard rails as an explicit target list.

```
base = --base, else the local tag deployed/<env>, else "no base" -> plan ALL
fetch origin's deployed/<env> tag; if it cannot be reconciled with the local one -> plan ALL
for each server unit:
    deploy it if its import closure touches a changed file,
           or it is new (a new export),
           or its deployed endpoint config differs from the file
           or an untracked env/config file it carries changed (hash it; changed hash -> ALL)
rules, indexes, storage config: deploy if changed
above ~60% of all units -> plan ALL
orphans (deployed but no longer in the code): list them
```

After a successful deploy that covered everything planned, move `deployed/<env>` to the deployed commit and push the tag, so a deploy from another clone plans from it.

**A plan of ALL is a bug report**, not a normal outcome. Fix the planner (usually an over-broad import or a config hash) instead of accepting full deploys.

## The ship command

One command, never a hand-typed deploy line:

- Refuses unless HEAD is exactly the expected SHA and the tree is clean. Re-checks before every platform call, so a checkout or edit mid-deploy stops it.
- Requires an explicit production confirmation (for example `CONFIRM_PROD=1`). *Why: shipping to production must be a sentence someone typed on purpose; a missing flag should fail loudly, not prompt and hang.*
- Prints the plan, then deploys in the fixed order: additive indexes, rules, changed units in batches of about 10 (rate limits), endpoint permission grants for new units only.
- Holds a per-environment lock for the whole run; a second deploy exits with a distinct code and waits.
- Times every phase, writes a one-line summary to stdout and a log, and exits non-zero on any failure.
- Keeps failed grants in a pending file and retries them on the next run.
- `--dry` runs everything except the deploy and grants.
- Retries a failed upload batch itself, and on a later run deploys only the failed and remaining units, never all again.

**Credentials:** deploy as a dedicated service account, not a person's login. *Why: personal logins expire overnight and block unattended deploys.* Keep the key outside the repo with owner-only permissions.

**Sandbox note:** if your agent runs commands inside a sandbox, large uploads may fail there intermittently. Run production deploys outside the sandbox when your tooling allows it, and still retry only failed batches.

## The auto-deployer

After review and a gate PASS, changed units can deploy without a person. The auto-deployer is deliberately narrower than a person:

```
poll every 5 minutes, oldest deploy marker first:
    take a single-run lock; wait ("deferred") while a manual deploy holds the deploy lock
    refuse everything while a HALTED file exists
    fetch; the sha must be on main and have a marker written by the merge queue
    already in deployed/<env> -> "already-live"
    check out the sha in a private worktree, clean, with pinned env files copied in
    RE-VERIFY THE GATE: run merge-results for the marker's gate run at that sha
        (the marker is not the verdict); a run that no longer passes -> "refused" for good
    plan; refuse (exit with "needs-person") when the plan includes:
        ALL units, security rules, indexes, storage config,
        or more than a size cap of units (for example 40)
    deploy via the ship command with an autopilot flag that makes the deploy script
        refuse rules/indexes/storage/ALL by itself too (defense in depth)
    write a status record: deployed | needs-person | deferred | refused | failed
    a deploy that started and then failed -> write HALTED; stop all auto-deploys
        until a person checks what is live and removes it
    the 6th "deferred" in a row -> needs-person
```

Principles:

- **Every marker flag fails closed:** only an explicit `false` means "unchanged".
- **Refuse risky targets** (rules, indexes, storage, ALL). A person deploys those after reading the plan.
- **HALTED is sticky.** A half-finished deploy needs a person to look at what is actually live.
- **Pinned env files**, never read from a working checkout. A changed pinned copy plans ALL, which means a person deploys once after re-pinning.

## After the deploy

- Backfills: dry run, check the numbers against expectations, then apply.
- Verify on production data: the new endpoint answers, the new field is written, the page shows the new text.
- Report "LIVE <sha>" with the deployed units, and update the handoff.
