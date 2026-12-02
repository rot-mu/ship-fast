# Destructive operations

Anything that deletes, overwrites or mass-writes production state, or that cannot be undone, follows this discipline. Speed rules never shorten it.

## Before any force flag or delete

1. **Use the tool's own preview.** Run the dry-run or plan mode (`--dry-run`, `--plan`, `terraform plan`, a migration's dry run) and read its output.
2. **Diff live state against the file.** Many "sync" deploys with a force flag delete everything live that is missing from the file, not only what you meant to remove. Fetch the live list (indexes, rules, functions, DNS records, scheduled jobs), diff it against the file you will deploy, and confirm the diff is exactly the intended change.
3. **Save a rollback file.** Export the current live state (the live index list, the current rules file, the rows you will change) to a dated file before acting, and note its path in the handoff.
4. **Prove it is unused** before deleting a resource: no code path, query or script references it (or it is an exact duplicate, or fully covered by another), an independent reviewer says SHIP, and the gate is green.
5. **Act, then verify** live state matches the plan. Record the result in the handoff.

## Data changes

- **Backfills and migrations:** dry run first, check the numbers against an expectation written down before the run, then apply. Money-touching migrations need the owner unless pre-authorized.
- **Idempotent by design:** a rerun after a crash must not double-apply. Use idempotency keys or "only where not yet migrated" conditions.
- **Bounded:** process in pages with a cap per run, and log what changed.

## Writes to external systems

Any path that writes to another system (scheduling, accounting, messaging, payments):

- **Ownership proof:** only modify or delete records your system created (store their ids; check before acting).
- **Caps** per run and per day.
- **A kill switch** that stops the path without a deploy.
- **Never mass-delete** external records. A bulk cleanup is an owner decision with a reviewed list.

## Processes and shared checkouts

- Kill only processes you started, by recorded PID. Never `pkill` by name.
- Never `git stash`, reset or clean a checkout other sessions use.
- Never force-push a shared branch; main moves by fast-forward only.

## Deploys

- One production deploy at a time per clone (a lock).
- A deploy that started and failed writes a HALTED marker; automated deploys stop until a person checks what is live.
- Rules, indexes, storage config and full deploys are deployed by a person after reading the plan, never by the auto-deployer.
