"""Tests for the task endpoints."""
URL = "/api/v1/tasks"


def make_task(client, **fields):
    return client.post(URL, json={"title": "Sample", **fields}).json()


def test_create_task(client):
    response = client.post(URL, json={"title": "  Study  "})
    body = response.json()
    assert response.status_code == 201
    assert body["title"] == "Study"
    assert body["status"] == "pending"
    assert body["priority"] == "medium"
    assert response.headers["location"] == f"{URL}/{body['id']}"


def test_read_and_filter_tasks(client):
    first = make_task(client)
    make_task(client, status="completed")
    assert len(client.get(URL).json()) == 2
    assert client.get(f"{URL}/{first['id']}").json()["id"] == first["id"]
    completed = client.get(URL, params={"status": "completed"}).json()
    assert [t["status"] for t in completed] == ["completed"]


def test_update_replaces_task(client):
    task = make_task(client, description="old", due_date="2027-01-15")
    response = client.put(f"{URL}/{task['id']}", json={"title": "New"})
    body = response.json()
    assert response.status_code == 200
    assert body["title"] == "New"
    assert body["description"] is None
    assert body["due_date"] is None


def test_delete_task(client):
    task = make_task(client)
    response = client.delete(f"{URL}/{task['id']}")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"{URL}/{task['id']}").status_code == 404


def test_invalid_input_returns_400(client):
    bad_bodies = [
        {},
        {"title": "   "},
        {"title": "a", "extra": 1},
        {"title": "a", "status": "done"},
    ]
    for body in bad_bodies:
        response = client.post(URL, json=body)
        assert response.status_code == 400, body
        assert response.json()["error"]["code"] == "BAD_REQUEST"
    malformed = client.post(URL, content="{bad", headers={"Content-Type": "application/json"})
    assert malformed.status_code == 400
    for task_id in ("0", "abc"):
        assert client.get(f"{URL}/{task_id}").status_code == 400


def test_missing_task_returns_404(client):
    responses = [
        client.get(f"{URL}/99"),
        client.put(f"{URL}/99", json={"title": "a"}),
        client.delete(f"{URL}/99"),
    ]
    for response in responses:
        assert response.status_code == 404
        assert response.json()["error"]["message"] == "Task 99 not found"
