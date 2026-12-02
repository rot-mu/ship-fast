<!--
Final-message template for every builder, reviewer and integrator.
At most 5 lines. The full report lives in the file on the branch.
Every SHA and count must come from tool output you have seen.
-->

Verdict: <SHIP | FIX-FIRST | DONE | BLOCKED | ESCALATE>
Branch: <branch>@<sha from git ls-remote>
Report: <path to the full report on the branch>
Checks: <typecheck exit 0; N/N tests; reviewer SHIP>
Blockers: <none | the one thing the head must decide or do>
