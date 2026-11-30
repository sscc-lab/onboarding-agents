# onboarding-agents — 4회차 AI Agent & Skills

AI에게 «우리 프로젝트의 규칙과 일하는 순서»를 알려 주고, 그 결과를 검증하는 실습입니다.

**이 Repository는 읽기만 합니다.** 작업은 3회차에 만든 **내 `onboarding-todo-server` · `onboarding-todo-web`** 에서 합니다.
새 Repository를 만들지 않으므로, Git 이력에 «AI에게 규칙을 주기 전과 후»가 그대로 남습니다.

| 순서 | 할 일 | 어디서 | 끝나면 |
|---|---|---|---|
| ① | 규칙 없이 AI에게 마감일 기능 시키기 — **비교 A** | server | Merge하지 않는 PR 하나 |
| ② | `AGENTS.md` 직접 쓰기 | server · web | PR 두 개 Merge |
| ③ | 같은 기능을 `AGENTS.md`와 함께 — **비교 B** · 비교표 | server → web | 마감일이 배포된 화면에 보인다 |
| ④ | 반복한 작업을 Skill로 만들기 *(심화)* | server | `SKILL.md` |
| ⑤ | Skill로 새 기능(우선순위) 만들기 *(심화)* | server | PR Merge |
| ⑥ | Skill 고치기 *(심화)* | server | `SKILL.md` 두 번째 Commit |

①을 ②보다 먼저 합니다. 규칙이 없을 때 AI가 무엇을 하는지 먼저 겪어야, 규칙에 무엇을 적어야 하는지 보입니다.

---

## 0. 준비

**3회차 기초까지 끝난 두 Repository** — `main`에서 `pytest`(서버) · `node --test`(웹)가 통과하고 CI가 초록이어야 합니다.

**AI 도구 하나.** `AGENTS.md`는 여러 도구가 함께 읽는 공통 형식이라 무엇을 써도 됩니다.
아래는 2026-11 기준 각 도구의 공식 문서에서 확인한 내용입니다 — 요금제와 한도는 자주 바뀌니 쓰기 전에 다시 봅니다.

| 도구 | 무료 | `AGENTS.md` | 이 실습의 Skill 위치 |
|---|---|---|---|
| **GitHub Copilot Free** — VS Code agent mode · Copilot CLI | 된다 (월 한도) — **권장** | 읽는다 | `.agents/skills/` |
| Antigravity CLI (Gemini CLI의 후속) | 무료 등급 (주간 한도) | 읽는다 | `.agents/skills/` |
| Codex | ChatGPT Free에 포함 (CLI 포함 여부는 문서에 없음) | 읽는다 | `.agents/skills/` |
| Claude Code | **없다** — 유료 계정 | `CLAUDE.md`가 없을 때 읽는다 | `.claude/skills/` (이것만 읽는다) |

- Gemini CLI는 2026-06-18부터 무료 개인 계정의 요청을 받지 않습니다 — Antigravity CLI를 씁니다.
- Copilot Student는 2026-04부터 신규 활성화가 멈춰 있다는 GitHub 공지가 있습니다. Copilot **Free**는 가입할 수 있습니다.
- Copilot Free에서 Skill이 꺼내지지 않으면(이름을 불러도) 심화는 Antigravity CLI로 바꿔서 합니다 — 무료 플랜의 Skill 지원 범위는 수업 전에 직접 확인합니다.
- Claude Code를 쓰면 Skill을 `.claude/skills/`에 둡니다. 이미 `CLAUDE.md`를 두었다면 그 첫 줄에 `@AGENTS.md`를 적어 가져옵니다.

**AI에게 주지 않는 것** — DB 주소 · 비밀번호 · Deploy Hook 같은 비밀 값, `.env` 내용. 명령 실행을 허락할 때는 무슨 명령인지 읽고 누릅니다.

---

## ① 비교 A — 규칙 없이 시키기 (server)

내 `onboarding-todo-server`에 Issue를 만듭니다. 이 Issue는 ①과 ③에서 **두 번** 씁니다.

<details>
<summary>Issue 제목 · 본문 — 그대로 붙여 넣기</summary>

제목: `[FEAT] TODO에 마감일(due_date) 추가`

```markdown
## 무엇을
TODO에 마감일을 둘 수 있게 한다.

## API 계약
| 요청 | 본문 | 성공 | 실패 |
|---|---|---|---|
| POST /todos | {"title", "due_date"?: "YYYY-MM-DD"} | 201 | 오늘보다 앞 날짜 400 · 날짜 모양이 틀리면 422 |
| PATCH /todos/{id} | {"due_date": "YYYY-MM-DD"} | 200 | 오늘보다 앞 날짜 400 · 없는 id 404 |
| GET /todos | — | 200 — 모든 TODO에 "due_date" (없으면 null) | — |

- 오늘 날짜는 된다. 마감일을 지우는 기능은 이번 범위 밖.
```
</details>

```bash
git switch main && git pull
git switch -c exp/#<번호>-due-date-no-rules
```

AI 도구를 이 폴더에서 열고, Issue 본문을 붙여 넣은 뒤 **아래 한 줄만** 더합니다. 더 설명하지 않습니다.

```text
(Issue 본문)
이 Issue를 구현해 줘.
```

AI가 끝났다고 하면 **고치지 않고** 그대로 올립니다. 테스트가 깨져 있어도 그대로입니다.

```bash
git add -A
git commit -m "#<번호> chore: 비교 A — 규칙 없이 AI가 만든 결과 그대로"
git push -u origin exp/#<번호>-due-date-no-rules
```

PR을 **Draft**로 만듭니다 — 제목 `[비교 A] 마감일 — 규칙 없이`. **Merge하지 않습니다.** ③에서 비교한 뒤 닫습니다.
본문에 두 가지를 적어 둡니다: AI가 고친 파일 목록, `pytest` 결과(몇 개 통과 · 실패).

---

## ② AGENTS.md 쓰기 (server · web)

`AGENTS.md`는 Repository 루트에 두는 «AI에게 주는 작업 규칙»입니다. README가 사람에게 «무엇인가»를 설명한다면,
`AGENTS.md`는 «여기서는 이렇게 고친다»를 적습니다.

**직접 씁니다.** AI에게 통째로 쓰게 하지 않습니다 — 규칙을 아는 사람은 3주 동안 이 코드를 만든 여러분입니다.
다 쓴 뒤 AI에게 «이 저장소를 읽고, 이 규칙에서 빠졌거나 실제 코드와 다른 곳을 찾아 줘»라고 물어보는 것은 좋습니다.

서버 `AGENTS.md`에 들어갈 칸 — 3회차까지 실제로 지킨 것을 적습니다.

| 칸 | 적을 것 (예) |
|---|---|
| 프로젝트 | 무엇을 하는 저장소인가, 언어 · 버전, 상대 저장소와의 관계 |
| 구조 · Layer 책임 | 폴더마다 하는 일, 의존 방향, 새 기능을 고치는 순서 |
| API 계약 | 경로 · Method · 상태 코드 · JSON 키 모양, 바뀌면 web에 무엇을 알리나 |
| DB 변경 | 열을 더할 때 이미 있는 DB는 어떻게 하나 (①에서 AI가 놓친 것이 있다면 여기에) |
| Git · PR | Branch · Commit · PR 이름 규칙, Squash |
| 테스트 · 빌드 · 배포 | 실행 명령, 기능을 더하면 어떤 테스트를 더하나, 배포는 누가 하나 |
| 하지 말 것 | 비밀 값 · 범위 밖 정리 · 테스트 삭제 같은 금지 |
| 끝났다고 말하기 전에 | 확인 목록 |

웹 `AGENTS.md`는 구조(`api.js`만 fetch · `config.js`만 주소) · API 계약 · Git · 테스트(`node --test`) · 하지 말 것을 적습니다.
**두 저장소에 같은 내용을 두 벌 쓰지 않습니다.** 각자의 책임을 적고, 맞닿는 규칙(API 계약)만 양쪽에 둡니다.

**좋은 규칙**은 확인할 수 있고(«`pytest`가 통과해야 PR을 연다»), 이유가 있고(«create_all은 없는 테이블만 만든다»), 짧습니다.
«깔끔하게 짠다» · «좋은 코드를 쓴다»는 AI도 사람도 확인할 수 없어 규칙이 아닙니다.

```bash
# 서버 · 웹 각각
git switch main && git pull
git switch -c docs/#<번호>-agents-md
# AGENTS.md 작성
git add AGENTS.md && git commit -m "#<번호> docs: AGENTS.md — 이 저장소의 구조 · 규칙 · 확인 방법"
git push -u origin docs/#<번호>-agents-md   # → PR [#<번호>] AGENTS.md 작성 · Closes #<번호> · Review는 Pair
```

---

## ③ 비교 B — AGENTS.md와 함께 (server → web)

②가 Merge된 `main`에서 **같은 Issue**로 다시 시작합니다.

```bash
git switch main && git pull
git switch -c feat/#<번호>-due-date
```

①과 **같은 한 문장**을 보냅니다. 이번에는 AI가 `AGENTS.md`를 읽습니다.
이번 결과는 Merge할 것이므로 여러분이 Review합니다 — `git diff`를 한 줄씩 읽고, 틀린 곳은 고치게 하거나 직접 고칩니다.

**DB 변경 — 이번 기능의 함정.** 모델에 열을 더해도 이미 있는 DB에는 열이 생기지 않습니다(`create_all`은 없는 테이블만 만든다).
테스트는 매번 새 DB에서 돌아 통과하지만, 배포하면 `GET /todos`가 500이 됩니다.

```text
SQLite(로컬 todo.db)   no such column: todo.due_date
PostgreSQL(Supabase)   column todo.due_date does not exist
```

그래서 Merge **전에**:

1. Supabase → **SQL Editor**에서 `ALTER TABLE todo ADD COLUMN due_date DATE;`
2. 로컬은 `todo.db`를 지우거나 같은 문을 실행
3. PR 본문에 그 `ALTER TABLE` 문을 적는다

PR — 제목 `[#<번호>] TODO에 마감일 추가`, 본문에 `Closes #<번호>`, `pytest` 결과, `ALTER TABLE`, 그리고 **비교표**:

```markdown
## 비교 — A(#<비교 A PR 번호>, 규칙 없이) vs B(이 PR, AGENTS.md)
| 기준 | A | B |
|---|---|---|
| 기존 Architecture 준수 (Layer · 의존 방향) | | |
| 파일 위치 | | |
| Naming Convention | | |
| API 규칙 (경로 · 상태 코드 · 키) | | |
| 불필요한 변경 | | |
| Test 수행 · 추가 | | |
| 변경 범위 (파일 수 · 줄 수) | | |
| 코드 일관성 | | |

AI 결과는 매번 다르다 — 이것은 한 번씩 해 본 관찰이지 증명이 아니다. 차이가 규칙 덕분인지 우연인지 한 줄로 적는다:
```

Merge하고 배포가 끝나면 비교 A PR을 닫습니다(`Close pull request` — Merge 아님).

**web** — 내 `onboarding-todo-web`에 Issue `[FEAT] 마감일 입력 · 표시`를 만들고, 같은 방법(AGENTS.md와 함께)으로:
등록할 때 날짜 입력(`<input type="date">`) → `createTodo(title, dueDate)`가 `due_date`를 보낸다, 목록에 마감일 표시,
`tests/api.test.js`에 본문 `{title, due_date}`를 확인하는 테스트. **서버가 먼저 배포된 뒤** Merge합니다.

---

## ④ Skill 만들기 *(심화)*

`AGENTS.md`는 **늘** 읽는 규칙이고, Skill은 **그 일을 할 때만** 꺼내 쓰는 절차서입니다.

| | AGENTS.md | Skill (`SKILL.md`) |
|---|---|---|
| 언제 읽나 | 이 저장소에서 일할 때마다 | 설명(description)이 지금 일과 맞을 때 |
| 무엇을 | 규칙 — 무엇을 지키나 | 절차 — 어떤 순서로, 무엇을 확인하나 |
| 크기 | 짧게 (매번 읽으므로) | 그 일에 필요한 만큼 |

**1. 반복한 일을 고릅니다.** 1–4회차에 두 번 이상 한 일 — 예: Backend 기능 추가(2회차 CRUD 넷 · ③ 마감일), 화면 API 연결, PR Review, 장애 원인 추적.

**2. AI에게 지난 작업을 분석시킵니다.**

```text
«이 저장소의 git log, ③ 마감일 PR(#<번호>)의 diff와 본문, AGENTS.md를 읽고,
 내가 Backend 기능을 추가할 때 밟은 순서와 확인한 것을 재사용 가능한 Skill로 만들어 줘.
 AGENTS.md에 이미 있는 규칙은 다시 적지 말고 순서와 확인 방법만.»
```

**3. 나온 초안을 직접 고칩니다.** 실제로 한 순서와 다르면 고치고, 확인할 수 없는 문장은 지웁니다.

```text
.agents/skills/backend-feature/SKILL.md     ← Claude Code는 .claude/skills/backend-feature/SKILL.md
```

```markdown
---
name: backend-feature
description: TODO에 필드나 API 기능을 더할 때 쓴다. (무엇을 할 때 이 Skill을 꺼내는지 — AI는 이 문장을 보고 고른다)
---

# Backend 기능 추가
## 0. 시작 전에 — 계약 표부터
## 1. 고치는 순서
## 2. 테스트
## 3. DB 변경 확인
## 4. PR 본문
## 하지 않는 것
```

`name`은 폴더 이름과 같게, 소문자와 하이픈으로. `description`은 «언제 쓰는가»를 구체적으로 — 이 문장이 흐리면 AI가 Skill을 꺼내지 않습니다.
`docs/#<번호>-skill-backend-feature` Branch → PR → Merge.

---

## ⑤ Skill로 새 기능 만들기 *(심화)*

새 Issue `[FEAT] TODO에 우선순위(priority) 추가`:

```markdown
## API 계약
| 요청 | 본문 | 성공 | 실패 |
|---|---|---|---|
| POST /todos | {"title", "priority"?: "low" · "normal" · "high"} | 201 — 없으면 "normal" | 그 밖의 값 422 |
| PATCH /todos/{id} | {"priority": …} | 200 — 보낸 값만 바뀐다 | 그 밖의 값 422 · 없는 id 404 |
| GET /todos | — | 200 — 모든 TODO에 "priority" | — |
```

`feat/#<번호>-priority`에서 AI에게: «backend-feature Skill로 Issue #<번호>를 구현해 줘.»
AI가 Skill을 실제로 썼는지 봅니다 — 계약 표부터 보여 줬나, 순서대로 고쳤나, `ALTER TABLE`을 챙겼나.

Supabase: `ALTER TABLE todo ADD COLUMN priority VARCHAR(10) NOT NULL DEFAULT 'normal';`

PR 본문에 **사용한 Skill 이름**과 **Skill대로 안 된 곳**을 적습니다.

---

## ⑥ Skill 고치기 *(심화)*

⑤에서 Skill대로 안 된 곳, 빠져 있던 확인, 너무 길어 무시된 문장을 고칩니다.
`docs/#<번호>-skill-fix` → PR 본문에 «⑤에서 무엇이 어긋났고, Skill의 어느 줄을 어떻게 바꿨나».

```text
사람이 직접 한다 → 방법을 이해한다 → 반복을 찾는다 → 문서로 적는다 → Skill로 만든다
→ AI에게 맡긴다 → 결과를 검증한다 → Skill을 고친다
```

---

## 완료 기준

- **기초**: 비교 A PR(Draft · 닫힘) · AGENTS.md 두 개 Merge · 마감일 PR(비교표 · `ALTER TABLE`) Merge · web 마감일 Merge · 배포된 화면에 마감일이 보인다
- **심화**: SKILL.md Merge → 우선순위 PR(사용한 Skill 적음) Merge → SKILL.md를 고친 PR Merge
- 그리고 말로: «AGENTS.md와 Skill은 어떻게 다른가», «AI가 짠 줄을 설명할 수 있는가», «비교표에서 가장 큰 차이와 그 이유»

## 이름 규칙 — 채점이 이 이름으로 찾습니다

| 무엇 | 이름 |
|---|---|
| 비교 A | Branch `exp/#번호-…` · PR 제목에 `[비교 A]` · Merge하지 않음 |
| 마감일 · 우선순위 PR | 제목에 «마감일» · «우선순위» |
| Skill | `.agents/skills/<이름>/SKILL.md` (또는 `.claude/skills` · `.github/skills`) |

## 막힐 때

| 보이는 것 | 의심할 곳 |
|---|---|
| 배포 뒤 `GET /todos`가 500 · `column … does not exist` | Supabase에서 `ALTER TABLE`을 안 했다 |
| 로컬에서 `no such column` | 로컬 `todo.db`가 옛 모양 — 지우거나 `ALTER TABLE` |
| AI가 AGENTS.md를 안 읽는 것 같다 | 파일이 저장소 **루트**에 있나 · Claude Code면 `CLAUDE.md`가 따로 있지 않나(있으면 `@AGENTS.md`) |
| AI가 Skill을 안 쓴다 | 폴더 위치 · `description`이 그 일을 가리키나 · «○○ Skill로»라고 이름을 불러 본다 |
| 무료 한도가 끝났다 | 다른 도구로 바꿔도 된다 — AGENTS.md · `.agents/skills`는 그대로 읽힌다 |
| 화면은 됐는데 등록에서 422 | 날짜 모양 — `YYYY-MM-DD`인지, 빈 값을 `""`로 보내지 않았는지 |
