---
name: complex-prompt
description: Install or update Complex Prompt for Codex CLI or Claude Code when the user asks to set it up.
---

# Complex Prompt

When the user asks to install or update Complex Prompt, follow the provider note for the current agent: [Codex](providers/codex.md) or [Claude Code](providers/claude.md). For questions about Complex Prompt or help using it, explain without installing it.

Before running an installer command, confirm `node --version` is 24 or later and `npm --version` succeeds. For installation, also confirm the provider's CLI is available. If a requirement is missing, stop and tell the user what is missing.

If the user asks to preview installation, run only the provider's preview command and report the result. Do not follow it with installation unless the user then asks to install. For an installation request, run the provider's documented install command and report whether it succeeded and any next step.
