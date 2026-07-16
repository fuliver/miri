# miri 유지보수 가이드 (코딩 에이전트용)

이 저장소를 수정하는 코딩 에이전트는 작업 전에 다음 규칙을 지킬 것:

1. **스킬은 두 호스트(Claude Code, Codex CLI)가 공유한다.** `miri/skills/`의 SKILL.md는
   미러 없이 양쪽에서 그대로 로드되므로, 특정 호스트에만 있는 도구 이름을 본문에
   하드코딩하지 말 것. 도구를 언급할 땐 "검색 도구(grep 등)"처럼 일반화하고
   호스트별 예시는 괄호로 든다.
2. **버전을 올릴 때는 두 파일을 동시에** — `miri/.claude-plugin/plugin.json`과
   `miri/.codex-plugin/plugin.json`의 `version`을 같이 올린다.
   patch = 문구 수정, minor = 동작 변경.
3. **Codex 쪽 동작은 아직 실측 검증 전이다.** 포장 구조는 haejwo(실측 검증된
   듀얼호스트 플러그인)를 따랐지만, 이 저장소에서는 Codex CLI로 직접 확인하지
   않았다. Codex 관련 가정을 바꾸면 실측 후 반영할 것.
4. `agents/`의 파일들(worker, fact-checker, base-auditor, security-watcher)은
   Claude Code 서브에이전트 형식이다. Codex에서는 checkpoint 스킬이 그 본문을
   네이티브 서브에이전트의 지시문으로 사용한다. 감시자를 추가할 때는 렌즈가
   겹치지 않게 하고, checkpoint 스킬의 역할 표와 흐름에 같이 반영할 것.
