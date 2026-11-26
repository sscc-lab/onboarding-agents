# 정답 예 — 4회차

**베끼지 않습니다.** AGENTS.md와 Skill은 여러분 저장소에서 실제로 지킨 규칙과 밟은 순서로 써야 의미가 있습니다.
막혔을 때 «칸을 어떻게 나누나 · 얼마나 짧게 쓰나»를 보는 용도입니다.

| 파일 | 무엇 |
|---|---|
| `server/AGENTS.md` · `web/AGENTS.md` | 3회차 기초 완성본 기준의 AGENTS.md |
| `server/.agents/skills/backend-feature/SKILL.md` | ④ Skill 예 — 마감일을 더하며 밟은 순서 |
| `compare-example.md` | ① · ③ 비교를 실제로 한 번 해 본 기록 |
| `reference/server-1-due-date.patch` | ③ 마감일 (서버) — 3회차 `solution-basic` 위에 `git apply` |
| `reference/server-2-priority.patch` | ⑤ 우선순위 (서버) — 위 패치 다음에 |
| `reference/web-due-date.patch` | ③ 마감일 (화면) — 3회차 웹 `solution` 위에 |

패치를 차례로 적용하면 서버 `pytest` 26 passed, 화면 `node --test` 8 pass입니다 (2026-11-27 확인).
