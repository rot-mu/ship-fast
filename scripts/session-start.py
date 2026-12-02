#!/usr/bin/env python3
"""SessionStart hook: re-inject the project's standing orders and its last HANDOFF block.

Runs on startup, resume, /clear and compact. It prints JSON whose
`additionalContext` Claude Code adds to the new session, so every fresh context
starts from the same rules and the same live state.

Opt-in per project: the hook does nothing unless the project has
`.claude/ship-fast.json`. Every key is optional:

    {
      "ordersFile": ".claude/STANDING_ORDERS.md", # file holding the standing orders
      "ordersHeading": "## Standing orders",      # section to inject
      "handoffFile": ".claude/HANDOFF.md",        # file holding HANDOFF blocks (newest last)
      "handoffMarker": "## HANDOFF",              # each block starts with this heading
      "maxHandoffChars": 12000,                   # truncate very long blocks (0 = no limit)
      "reminders": ["Load the ship-fast skill first."]  # extra lines printed first
    }

Heading matching: a heading matches a line that starts with the heading text,
followed by the end of the line or a space and anything else. So "## HANDOFF"
matches "## HANDOFF 2026-01-31 09:00" but not "### HANDOFF" or "## HANDOFFS",
and mentions inside prose or comments are ignored. The orders section runs to
the next heading of the same or a higher level; the handoff block is the last
matching heading through the end of the file.

Relative paths resolve from the project root; `~` is expanded. Standard library
only. The hook never fails a session: on any problem it prints what it could and
exits 0.
"""
import json
import os
import re
import sys

DEFAULTS = {
    "ordersFile": ".claude/STANDING_ORDERS.md",
    "ordersHeading": "## Standing orders",
    "handoffFile": ".claude/HANDOFF.md",
    "handoffMarker": "## HANDOFF",
    "maxHandoffChars": 12000,
    "reminders": [
        "Load the ship-fast skill before briefing any agent.",
        "Resume every in-flight item in the HANDOFF block before starting new work.",
    ],
}


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return ""


def resolve(root, path):
    path = os.path.expanduser(str(path))
    return path if os.path.isabs(path) else os.path.join(root, path)


def heading_starts(text, heading):
    """Offsets of lines that start with `heading`, followed by end of line or a space or tab."""
    pattern = r"^" + re.escape(heading.strip()) + r"(?:[ \t].*)?$"
    return [m.start() for m in re.finditer(pattern, text, re.M)]


def section(text, heading):
    """The section from `heading` to the next heading of the same or a higher level."""
    starts = heading_starts(text, heading)
    if not starts:
        return ""
    start = starts[0]
    level = len(heading.strip().split(" ", 1)[0]) or 2  # "##" -> 2
    nxt = re.compile(r"^#{1,%d} " % level, re.M).search(text, start + len(heading.strip()))
    return text[start:nxt.start() if nxt else len(text)].strip()


def last_block(text, marker):
    starts = heading_starts(text, marker)
    return text[starts[-1]:].strip() if starts else ""


def load_config(path):
    """DEFAULTS merged with the project's config; bad values fall back to defaults with a note."""
    cfg = dict(DEFAULTS)
    notes = []
    try:
        raw = json.loads(read(path) or "{}")
    except ValueError:
        raw = {}
        notes.append(".claude/ship-fast.json is not valid JSON; using defaults. Fix it.")
    if not isinstance(raw, dict):
        notes.append(".claude/ship-fast.json must be a JSON object; using defaults. Fix it.")
        raw = {}
    for key in ("ordersFile", "ordersHeading", "handoffFile", "handoffMarker"):
        if isinstance(raw.get(key), str) and raw[key].strip():
            cfg[key] = raw[key]
    try:
        cfg["maxHandoffChars"] = max(0, int(raw.get("maxHandoffChars", DEFAULTS["maxHandoffChars"])))
    except (TypeError, ValueError):
        notes.append("maxHandoffChars must be a number; using the default.")
    reminders = raw.get("reminders", DEFAULTS["reminders"])
    if isinstance(reminders, str):
        reminders = [reminders]
    if not isinstance(reminders, list):
        reminders = DEFAULTS["reminders"]
    cfg["reminders"] = [str(r) for r in reminders] + notes
    return cfg


def main():
    try:
        event = json.load(sys.stdin)
    except (ValueError, OSError):
        event = {}
    if not isinstance(event, dict):
        event = {}
    root = os.environ.get("CLAUDE_PROJECT_DIR") or str(event.get("cwd") or "") or os.getcwd()
    source = str(event.get("source") or "startup")

    cfg_path = os.path.join(root, ".claude", "ship-fast.json")
    if not os.path.isfile(cfg_path):
        return  # project has not adopted ship-fast: stay silent
    cfg = load_config(cfg_path)

    orders = section(read(resolve(root, cfg["ordersFile"])), cfg["ordersHeading"])
    handoff = last_block(read(resolve(root, cfg["handoffFile"])), cfg["handoffMarker"])
    limit = cfg["maxHandoffChars"]
    if limit and len(handoff) > limit:
        handoff = handoff[:limit] + "\n...(truncated; read the handoff file for the rest)"

    lines = [f"=== SESSION START ({source}): read before any action ==="]
    lines += [f"- {r}" for r in cfg["reminders"]]
    lines += ["", orders or f"(No '{cfg['ordersHeading']}' section found in {cfg['ordersFile']}.)"]
    lines += ["", "=== LAST HANDOFF BLOCK ===", handoff or "(No HANDOFF block found.)", "=== END SESSION START ==="]

    print(json.dumps({
        "systemMessage": "ship-fast: standing orders and last handoff loaded.",
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": "\n".join(lines),
        },
    }))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # never block a session start
        print(json.dumps({"systemMessage": f"ship-fast session-start hook error: {exc}"}))
    sys.exit(0)
