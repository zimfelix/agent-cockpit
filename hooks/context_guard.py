#!/usr/bin/env python3
"""Claude Code UserPromptSubmit hook: recommend a handoff before a long chat degrades.

Reads the context size from the transcript (usage of the last main-chain answer) and, from
WARN_TOKENS on, tells Claude to offer a handoff; from ALERT_TOKENS on, to write it before new
substantial work. No model call, no network, no conversation text leaves the machine; any
error prints nothing so the prompt always goes through. Standard library only.
"""
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

# Same absolute thresholds as the status line colours (statusline/statusline.py).
WARN_TOKENS = 200_000
ALERT_TOKENS = 250_000
TAIL_BYTES = 4 * 1024 * 1024
STATE_DIR = Path.home() / ".claude" / "context-guard"

WARN_TEXT = (
    "Context guard: this conversation already holds about {tokens}k tokens of context "
    "(warning threshold {warn}k). Answer the current prompt normally. At the end of your answer, "
    "unless the work is finished, recommend in one line that the user continues in a fresh chat "
    "and offer to write the handoff now (handoff skill). Mention it once, not in every answer. "
    "For the handoff: this chat's transcript is {transcript}"
)
ALERT_TEXT = (
    "Context guard: this conversation holds about {tokens}k tokens of context, above the "
    "{alert}k limit from which answer quality drops. Unless the user already decided in this "
    "conversation to continue here, or the prompt is a quick question that needs no new work: "
    "do not start new substantial work. Write the handoff first with the handoff skill, include "
    "the current prompt as the next step, and say in one line why. If the user decided to "
    "continue, do so without repeating this. For the handoff: this chat's transcript is {transcript}"
)
WARN_NOTICE = "Context ~{tokens}k tokens: handoff recommended (Claude offers it at the end)."
ALERT_NOTICE = "Context ~{tokens}k tokens: over {alert}k, Claude writes the handoff before new work."


def number(value):
    return value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else 0


def usage_tokens(entry):
    """Context size after this entry, or None if it says nothing about the context."""
    if entry.get("type") == "system" and entry.get("subtype") == "compact_boundary":
        return 0
    if entry.get("type") != "assistant" or entry.get("isSidechain"):
        return None
    usage = (entry.get("message") or {}).get("usage")
    if not isinstance(usage, dict):
        return None
    keys = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
    total = sum(number(usage.get(key)) for key in keys)
    return total or None


def last_tokens(lines):
    for line in reversed(lines):
        if b'"assistant"' not in line and b"compact_boundary" not in line:
            continue  # cheap filter: most lines are tool results
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        tokens = usage_tokens(entry) if isinstance(entry, dict) else None
        if tokens is not None:
            return tokens
    return None


def context_tokens(transcript, tail=TAIL_BYTES):
    with Path(transcript).open("rb") as stream:
        size = os.fstat(stream.fileno()).st_size
        start = max(0, size - tail)
        stream.seek(start)
        lines = stream.read().split(b"\n")
    if start:
        lines = lines[1:]  # first line is cut
    tokens = last_tokens(lines)
    if tokens is None and start:
        return context_tokens(transcript, tail=size)
    return tokens


def level_of(tokens):
    return 2 if tokens >= ALERT_TOKENS else 1 if tokens >= WARN_TOKENS else 0


def state_path(session, transcript, state_dir):
    key = hashlib.sha256(f"{session}:{transcript}".encode()).hexdigest()
    return state_dir / f"{key}.json"


def load_level(path):
    try:
        return int(json.loads(path.read_text()).get("level", 0))
    except (OSError, ValueError, TypeError, AttributeError):
        return 0


def save_level(path, level):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix=".guard-")
    try:
        with os.fdopen(fd, "w") as stream:
            json.dump({"level": level}, stream)
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def decide(data, state_dir=STATE_DIR):
    """Hook output as a dict, or None when nothing is to be said."""
    transcript, session = data.get("transcript_path"), data.get("session_id")
    if not isinstance(transcript, str) or not isinstance(session, str):
        return None
    tokens = context_tokens(transcript)
    if tokens is None:
        return None
    level = level_of(tokens)
    path = state_path(session, transcript, state_dir)
    previous = load_level(path)
    if level != previous:
        save_level(path, level)  # also resets after /compact or /clear
    if level == 0 or (level == 1 and previous >= 1):
        return None  # the warning is given once; the alert on every prompt
    values = {"tokens": round(tokens / 1000), "warn": WARN_TOKENS // 1000,
              "alert": ALERT_TOKENS // 1000, "transcript": transcript}
    text, notice = (ALERT_TEXT, ALERT_NOTICE) if level == 2 else (WARN_TEXT, WARN_NOTICE)
    result = {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                     "additionalContext": text.format(**values)}}
    if level != previous:  # the visible line only when the level changes
        result["systemMessage"] = notice.format(**values)
    return result


def main():
    try:
        data = json.load(sys.stdin)
        result = decide(data) if isinstance(data, dict) else None
    except (OSError, ValueError, TypeError, AttributeError):
        return
    if result:
        print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
