"""Codex adapter: hook payloads carry ``turn_id``; rollout JSONL history."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .common import extract_text, jsonl_entries

NAME = "codex"
PLUGIN_ROOT_ENV = "PLUGIN_ROOT"
PLUGIN_DATA_ENV = "PLUGIN_DATA"


def normalize_prompt_event(event: dict[str, Any]) -> dict[str, Any] | None:
    session_id = event.get("session_id")
    turn_id = event.get("turn_id")
    if not isinstance(session_id, str) or not isinstance(turn_id, str):
        return None
    return {"session_id": session_id, "turn_id": turn_id}


def _messages(path: Path) -> list[tuple[str, str, str | None]]:
    messages: list[tuple[str, str, str | None]] = []
    for entry in jsonl_entries(path):
        payload = entry.get("payload") if isinstance(entry.get("payload"), dict) else entry
        role = payload.get("role")
        if role not in {"user", "assistant"}:
            item_type = payload.get("type") or entry.get("type")
            if item_type in {"user_message", "userMessage"}:
                role = "user"
            elif item_type in {"assistant_message", "assistantMessage"}:
                role = "assistant"
        if role not in {"user", "assistant"}:
            continue
        text = extract_text(payload.get("content"))
        if not text and isinstance(payload.get("message"), dict):
            text = extract_text(payload["message"].get("content"))
        if not text:
            text = extract_text(payload.get("text"))
        if text:
            turn_id = payload.get("turn_id")
            messages.append((role, text, turn_id if isinstance(turn_id, str) else None))
    return messages


def previous_response(record: dict[str, Any], transcript: Path) -> tuple[str | None, bool]:
    messages = _messages(transcript)
    event_turn_id = record.get("turn_id")
    matches = [
        index
        for index, (role, _, turn_id) in enumerate(messages)
        if role == "user" and event_turn_id is not None and turn_id == event_turn_id
    ]
    anchor = matches[0] if len(matches) == 1 else None
    candidates = messages[:anchor] if anchor is not None else messages
    previous = next((text for role, text, _ in reversed(candidates) if role == "assistant"), None)
    return previous, anchor is not None
