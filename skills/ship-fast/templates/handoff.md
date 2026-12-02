<!--
HANDOFF template. Append a new block at the END of your handoff file
(default .claude/HANDOFF.md) and keep it current after every launch, verdict,
merge and deploy. The session-start hook injects the LAST block only.
Live items only: move done or parked items to an archive file that is not
loaded at startup. Keep the block under about 150 lines.
Never write a SHA, count or status you have not seen in tool output.
-->

## HANDOFF <YYYY-MM-DD HH:MM tz>

### Owner steps waiting
- <step the owner must do, e.g. "re-login to the deploy CLI"> - <since when>

### Running builders
| Lane | Agent / tier | Branch | Task or trigger id | Started | Brief path | State |
|---|---|---|---|---|---|---|
| <lane> | builder | feat/<x> | <id> | <HH:MM> | <path> | building / self-review / reported |

### Reviews
| Branch@sha | Reviewer | Verdict | Next |
|---|---|---|---|
| feat/<x>@<sha> | reviewer | FIX-FIRST (2 items) | back to same builder |

### Queue, gates and deploys
| Pin | Run id | Gate | Landed | Deployed |
|---|---|---|---|---|
| feat/<x>@<sha> | q-<sha7>-<hhmm> | <done>/<N> shards, <k> problems | - | - |

### Partner PRs
| PR | Partner branch | State (reviewing / fix-first / queued / live) | ETA posted |
|---|---|---|---|

### Background jobs, monitors, watchdog
- <job or monitor> - <what it watches> - <how to stop it (PID or id)>
- Watchdog: every 30 min via <loop or scheduled task id>; last tick <HH:MM>

### Decisions taken while the owner was away
- <decision> - <default chosen> - <how to reverse>

### Questions batched for the owner
- <question> - <recommended answer>

### Lane budget today
- P1/P2 lanes used: <n> of <cap>; queued: <lane (tier)>

### Slowest step right now + fix
- <the bottleneck> -> <the fix>
