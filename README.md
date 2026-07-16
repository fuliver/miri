# miri (미리)

> **everything, beforehand.** 미리 살펴보고, 미리 세우고, 미리 잡는다.

Claude Code · Codex CLI용 워크플로우 플러그인. 원칙은 하나다: **이해(또는 합의) 없이 코드를 만지지 않는다.**

```
기존 코드 있음:  codebase-scan → BASE.md (발견·기록) ┐
코드 없음:      base-founder  → BASE.md (결정·선언) ┴→ base-keeper가 유지
```

- **분석 먼저** — 기존 코드를 수정하기 전에 전체 구조를 스캔하고 `BASE.md`에 기록한다.
- **베이스 세우기** — 빈 프로젝트라면 스택·구조·컨벤션을 사용자와 결정하고 `BASE.md`로 선언한 뒤 뼈대부터 만든다.
- **베이스 유지** — 이후의 모든 편집은 컨벤션과 최소 diff를 지키고, 베이스를 바꾸는 결정은 사용자에게 먼저 묻는다.
- **증거로 검문** — 큰 작업은 단계로 쪼개고, 단계마다 감시자 패널이 병렬로 검증한다. 말로 하는 확신은 증거가 아니다 — **명령과 그 출력만이 증거다.**

스킬 (8)

설치 후 외울 명령어는 없다 — 상황에 맞는 스킬이 알아서 발동한다. 수동 호출은 `/miri:codebase-scan`처럼 슬래시 명령으로.

| 스킬              | 발동 시점               | 하는 일                                                          |
| ----------------- | ----------------------- | ---------------------------------------------------------------- |
| `codebase-scan` | 기존 프로젝트 작업 시작 | 전체 분석 →`BASE.md` 생성                                     |
| `base-founder`  | 빈 프로젝트 시작        | 도메인 판별 → 인터뷰 → 베이스 결정 → 뼈대 생성                |
| `base-keeper`   | 편집 직전               | 컨벤션 준수, 최소 diff, 베이스 변경은 승인제                     |
| `checkpoint`    | 큰 작업 시작            | 단계 계획 → 단계마다 증거 붙은 보고 → 검문 후 진행             |
| `lean-context`  | 탐색·읽기 직전         | 검색 먼저 조준 읽기, 서브에이전트 위임, 중복 제거                |
| `readme-keeper` | 작업 마무리             | README 작성·동기화 (무엇을 → 스택 → 실행법)                   |
| `live-progress` | 긴 명령 실행            | `[████░░░░] N/M` 실시간 블록 진행 바, 가짜 퍼센트 금지 |
| `env-keeper`    | Python 작업 시작        | 코드보다 uv 가상환경 먼저,`##` 카테고리별 requirements.txt     |

`base-founder`는 도메인 라우터다: 만드는 것에 맞는 참고 문서(`references/` — webapp · ml · game · automation)를 읽어 인터뷰와 제안에 반영하고, 모르는 도메인이면 문서 신설을 제안한다.

## 에이전트 (4)

checkpoint의 자동 모드에서 사용자 확인을 대신하는 역할들. 문제가 있을 때만 사용자를 호출한다.

| 에이전트             | 모델           | 렌즈                                                                     |
| -------------------- | -------------- | ------------------------------------------------------------------------ |
| `worker`           | haiku (저비용) | 실행자 — 반복 편집·테스트 실행 같은 기계적 잡무                        |
| `fact-checker`     | 상속           | "주장이 사실인가" — 직접 재실행, 지어낸 API 탐지                        |
| `base-auditor`     | sonnet         | "베이스를 지켰는가" — 컨벤션, 최소 diff, 무승인 변경                    |
| `security-watcher` | 상속           | "악용될 수 있는가" — 인증·입력·시크릿을 건드리는 단계에만 조건부 투입 |

## 설치

**Claude Code:**

```
/plugin marketplace add fuliver/miri
/plugin install miri@miri
```

열려 있는 세션에는 `/reload-plugins`, 새 세션은 자동으로 로드된다.

**Codex CLI** (같은 저장소, 같은 스킬 — 미러 없이 공유):

```
codex plugin marketplace add https://github.com/fuliver/miri
codex plugin add miri@miri
```

> ⚠️ Codex 쪽 포장은 [haejwo](https://github.com/jungzuna/haejwo)의 실측 검증된 듀얼호스트 구조를 따랐지만, 이 저장소에서는 아직 Codex CLI로 직접 검증하지 않았다. 문제를 발견하면 이슈로 알려달라.

**로컬 개발:**

```
/plugin marketplace add <클론한 폴더 경로>
/plugin install miri@miri
```

플러그인 전체가 부담스러우면 원하는 스킬 폴더 하나만 (예: `miri/skills/checkpoint/`) 복사해서 `~/.claude/skills/`에 넣어도 동작한다 — 스킬은 그냥 SKILL.md가 든 폴더다.

## 구성

```
miri/
├── .claude-plugin/plugin.json   ← Claude Code용 포장
├── .codex-plugin/plugin.json    ← Codex CLI용 포장
├── agents/                      ← worker · fact-checker · base-auditor · security-watcher
├── scripts/progress_bar.py     ← 로그를 지켜보며 블록 진행 바를 그리는 스크립트
└── skills/                      ← 스킬 8개 (base-founder는 references/ 포함)
```

## 로드맵

**완료**

- [X] 스킬 8종 — 분석·베이스·검문·진행 바·환경 규율의 전체 워크플로우
- [X] 역할 세분화 — 생산자 / 실행자(worker, haiku 티어링) / 감시자 패널(fact-checker · base-auditor · security-watcher)
- [X] base-founder 도메인 라우터 — webapp/ml/game/automation references, 미지 도메인은 문서 신설 제안
- [X] Codex CLI 듀얼호스트 포장 — `.codex-plugin` + `.agents/plugins/marketplace.json`, 스킬은 미러 없이 공유

**예정**

- [ ] 훅 — `BASE.md` 없이 코드 파일을 편집하려 하면 PreToolUse 훅이 물리적으로 차단 (부탁 → 강제로 승격)
- [ ] 테스트 — haejwo의 `tests/test_hooks.py` 방식
- [ ] Codex CLI 실측 검증 (haejwo 원칙: "추측이 아니라 실측")
- [ ] 교차 벤더 감시자 — codex 등 다른 회사 모델의 리뷰

## 라이선스

[Apache-2.0](LICENSE)
