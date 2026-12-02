# Usage budget: same quality, less usage

Quality rules never change to save usage: every gate, every review round, the bug-fix rule and the risky-path rules stay. What changes is how much context each request carries and which tier does work that does not need the top model.

## Where usage goes

Measure your own split once a week. On the project this came from, one week looked like this:

| Where | Share | Why |
|---|---|---|
| Cloud builders, integrators, audits | about half | Many top-tier builder sessions |
| The head's own requests | about a quarter | Average context near 500k tokens; most of the cost was re-reading context |
| Local subagents | about an eighth | Forks started with the head's whole context |
| Gate shards | small | Already cheap |
| Reviewers | small | Short sessions |

The two biggest levers were the head's context size and routing routine work away from the top tier.

## 1. Head context budget

- Soft budget: about 60% of the context window (example; tune it). Check the context meter on every watchdog tick and after every hand-back. Ask for `/clear` by about 75% at the latest.
- At the budget: write the handoff, ask the owner once for `/clear`, and **keep working** (launch, gate, land, deploy). Never pause builds because of context size.
- Never ask for `/clear` while a production deploy runs from this session, and record every background job first (SKILL.md § 7).
- Never paste big output into the head. Logs, diffs and reports go to files.

## 2. Startup diet

Target a small first request (example: under about 40k tokens).

- The handoff lists live items only; finished items go to an archive file that is not loaded at startup.
- The memory index points to files; it does not inline them.
- Long docs are read by section: `grep -n '^## ' docs/X.md`, then read only the section the step needs.

## 3. Hand-backs and wakes

Every hand-back wakes the head at full context.

- Reports go to files; final messages are 5 lines.
- Launch related agents together so they return together.
- One recurring wake only: the watchdog, every 30 minutes (SKILL.md § 8 says how to set it up). No extra polling crons. *Why: on the source project, about 1 in 10 extra polls found anything.*
- Monitors and watch scripts print only lines the head acts on: failures, stopped, final result. Never per-batch progress; a 15-batch deploy that prints each batch is 15 wakes.

## 4. Lane tiers (speed first)

Speed comes first: there is no cap on P0 or P1 builder lanes. The savings come from making each lane cheaper (sections 1-3), not from running fewer lanes.

- **P0, launch at once, no cap:** production bugs, money or customer-facing fixes, partner reviews, owner-urgent items.
- **P1, launch at once, no cap:** features and fixes the owner asked for. Run as many builders in parallel as the work splits into (one feature or fix per builder, clear file ownership).
- **P2, only with the owner's OK:** cleanup, trims, refactors, audits, speculative work. Queue P2 lanes in the handoff with their tier and batch them into the owner's questions. *Why: on the source project, most low-value spend was P2 work nobody asked for; capping P1 instead cost speed on work the owner wanted.*

Partners' own sessions follow the same tiers. Machine limits (local builders, emulators, memory) still apply, so heavy work goes to cloud builders.

## 5. Measure weekly

Track, per week:

| Metric | Target direction |
|---|---|
| Head average context per request | under the soft budget |
| Head first-request context | under ~40k |
| Fork runs | 0 |
| Cost per hand-back wake | falling |
| Mid-tier share of builder spend | rising (only where the shadow check passed) |
| Total usage | falling with the same shipped volume |

Use your platform's usage export or session logs; a small script that sums tokens per session type is enough.

## 6. Shadow check before widening the mid tier

Before routing more kinds of lanes to `builder-light` or `reviewer-light`:

1. Take about 10 already-reviewed branches from recent weeks: half light-path, half ordinary features that touch no risky path.
2. Give `builder-light` the same briefs the original builders got, on scratch branches. Give `reviewer-light` the original diffs (before the fix rounds).
3. Compare with the top-tier results: tests passing, the independent top-tier reviewer's verdict on the mid-tier build, and whether `reviewer-light` caught the FIX-FIRST items the top tier caught.
4. Adopt for a category only if the mid-tier builds pass the same review at the same rate. Write the result down.

## 7. Terse output (optional)

A terse chat style (fragments, no filler, exact paths and errors kept) for agent reports and head status lines saves tokens on every later turn. Keep code, comments, commit messages, docs and anything a person outside the team reads in normal prose. Any terse-output tool or plain instruction works; this pack does not bundle one.
