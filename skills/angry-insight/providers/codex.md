# Angry Insight — Codex

- Invocation: `$angry-insight`.
- Hooks: `hooks/codex-hooks.json`, run with `--runtime codex`. Hook processes receive `PLUGIN_ROOT` and `PLUGIN_DATA`.
- Hook trust: if the helper path and data directory are missing from the session context, ask the user to review and trust the plugin hooks in `/hooks`, then start a new Codex session.
- Conversation history: Codex rollout JSONL. The prompt is anchored by the hook's `turn_id`.
