#!/usr/bin/env python3
"""Project-partitioned local prompt queue for the trusted angry-insight hook.

Runtime-neutral core. Host-specific behavior lives in ``adapters/``.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import secrets
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import adapters

RETENTION = dt.timedelta(days=30)


SELECTED_RUNTIME: str | None = None


def data_root() -> Path:
    # Prefer the selected runtime's variable: hooks may inherit the other runtime's env.
    names = adapters.env_names("data", prefer=SELECTED_RUNTIME)
    value = next((os.environ[name] for name in names if os.environ.get(name)), None)
    if not value:
        raise RuntimeError("Plugin data directory is unavailable; run from a plugin hook or pass --data-dir.")
    return Path(value).expanduser()


def now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def timestamp(value: dt.datetime | None = None) -> str:
    return (value or now()).isoformat(timespec="seconds").replace("+00:00", "Z")


def parse_time(value: Any) -> dt.datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed.astimezone(dt.timezone.utc)
    except ValueError:
        return None


def project_root(cwd: str | None = None) -> str:
    path = Path(cwd or os.getcwd()).expanduser().resolve()
    try:
        result = subprocess.run(
            ["git", "-C", str(path), "rev-parse", "--show-toplevel"],
            check=True,
            capture_output=True,
            text=True,
            timeout=2,
        )
        return str(Path(result.stdout.strip()).resolve())
    except (OSError, subprocess.SubprocessError):
        return str(path)


def read_json(path: Path) -> dict[str, Any] | None:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else None
    except (OSError, UnicodeError, json.JSONDecodeError):
        return None


def atomic_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise


def expire_pending(root: Path) -> int:
    """Delete expired pending records and abandoned atomic-write temp files."""
    pending = root / "pending"
    if not pending.exists():
        return 0
    cutoff = now() - RETENTION
    removed = 0
    for path in pending.rglob("*"):
        if not path.is_file():
            continue
        record = read_json(path) if path.suffix == ".json" else None
        captured = parse_time(record.get("captured_at")) if record else None
        try:
            # Temporary files may not contain parseable data; use mtime so a
            # crash during write cannot leave prompt fragments forever.
            expired = captured < cutoff if captured else dt.datetime.fromtimestamp(
                path.stat().st_mtime, tz=dt.timezone.utc
            ) < cutoff
            if expired:
                path.unlink()
                removed += 1
        except OSError:
            continue
    return removed


def project_bucket(project: str) -> str:
    return hashlib.sha256(project.encode("utf-8")).hexdigest()


def project_pending_dir(root: Path, project: str) -> Path:
    return root / "pending" / project_bucket(project)


def migrate_legacy_pending(root: Path) -> int:
    """Move old flat queue files into project-specific directories."""
    pending = root / "pending"
    if not pending.exists():
        return 0
    moved = 0
    for path in pending.iterdir():
        if not path.is_file() or path.suffix != ".json":
            continue
        record = read_json(path)
        project = record.get("project_root") if record else None
        if not isinstance(project, str) or not project:
            continue
        destination_dir = project_pending_dir(root, project)
        destination_dir.mkdir(parents=True, exist_ok=True)
        destination = destination_dir / path.name
        try:
            if not destination.exists():
                path.replace(destination)
                moved += 1
        except OSError:
            continue
    return moved


def require_current_project(record: dict[str, Any], project: str) -> None:
    if record.get("project_root") != project:
        raise RuntimeError("Pending event not found in the current project.")


def validate_event_id(event_id: str) -> None:
    if not re.fullmatch(r"[0-9a-f]{32}", event_id):
        raise RuntimeError("Invalid event ID.")


def capture(runtime: str | None) -> None:
    try:
        event = json.load(sys.stdin)
        if not isinstance(event, dict):
            return
        prompt = event.get("prompt")
        if not isinstance(prompt, str) or not prompt.strip():
            return
        adapter = adapters.get(runtime)
        identity = adapter.normalize_prompt_event(event)
        if identity is None:
            return

        root = data_root()
        current_project = project_root(event.get("cwd"))
        pending_dir = project_pending_dir(root, current_project)
        cases_dir = root / "cases"
        pending_dir.mkdir(parents=True, exist_ok=True)

        event_id = secrets.token_hex(16)
        record = {
            "event_id": event_id,
            "project_root": current_project,
            "runtime": adapter.NAME,
            "session_id": identity["session_id"],
            "turn_id": identity["turn_id"],
            "captured_at": timestamp(),
            "prompt_text": prompt,
            "transcript_path": event.get("transcript_path") if isinstance(event.get("transcript_path"), str) else None,
        }
        # Omit any accidental event ID collision with an existing result.
        if (cases_dir / f"{event_id}.json").exists():
            return
        atomic_json(pending_dir / f"{event_id}.json", record)
    except Exception as exc:
        # Fail open: a local capture problem must not block prompt submission.
        print(f"angry-insight capture skipped: {type(exc).__name__}", file=sys.stderr)


def inspect(event_id: str) -> None:
    validate_event_id(event_id)
    root = data_root()
    current_project = project_root()
    record_path = project_pending_dir(root, current_project) / f"{event_id}.json"
    record = read_json(record_path)
    if not record or record.get("event_id") != event_id:
        raise RuntimeError("Pending event not found or invalid.")
    require_current_project(record, current_project)

    transcript_path = record.get("transcript_path")
    previous, matched = None, False
    if isinstance(transcript_path, str):
        # Records written before adapters existed have no runtime; they came from Codex.
        adapter = adapters.get(record.get("runtime"))
        previous, matched = adapter.previous_response(record, Path(transcript_path))
    output = {
        "event_id": event_id,
        "project_root": record.get("project_root"),
        "captured_at": record.get("captured_at"),
        "prompt_text": record.get("prompt_text", ""),
        "previous_assistant_response": previous,
        "transcript_match": matched,
    }
    print(json.dumps(output, ensure_ascii=False))


def list_pending() -> None:
    root = data_root()
    migrate_legacy_pending(root)
    expire_pending(root)
    current_project = project_root()
    pending_dir = project_pending_dir(root, current_project)
    eligible_records: list[tuple[str, Path, dict[str, Any]]] = []
    for path in sorted(pending_dir.glob("*.json")) if pending_dir.exists() else []:
        item = read_json(path)
        if not item or not isinstance(item.get("event_id"), str):
            continue
        if item.get("project_root") == current_project:
            eligible_records.append((str(item.get("captured_at", "")), path, item))

    # Repeated hook deliveries are coalesced here, off the prompt-submit path.
    seen_turns: set[tuple[str, str, str]] = set()
    records = []
    for _, path, item in sorted(eligible_records, key=lambda entry: entry[0]):
        session_id = item.get("session_id")
        turn_id = item.get("turn_id")
        project = item.get("project_root")
        if isinstance(session_id, str) and isinstance(turn_id, str) and isinstance(project, str):
            key = (project, session_id, turn_id)
            if key in seen_turns:
                try:
                    path.unlink()
                except OSError:
                    continue
                continue
            seen_turns.add(key)
        records.append({"event_id": item["event_id"], "captured_at": item.get("captured_at"), "project_root": project})
    print(json.dumps(records, ensure_ascii=False))


def finish(args: argparse.Namespace) -> None:
    validate_event_id(args.event_id)
    root = data_root()
    current_project = project_root()
    pending_path = project_pending_dir(root, current_project) / f"{args.event_id}.json"
    record = read_json(pending_path)
    if not record or record.get("event_id") != args.event_id:
        raise RuntimeError("Pending event not found or invalid.")
    require_current_project(record, current_project)
    if args.classification == "complaint":
        result = json.load(sys.stdin)
        if not isinstance(result, dict):
            raise RuntimeError("Expected a JSON object on stdin.")
        for key in ("prompt_summary", "assistant_mistake", "recommendation_report"):
            if not isinstance(result.get(key), str) or not result[key].strip():
                raise RuntimeError(f"Missing required field: {key}")
        # Explicit allowlist: never copy prompt, transcript, or session metadata.
        case = {
            "event_id": record["event_id"],
            "project_root": record.get("project_root"),
            "captured_at": record.get("captured_at"),
            "processed_at": timestamp(),
            "prompt_summary": result["prompt_summary"],
            "assistant_mistake": result["assistant_mistake"],
            "recommendation_report": result["recommendation_report"],
        }
        cases_dir = root / "cases"
        cases_dir.mkdir(parents=True, exist_ok=True)
        case_path = cases_dir / f"{args.event_id}.json"
        if not case_path.exists():
            atomic_json(case_path, case)
    # A result is durable before its original prompt/transcript path is removed.
    pending_path.unlink(missing_ok=True)
    print(json.dumps({"event_id": args.event_id, "classification": args.classification, "saved": args.classification == "complaint"}))


def clear(_: argparse.Namespace) -> None:
    root = data_root()
    removed = 0
    for directory in (root / "pending", root / "cases"):
        if directory.exists():
            for path in directory.rglob("*"):
                if path.is_file():
                    path.unlink()
                    removed += 1
            for path in sorted(directory.rglob("*"), reverse=True):
                if path.is_dir():
                    try:
                        path.rmdir()
                    except OSError:
                        pass
    settings_path = root / "settings.json"
    if settings_path.exists():
        settings_path.unlink()
        removed += 1
    print(json.dumps({"deleted_files": removed}))


def expire(_: argparse.Namespace) -> None:
    removed = expire_pending(data_root())
    print(json.dumps({"expired_files": removed}))


def session_start(args: argparse.Namespace) -> None:
    root = data_root()
    migrate_legacy_pending(root)
    expire_pending(root)
    adapter = adapters.get(args.runtime)
    plugin_root = os.environ.get(adapter.PLUGIN_ROOT_ENV) or str(Path(__file__).resolve().parents[3])
    helper = Path(plugin_root) / "skills" / "angry-insight" / "scripts" / "queue.py"
    context = (
        "Angry Insight helper path: " + str(helper) + "\n"
        "Angry Insight data directory: " + str(data_root().resolve())
    )
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": context,
        }
    }, ensure_ascii=False))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", help="Plugin data directory supplied by the SessionStart hook.")
    parser.add_argument("--runtime", choices=sorted(adapters.ADAPTERS), help="Host runtime; set by the hook configuration.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("capture")
    commands.add_parser("list")
    inspect_parser = commands.add_parser("inspect")
    inspect_parser.add_argument("event_id")
    finish_parser = commands.add_parser("finish")
    finish_parser.add_argument("event_id")
    finish_parser.add_argument("classification", choices=("complaint", "not-complaint"))
    commands.add_parser("clear")
    commands.add_parser("expire")
    commands.add_parser("session-start")
    args = parser.parse_args()
    global SELECTED_RUNTIME
    SELECTED_RUNTIME = args.runtime
    try:
        if args.data_dir:
            data_dir = Path(args.data_dir).expanduser()
            if not data_dir.is_absolute():
                raise RuntimeError("--data-dir must be an absolute path.")
            for name in adapters.env_names("data"):
                os.environ[name] = str(data_dir)
        if args.command == "capture":
            capture(args.runtime)
        elif args.command == "list":
            list_pending()
        elif args.command == "inspect":
            inspect(args.event_id)
        elif args.command == "finish":
            finish(args)
        elif args.command == "clear":
            clear(args)
        elif args.command == "expire":
            expire(args)
        elif args.command == "session-start":
            session_start(args)
        return 0
    except Exception as exc:
        print(f"angry-insight: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
