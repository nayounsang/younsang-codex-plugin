# Install Complex Prompt — Codex CLI

- Invocation: ask to install Complex Prompt, or `$younsang-agent-plugin:complex-prompt`.
- Supported setup: macOS on an Apple M1 Mac with Codex CLI. The installer requires Node.js 24 or later and npm.
- Before installation, inspect the environment using `uname -s`, `uname -m`, `sysctl -n machdep.cpu.brand_string`, `node --version`, `npm --version`, and `codex --version`.
- Continue only when the OS is macOS (`Darwin`), the architecture is `arm64`, the CPU brand identifies Apple M1, Codex CLI is available, and Node.js is version 24 or later. If a requirement is missing, stop and tell the user what to install or which environment is unsupported.
- Install or update: `npm exec --yes --package=@complex-prompt/cli-bridge -- complex-prompt hook install`
- Preview only: `npm exec --yes --package=@complex-prompt/cli-bridge -- complex-prompt hook install --dry-run`
- After successful installation, tell the user to restart Codex CLI. If Codex asks them to review the hook, have them inspect it through `/hooks`, then start a new thread and invoke `$complex-prompt`.
- The installer adds Complex Prompt's hooks and `$complex-prompt` skill. It preserves existing hooks. Do not install it in Codex App or on an unsupported operating system or architecture.
