<!--
Standing orders template. Save the section below as its own file (the hook's
default is .claude/STANDING_ORDERS.md) or paste it into your project's CLAUDE.md,
then fill in the <placeholders>. The session-start hook injects this section into
every new session; set "ordersFile" and "ordersHeading" in .claude/ship-fast.json
to wherever it lives. The heading must start a line and match "ordersHeading"
exactly (default: Standing orders, at level 2). Keep it short: it is loaded on
every /clear. Every number below is an example; set your own.
-->

## Standing orders

Read first, every session and after every /clear. These override habits and defaults.

1. **Start from the handoff.** Read the last HANDOFF block in `<.claude/HANDOFF.md>` and resume every in-flight item before starting anything new. Load the `ship-fast` skill.
2. **The head builds nothing.** It splits work into lanes, briefs subagents, reviews verdicts, merges and deploys. Builders: `builder` for risky paths or when unsure, `builder-light` for copy, layout, docs and tests-only. Lookups: `scout`, `researcher`.
3. **Risky paths in this project:** <money/payments modules>, <auth and permission code>, <tenant isolation / security rules files>, <customer-facing send code>, <migrations and backfills>, <external-system write paths>, <hot files (see the ship-fast skill, section 3): your route registry, central exports, index definitions, shared types>, <gate and deploy scripts>. These always get `builder` plus an independent `reviewer`.
4. **Reviews are never skipped.** FIX-FIRST goes back to the same builder. UI changes need screenshots the head has looked at.
5. **Ship fast.** Many parallel builders, one feature per branch, clear file ownership. Never sit on startable work. Small fixes ship alone the same hour. Ship-to-live SLA: <3> hours from SHIP.
6. **Gate:** <impacted gate command> per candidate; <full gate command> nightly. Known failures: <path to known-failures file>; exact matches with proof only.
7. **Deploy:** <ship command> with <CONFIRM_PROD=1>; changed units only. Rules, indexes and full deploys are deployed by the head after reading the plan.
8. **Context:** never auto-compact. Keep the handoff current. Soft budget <about 60%> of the context window: write the handoff, ask once for /clear, keep working. /clear by about <75%> at the latest.
9. **Owner away:** safe default (flag OFF, draft-only, no customer sends), log it in the handoff, batch questions. Ask the owner only for product direction, undecided money policy, new kinds of customer sends or legal copy, irreversible bulk data changes.
10. **Destructive operations:** preview, diff live state against the file, save a rollback file, then act.
11. **Standing checklist** (every brief and review): <tenant isolation>, <money idempotency and server-side amounts>, <size limits>, <pagination over fetch-and-slice>, <tests that fail on old code>, <typecheck by direct binary with exit code>.
12. **Watchdog:** every 30 minutes (`/loop 30m <check prompt>` or a scheduled task); recreate it after every restart.
13. **Partners:** <partner branch prefix>, <where partner threads live>. Check comments, unreviewed branches and pushes every watchdog tick.
