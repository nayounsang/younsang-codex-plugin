# Skill bundle contract

Each child directory of `skills/` is an independent agent skill shared by
Codex and Claude Code. A valid
skill package contains:

```text
skills/<skill-name>/
├── SKILL.md
├── agents/       # optional Codex metadata (openai.yaml)
├── providers/    # optional runtime-specific notes (codex.md, claude.md)
├── references/   # optional supporting guidance
├── scripts/      # optional skill-owned tooling
└── assets/       # optional skill-owned assets
```

Keep all paths in a skill relative to that skill's directory. Write `SKILL.md` runtime-neutral and move runtime-specific guidance into
`providers/`. See [docs/multi-runtime.md](../docs/multi-runtime.md). Codex
discovers `skills/` through `.codex-plugin/plugin.json`; Claude Code discovers
it by convention next to `.claude-plugin/plugin.json`.
