---
name: grade-agents-practice
description: SSCCOps 4회차 AI Agent & Skills 실습을 평가표(grading/rubric.md)로 채점한다. 학생 아이디를 받아 그 사람의 onboarding-todo-server · onboarding-todo-web에서 AGENTS.md · 비교 A/B PR · 비교표 · 마감일 · Skill(SKILL.md) · 우선순위 PR · Skill 수정 기록을 확인하고, 정본 API 테스트를 돌려 사람별 점수 · 판정 · 보완할 점을 보고한다. "4회차 채점" "AGENTS 실습 채점" "Skill 실습 확인" 요청에 쓴다.
---

# 4회차 실습 채점

평가 기준의 정본은 `grading/rubric.md`다. 이 절차는 그 표를 그대로 적용하는 방법만 정한다.

## 시작 전 확인

1. **채점 목록** — 한 줄에 한 사람: `아이디`. Repository 이름이 기본(`onboarding-todo-server` · `onboarding-todo-web`)과 다르면 `server=` · `web=`.
2. `gh auth status` — 로그인되어 있어야 한다.
3. 채점은 `sscc-lab/onboarding-agents`의 **`solution` Branch**에서 한다. `pip install fastapi sqlalchemy pydantic httpx pytest`.
4. `grading/rubric.md`를 처음부터 끝까지 읽는다.
5. **A4 · S2는 학생 코드를 이 컴퓨터에서 실행한다**는 것을 채점자에게 한 줄로 알린다. 원하지 않으면 `--no-run`.

## 절차

### 1. 기록 모으기와 자동 판정

```bash
python grading/collect.py --list <임시 폴더>/people.txt --format json > <임시 폴더>/evidence.json
```

결과는 Repository 바깥에 둔다. Windows에서 한글이 깨지면 `PYTHONIOENCODING=utf-8`.

### 2. AI 확인 항목 판정

`ai_check: true`인 항목(A1 · A3 · S1 · S3)만 `rubric.md`의 «AI 확인 항목에서 보는 것»으로 판정한다.

- A1 · S1은 JSON의 `agents` · `skills` 본문을 읽는다. A3는 학생 server 저장소의 마감일 PR 본문을 `gh pr view <번호> -R <server> --json body`로 읽는다.
- A1에서 «저장소에 없는 폴더 · 명령»을 판단할 때는 `gh api repos/<server>/contents/<경로>`로 실제로 있는지 확인한다.
- **내릴 수만 있다.** 자동 판정의 «미충족»을 올리지 않는다. 바꿨으면 이유를 한 줄로 남기고 합계 · 판정을 다시 계산한다.

### 3. 보고

```markdown
| 아이디 | 점수 | 판정 | 사람 확인 남음 | 보완할 점 |
|---|---|---|---|---|
| @alice | 90 | 완료 | 배포 화면 마감일 | Skill description을 «언제 쓰나»로 |
| @bob | 45 | 보완 | — | 비교 A PR이 Merge됐다 — revert하고 비교표에 링크 · Supabase ALTER TABLE |
```

보완할 점은 학생이 **다음에 무엇을 하면 되는지**로 쓴다. AI가 바꾼 판정에는 «AI 판정: 이유»를 덧붙인다.
AI 결과의 품질 자체(코드가 예쁜가)로 깎지 않는다 — 규칙을 적고 · 비교하고 · 검증했는지를 본다.

## 지킬 것

- 비밀 값 위치(`secret_locations`)가 있으면 보고 맨 위에 따로 적는다 — 값은 옮겨 적지 않고, 비밀번호 변경 · Deploy Hook 재발급이 채점보다 먼저다.
- GitHub에 쓰지 않는다. Comment · Review · Issue는 채점자가 정한다.
- `evidence`에 없는 사실로 점수를 올리지 않는다.
