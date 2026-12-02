# Partner review checklist

Run this before every push you want reviewed, together with your own top-tier reviewer over the diff. The head's review checks exactly these items, so a branch that passes here usually ships on the first round. Delete the sections that do not apply to your project.

## 1. Nothing live breaks
- [ ] Branched from, and just merged, the latest `origin/main`. Conflicts resolved by keeping both sides; nobody's newer code reverted.
- [ ] No screen, button, menu item, field, setting, state (loading, error, empty) or permission check that exists on main was removed. Moving or restyling is fine; dropping is not.
- [ ] A styling or design PR changes no logic (data writes, server code, money math, rules). A needed logic change goes in its own small PR with the reason given.

## 2. Gates (paste the results in the PR)
- [ ] Typecheck exits 0 for every package touched. Checked the exit code itself, not filtered output.
- [ ] The test files for every area touched pass. New behavior has tests that fail on the old code.
- [ ] A server endpoint or trigger change has an integration or emulator test run on its own.
- [ ] Every new endpoint is registered wherever the project lists endpoints and permission grants.

## 3. Money and customer sends (when touched)
- [ ] Amounts are integer minor units, clamped to the balance, never taken from the caller. A retry can never double-charge or double-record (idempotency key).
- [ ] Customer-visible values on a sent document are snapshotted at send. Later edits to settings or source records do not re-render sent or paid documents.
- [ ] No new kind of customer send (email, SMS, push) without the owner's explicit OK. Imports and quiet writes never trigger sends.
- [ ] External-system writes keep the ownership proof, caps and kill switch.

## 4. Security rules and indexes (when touched)
- [ ] Every new field is bounded (type, size, allowed keys), scoped to the tenant, with the creator set to the caller on every create path and timestamps tied to server time.
- [ ] Files with hard platform size limits stay under them (report the number).
- [ ] New queries have their indexes.

## 5. Screenshots (every UI change)
- [ ] Before/after images of every screen touched, at each supported size (desktop, phone, tablet when the layout differs), light and dark.

## 6. Size and freshness
- [ ] One feature per PR, aiming for fewer than ~40 files. A UI overhaul is split into one PR per area.
- [ ] Main was merged into the branch at least once a day while it was open.
- [ ] The branch is no more than ~2 days old without a PR.

## 7. Code review before the PR
- [ ] Ran a code review (built-in review command or the `reviewer` agent) over the diff against `origin/main`, fixed what it found, and pasted its summary into the PR description.

## 8. The review reply
- [ ] After a FIX-FIRST, reply with one line per item: "1. fixed in `<sha>`: what changed" or "1. not changed: why".

## How fixes are split
- The head fixes small, mechanical items itself at integration (one-line rule fixes, a missing test, wording, merge conflicts) and says what it changed.
- Anything about your design, features or money logic comes back to you as FIX-FIRST.
- Money paths always get an independent review.
