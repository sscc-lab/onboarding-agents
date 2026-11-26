"""4회차 Issue «우선순위(priority) 추가» — Skill을 적용해 만든 기능의 API 계약."""


def test_default_priority_is_normal(client):
    assert client.post("/todos", json={"title": "공부하기"}).json()["priority"] == "normal"


def test_create_with_priority(client):
    res = client.post("/todos", json={"title": "공부하기", "priority": "high"})
    assert res.status_code == 201
    assert res.json()["priority"] == "high"


def test_unknown_priority_is_422(client):
    assert client.post("/todos", json={"title": "공부하기", "priority": "urgent"}).status_code == 422


def test_patch_priority(client):
    todo_id = client.post("/todos", json={"title": "공부하기"}).json()["id"]
    res = client.patch(f"/todos/{todo_id}", json={"priority": "low"})
    assert res.status_code == 200
    assert res.json()["priority"] == "low"
    assert res.json()["title"] == "공부하기"  # 보낸 값만 바뀐다
