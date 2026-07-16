# miri (미리)

> **everything, beforehand.** 미리 살펴보고, 미리 세우고, 미리 잡는다.

Claude Code용 워크플로우 플러그인. 원칙은 하나다: **이해(또는 합의) 없이 코드를 만지지 않는다.**

1. **분석 먼저** (기존 코드가 있을 때) — 코드를 수정하기 전에 전체 구조를 스캔하고 `BASE.md`에 기록한다.
2. **베이스 세우기** (코드가 없을 때) — 코드를 쓰기 전에 스택·구조·컨벤션을 사용자와 결정하고 `BASE.md`로 선언한 뒤 뼈대부터 만든다.
3. **베이스 유지** — 이후의 모든 편집은 `BASE.md`의 컨벤션과 구조를 따르고, 최소 diff를 지키고, 베이스를 바꾸는 결정은 사용자에게 먼저 묻는다.

```
기존 코드 있음:  codebase-scan → BASE.md (발견·기록) ┐
코드 없음:      base-founder  → BASE.md (결정·선언) ┴→ base-keeper가 유지
```

[haejwo](https://github.com/jungzuna/haejwo)에서 영감을 받았다. haejwo가 "비싼 모델은 판단만, 실행은 위임"을 강제한다면, miri는 "이해 없이 수정하지 않기"를 강제한다.

## 구성

```
miri/
├── .claude-plugin/plugin.json   ← Claude Code용 포장
├── .codex-plugin/plugin.json    ← Codex CLI용 포장 (skills/ 폴더를 그대로 공유)
├── agents/
│   ├── worker.md                ← 실행자(haiku): 반복 편집·테스트 실행 같은 기계적 잡무를 저비용으로
│   ├── fact-checker.md          ← 사실 감시자: 주장을 직접 재실행해 검증, 지어낸 API 탐지 (할루시네이션 전담)
│   ├── base-auditor.md          ← 베이스 감사관(sonnet): 컨벤션·최소 diff·승인 없는 변경 감사
│   └── security-watcher.md      ← 보안 감시자(조건부): 인증·입력·시크릿을 건드리는 단계에만 투입
├── scripts/
│   └── progress_bar.py          ← 로그를 지켜보며 [████░░░░] 블록 진행 바를 실시간으로 그리는 스크립트
└── skills/
    ├── codebase-scan/SKILL.md   ← 기존 프로젝트 작업 시작 시 자동 발동: 전체 분석 → BASE.md 생성
    ├── base-founder/            ← 빈 프로젝트 시작 시 자동 발동: 도메인 판별 → 인터뷰 → 베이스 결정 → BASE.md → 뼈대
    │   ├── SKILL.md                (도메인 라우터: 만드는 것에 맞는 references 문서를 읽어 인터뷰·제안에 반영)
    │   └── references/             webapp.md · ml.md · game.md · automation.md
    │                               — 각 도메인의 추가 질문 + 흔한 함정 + "사용자 선례"(실전에서 자라는 살아있는 문서)
    ├── base-keeper/SKILL.md     ← 편집 직전 자동 발동: 컨벤션 준수, 최소 diff, 베이스 변경은 승인제
    ├── lean-context/SKILL.md    ← 탐색·읽기 직전 자동 발동: 검색 먼저, 서브에이전트 위임, 중복 제거
    ├── readme-keeper/SKILL.md   ← 작업 마무리 때 자동 발동: README 작성·동기화 (무엇을→스택→실행법)
    ├── checkpoint/SKILL.md      ← 큰 작업 시작 시 자동 발동: 단계 계획 → 단계마다 증거 붙은 보고 → 확인 후 진행
    │                               (자동 모드: 사용자 확인 대신 감시자 패널이 병렬 검문, 문제 있을 때만 사용자 호출)
    ├── live-progress/SKILL.md   ← 긴 명령(설치·빌드·테스트) 실행 시 자동 발동: 로그 파일 + 실시간 진행 바 안내,
    │                               보고에도 [████░░░░] N/M 블록 바, 가짜 퍼센트 금지
    └── env-keeper/SKILL.md      ← Python 작업 시작·패키지 설치 시 자동 발동: 코드보다 uv 가상환경 먼저
                                    (어울리는 이름으로), 설치마다 ## 카테고리별 requirements.txt 동기화
```

## 설치

**Claude Code:**

```
/plugin marketplace add fuliver/miri
/plugin install miri@miri
```

이미 열려 있는 세션에는 `/reload-plugins`, 새 세션은 자동으로 로드된다.

**Codex CLI** (같은 저장소, 같은 스킬 — 미러 없이 공유):

```
codex plugin marketplace add https://github.com/fuliver/miri
codex plugin add miri@miri
```

> ⚠️ Codex 쪽 포장은 [haejwo](https://github.com/jungzuna/haejwo)의 실측 검증된 듀얼호스트 구조를 따랐지만,
> 이 저장소에서는 아직 Codex CLI로 직접 검증하지 않았다. 문제를 발견하면 이슈로 알려달라.

로컬에서 클론해 쓰거나 개발할 때는:

```
/plugin marketplace add <클론한 폴더 경로>
/plugin install miri@miri
```

설치 후에는 외울 명령어가 없다 — 기존 프로젝트에 작업을 요청하면 분석부터, 빈 폴더에서 요청하면 베이스 세우기부터 알아서 시작한다. 스킬을 수동으로 부르고 싶으면 `/miri:codebase-scan`처럼 슬래시 명령으로도 호출할 수 있다.

플러그인 전체가 부담스러우면 원하는 스킬 폴더 하나만 (예: `miri/skills/checkpoint/`) 복사해서 `~/.claude/skills/`에 넣어도 동작한다 — 스킬은 그냥 SKILL.md가 든 폴더다.

## 로드맵

- [x] 1단계: 스킬 (codebase-scan, base-founder, base-keeper, lean-context, readme-keeper, checkpoint, live-progress, env-keeper)
- [ ] 2단계: 훅 — `BASE.md` 없이 코드 파일을 편집하려 하면 PreToolUse 훅이 물리적으로 차단 (부탁 → 강제로 승격)
- [x] 3단계: 역할 세분화 — 생산자 / 실행자(worker, haiku 티어링) / 감시자 패널(fact-checker · base-auditor · security-watcher)
- [x] 6단계: base-founder 도메인 라우터 — webapp/ml/game/automation references, 미지 도메인은 문서 신설 제안
- [ ] 7단계: 교차 벤더 감시자 (codex 등 다른 회사 모델의 리뷰)
- [x] 5단계 (포장만): Codex CLI 듀얼호스트 — `.codex-plugin` + `.agents/plugins/marketplace.json`, 스킬은 미러 없이 공유
- [ ] 5단계 (검증): Codex CLI 실측 확인 (haejwo 원칙: "추측이 아니라 실측")
- [ ] 4단계: 테스트 (haejwo의 `tests/test_hooks.py` 방식)

## 라이선스

[Apache-2.0](LICENSE)
