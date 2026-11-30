---
name: complex-prompt
description: Install or update Complex Prompt for Codex CLI or Claude Code when the user asks to set it up.
---

# Complex Prompt

When the user asks to install or update Complex Prompt, follow the provider note for the explicitly requested target runtime, even if it differs from the current agent: [Codex CLI](providers/codex.md) or [Claude Code](providers/claude.md). If the user does not name a target, use the current agent's runtime. The Codex app is unsupported; explain this and do not install if the user targets it. For questions about Complex Prompt or help using it, explain the setup without installing it.

If the user asks to preview installation, run only the target provider's preview command and report the result. Do not follow it with the install command unless the user then asks to install. For an installation request, run the target provider's documented command and report whether it succeeded and any next step.
