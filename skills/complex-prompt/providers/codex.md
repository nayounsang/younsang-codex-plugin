# Complex Prompt — Codex CLI

- Invocation: ask to install Complex Prompt, or `$younsang-agent-plugin:complex-prompt`.
- Before installation, confirm `codex --version` succeeds.
- Install or update: `npm exec --yes --package=@complex-prompt/cli-bridge -- complex-prompt hook install`
- Preview: `npm exec --yes --package=@complex-prompt/cli-bridge -- complex-prompt hook install --dry-run`
- After installation, restart Codex CLI. If it asks you to review the new hook, inspect it in `/hooks` and approve it before starting a new thread.
- The Codex app is not supported. After installation, use `$complex-prompt <request>` in Codex CLI.
