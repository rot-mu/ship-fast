# Changelog

## 0.1.1

- Lane tiers replace the daily lane budget: no cap on P0 (production, money, customer-facing, partner reviews) or P1 (owner-requested) builder lanes; P2 (cleanup, refactors, speculative work) runs only with the owner's OK. Savings come from cheaper lanes, not fewer lanes.

## 0.1.0

First public version.

- `ship-fast` skill: the coordinator playbook (head role, model tiers, briefs, 5-line reports, review rounds, handoff and /clear discipline, context and usage budget, speed rules, owner-away defaults, engineering rules).
- References: shipping pipeline, merge queue, cloud gate, changed-only deploys, usage budget, partner review, owner-away defaults, destructive operations, lessons.
- Agents: `scout`, `researcher`, `builder`, `builder-light`, `reviewer`, `reviewer-light`.
- Templates (in `skills/ship-fast/templates/`): standing-orders snippet, HANDOFF block, brief, 5-line report, partner review checklist, ship-queue and hook config examples.
- SessionStart hook that re-injects the standing orders and the last HANDOFF block (opt-in per project).
- Plugin and marketplace manifests.
