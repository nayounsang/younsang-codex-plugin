# Angry Insight — Claude Code

- Invocation: `/angry-insight` (or `/younsang-codex-plugin:angry-insight`).
- Hooks: `hooks/hooks.json`, run with `--runtime claude`. Hook processes receive `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PLUGIN_DATA`.
- Hook trust: if the helper path and data directory are missing from the session context, ask the user to confirm the plugin is enabled in `/plugin` and its hooks appear in `/hooks`, then start a new Claude Code session.
- Conversation history: Claude Code session JSONL. Claude Code's prompt hook has no turn ID, so the prompt is anchored by matching its text with the first user entry recorded at or after capture time. When the same text was sent again shortly afterward, the match may be the later one; treat `transcript_match` as best-effort.
