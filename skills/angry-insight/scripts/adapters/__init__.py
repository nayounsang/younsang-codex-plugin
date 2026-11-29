"""Host-runtime adapters for the angry-insight queue.

The queue core in ``queue.py`` is runtime-neutral. Everything that depends on
the host agent (hook payload shape, environment variable names, conversation
history format) lives in one adapter module per runtime.
"""

from __future__ import annotations

from . import claude, codex

ADAPTERS = {codex.NAME: codex, claude.NAME: claude}
DEFAULT = codex.NAME


def get(name: str | None):
    return ADAPTERS.get(name or DEFAULT, ADAPTERS[DEFAULT])


def env_names(kind: str, prefer: str | None = None) -> list[str]:
    """Return every adapter's variable name for ``root`` or ``data``, ``prefer`` first."""
    ordered = sorted(ADAPTERS.values(), key=lambda adapter: adapter.NAME != prefer)
    return [getattr(adapter, f"PLUGIN_{kind.upper()}_ENV") for adapter in ordered]
