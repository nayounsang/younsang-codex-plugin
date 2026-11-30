# Complex Prompt — Claude Code

- Invocation: ask to install Complex Prompt, or `/younsang-agent-plugin:complex-prompt`.
- Before installation, confirm `claude --version` succeeds.
- Install or update: `npm exec --yes --package=@complex-prompt/cli-bridge -- complex-prompt hook install --claude`
- Preview: `npm exec --yes --package=@complex-prompt/cli-bridge -- complex-prompt hook install --claude --dry-run`
- After installation, start a new Claude Code session and use `/complex-prompt <request>`. The installer adds hooks to `~/.claude/settings.json` or `$CLAUDE_CONFIG_DIR/settings.json` and installs the skill in the corresponding `skills` directory.
