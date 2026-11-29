# Angry Insight — Claude Code

- Invocation: `/younsang-agent-plugin:angry-insight`.
- Hooks: `hooks/hooks.json`, run with `--runtime claude`. Hook processes receive `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PLUGIN_DATA`.
- Activation: plugin hooks run once the plugin is installed and enabled; the `/hooks` menu only shows them and cannot enable or disable individual hooks.
- Stopping collection: Claude Code cannot disable a single plugin hook. Offer the two options and their tradeoffs: disable the plugin with `/plugin` (also removes its skills), or set `"disableAllHooks": true` in Claude Code settings (also stops every other hook). Do not edit settings without the user's approval.
- Hook trust: if the helper path and data directory are missing from the session context, ask the user to confirm the plugin is enabled in `/plugin` and its hooks appear in `/hooks`, then start a new Claude Code session.
- Conversation history: Claude Code session JSONL. Claude Code's prompt hook has no turn ID, so the prompt is anchored by matching its text with the first user entry recorded at or after capture time. When the same text was sent again shortly afterward, the match may be the later one; treat `transcript_match` as best-effort. When no entry matches (for example, a slash command stored as markup), no previous response is returned rather than guessing one.
