# 개발 워크플로우

## 작업 과정

1. 작업을 시작하기 전에 현재 브랜치와 worktree 상태를 확인한다.

2. 원격 `main`을 최신 상태로 동기화한 뒤, 작업 목적을 설명하는 전용
   브랜치를 만든다.

3. 새로운 스킬은 `skills/<skill-name>/` 아래에 추가한다. 스킬 이름은
   소문자 하이픈 형식을 사용하고, 최소한 루트에 `SKILL.md`를 둔다.

4. 스킬별 설명과 사용 방법, 사람이 읽는 개발 문서는 `docs/`에 둔다.
   새로운 스킬을 추가할 때는 `SKILL.md`, 관련
   `docs/<skill-name>.md`, README의 `Features` 항목을 같은 작업에서
   함께 작성한다.

   기존 스킬의 목적, 사용법, 동작 정책, 출력 형식 또는 참조 절차를
   변경할 때도 관련 docs와 README 요약을 같은 작업에서 갱신한다.

5. 플러그인 manifest는 Codex용 `.codex-plugin/plugin.json`과 Claude Code용
   `.claude-plugin/plugin.json`에 유지한다. 스킬 본문은 런타임 중립으로 쓰고,
   런타임별 내용·metadata·코드는 [동시 지원 구조](multi-runtime.md)의 어댑터
   규칙을 따른다. 스킬을
   추가할 때는 `skills` 경로가 전체 스킬 디렉터리를 가리키는지 확인한다.
   중첩 스킬을 추가하거나 삭제하면 `python3 scripts/sync-claude-manifest.py`로
   Claude manifest를 갱신한다.

6. 변경 후 Codex의 내장 `validate_plugin`과 `claude plugin validate .` 검증을
   실행하고, 변경된 스킬의
   내부 링크, 참조 파일, 에이전트 metadata가 실제 파일과 일치하는지
   확인한 뒤 필요한 테스트나 수동 검증을 수행한다. 문서 검증에서는
   README 링크, docs 파일 경로, 스킬 내부 reference 링크도 확인한다.

   기능 변경 시 docs의 내용이 실제 `SKILL.md`와 reference 파일의
   동작·정책과 일치하는지 확인한다.

7. diff를 검토해 다른 스킬의 동작 정책이나 파일을 의도치 않게 바꾸지
   않았는지 확인한 뒤 커밋한다.

   기존 `validate_plugin` 실행과 최종 diff 검토 절차는 문서 변경만
   포함된 작업에서도 유지한다.

8. Codex marketplace(`.agents/plugins/marketplace.json`)는 직접 편집하지 않고,
   `plugin-creator`가 제공하는 scaffold/update 흐름을 사용한다. Claude Code
   marketplace(`.claude-plugin/marketplace.json`)는 직접 편집한 뒤
   `claude plugin validate .`로 확인한다. 플러그인 manifest나 스킬 구조가
   바뀌면 새 Codex thread와 새 Claude Code 세션에서 동작을 확인한다.

## 릴리즈

Release Please는 `main`에 병합된 Conventional Commit 메시지를 바탕으로 버전을
정하고 changelog를 갱신하는 릴리즈 PR을 만든다. 릴리즈 PR을 병합하면 태그와
GitHub Release가 생성된다. prefix에 따른 버전 변경은 다음과 같다.

| 커밋 prefix | 버전 변경 | 예시 |
| --- | --- | --- |
| `feat:` | minor | `feat: add prompt filters` |
| `fix:`, `perf:`, `revert:` | patch | `fix: handle empty queue` |
| 모든 prefix 뒤의 `!` (breaking change) | major | `feat!: change queue format` |
| `docs:`, `style:`, `refactor:`, `test:`, `build:`, `ci:`, `chore:` | 버전 변경 없음 | `docs: clarify release process` |

## PR 생성

- PR 제목은 GitHub Actions로 검증된다. `feat: 작업 내용` 형식으로 작성한다.
- 가능한 prefix는 [여기](../.github/workflows/pr-title.yml)의 types에서 확인할 수 있다.
- scope를 쓰면 `feat(scope): 작업 내용` 형식으로 작성한다. breaking change는
  `feat!:` 또는 `feat(scope)!:`처럼 `!`로 표시한다.
