#!/usr/bin/env python3
"""4회차 실습 채점 — 학생의 onboarding-todo-server · onboarding-todo-web 두 Repository를 본다.

준비: gh CLI 로그인(gh auth login), Python 3.12, pip install fastapi sqlalchemy pydantic httpx pytest

사용법 (한 줄 = 한 사람)
    python grading/collect.py alice
    python grading/collect.py --list people.txt --format json > ../evidence.json

people.txt
    alice
    bob    server=bob/todo-server  web=bob/todo-web

주의
- A4 · S2는 학생 코드를 이 컴퓨터에서 실행한다(정본 API 테스트, 임시 SQLite). 실행하지 않으려면 --no-run.
- AI 도구는 사람마다 다르다. Skill 파일은 알려진 폴더 네 곳을 모두 찾는다.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CANON = os.path.join(HERE, "canon_tests")
SKILL_DIRS = [".claude/skills", ".agents/skills", ".github/skills", ".gemini/skills"]
TYPES = "feat|fix|docs|refactor|test|chore|init"
RE_BRANCH = re.compile(r"^(feat|fix|docs|refactor|test|chore)/#(\d+)-\S+$")
RE_PR_TITLE = re.compile(r"^\[#(\d+)\] \S")
RE_FRONT = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)
RE_SECRET = re.compile(r"postgres(?:ql)?(?:\+\w+)?://[^\s:/'\"]+:(?!\[|password|PASSWORD|…)[^\s@'\"]+@|api\.render\.com/deploy/srv-[\w-]+\?key=\w")
PENALTY = 10

ITEMS = [
    ("A1", "기초 · AGENTS.md (서버 · 웹)", 15),
    ("A2", "기초 · 비교 A — 규칙 없이 만든 결과", 10),
    ("A3", "기초 · 비교표", 10),
    ("A4", "기초 · 마감일 동작 (정본 테스트)", 15),
    ("A5", "기초 · DB 변경 기록", 5),
    ("A6", "기초 · 화면 마감일", 5),
    ("S1", "심화 · Skill 파일", 10),
    ("S2", "심화 · Skill로 우선순위 추가", 15),
    ("S3", "심화 · Skill 고치기", 10),
    ("W1", "공통 · Issue → Branch → PR 흐름", 5),
]
POINTS = {k: p for k, _, p in ITEMS}
TITLES = {k: t for k, t, _ in ITEMS}
PASS_SCORE = 70

# AGENTS.md에 있어야 할 것 — 칸마다 이 낱말 중 하나라도 있으면 그 칸이 있다고 본다
AGENTS_SERVER = {
    "구조 · Layer": ["layer", "router", "service", "repository", "구조"],
    "API 규칙": ["api", "계약", "status", "상태 코드"],
    "DB": ["db", "database", "alter", "데이터베이스", "sqlite", "postgres"],
    "Git · PR": ["branch", "commit", "pr", "pull request"],
    "테스트": ["pytest", "테스트", "test"],
    "하지 말 것": ["하지 말", "하지 않는다", "금지", "않는다", "don't", "do not"],
}
AGENTS_WEB = {
    "구조": ["api.js", "app.js", "config", "구조"],
    "API 규칙": ["api", "계약", "fetch"],
    "Git · PR": ["branch", "commit", "pr"],
    "테스트": ["node --test", "테스트", "test"],
}
COMPARE_WORDS = {
    "Architecture": ["architecture", "아키텍처", "layer", "구조"],
    "파일 위치": ["파일 위치", "위치"],
    "Naming": ["naming", "이름"],
    "API 규칙": ["api"],
    "불필요한 변경": ["불필요"],
    "Test": ["test", "테스트"],
    "변경 범위": ["범위"],
    "일관성": ["일관"],
}

QUERY = """
query($owner: String!, $name: String!) {
  repository(owner: $owner, name: $name) {
    nameWithOwner
    issues(first: 100, orderBy: {field: CREATED_AT, direction: ASC}) { nodes { number title state } }
    pullRequests(first: 100, orderBy: {field: CREATED_AT, direction: ASC}) { nodes {
      number title body state merged isDraft headRefName mergedAt
      closingIssuesReferences(first: 5) { nodes { number } }
      files(first: 60) { nodes { path } }
    } }
  }
}
"""


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)


def gh_repo(full):
    owner, name = full.split("/", 1)
    res = run(["gh", "api", "graphql", "-f", f"query={QUERY}", "-F", f"owner={owner}", "-F", f"name={name}"])
    if res.returncode != 0:
        return None, res.stderr.strip()
    repo = (json.loads(res.stdout).get("data") or {}).get("repository")
    return (repo, None) if repo else (None, res.stdout[:300])


def clone(full, dest):
    res = run(["git", "clone", "--quiet", f"https://github.com/{full}.git", dest])
    if res.returncode != 0:
        raise SystemExit(f"[{full}] clone 실패: {res.stderr.strip()}")


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


def find_skills(root):
    """알려진 폴더에서 SKILL.md를 모두 찾는다 → [{path, name, description, commits}]."""
    found = []
    for base in SKILL_DIRS:
        d = os.path.join(root, base)
        if not os.path.isdir(d):
            continue
        for name in sorted(os.listdir(d)):
            p = os.path.join(d, name, "SKILL.md")
            text = read(p)
            if text is None:
                continue
            m = RE_FRONT.match(text)
            front = m.group(1) if m else ""
            get = lambda k: (re.search(rf"^{k}:\s*(.+)$", front, re.M) or [None, ""])[1].strip()  # noqa: E731
            rel = f"{base}/{name}/SKILL.md"
            log = run(["git", "log", "--format=%h %s", "--follow", "--", rel], cwd=root).stdout.strip().splitlines()
            found.append({"path": rel, "name": get("name"), "description": get("description"), "lines": text.count("\n"), "commits": log, "body": text})
    return found


def run_canon(dest, files):
    """학생의 app/에 정본 테스트를 붙여 pytest를 돌린다 (임시 SQLite)."""
    work = tempfile.mkdtemp(prefix="todo4-test-")
    try:
        shutil.copytree(os.path.join(dest, "app"), os.path.join(work, "app"))
        os.makedirs(os.path.join(work, "tests"))
        for f in ["__init__.py", "conftest.py", *files]:
            shutil.copy(os.path.join(CANON, f), os.path.join(work, "tests", f))
        xml = os.path.join(work, "r.xml")
        env = {k: v for k, v in os.environ.items() if k not in ("DATABASE_URL", "REQUIRE_DATABASE_URL", "ALLOWED_ORIGINS")}
        try:
            res = run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={xml}", "tests"], cwd=work, env=env, timeout=180)
        except subprocess.TimeoutExpired:
            return {"error": "180초 안에 끝나지 않았다", "cases": []}
        if not os.path.exists(xml):
            return {"error": (res.stdout + res.stderr)[-500:], "cases": []}
        cases = []
        for tc in ET.parse(xml).getroot().iter("testcase"):
            bad = tc.find("failure") if tc.find("failure") is not None else tc.find("error")
            cases.append({"name": tc.get("name"), "ok": bad is None and tc.find("skipped") is None,
                          "detail": (bad.get("message") or "")[:160] if bad is not None else ""})
        return {"error": None if cases else (res.stdout + res.stderr)[-500:], "cases": cases}
    finally:
        shutil.rmtree(work, ignore_errors=True)


def collect(spec, run_tests=True):
    login = spec["login"]
    s_name = spec.get("server") or f"{login}/onboarding-todo-server"
    w_name = spec.get("web") or f"{login}/onboarding-todo-web"
    server, err = gh_repo(s_name)
    if server is None:
        raise SystemExit(f"[{s_name}] GitHub에서 읽지 못했습니다: {err}")
    web, _ = gh_repo(w_name)
    out = {"spec": spec, "server": server, "web": web, "local": {}}
    tmp = tempfile.mkdtemp(prefix="todo4-")
    try:
        sd = os.path.join(tmp, "server")
        clone(s_name, sd)
        L = out["local"]
        L["server_agents"] = read(os.path.join(sd, "AGENTS.md"))
        L["server_claude"] = read(os.path.join(sd, "CLAUDE.md"))
        L["skills"] = find_skills(sd)
        L["model"] = read(os.path.join(sd, "app", "models", "todo.py")) or ""
        if run_tests and os.path.isdir(os.path.join(sd, "app")):
            L["due_tests"] = run_canon(sd, ["test_todo_api.py", "test_due_date_api.py"])
            L["priority_tests"] = run_canon(sd, ["test_priority_api.py"])
        if web:
            wd = os.path.join(tmp, "web")
            clone(w_name, wd)
            L["web_agents"] = read(os.path.join(wd, "AGENTS.md"))
            L["api_js"] = read(os.path.join(wd, "js", "api.js")) or ""
            L["api_test"] = read(os.path.join(wd, "tests", "api.test.js")) or ""
            L["skills"] += [dict(s, path="web:" + s["path"]) for s in find_skills(wd)]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return out


# ───────────────────────── 판정 ─────────────────────────

def nodes(obj, key):
    return ((obj or {}).get(key) or {}).get("nodes") or []


def result(key, status, evidence, ai=False, score=None):
    full = POINTS[key]
    if score is None:
        score = {"pass": full, "partial": (full + 1) // 2, "fail": 0, "human": 0}[status]
    return {"id": key, "title": TITLES[key], "points": full, "status": status, "score": score, "ai_check": ai, "evidence": evidence}


def sections(text, table):
    low = (text or "").lower()
    return {k: any(w in low for w in ws) for k, ws in table.items()}


def touches(pr, prefix):
    return any(n["path"].startswith(prefix) for n in nodes(pr, "files"))


def is_due_pr(pr):
    t = (pr["title"] + " " + pr["headRefName"]).lower()
    return "마감" in t or "due" in t


def tests_summary(t):
    if not t:
        return None, "실행하지 않았다"
    if t.get("error") and not t.get("cases"):
        return False, "실행 실패 — " + t["error"][-200:]
    bad = [c for c in t["cases"] if not c["ok"]]
    return (not bad), f"{len(t['cases']) - len(bad)}/{len(t['cases'])} 통과" + ("" if not bad else " — 실패: " + ", ".join(c["name"] for c in bad[:5]))


def judge(ev):
    L, S, W = ev["local"], ev["server"], ev["web"] or {}
    prs = nodes(S, "pullRequests")
    res = []

    # A1 AGENTS.md
    s_sec, w_sec = sections(L.get("server_agents"), AGENTS_SERVER), sections(L.get("web_agents"), AGENTS_WEB)
    s_ok = L.get("server_agents") and all(s_sec.values()) and L["server_agents"].count("\n") >= 20
    w_ok = L.get("web_agents") and all(w_sec.values())
    via_pr = any(p["merged"] and any(n["path"] == "AGENTS.md" for n in nodes(p, "files")) for p in prs)
    ev1 = [f"서버 AGENTS.md: {'있음 ' + str(L['server_agents'].count(chr(10))) + '줄' if L.get('server_agents') else '없음'} — 빠진 칸: {[k for k, v in s_sec.items() if not v] or '없음'}",
           f"웹 AGENTS.md: {'있음' if L.get('web_agents') else '없음'} — 빠진 칸: {[k for k, v in w_sec.items() if not v] or '없음'}",
           f"PR로 Merge: {'예' if via_pr else '아니오(직접 Push했거나 찾지 못함)'}",
           "규칙이 이 저장소에 맞는지(검증 가능한가 · 이유가 있는가)는 AI 확인"]
    st = "pass" if s_ok and w_ok and via_pr else "partial" if L.get("server_agents") else "fail"
    res.append(result("A1", st, ev1, ai=True))

    # A2 비교 A — 규칙 없이 만든 결과 (Merge하지 않은 PR)
    a = [p for p in prs if is_due_pr(p) and not p["merged"] and ("비교" in p["title"] or p["headRefName"].startswith("exp/"))]
    a_ok = [p for p in a if touches(p, "app/")]
    res.append(result("A2", "pass" if a_ok else "partial" if a else "fail",
                      [f"PR #{p['number']} {p['title']} ({p['state']}, 바꾼 파일 {len(nodes(p, 'files'))}개)" for p in a] or ["«[비교 A]» 또는 exp/ Branch의 마감일 PR을 찾지 못했다"]))

    # A3 비교표 — B PR 본문
    b = [p for p in prs if is_due_pr(p) and p["merged"]]
    body = " ".join(p["body"] or "" for p in b).lower()
    have = {k: any(w in body for w in ws) for k, ws in COMPARE_WORDS.items()}
    n = sum(have.values())
    linked = any(f"#{p['number']}" in body for p in a)
    res.append(result("A3", "pass" if n >= 6 and linked else "partial" if n >= 3 else "fail",
                      [f"Merge된 마감일 PR: {[p['number'] for p in b] or '없음'}", f"비교 기준 {n}/8 — 빠짐: {[k for k, v in have.items() if not v]}",
                       f"비교 A PR 링크: {'있음' if linked else '없음'}", "칸마다 A · B 차이를 실제로 적었는지는 AI 확인"], ai=True))

    # A4 마감일 정본 테스트
    ok, msg = tests_summary(L.get("due_tests"))
    res.append(result("A4", "human" if ok is None else "pass" if ok else "fail", [msg]))

    # A5 DB 변경 기록
    alter = "alter table" in body and "due_date" in body
    res.append(result("A5", "pass" if alter else "fail", ["마감일 PR 본문에 ALTER TABLE … due_date: " + ("있음" if alter else "없음"),
                                                         "Supabase에서 실제로 실행했는지는 배포된 화면으로 사람이 확인"]))

    # A6 화면 마감일
    api, t = L.get("api_js") or "", L.get("api_test") or ""
    st6 = "pass" if "due_date" in api and "due_date" in t else "partial" if "due_date" in api else "fail"
    res.append(result("A6", st6, [f"api.js due_date: {'있음' if 'due_date' in api else '없음'}", f"api.test.js due_date: {'있음' if 'due_date' in t else '없음'}"]))

    # S1 Skill 파일
    sk = L.get("skills") or []
    good = [s for s in sk if s["name"] and len(s["description"]) >= 40 and s["lines"] >= 15]
    res.append(result("S1", "pass" if good else "partial" if sk else "fail",
                      [f"{s['path']} — name={s['name'] or '없음'} · description {len(s['description'])}자 · {s['lines']}줄" for s in sk] or
                      ["SKILL.md를 찾지 못했다 (" + " · ".join(SKILL_DIRS) + ")"], ai=True))

    # S2 Skill로 우선순위
    p2 = [p for p in prs if p["merged"] and ("우선순위" in p["title"] or "priority" in (p["title"] + p["headRefName"]).lower())]
    ok2, msg2 = tests_summary(L.get("priority_tests"))
    names = [s["name"] for s in sk if s["name"]]
    mentions = any(any(nm and nm in (p["body"] or "") for nm in names) or "skill" in (p["body"] or "").lower() for p in p2)
    st2 = "pass" if p2 and ok2 and mentions else "partial" if p2 and (ok2 or mentions) else "fail"
    res.append(result("S2", st2, [f"Merge된 우선순위 PR: {[p['number'] for p in p2] or '없음'}", f"정본 테스트: {msg2}",
                                  f"PR 본문에 사용한 Skill: {'있음' if mentions else '없음'}"]))

    # S3 Skill 고치기 — SKILL.md를 두 번 이상 Commit
    revised = [s for s in sk if len(s["commits"]) >= 2]
    res.append(result("S3", "pass" if revised else "fail",
                      [f"{s['path']}: Commit {len(s['commits'])}개 — {s['commits'][:3]}" for s in sk] or ["SKILL.md 없음"],
                      ai=True))

    # W1 흐름 — 4회차 PR(Merge된 것)의 Branch · 제목 · Issue 연결
    w4 = [p for p in prs if p["merged"] and (is_due_pr(p) or p in p2 or any(n["path"] == "AGENTS.md" or "SKILL.md" in n["path"] for n in nodes(p, "files")))]
    bad = [p["number"] for p in w4 if not (RE_BRANCH.match(p["headRefName"]) and RE_PR_TITLE.match(p["title"]) and nodes(p, "closingIssuesReferences"))]
    res.append(result("W1", "pass" if w4 and not bad else "partial" if w4 else "fail",
                      [f"4회차 PR {len(w4)}개 — 규칙에 안 맞는 PR: {bad or '없음'}"]))
    return res


def secrets(ev):
    """AGENTS.md · SKILL.md 본문 · PR 본문에서 비밀 값처럼 보이는 것의 위치 (값은 쓰지 않는다)."""
    L, hits = ev["local"], []
    for k in ("server_agents", "web_agents"):
        if RE_SECRET.search(L.get(k) or ""):
            hits.append(k)
    for s in L.get("skills") or []:
        if RE_SECRET.search(s.get("body") or ""):
            hits.append(s["path"])
    for repo in ("server", "web"):
        for p in nodes(ev.get(repo), "pullRequests"):
            if RE_SECRET.search(p.get("body") or ""):
                hits.append(f"{repo} PR #{p['number']} 본문")
    return hits


def render(ev, res, fmt):
    leaks = secrets(ev)
    total = max(0, sum(r["score"] for r in res) - (PENALTY if leaks else 0))
    if fmt == "json":
        return json.dumps({"login": ev["spec"]["login"], "total": total, "pass": total >= PASS_SCORE, "items": res, "secret_locations": leaks,
                           "agents": {"server": ev["local"].get("server_agents"), "web": ev["local"].get("web_agents")},
                           "skills": ev["local"].get("skills")}, ensure_ascii=False, indent=1)
    lines = [f"# {ev['spec']['login']} — {total}/100 ({'통과' if total >= PASS_SCORE else '미달'} · 기준 {PASS_SCORE})", ""]
    if leaks:
        lines += [f"- [!] 비밀 값으로 보이는 문자열 -{PENALTY} — 위치: {leaks} (값은 적지 않았다)", ""]
    for r in res:
        mark = {"pass": "O", "partial": "△", "fail": "X", "human": "?"}[r["status"]]
        lines.append(f"- [{mark}] {r['id']} {r['title']} — {r['score']}/{r['points']}" + (" · AI 확인" if r["ai_check"] else ""))
        lines += [f"    - {e}" for e in r["evidence"]]
    return "\n".join(lines)


def parse_line(line):
    parts = line.split()
    spec = {"login": parts[0]}
    for p in parts[1:]:
        k, _, v = p.partition("=")
        spec[k] = v
    return spec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("who", nargs="*")
    ap.add_argument("--list")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    ap.add_argument("--no-run", action="store_true")
    a = ap.parse_args()
    specs = []
    if a.list:
        specs = [parse_line(x) for x in open(a.list, encoding="utf-8") if x.strip() and not x.startswith("#")]
    if a.who:
        specs.append(parse_line(" ".join(a.who)))
    if not specs:
        ap.error("아이디나 --list가 필요하다")
    outs = []
    for spec in specs:
        ev = collect(spec, run_tests=not a.no_run)
        outs.append(render(ev, judge(ev), a.format))
    print(("[" + ",\n".join(outs) + "]") if a.format == "json" and len(outs) > 1 else "\n\n".join(outs))


if __name__ == "__main__":
    main()
