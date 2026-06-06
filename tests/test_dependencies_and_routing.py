"""Тесты зависимостей и расширенной маршрутизации (задание 4)."""

TASK_PAYLOAD = {
    "title": "Задача пользователя",
    "description": "Обычная задача",
    "status": "todo",
    "priority": 3,
}


def test_users_me_returns_current_user(client, user_headers):
    response = client.get("/users/me", headers=user_headers)
    assert response.status_code == 200
    assert response.json() == {"id": 10, "role": "user"}


def test_users_me_without_header_returns_401(client):
    response = client.get("/users/me")
    assert response.status_code == 401


def test_regular_user_gets_403_on_admin_stats(client, user_headers):
    response = client.get("/admin/stats", headers=user_headers)
    assert response.status_code == 403


def test_admin_gets_stats_for_all_tasks(client, user_headers, admin_headers):
    client.post(
        "/tasks", json={**TASK_PAYLOAD, "status": "todo"}, headers=user_headers
    )
    client.post(
        "/tasks", json={**TASK_PAYLOAD, "status": "todo"}, headers=user_headers
    )
    client.post(
        "/tasks",
        json={**TASK_PAYLOAD, "status": "in_progress"},
        headers={"X-User-Id": "20"},
    )
    client.post(
        "/tasks",
        json={**TASK_PAYLOAD, "status": "done"},
        headers={"X-User-Id": "30"},
    )

    response = client.get("/admin/stats", headers=admin_headers)
    assert response.status_code == 200
    assert response.json() == {
        "total_tasks": 4,
        "by_status": {"todo": 2, "in_progress": 1, "done": 1},
    }


def test_regular_user_cannot_delete_foreign_task(client, user_headers):
    created = client.post(
        "/tasks", json=TASK_PAYLOAD, headers=user_headers
    ).json()
    response = client.delete(
        f"/tasks/{created['id']}", headers={"X-User-Id": "20"}
    )
    assert response.status_code == 404
    # Задача на месте
    assert (
        client.get(f"/tasks/{created['id']}", headers=user_headers).status_code
        == 200
    )


def test_admin_can_delete_any_task(client, user_headers, admin_headers):
    created = client.post(
        "/tasks", json=TASK_PAYLOAD, headers=user_headers
    ).json()
    response = client.delete(
        f"/admin/tasks/{created['id']}", headers=admin_headers
    )
    assert response.status_code == 204
    assert (
        client.get(f"/tasks/{created['id']}", headers=user_headers).status_code
        == 404
    )


def test_regular_user_gets_403_on_admin_delete(client, user_headers):
    created = client.post(
        "/tasks", json=TASK_PAYLOAD, headers=user_headers
    ).json()
    response = client.delete(
        f"/admin/tasks/{created['id']}", headers=user_headers
    )
    assert response.status_code == 403


def test_openapi_routes_grouped_by_tags(client):
    schema = client.get("/openapi.json").json()
    tags = set()
    for path in schema["paths"].values():
        for operation in path.values():
            tags.update(operation.get("tags", []))
    assert {"tasks", "users", "admin"} <= tags
