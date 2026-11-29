# Codex · Claude Code 동시 지원 구조

이 플러그인은 한 저장소에서 Codex와 Claude Code를 함께 지원합니다. 원칙은
**런타임 중립 본체 + 런타임별 어댑터**입니다. 본체는 하나만 두고, 런타임마다
달라지는 부분만 어댑터로 분리합니다.

## 계층

| 계층 | 런타임 중립 본체 | Codex 어댑터 | Claude Code 어댑터 |
| --- | --- | --- | --- |
| 플러그인 manifest | — | `.codex-plugin/plugin.json` | `.claude-plugin/plugin.json` |
| marketplace | — | `.agents/plugins/marketplace.json` | `.claude-plugin/marketplace.json` |
| 스킬 본문 | `skills/<name>/SKILL.md` | `skills/<name>/providers/codex.md` | `skills/<name>/providers/claude.md` |
| 스킬 metadata | `SKILL.md`의 `name`, `description` | `skills/<name>/agents/openai.yaml` | `SKILL.md` frontmatter의 Claude 전용 키 (예: `disable-model-invocation`) |
| hooks | 훅이 실행하는 스크립트의 코어 | `hooks/codex-hooks.json` (`${PLUGIN_ROOT}`, `--runtime codex`) | `hooks/hooks.json` (`${CLAUDE_PLUGIN_ROOT}`, `--runtime claude`) |
| 스크립트 | 예: `skills/angry-insight/scripts/queue.py` | 예: `skills/angry-insight/scripts/adapters/codex.py` | 예: `skills/angry-insight/scripts/adapters/claude.py` |
| MCP | `.mcp.json` (공유) | — | — |

## 스킬 본문 규칙

- `SKILL.md`에서는 "Codex", `$skill` 같은 런타임 고유 표현 대신 "the agent",
  "explicitly invokes the `<name>` skill"처럼 중립적으로 씁니다.
- 프로젝트 지침 파일은 `AGENTS.md`와 `CLAUDE.md`를 함께 언급합니다.
- 호출 문법, 훅 신뢰 절차, 대화 기록 형식, 재시작 안내처럼 런타임마다 다른
  내용은 `providers/<runtime>.md`에 두고 `SKILL.md`에서 링크합니다. 차이가
  없는 스킬에는 provider 파일을 만들지 않습니다.
- 명시적 호출 전용 정책은 두 런타임에 모두 표시합니다. Codex는
  `agents/openai.yaml`의 `allow_implicit_invocation: false`, Claude Code는
  frontmatter의 `disable-model-invocation: true`를 씁니다.

## 코드 규칙

- 런타임 중립 로직(저장, 만료, 프로젝트 분리 등)은 코어에 둡니다.
- hook payload 형태, 환경변수 이름, 대화 기록 형식처럼 런타임에 따라 다른
  부분은 adapter 모듈로 분리하고, 훅 설정에서 `--runtime`으로 adapter를
  명시합니다.
- 저장 레코드에는 `runtime`을 남겨, 나중에 읽을 때 같은 adapter를 씁니다.
  이 필드가 없는 기존 레코드는 Codex로 처리합니다.

## 런타임별 지원 현황

| 스킬 | Codex | Claude Code |
| --- | --- | --- |
| `skill-evaluation` | 전체 | 정적 분석·케이스 설계까지만. 동적 실행은 Codex 전용 |
| 그 외 | 전체 | 전체 |

## 알려진 차이

- Claude Code의 `UserPromptSubmit` 훅에는 `turn_id`가 없습니다. 그래서
  `angry-insight`는 프롬프트 텍스트와 수집 시각으로 대화 기록 위치를 찾고,
  같은 세션의 중복 수집 병합은 건너뜁니다.
- Claude Code는 `skills/<name>/SKILL.md` 한 단계만 자동으로 찾습니다.
  `skills/write-pr-content/<child>/`처럼 중첩된 스킬은
  `.claude-plugin/plugin.json`의 `skills` 배열에 등록해야 합니다. 중첩
  스킬을 추가하거나 삭제할 때 저장소 루트에서
  `python3 scripts/sync-claude-manifest.py`를 실행해 배열을 갱신합니다.
  CI는 `--check`로 갱신 누락을 검사합니다. 이후
  `claude --plugin-dir . plugin details younsang-agent-plugin`으로 인식된 스킬
  목록을 확인합니다.
