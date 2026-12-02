# Ship Fast

A Claude Code skill pack for running a software project the way a small, fast team would: one coordinator session that builds nothing itself, cheap and expensive subagents used where each fits, independent reviews on every risky change, a written handoff that survives `/clear`, and a pipeline that gets reviewed work live within hours instead of days.

It is stack-agnostic. Examples mention a serverless backend with security rules and indexes because that is where the rules were learned; the rules apply to any repo.

## What is inside

```
.claude-plugin/       plugin.json + marketplace.json (install as a plugin)
skills/ship-fast/     SKILL.md: the playbook (start here; it defines its terms)
  references/         depth: pipeline, merge queue, cloud gate, deploys, usage,
                      partner review, owner-away defaults, destructive ops, lessons
  templates/          standing orders, HANDOFF block, brief, 5-line report,
                      partner checklist, ship-queue and hook config examples
agents/               scout, researcher, builder, builder-light, reviewer, reviewer-light
hooks/ + scripts/     SessionStart hook: re-injects standing orders + last HANDOFF
```

## The idea in one minute

- **The head coordinates; it never builds.** It splits work into lanes by file, writes a brief for each, reads 5-line verdicts, and gates every commit.
- **Cheapest model tier that fits.** A fast read-only `scout` finds code. A mid-tier `researcher` looks things up. `builder-light` and `reviewer-light` take low-risk lanes (copy, layout, docs, tests). `builder` and `reviewer` (top tier) take anything touching money, auth, data isolation, security rules, customer-facing sends, migrations or deploy tooling.
- **Every change gets reviewed; FIX-FIRST goes back to the same builder.** Risky paths get an independent reviewer on top of the builder's own.
- **The handoff is the memory.** Never auto-compact. Keep a HANDOFF block current with every running builder, branch, gate and owner step. `/clear` loses nothing.
- **Reviewed work ships the same hour.** Many parallel builders, a merge queue with commits pinned to the reviewed SHA, an impacted-tests gate per branch, changed-only deploys, small fixes alone.
- **When the owner is away, nothing blocks.** Safe defaults (flag off, draft only, no customer sends), logged and batched for later.

## Install (about 2 minutes)

You need Claude Code. The session-start hook needs `python3` on your PATH.

### Option A: as a plugin

From a clone of this repo (or after it is published, from its git URL):

```bash
# register the marketplace (from GitHub, or a local clone path)
claude plugin marketplace add rot-mu/ship-fast
claude plugin install ship-fast@ship-fast-plugins
```

Or inside a session: `/plugin marketplace add rot-mu/ship-fast`, then `/plugin install ship-fast@ship-fast-plugins`.

To try it without installing: `claude --plugin-dir ./path/to/this-repo`.

Installed as a plugin, the agents are namespaced: `ship-fast:builder`, `ship-fast:reviewer`, and so on. The skill is `ship-fast:ship-fast`.

### Option B: copy the folders

Per project (shared with your team through git) or per user (`~/.claude/` instead of `.claude/`):

```bash
mkdir -p .claude/skills .claude/agents .claude/hooks
cp -r path/to/this-repo/skills/ship-fast .claude/skills/
cp path/to/this-repo/agents/*.md .claude/agents/
cp path/to/this-repo/scripts/session-start.py .claude/hooks/
```

Then add the hook to `.claude/settings.json` (project copy):

```json
{
  "hooks": {
    "SessionStart": [
      { "hooks": [ { "type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/session-start.py" } ] }
    ]
  }
}
```

For a per-user copy, put the script in `~/.claude/hooks/` instead and use this command in `~/.claude/settings.json`: `python3 ~/.claude/hooks/session-start.py`. Either way the hook only acts in projects that have `.claude/ship-fast.json` (step 2 below).

If you already have agents named `builder`, `reviewer` and so on, rename one set (file name and the `name:` field) so they do not shadow each other.

## Adopt it on a project

All templates are in `skills/ship-fast/templates/` (inside the skill folder, so they travel with it in both install options).

1. **Standing orders.** Copy `templates/standing-orders-snippet.md` to `.claude/STANDING_ORDERS.md` (the hook's default) or paste its section into your `CLAUDE.md`, and fill in the placeholders, especially your **risky paths** and **hot files**. If it lives in `CLAUDE.md`, set `"ordersFile": "CLAUDE.md"` in the next step.
2. **Turn on the hook.** Copy `templates/ship-fast.example.json` to `.claude/ship-fast.json` in your project. The hook stays silent in projects without this file.
3. **Start a handoff file** (default `.claude/HANDOFF.md`) with one block from `templates/handoff.md`. Decide whether it is committed or local; it holds in-flight state, so many teams keep it out of git.
4. **Turn off auto-compact** in `/config`.
5. **Start the session** and say: "Load the ship-fast skill and act as the head." Then give it work.
6. **Start the watchdog** once work is running, for example `/loop 30m Run the ship-fast watchdog tick: builder and gate health, ship-to-live SLA, partner watch, credentials; update the handoff.` Recreate it after every restart.
7. **Grow the pipeline as you need it.** You do not need a merge queue or a sharded gate on day one. Start with lanes, briefs, reviews and the handoff. Add the release-lane classifier, the merge queue, the cloud gate and the changed-only deployer (recipes in `skills/ship-fast/references/`) when waiting on CI or deploys becomes the slowest step.

## What to customize

| What | Where |
|---|---|
| Risky paths, hot files, standing checklist | Your standing orders (`.claude/STANDING_ORDERS.md` or `CLAUDE.md`) |
| Model per agent | `model:` in `agents/*.md` (`haiku`, `sonnet`, `opus`, a full model id, or `inherit`) |
| Context soft budget, lane budget, SLA, time budgets, shard count | Your standing orders (the skill's numbers are examples) |
| Hook files and headings | `.claude/ship-fast.json` |
| Partner rules | `skills/ship-fast/templates/partner-review-checklist.md`, `skills/ship-fast/references/partner-review.md` |
| Report and brief format | `skills/ship-fast/templates/brief.md`, `skills/ship-fast/templates/report.md` |

## FAQ

**Is this overkill for a solo project?** Use the parts that pay off at your size. Even solo, the head-plus-briefs pattern, 5-line reports, the handoff, and "bug fix = regression test + class guard + root cause" pay for themselves in a week.

**Do I need cloud sessions?** No. "Cloud builders" just means builders that run as their own sessions (remote or scheduled Claude Code agents, background sessions, or teammates in separate git worktrees) instead of inside the head. Local background sessions work. Remote ones help when you run many builders or a sharded gate and do not want them on your laptop.

**Does it depend on a specific stack?** No. Commands are written as recipes and pseudocode. Translate them to your tools.

## License

MIT. See `LICENSE`.
