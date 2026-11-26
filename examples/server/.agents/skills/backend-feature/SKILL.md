---
name: backend-feature
description: onboarding-todo-server에 TODO 필드나 API 기능을 더할 때 쓴다. Layer 순서(models → schemas → services → routers → tests)로 고치고, DB 열이 바뀌면 ALTER TABLE을 PR에 남기며, pytest로 확인한 뒤 PR 본문까지 쓴다. "필드 추가", "API 추가", "기능 추가" 요청에 쓴다.
---

# Backend 기능 추가

`due_date`(마감일)를 더하며 실제로 밟은 순서를 옮긴 것입니다. 규칙의 정본은 `AGENTS.md`이고,
이 Skill은 그 규칙을 **어떤 순서로** 적용하는지를 적습니다.

## 0. 시작 전에 — 계약부터 정한다

코드를 고치기 전에 Issue를 읽고 아래 표를 채워 사용자에게 보여 준다. 표가 맞다고 하기 전에는 코드를 고치지 않는다.

| 항목 | 채울 것 |
|---|---|
| 요청 | 어느 Method · 경로에 어떤 키를 더하나 (예: POST · PATCH `/todos`에 `due_date`) |
| 응답 | 응답 JSON에 무엇이 더해지나, 없을 때 값은 (예: `null`) |
| 규칙 | 어떤 값이 거부되나 → 몇 번 (규칙 위반 400 / 모양 틀림 422) |
| DB | 새 열 이름 · 타입 · 비어도 되는가 / 기본값 |
| 범위 밖 | 이번에 하지 않는 것 (예: 마감일 지우기) |

## 1. 고치는 순서

1. `app/models/todo.py` — 열 추가. 이미 있는 행이 있으므로 `nullable=True` 또는 기본값(`server_default`).
2. `app/schemas/todo.py` — `TodoCreate` · `TodoUpdate`(선택값, 기본 `None`) · `TodoResponse`에 같은 키.
   값이 정해진 몇 개뿐이면 `Literal[...]`로 — 그러면 다른 값은 FastAPI가 422로 막는다.
3. `app/services/todo_service.py` — 규칙이 있으면 여기만. 실패는 새 예외 클래스(`Invalid…Error`)로 던진다. HTTP를 쓰지 않는다.
4. `app/routers/todo.py` — 값 넘기기 + 새 예외를 `HTTPException(400, …)`으로. 규칙을 여기 쓰지 않는다.
5. `tests/test_<기능>.py` — 아래 «테스트» 목록.

Repository는 조회 조건이 바뀔 때만 고친다(필드 추가만이면 안 고친다).

## 2. 테스트 — 적어도 이만큼

- 안 보냈을 때의 값 (기존 요청이 그대로 동작하는가)
- 보냈을 때 응답과 `GET /todos`에 보이는가
- 규칙 위반 → 400, 모양 틀림 → 422
- PATCH로 바꿀 수 있고, 보내지 않은 다른 필드는 그대로인가

```bash
pytest
```

전부 통과하기 전에는 끝났다고 말하지 않는다. 기존 테스트를 고쳐서 통과시켰다면 왜 고쳤는지 사용자에게 먼저 말한다.

## 3. DB 변경 확인

열을 더했으면 반드시:

- PR 본문에 `ALTER TABLE todo ADD COLUMN …;`을 적는다 (타입은 PostgreSQL 기준 — `DATE`, `VARCHAR(10)` …).
- 사용자에게 «Merge 전에 Supabase SQL Editor에서 실행하세요»라고 알린다.
- 로컬 `todo.db`도 같은 문을 실행하거나 지워야 한다고 알린다.

테스트는 매번 새 SQLite를 만들어서 이 문제를 잡지 못한다 — 그래서 이 단계는 건너뛰지 않는다.

## 4. PR 본문

```markdown
## 무엇을 · 왜
Closes #번호 — (한 줄)

## API 계약 변경
| Method · 경로 | 더한 키 | 규칙 |
|---|---|---|

## DB 변경
ALTER TABLE todo ADD COLUMN …;   ← Merge 전에 Supabase에서 실행

## 확인
- pytest N passed
- onboarding-todo-web에 할 일: (계약이 바뀌었으면)
```

## 하지 않는 것

- 요청 범위 밖의 리팩터링 · 이름 바꾸기 · 포맷 정리
- Service에서 `HTTPException`, Router에서 규칙 · SQL
- 테스트 삭제 · skip
