"""Claude Code adapter.

UserPromptSubmit payloads have no ``turn_id``, so the prompt is anchored in the
transcript by matching its text against the first non-meta user entry
recorded at or after capture time. Assistant replies are split into one JSONL
entry per content block; consecutive text blocks are joined into one response.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Any

from .common import extract_text, jsonl_entries

NAME = "claude"
PLUGIN_ROOT_ENV = "CLAUDE_PLUGIN_ROOT"
PLUGIN_DATA_ENV = "CLAUDE_PLUGIN_DATA"
CLOCK_SLACK = dt.timedelta(seconds=10)


def normalize_prompt_event(event: dict[str, Any]) -> dict[str, Any] | None:
    session_id = event.get("session_id")
    if not isinstance(session_id, str):
        return None
    # No turn identifier exists; list-time duplicate coalescing is skipped.
    return {"session_id": session_id, "turn_id": None}


def _time(value: Any) -> dt.datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=dt.timezone.utc)


def _is_prompt(entry: dict[str, Any]) -> bool:
    """A real user prompt: not meta, not a tool result, has text."""
    if entry.get("type") != "user" or entry.get("isMeta"):
        return False
    content = (entry.get("message") or {}).get("content")
    if isinstance(content, list) and any(
        isinstance(block, dict) and block.get("type") == "tool_result" for block in content
    ):
        return False
    return bool(extract_text(content).strip())


def previous_response(record: dict[str, Any], transcript: Path) -> tuple[str | None, bool]:
    entries = list(jsonl_entries(transcript))
    prompt = (record.get("prompt_text") or "").strip()
    captured = _time(record.get("captured_at"))
    anchor = None
    for index, entry in enumerate(entries):
        if not _is_prompt(entry):
            continue
        if extract_text(entry["message"].get("content")).strip() != prompt:
            continue
        stamp = _time(entry.get("timestamp"))
        if captured is None or stamp is None or stamp >= captured - CLOCK_SLACK:
            anchor = index
            break
    if anchor is None:
        # Never guess: an unmatched prompt (e.g. a slash command stored as markup)
        # would otherwise borrow an unrelated reply from the transcript tail.
        return None, False
    candidates = entries[:anchor]
    blocks: list[str] = []
    for entry in reversed(candidates):
        if _is_prompt(entry):
            if blocks:
                break
            continue
        if entry.get("type") == "assistant":
            text = extract_text((entry.get("message") or {}).get("content"))
            if text:
                blocks.append(text)
    previous = "\n\n".join(reversed(blocks)) if blocks else None
    return previous, anchor is not None
