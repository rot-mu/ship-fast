# When the owner is away

The owner measures the head by what is live, not by what is built. A question asked at 2 AM that waits until 9 AM is seven idle hours.

## Do not block

- Never stop to ask a question that waits on the owner while they are away or asleep, or after they pre-authorized work ("ship it when it's good").
- Take the recommended or safest default, keep every build and release moving, and write each choice in the handoff under "Decisions taken while away" so the owner can reverse it.
- Batch the remaining questions for when the owner is back. Use an interactive picker only while the owner is actively in the session.

## Safe defaults

| Situation | Default |
|---|---|
| A new feature's behavior is undecided | Ship behind a feature flag, flag OFF |
| A new customer-facing message or document | Draft only; no sends |
| A change that would send to customers | No sends until the owner says so |
| An external-system write path | Draft or dry-run mode; caps on |
| A data migration or backfill | Dry run and report the numbers; apply waits unless pre-authorized |
| Two reasonable designs | The smaller, reversible one; note the other |

## What still waits for the owner

Only real blockers: product-direction changes, undecided money policy (what customers are charged, billing rules), new kinds of customer-facing sends or legal copy, irreversible bulk production data changes or deletes. Even then, keep all other work running and send the question without stopping.

Regular work (reviewed fixes, partner PRs, features the owner asked for) ships without asking, day or night.

## Keep the watch manned

- While work is in flight and the owner is away, keep the 30-minute watchdog running (for example `/loop 30m <check prompt>` or a scheduled task). *Why: a stalled deploy or an idle teammate reports nothing; only a scheduled check notices.*
- Each tick: main moved as expected; gate and deploy processes alive; teammates and builders not silently idle; credentials still valid (personal logins expire every few hours; refresh them with the owner before they sleep, or use a service account).
- Watch for completions with a script or monitor that fires the moment a gate finishes or a branch is pushed. *Why: scheduled checks may not fire while the session is busy or a question is open.*
- After every cloud launch, confirm the session is actually running; relaunch at once if not.
- If a tick finds the previous one too old, say so and catch up partners first.
- Recreate the watchdog after every session restart; it does not survive one.
