"""Интеграционные тесты API задач (задание 1)."""

TASK_PAYLOAD = {
    "title": "Подготовить тесты",
    "description": "Написать интеграционные тесты для основных сценариев",
    "status": "todo",
    "priority": 4,
}


def test_create_task_success(client, user_headers):
    response = client.post("/tasks", json=TASK_PAYLOAD, headers=user_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == TASK_PAYLOAD["title"]
    assert data["description"] == TASK_PAYLOAD["description"]
    assert data["status"] == "todo"
    assert data["priority"] == 4
    assert data["owner_id"] == 10


def test_create_task_short_title_returns_422(client, user_headers):
    payload = {**TASK_PAYLOAD, "title": "ab"}
    response = client.post("/tasks", json=payload, headers=user_headers)
    assert response.status_code == 422


def test_missing_user_header_returns_401(client):
    response = client.get("/tasks")
    assert response.status_code == 401

    response = client.post("/tasks", json=TASK_PAYLOAD)
    assert response.status_code == 401


def test_invalid_user_header_returns_401(client):
    response = client.get("/tasks", headers={"X-User-Id": "not-a-number"})
    assert response.status_code == 401


def test_user_sees_only_own_tasks(client, user_headers):
    other_headers = {"X-User-Id": "20"}
    client.post("/tasks", json=TASK_PAYLOAD, headers=user_headers)
    client.post(
        "/tasks",
        json={**TASK_PAYLOAD, "title": "Чужая задача"},
        headers=other_headers,
    )

    response = client.get("/tasks", headers=user_headers)
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert all(task["owner_id"] == 10 for task in tasks)


def test_filter_by_status_and_min_priority(client, user_headers):
    client.post(
        "/tasks",
        json={**TASK_PAYLOAD, "status": "todo", "priority": 2},
        headers=user_headers,
    )
    client.post(
        "/tasks",
        json={**TASK_PAYLOAD, "status": "done", "priority": 5},
        headers=user_headers,
    )
    client.post(
        "/tasks",
        json={**TASK_PAYLOAD, "status": "todo", "priority": 4},
        headers=user_headers,
    )

    response = client.get("/tasks?status=todo", headers=user_headers)
    assert {t["status"] for t in response.json()} == {"todo"}
    assert len(response.json()) == 2

    response = client.get("/tasks?min_priority=4", headers=user_headers)
    assert len(response.json()) == 2
    assert all(t["priority"] >= 4 for t in response.json())

    response = client.get(
        "/tasks?status=todo&min_priority=4", headers=user_headers
    )
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["status"] == "todo"
    assert tasks[0]["priority"] == 4


def test_get_single_task(client, user_headers):
    created = client.post(
        "/tasks", json=TASK_PAYLOAD, headers=user_headers
    ).json()
    response = client.get(f"/tasks/{created['id']}", headers=user_headers)
    assert response.status_code == 200
    assert response.json() == created


def test_update_task_status(client, user_headers):
    created = client.post(
        "/tasks", json=TASK_PAYLOAD, headers=user_headers
    ).json()
    response = client.patch(
        f"/tasks/{created['id']}/status",
        json={"status": "done"},
        headers=user_headers,
    )
    assert response.status_code == 200
    assert response.json()["status"] == "done"

    response = client.get(f"/tasks/{created['id']}", headers=user_headers)
    assert response.json()["status"] == "done"


def test_foreign_or_missing_task_returns_404(client, user_headers):
    created = client.post(
        "/tasks", json=TASK_PAYLOAD, headers=user_headers
    ).json()
    other_headers = {"X-User-Id": "20"}

    # Чужая задача
    assert (
        client.get(f"/tasks/{created['id']}", headers=other_headers).status_code
        == 404
    )
    # Несуществующая задача
    assert client.get("/tasks/999", headers=user_headers).status_code == 404
    # Чужая задача при изменении статуса и удалении
    assert (
        client.patch(
            f"/tasks/{created['id']}/status",
            json={"status": "done"},
            headers=other_headers,
        ).status_code
        == 404
    )
    assert (
        client.delete(
            f"/tasks/{created['id']}", headers=other_headers
        ).status_code
        == 404
    )


def test_delete_task_success(client, user_headers):
    created = client.post(
        "/tasks", json=TASK_PAYLOAD, headers=user_headers
    ).json()
    response = client.delete(f"/tasks/{created['id']}", headers=user_headers)
    assert response.status_code == 204

    response = client.get(f"/tasks/{created['id']}", headers=user_headers)
    assert response.status_code == 404
