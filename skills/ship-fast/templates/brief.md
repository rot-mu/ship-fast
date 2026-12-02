<!--
Brief template. The brief is the ONLY context the agent gets: no "as discussed",
no "find where X is". Give paths. Keep it to what this lane needs.
-->

Lane: <name>    Branch: <type/short-name> (from origin/main)    Agent: <builder | builder-light>   Tier: <top | mid>

Goal: <one or two sentences: the user-visible outcome>

Scope:
- Touch: <exact files or directories this lane owns>
- Do NOT touch: <files owned by other lanes; hot files unless assigned>

Context pack:
- <path:line-range> - <why it matters>
- <path to related tests>
- <spec or issue section>

Invariants (must never break):
- <e.g. amounts are computed on the server, never taken from the caller>
- <e.g. every query is scoped to the caller's tenant>
- <e.g. existing screens, fields, states and permissions stay>

Standing checklist: <link to the standing orders section>

Environment: <setup command for a fresh sandbox, credentials NOT available, test commands>

Self-check before reporting:
1. Typecheck via the direct binary; check the exit code.
2. The touched tests, plus a new test that fails on the old code.
3. For a bug fix: regression test, class guard, one-line root cause.
4. Self-check review: if you run as your own session (cloud, background, teammate), run <reviewer | reviewer-light> in the foreground and fix its FIX-FIRST items. If you are a subagent inside the head's session (you cannot spawn subagents), skip this step; the head runs the reviewer.

Session size: commit and push after every green step. If your context grows large, write the state to the report and end, so a fresh session can continue the branch.

Report: full report in <docs/reports/<lane>.md> on the branch. Final message at most 5 lines (templates/report.md).
