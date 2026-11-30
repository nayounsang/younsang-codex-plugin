# Complex Prompt

[Complex Prompt](https://github.com/nayounsang/complex-prompt)는 Codex CLI와 Claude Code에서 복잡한 작업, 리서치, 문서 작성 요청을 브라우저의 마크다운 에디터에서 작성하고, 사용 중인 에이전트의 피드백을 반영해 다듬은 뒤 실행할 수 있게 해줍니다. Codex App은 지원하지 않습니다.

## 1. 해결하는 문제

복잡한 작업을 채팅으로 주고받으며 수정하면 목표와 세부 조건이 대화에 흩어지고, 에이전트가 반영한 내용을 한눈에 확인하기 어렵습니다. 요청을 한 문서로 작성하고 직접 고친 뒤, 선택한 부분에 대한 피드백을 받아 전체 요청을 검토할 수 있습니다.

## 2. 설치

### 이 marketplace의 스킬로 설치

Codex CLI에서는 `$younsang-agent-plugin:complex-prompt`, Claude Code에서는 `/younsang-agent-plugin:complex-prompt`를 실행해 이 marketplace의 설치 스킬을 요청합니다. 설치 대상 런타임을 명시하면 스킬이 그 런타임에 설치하고, 지정하지 않으면 현재 에이전트의 런타임을 기본값으로 사용합니다.

### 설치 명령으로 직접 설치

Node.js 24 이상과 npm이 필요합니다.

Codex CLI:

```bash
npm exec --yes --package=@complex-prompt/cli-bridge -- complex-prompt hook install
```

설치가 끝나면 Codex CLI를 재시작합니다. 새 hook을 검토하라는 안내가 나오면 `/hooks`에서 내용을 확인하고 승인한 뒤 새 대화에서 사용합니다.

Claude Code:

```bash
npm exec --yes --package=@complex-prompt/cli-bridge -- complex-prompt hook install --claude
```

설치기는 `~/.claude/settings.json` 또는 `$CLAUDE_CONFIG_DIR/settings.json`에 hook을 추가하고 해당 설정의 `skills` 디렉터리에 스킬을 설치합니다. Claude Code를 새로 시작한 뒤 사용합니다.

## 3. 사용

Codex CLI에서는 `$complex-prompt`, Claude Code에서는 `/complex-prompt`를 호출합니다.

```text
$complex-prompt 결제 기능을 조사하고 구현 요청 문서를 작성해줘
/complex-prompt 결제 기능을 조사하고 구현 요청 문서를 작성해줘
```

- 요청 없이 호출하면 빈 문서로 시작합니다.
- 일반 텍스트를 입력하면 그 내용을 초안으로 사용합니다.
- `.md` 또는 `.txt` 파일 경로를 입력하면 파일 내용을 초안으로 불러옵니다. 원본 파일은 수정하지 않습니다.

브라우저 편집기에서 요청을 직접 수정하고, 템플릿으로 초안을 시작하거나 그림과 이미지를 첨부할 수 있습니다.

## 4. 에이전트 피드백을 반영하고 실행하기

기능 구현 전 사용자 흐름과 예외 조건을 정리하거나, 리서치 범위와 결과 형식 또는 문서 작성 조건을 모으는 데 사용할 수 있습니다.

1. 문서를 직접 작성하거나 수정합니다.
2. 검토가 필요한 부분을 선택해 `Send Feedback`으로 현재 에이전트에게 피드백을 요청합니다. 반영된 문서가 편집기에서 다시 열립니다.
3. 결과를 확인하고 필요하면 더 수정하거나 피드백을 반복합니다.
4. 요청이 준비되면 `Submit`을 눌러 문서 내용을 현재 CLI 에이전트에 전달하고 실행합니다.

자세한 사용 안내는 [Complex Prompt 저장소의 README](https://github.com/nayounsang/complex-prompt#readme)를 참고하세요.

## 5. 설치 제거

Complex Prompt가 설치한 hook과 스킬을 제거하려면 사용 중인 런타임에 맞는 명령을 실행합니다. 다른 사용자의 hook과 설정은 그대로 둡니다.

Codex CLI:

```bash
npm exec --yes --package=@complex-prompt/cli-bridge -- complex-prompt hook remove
```

Claude Code:

```bash
npm exec --yes --package=@complex-prompt/cli-bridge -- complex-prompt hook remove --claude
```
