"""채점 정본 — 4회차 Issue «마감일(due_date) 추가»의 API 계약 (Issue 본문의 표 그대로)."""

from datetime import date, timedelta

TOMORROW = (date.today() + timedelta(days=1)).isoformat()
YESTERDAY = (date.today() - timedelta(days=1)).isoformat()


def test_create_without_due_date_is_null(client):
    res = client.post("/todos", json={"title": "공부하기"})
    assert res.status_code == 201
    assert res.json()["due_date"] is None


def test_create_with_due_date(client):
    res = client.post("/todos", json={"title": "공부하기", "due_date": TOMORROW})
    assert res.status_code == 201
    assert res.json()["due_date"] == TOMORROW
    assert client.get("/todos").json()[0]["due_date"] == TOMORROW


def test_create_with_past_due_date_is_400(client):
    assert client.post("/todos", json={"title": "공부하기", "due_date": YESTERDAY}).status_code == 400


def test_bad_date_format_is_422(client):
    assert client.post("/todos", json={"title": "공부하기", "due_date": "내일"}).status_code == 422


def test_patch_due_date(client):
    todo_id = client.post("/todos", json={"title": "공부하기"}).json()["id"]
    res = client.patch(f"/todos/{todo_id}", json={"due_date": TOMORROW})
    assert res.status_code == 200
    assert res.json()["due_date"] == TOMORROW
    assert client.patch(f"/todos/{todo_id}", json={"due_date": YESTERDAY}).status_code == 400


def test_today_is_allowed(client):
    assert client.post("/todos", json={"title": "공부하기", "due_date": date.today().isoformat()}).status_code == 201
