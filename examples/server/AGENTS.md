# AGENTS.md — onboarding-todo-server

AI Agent와 사람이 이 저장소에서 일할 때 지키는 규칙입니다. 설명서(README)가 «무엇인가»를 말한다면,
이 파일은 «여기서는 이렇게 고친다»를 말합니다. 규칙을 바꾸면 이 파일도 같은 PR에서 고칩니다.

## 프로젝트

- TODO 서비스의 Backend(FastAPI). 화면은 다른 저장소 `onboarding-todo-web`에 있고, 둘은 아래 «API 계약»으로만 이어진다.
- Python 3.12 · FastAPI · SQLAlchemy 2 · Pydantic 2. 로컬 DB는 SQLite(`todo.db`), 운영 DB는 Supabase PostgreSQL.

## 구조와 Layer 책임

```text
app/main.py          앱 조립만 (CORS · Router 등록 · GET /)
app/routers/         HTTP — 요청에서 값 꺼내기, Service 부르기, 예외 → 상태 코드
app/services/        규칙 — HTTP를 모른다. 실패는 이 층의 예외(…Error)로 던진다
app/repositories/    DB — SQLAlchemy(Session · select)는 이 층에만
app/models/          DB 테이블 모양 (SQLAlchemy)
app/schemas/         요청 · 응답 JSON 모양 (Pydantic) = API 계약
```

- 의존은 위에서 아래로만: Router → Service → Repository. 거꾸로 import하지 않는다.
- Service에 `HTTPException` · 상태 코드를 쓰지 않는다. Router에 규칙이나 SQL을 쓰지 않는다.
- 새 기능은 이 순서로 고친다: models → schemas → repositories(필요할 때) → services → routers → tests.

## API 계약

- 자원은 `/todos`, 하나는 `/todos/{id}`. 동작은 Method로(GET · POST · PATCH · DELETE), 동사를 경로에 넣지 않는다.
- 응답 JSON 키는 snake_case. 날짜는 `YYYY-MM-DD`, 시각은 ISO 8601 문자열.
- 상태 코드: 등록 201 · 삭제 204 · 규칙 위반 400 · 없는 id 404 · JSON 모양 틀림 422(FastAPI가 자동).
- 계약(경로 · 키 · 상태 코드)을 바꾸면 `onboarding-todo-web`의 `js/api.js`와 그 테스트도 고쳐야 한다 — PR 본문에 적는다.

## DB 변경

- `create_all`은 **없는 테이블만** 만든다. 열을 더해도 이미 있는 DB에는 생기지 않는다.
- 모델에 열을 더하면:
  1. 그 열을 만드는 `ALTER TABLE` 문을 PR 본문에 적는다 (예: `ALTER TABLE todo ADD COLUMN due_date DATE;`).
  2. Merge **전에** Supabase SQL Editor에서 실행한다. 안 하면 배포 뒤 `column … does not exist`로 500이 난다.
  3. 로컬은 `todo.db`를 지우거나 같은 문을 실행한다 (`no such column`).
- 새 열은 비어 있어도 되게(`nullable`) 하거나 기본값을 준다 — 이미 있는 행이 있다.

## Git · PR

- Issue 하나 = Branch 하나 = PR 하나. `main`에 직접 Push하지 않는다(보호 규칙).
- Branch `feat/#번호-설명` · `fix/#번호-설명` · `chore/#번호-설명` · `docs/#번호-설명`.
- Commit `#번호 type: 내용` — type은 feat · fix · docs · refactor · test · chore.
- PR 제목 `[#번호] 내용`, 본문에 `Closes #번호`, 무엇을 왜 · 어떻게 확인했나 · DB 변경(있으면). Merge는 Squash.

## 테스트 · 빌드 · 배포

```bash
pip install -r requirements-dev.txt
pytest                    # 전부 통과해야 PR을 연다 — CI(test Job)도 같은 명령
uvicorn app.main:app --reload
docker build -t todo-server .   # 빌드 확인 (심화)
```

- 기능을 더하면 API 테스트(`tests/test_*.py`, `client` fixture)를 함께 더한다. 규칙은 Service 테스트(FakeRepository)로도.
- 테스트는 임시 SQLite에서 돈다 — 운영 DB(PostgreSQL)와 다르다는 점을 잊지 않는다(위 «DB 변경»).
- 배포는 `main`에 Merge하면 GitHub Actions가 한다. 손으로 Render를 누르지 않는다.

## 하지 말 것

- 비밀 값(DB 주소 · 비밀번호 · Deploy Hook)을 코드 · 로그 · PR에 쓰지 않는다. 환경변수(`.env`는 Git 제외)로.
- 요청하지 않은 파일 정리 · 이름 바꾸기 · 포맷 변경을 같은 PR에 섞지 않는다.
- 테스트를 지우거나 건너뛰어(skip) 통과시키지 않는다.
- `requirements.txt`에 패키지를 더할 때는 PR 본문에 이유를 적는다.

## 끝났다고 말하기 전에

- [ ] `pytest` 전부 통과 · 새 기능의 테스트가 있다
- [ ] Layer 규칙을 지켰다 (Service에 HTTP 없음, Router에 규칙 · SQL 없음)
- [ ] DB 열을 바꿨다면 `ALTER TABLE`을 PR에 적었다
- [ ] API 계약이 바뀌었다면 web 저장소에 할 일을 적었다
