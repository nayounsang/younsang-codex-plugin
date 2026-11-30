# Complex Prompt — Claude Code

- Invocation: ask to install Complex Prompt, or `/younsang-agent-plugin:complex-prompt`.
- Supported setup: macOS on an Apple M1 Mac with Claude Code. The CLI installer requires Node.js 24 or later and npm.
- Before installation, inspect the environment using `uname -s`, `uname -m`, `sysctl -n machdep.cpu.brand_string`, `node --version`, `npm --version`, and `claude --version`.
- Continue only when the OS is macOS (`Darwin`), the architecture is `arm64`, the CPU brand identifies Apple M1, Claude Code is available, and Node.js is version 24 or later. If a requirement is missing, stop and tell the user what to install or which environment is unsupported.
- Install or update: `npm exec --yes --package=@complex-prompt/cli-bridge -- complex-prompt hook install --claude`
- Preview: `npm exec --yes --package=@complex-prompt/cli-bridge -- complex-prompt hook install --claude --dry-run`
- After installation, start a new Claude Code session and use `/complex-prompt <request>`. The installer adds hooks to `~/.claude/settings.json` or `$CLAUDE_CONFIG_DIR/settings.json` and installs the skill in the corresponding `skills` directory.
