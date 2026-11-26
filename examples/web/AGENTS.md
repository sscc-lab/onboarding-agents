# AGENTS.md — onboarding-todo-web

AI Agent와 사람이 이 저장소에서 일할 때 지키는 규칙입니다. 규칙을 바꾸면 이 파일도 같은 PR에서 고칩니다.

## 프로젝트

- TODO 서비스의 Frontend. 빌드 도구 없는 HTML + JavaScript(ES Module) — `index.html`을 그대로 내려준다.
- 서버는 다른 저장소 `onboarding-todo-server`(FastAPI)에 있고, 둘은 아래 «API 계약»으로만 이어진다.

## 구조와 책임

```text
index.html     화면 뼈대 · 스타일
js/config.js   API_BASE — 서버 주소는 여기 한 곳에만
js/api.js      서버에 닿는 유일한 곳 — fetch는 이 파일에만
js/app.js      화면 그리기 · 버튼 — fetch도 주소도 모른다, api.js 함수만 부른다
tests/         api.js 테스트 (가짜 fetch, 서버 없이 돈다)
```

- `app.js`에서 `fetch`를 직접 부르지 않는다. 새 요청은 `api.js`에 함수를 더하고 `app.js`가 그것을 부른다.
- 서버 주소를 코드에 적지 않는다 — `config.js`의 `API_BASE`만 쓴다.

## API 계약

- 서버 저장소의 계약을 따른다: `/todos` · `/todos/{id}`, JSON 키는 snake_case(`due_date`), 날짜는 `YYYY-MM-DD`.
- 일부만 바꿀 때는 PATCH에 **바꿀 값만** 보낸다. 실패 응답(4xx · 5xx)은 `check()`가 오류로 던지고 화면에 보인다.
- 계약이 바뀌면 서버 PR이 먼저 Merge된 뒤 이 저장소를 고친다 — 반대 순서면 배포한 화면이 깨진다.

## Git · PR

- Issue 하나 = Branch 하나 = PR 하나. `main`에 직접 Push하지 않는다.
- Branch `feat/#번호-설명` · Commit `#번호 type: 내용` · PR 제목 `[#번호] 내용` · 본문 `Closes #번호` · Squash Merge.

## 테스트 · 실행 · 배포

```bash
node --test                 # api.js 테스트 — CI(test Job)도 같은 명령
python -m http.server 5500  # http://localhost:5500 (서버는 localhost:8000)
```

- `api.js`에 함수를 더하면 `tests/api.test.js`에 Method · 주소 · 본문을 확인하는 테스트를 더한다.
- 빌드 단계는 없다 — 파일이 곧 결과물이다. `main`에 Merge하면 Cloudflare Pages가 배포한다.

## 하지 말 것

- npm 패키지 · 프레임워크를 더하지 않는다 (5회차 Next.js 전까지는 빌드 없는 구조를 유지).
- 요청하지 않은 스타일 정리 · 파일 이동을 같은 PR에 섞지 않는다.
- 테스트를 지우거나 건너뛰어 통과시키지 않는다.

## 끝났다고 말하기 전에

- [ ] `node --test` 전부 통과 · 새 함수의 테스트가 있다
- [ ] `fetch`는 `api.js`에만 있다
- [ ] 브라우저에서 직접 눌러 봤다 (등록 · 실패 메시지)
