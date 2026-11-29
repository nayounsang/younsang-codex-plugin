# Angry Insight — Codex

- Invocation: `$angry-insight`.
- Hooks: `hooks/codex-hooks.json`, run with `--runtime codex`. Hook processes receive `PLUGIN_ROOT` and `PLUGIN_DATA`.
- Activation: the user reviews and trusts both the `UserPromptSubmit` and `SessionStart` hooks in `/hooks`.
- Stopping collection: the user disables or untrusts the hook in `/hooks`.
- Hook trust: if the helper path and data directory are missing from the session context, ask the user to review and trust the plugin hooks in `/hooks`, then start a new Codex session.
- Conversation history: Codex rollout JSONL. The prompt is anchored by the hook's `turn_id`.
